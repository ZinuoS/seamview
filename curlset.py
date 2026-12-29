#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""curlset: the curl lens on any set of tifxyz meshes, unattended.

    python seamview.py lens-set SET OUT [options]        (or: python curlset.py SET OUT [options])

SET is a folder (searched for tifxyz folders, that is, folders holding x.tif, y.tif, z.tif) or a JSON file:
    {"name": "...", "voxel_um": 9.362, "meshes": [{"id": "w059", "mesh": "path"}, ...]}     ("windings" is accepted too)
With a folder, --voxel-um is required: the tifxyz format does not say how large a voxel is.

What is measured. The turn of a direction carried round a square loop on the traced surface, in degrees: the sum of the
angle defects of the nodes inside the loop. It is the integral of the Gaussian curvature over the loop (Gauss-Bonnet),
no more. It needs no flattening. The flattening measures beside it (L2 stretch, area and angle distortion, a 10 mm
ruler) are those of the mesh against its own flat grid.

OUT/windings.csv       one row per mesh, also for a mesh that failed (status says why)
OUT/scroll.json        the same, pooled over the set, with the parameters
OUT/look_first.csv     the largest connected high-curl regions of every mesh, with positions
OUT/look_first_points.json   the same as VC3D point collections (vc_pointcollections_json_version 1)
OUT/meshes/ID.json, ID.npz   per mesh: the row, the regions, histograms, and the maps
OUT/progress.log       one line per mesh (the only file with times and memory in it)

A run that is stopped goes on where it was: a mesh is skipped if its files, the parameters and this program are
unchanged. A mesh that cannot be read is reported and the run goes on; the exit code is then 2."""
import argparse, csv, hashlib, io, json, math, os, resource, sys, time, uuid
import numpy as np
from scipy.ndimage import find_objects, label, maximum_filter

VERSION = 'curlset 1'
Q = 2.0 ** 40                                     # defects are summed as whole numbers of 2^-40 rad, so no sum depends on how the mesh was cut up
RING = [(0, 1), (1, 1), (1, 0), (0, -1), (-1, -1), (-1, 0)]      # the six neighbours under the diagonal (i, j)-(i+1, j+1)
HIST = np.r_[np.arange(0, 90, 0.05), np.inf]      # degrees, for pooling percentiles over a set


class MeshError(ValueError): pass


# ---------------------------------------------------------------- input
def read_tifxyz(d):
    """x, y, z as float32 (NaN where untraced), and the grid steps in voxels (down the rows, along the columns)."""
    import tifffile
    a = []
    for c in 'xyz':
        p = os.path.join(d, c + '.tif')
        if not os.path.isfile(p): raise MeshError(f'{c}.tif is missing')
        try: t = tifffile.imread(p)
        except Exception as e: raise MeshError(f'{c}.tif cannot be read ({type(e).__name__}: {str(e)[:80]})')
        if t.ndim != 2: raise MeshError(f'{c}.tif has {t.ndim} dimensions, 2 expected')
        if a and t.shape != a[0].shape: raise MeshError(f'{c}.tif is {t.shape}, x.tif is {a[0].shape}')
        a.append(np.array(t, dtype=np.float32))
    p = os.path.join(d, 'meta.json')
    if not os.path.isfile(p): raise MeshError('meta.json is missing')
    try: s = json.load(open(p))['scale']; su, sv = float(s[0]), float(s[1])
    except Exception as e: raise MeshError(f'meta.json has no usable "scale" ({type(e).__name__})')
    if not (np.isfinite([su, sv]).all() and 0 < su <= 10 and 0 < sv <= 10): raise MeshError(f'meta.json: scale {s} is not usable')
    if min(a[0].shape) < 3: raise MeshError(f'grid {a[0].shape} is smaller than 3 x 3')
    bad = ~(a[2] > 0) | ~np.isfinite(a[0]) | ~np.isfinite(a[1]) | ~np.isfinite(a[2])
    for t in a: t[bad] = np.nan
    if bad.all(): raise MeshError('no traced node')
    return a, (1 / sv, 1 / su)                     # scale is (along, down)


def digest(d):
    h = hashlib.sha256()
    for f in ('x.tif', 'y.tif', 'z.tif', 'meta.json'):
        p = os.path.join(d, f)
        if os.path.isfile(p):
            with open(p, 'rb') as fh:
                while b := fh.read(1 << 20): h.update(b)
        h.update(f.encode())
    return h.hexdigest()


# ---------------------------------------------------------------- geometry
def defects(P):
    """Angle defect (rad) at the interior nodes of P (H, W, 3): shape (H-2, W-2). NaN if one of the six triangles is
    missing or has no area (two nodes in one place)."""
    H, W = P.shape[:2]; c = P[1:-1, 1:-1]; R = [P[1 + a:H - 1 + a, 1 + b:W - 1 + b] - c for a, b in RING]; tot = np.zeros(c.shape[:2]); flat = np.zeros(c.shape[:2], bool)
    for k in range(6):
        u, v = R[k], R[(k + 1) % 6]; cr = np.cross(u, v); s = np.sqrt((cr * cr).sum(-1)); tot += np.arctan2(s, (u * v).sum(-1)); flat |= s == 0
    tot = 2 * np.pi - tot; tot[flat] = np.nan; return tot


def triangle_metrics(P, cv, cu):
    """Both triangles of every grid cell against their place in the flat grid: principal stretches s1 >= s2 and the
    area on the surface. Shape (2, H-1, W-1). Same definitions as flatboi's triangle_stretch (villa)."""
    a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; out = []
    for Su, Sv in (((b - a) / cu, (c - b) / cv), ((c - d) / cu, (d - a) / cv)):
        E, F, G = (Su * Su).sum(-1), (Su * Sv).sum(-1), (Sv * Sv).sum(-1); m = (E + G) / 2; r = np.sqrt(((E - G) / 2) ** 2 + F * F)
        out.append((np.sqrt(m + r), np.sqrt(np.maximum(m - r, 0)), np.sqrt(np.maximum(E * G - F * F, 0)) * cu * cv / 2))
    return [np.stack([o[k] for o in out]) for k in range(3)]


def boxsum_int(K, ok, n, m):
    """Sums of K over n x m nodes (n rows, m columns); a loop counts only if every node in it is there. Centred as
    scipy's uniform_filter centres (an even box leans to the low side). Whole numbers in, whole numbers out."""
    H, W = K.shape; out = np.zeros((H, W), np.int64); good = np.zeros((H, W), bool)
    if H < n or W < m: return out, good
    def S(a): s = np.zeros((H + 1, W + 1), np.int64); np.cumsum(np.cumsum(a, 0, dtype=np.int64), 1, out=s[1:, 1:]); return s[n:, m:] - s[:-n, m:] - s[n:, :-m] + s[:-n, :-m]
    k = S(np.where(ok, K, 0)); c = S(ok) == n * m; i, j = n // 2, m // 2
    out[i:i + k.shape[0], j:j + k.shape[1]] = np.where(c, k, 0); good[i:i + k.shape[0], j:j + k.shape[1]] = c; return out, good


def _window(a, n, m, up, left):
    """Sums of whole numbers over the n x m window that starts `up` rows above and `left` columns before each node; nodes outside the grid count as 0."""
    H, W = a.shape; s = np.zeros((H + 1, W + 1), np.int64); np.cumsum(np.cumsum(a, 0, dtype=np.int64), 1, out=s[1:, 1:]); i, j = np.arange(H), np.arange(W); r0, r1, c0, c1 = np.clip(i - up, 0, H), np.clip(i - up + n, 0, H), np.clip(j - left, 0, W), np.clip(j - left + m, 0, W)
    t = s[r1] - s[r0]; return t[:, c1] - t[:, c0]


def mean_turn_map(K, ok, n, m, chunk=512):
    """The mean turn, in degrees, of all the n x m loops that go round a node (up to n * m of them; at least half must
    be whole). One square loop has a hard rim, and a small bump beside a small hollow turns it by a large angle when
    the rim runs between them; the mean over all loops round the place does not depend on where a rim falls."""
    H, W = K.shape; T = np.full((H, W), np.nan, np.float32)
    for r0 in range(0, H, chunk):
        r1 = min(r0 + chunk, H); a, b = max(r0 - 2 * n, 0), min(r1 + 2 * n, H); s, g = boxsum_int(K[a:b], ok[a:b], n, m); u, l = n - 1 - n // 2, m - 1 - m // 2
        s = np.rint(s / 2 ** 12).astype(np.int64); q, c = _window(np.where(g, s, 0), n, m, u, l)[r0 - a:r1 - a], _window(g, n, m, u, l)[r0 - a:r1 - a]; f = (2 * c >= n * m) & ok[r0:r1]
        T[r0:r1] = np.where(f, np.degrees(q / np.maximum(c, 1) * (2 ** 12 / Q)), np.nan)
    return T


def folds(P):
    """Cells where the surface turns back on itself: the two triangles, or two neighbouring cells, face opposite ways.
    The same test as villa's scripts/check_sheet_grid.py (crossed quads, flipped neighbours)."""
    a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; t1, t2 = np.cross(b - a, d - a), np.cross(d - c, b - c); N = t1 + t2; f = (t1 * t2).sum(-1) < 0
    v = (N[:-1] * N[1:]).sum(-1) < 0; f[:-1] |= v; v = (N[:, :-1] * N[:, 1:]).sum(-1) < 0; f[:, :-1] |= v; return f


def turn_map(K, ok, n, m, chunk=512):
    """Degrees (float32, NaN where the loop is not whole), computed in strips of `chunk` rows with a margin."""
    H, W = K.shape; T = np.full((H, W), np.nan, np.float32)
    for r0 in range(0, H, chunk):
        r1 = min(r0 + chunk, H); a, b = max(r0 - n, 0), min(r1 + n, H); s, g = boxsum_int(K[a:b], ok[a:b], n, m)
        s, g = s[r0 - a:r1 - a], g[r0 - a:r1 - a]; T[r0:r1] = np.where(g, np.degrees(s / Q), np.nan)
    return T


def ruler(P3, cv, cu, mm, length=10.0, chunk=512):
    """Length on the surface minus length on the flat grid, for straight grid rulers of `length` mm (float32 mm).
    Rulers down the sheet are done in strips of columns, rulers along it in strips of rows."""
    out = []; H, W = P3[0].shape
    for ax, step in ((0, cv), (1, cu)):
        n = max(int(round(length / (step * mm))), 1)
        if (H, W)[ax] <= n: continue
        for s0 in range(0, (W, H)[ax], chunk):
            q = [c[:, s0:s0 + chunk].T if ax == 0 else c[s0:s0 + chunk] for c in P3]; d = np.sqrt(sum(np.diff(c, axis=1).astype(np.float64) ** 2 for c in q)); f = np.isfinite(d)
            S = lambda a: (lambda z: z[:, n:] - z[:, :-n])(np.concatenate([np.zeros((len(a), 1), np.int64), np.cumsum(a, 1, dtype=np.int64)], 1))
            g = S(f) == n; out.append((S(np.rint(np.where(f, d, 0) * 2 ** 24).astype(np.int64))[g] / 2 ** 24 * mm - n * step * mm).astype(np.float32))
    return np.concatenate(out) if out else np.zeros(0, np.float32)


# ---------------------------------------------------------------- where to look first
def regions(T, P3, cell_mm, thr, loop, top, fold=None):
    """Connected places where a loop turns an arrow by at least thr degrees, largest first. Dome-like and saddle-like
    loops count together, and gaps up to a quarter of a loop are bridged, because one dent gives a dome beside a saddle and
    is one place to look at. row, col: the node of the place nearest its centre of weight. peak: the largest turn."""
    f = np.isfinite(T); n, m = loop; H, W = T.shape
    if not f.any(): return [], 0
    near = f & ~boxsum_int(np.zeros(T.shape, np.int64), f, min(2 * (n // 2) + 1, H), min(2 * (m // 2) + 1, W))[1]      # loops at the rim of what can be measured
    A = np.where(f, np.abs(T), 0).astype(np.float64); hit = f & (A >= thr); r = (max(n // 8, 1), max(m // 8, 1))
    lab, k = label(maximum_filter(hit.astype(np.uint8), (2 * r[0] + 1, 2 * r[1] + 1)), np.ones((3, 3))); lab[~hit] = 0; out = []
    for i, sl in enumerate(find_objects(lab), 1):
        if sl is None: continue
        g = lab[sl] == i; t = np.where(g, A[sl], 0); I, J = np.nonzero(g); w = t[g]; r0, c0 = sl[0].start, sl[1].start; q = np.argmin((I - (I * w).sum() / w.sum()) ** 2 + (J - (J * w).sum() / w.sum()) ** 2)
        r_, c_ = int(I[q] + r0), int(J[q] + c0); p = np.unravel_index(np.argmax(t), t.shape); pr, pc = int(p[0] + r0), int(p[1] + c0); v = T[sl][g]; xyz = [float(a[r_, c_]) for a in P3]
        out.append(dict(loops=len(I), area_mm2=round(float(len(I) * cell_mm[0] * cell_mm[1]), 3), peak_deg=round(float(T[pr, pc]), 2), most_dome_deg=round(float(max(v.max(), 0)), 2), most_saddle_deg=round(float(min(v.min(), 0)), 2), down_mm=round(r_ * cell_mm[0], 2), along_mm=round(c_ * cell_mm[1], 2), row=r_, col=c_,
                        x=round(xyz[0], 1), y=round(xyz[1], 1), z=round(xyz[2], 1), peak_row=pr, peak_col=pc, height_mm=round((sl[0].stop - r0) * cell_mm[0], 2), width_mm=round((sl[1].stop - c0) * cell_mm[1], 2), folded_cells=int(fold[sl][g].sum()) if fold is not None else 0, at_rim=int(near[sl][g].mean() > .5)))
    out.sort(key=lambda d: (-d['loops'], -abs(d['peak_deg']), d['row'], d['col'])); return out[:top], len(out)


# ---------------------------------------------------------------- one mesh
def one(d, mm, loops=(1.5, 3.0, 6.0), thr=10.0, look_loop=3.0, look_deg=10.0, top=10, chunk=512, maps=True):
    P3, (cv, cu) = read_tifxyz(d); H, W = P3[2].shape; valid = np.isfinite(P3[2]); cell = (cv * mm, cu * mm); A2 = cu * cv / 2
    K = np.zeros((H, W), np.int64); ok = np.zeros((H, W), bool); fold = np.zeros((H, W), bool); sums = np.zeros((H - 1, 3)); linf = 0.0; la, ra = [], []
    for r0 in range(0, H, chunk):                                      # everything that needs the points themselves, strip by strip
        a, b = max(r0 - 1, 0), min(r0 + chunk + 1, H); P = np.stack([c[a:b] for c in P3], -1).astype(np.float64)
        if P.shape[0] >= 3: q = defects(P); g = np.isfinite(q); K[a + 1:b - 1, 1:-1] = np.rint(np.where(g, q, 0) * Q).astype(np.int64); ok[a + 1:b - 1, 1:-1] = g
        e = min(r0 + chunk, H - 1)
        if e <= r0: continue
        b_ = min(e + 2, H); fold[r0:e, :-1] = folds(np.stack([c[r0:b_] for c in P3], -1).astype(np.float64))[:e - r0]
        s1, s2, A = triangle_metrics(P[r0 - a:e + 1 - a], cv, cu); g = np.isfinite(A) & (A > 0); z = lambda x: np.where(g, x, 0).sum((0, 2))
        sums[r0:e, 0] = z(A); sums[r0:e, 1] = z((s1 ** 2 + s2 ** 2) / 2 * A); sums[r0:e, 2] = g.sum((0, 2))      # row by row, so the totals do not depend on the strips
        if g.any(): linf = max(linf, float(s1[g].max())); la.append(np.log(A[g] / A2).astype(np.float32)); ra.append((s1[g] / np.maximum(s2[g], 1e-9)).astype(np.float32))
    del P
    if not la: raise MeshError('no complete grid cell')
    la, ra = np.concatenate(la), np.concatenate(ra); area, l2a, nt = sums.sum(0); mla = math.log(area / nt / A2); pc = lambda x, q: float(np.percentile(x, q)); ab = np.abs(la)
    row = dict(status='ok', rows=H, cols=W, nodes=int(valid.sum()), node_mm_down=round(cell[0], 6), node_mm_along=round(cell[1], 6), area_mm2=round(float(area) * mm * mm, 3), grid_filled=round(float(valid.mean()), 5),
               no_defect=int(valid.sum() - ok.sum()), folded_cells=int(fold.sum()), l2_mean=round(math.sqrt(l2a / area), 6), linf=round(linf, 4), area_error=round(float((1 - np.exp(-np.abs(la - mla))).mean(dtype=np.float64)), 5),
               abs_log_area_p50=round(pc(ab, 50), 5), abs_log_area_p95=round(pc(ab, 95), 5), angle_ratio_p50=round(pc(ra, 50), 5), angle_ratio_p95=round(pc(ra, 95), 5)); del la, ra, ab
    e = ruler(P3, cv, cu, mm, chunk=chunk); q = len(e) > 0
    row.update(ruler10_n=len(e), ruler10_within_quarter_mm=round(float((np.abs(e) <= .25).mean()), 5) if q else None, ruler10_p05=round(pc(e, 5), 4) if q else None, ruler10_p95=round(pc(e, 95), 4) if q else None); del e
    hist, M, look, nreg = {}, {}, [], 0
    for L in loops:
        n, m = max(int(round(L / cell[0])), 1), max(int(round(L / cell[1])), 1); T = turn_map(K, ok, n, m, chunk); t = np.abs(T[np.isfinite(T)]); k = f'{L:g}mm'; q = len(t) > 0
        row.update({f'loops_{k}': len(t), f'loop_nodes_{k}': f'{n}x{m}', f'covered_{k}': round(len(t) / row['nodes'], 5), f'turn_p50_{k}': round(pc(t, 50), 3) if q else None,
                    f'turn_p95_{k}': round(pc(t, 95), 3) if q else None, f'above_{thr:g}deg_{k}': round(float((t > thr).mean()), 5) if q else None})
        hist[k] = sum(np.histogram(t[i:i + (1 << 20)], HIST)[0] for i in range(0, max(len(t), 1), 1 << 20)); del t
        B = mean_turn_map(K, ok, n, m, chunk); t = np.abs(B[np.isfinite(B)]); q = len(t) > 0
        row.update({f'mean_turn_covered_{k}': round(len(t) / row['nodes'], 5), f'mean_turn_p50_{k}': round(pc(t, 50), 3) if q else None, f'mean_turn_p95_{k}': round(pc(t, 95), 3) if q else None, f'mean_turn_above_{thr:g}deg_{k}': round(float((t > thr).mean()), 5) if q else None})
        hist['mean_' + k] = sum(np.histogram(t[i:i + (1 << 20)], HIST)[0] for i in range(0, max(len(t), 1), 1 << 20)); del t
        if L == look_loop: look, nreg = regions(B, P3, cell, look_deg, (n, m), top, fold)
        if maps: M['turn_' + k.replace('.', 'p')] = T; M['mean_turn_' + k.replace('.', 'p')] = B
    row['regions'] = nreg; return row, look, hist, M


# ---------------------------------------------------------------- a set
def mesh_list(src, voxel_um):
    if os.path.isdir(src):
        if not voxel_um: sys.exit('a folder of meshes needs --voxel-um')
        found = []
        for r, ds, fs in os.walk(src):
            ds.sort()
            if any(c + '.tif' in fs for c in 'xyz') and ('meta.json' in fs or all(c + '.tif' in fs for c in 'xyz')): found.append(r)
        if not found: sys.exit(f'no tifxyz folder under {src}')
        found.sort(); short = [os.path.relpath(f, src).replace(os.sep, '__') if f != src else os.path.basename(os.path.abspath(f)) for f in found]
        return os.path.basename(os.path.abspath(src)), voxel_um, list(zip(short, found))
    cfg = json.load(open(src)); base = os.path.dirname(os.path.abspath(src)); w = cfg.get('meshes') or cfg.get('windings') or sys.exit(f'{src}: neither "meshes" nor "windings"')
    um = voxel_um or cfg.get('voxel_um') or sys.exit(f'{src}: no voxel_um'); ids = [x['id'] for x in w]
    if len(set(ids)) < len(ids): sys.exit(f'{src}: the same id is used twice')
    return cfg.get('name', os.path.basename(src)), um, [(x['id'], x['mesh'] if os.path.isabs(x['mesh']) else os.path.join(base, x['mesh'])) for x in w]


def _write(path, data):
    t = path + '.part'
    with open(t, 'wb') as fh: fh.write(data if isinstance(data, bytes) else data.encode())
    os.replace(t, path)


def pooled(hist, q):
    c = np.cumsum(hist)
    if c[-1] == 0: return None
    i = int(np.searchsorted(c, q * c[-1])); return round(float(HIST[i] + .025), 3)


def points_json(name, looks):
    """VC3D point collections, one per region, coordinates in voxels of the scan the mesh was traced on."""
    col = {}; pid = 1
    for i, (w, r, d) in enumerate(looks, 1):
        rgb = [1.0, .55, .1] if d['peak_deg'] > 0 else [.2, .5, 1.0]
        col[str(i)] = dict(uuid=str(uuid.uuid5(uuid.NAMESPACE_URL, f'curl/{name}/{w}/{r}')), name=f"curl {w} #{r} {d['peak_deg']:+.0f} deg", points={str(pid): dict(p=[d['x'], d['y'], d['z']], creation_time=0, wind_a=None)}, metadata=dict(winding_is_absolute=False), color=rgb); pid += 1
    return json.dumps(dict(vc_pointcollections_json_version='1', collections=col), indent=1)


def run(src, out, voxel_um=None, loops=(1.5, 3.0, 6.0), thr=10.0, look_loop=3.0, look_deg=10.0, top=10, chunk=512, maps=True, jobs=1, quiet=False):
    name, um, todo = mesh_list(src, voxel_um); loops = tuple(sorted(set(loops) | {look_loop})); os.makedirs(os.path.join(out, 'meshes'), exist_ok=True)
    par = dict(version=VERSION, code=hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16], voxel_um=um, loops_mm=list(loops), threshold_deg=thr, look_loop_mm=look_loop, look_deg=look_deg, top=top, maps=maps)
    log = open(os.path.join(out, 'progress.log'), 'a')
    def say(s):
        log.write(time.strftime('%Y-%m-%dT%H:%M:%S ') + s + '\n'); log.flush()
        if not quiet: print(s, flush=True)
    t0 = time.time(); say(f'start: {name}, {len(todo)} meshes, voxel {um} um'); args = [(i, d, out, um, par, loops, thr, look_loop, look_deg, top, chunk, maps) for i, d in todo]; rows, hists, looks = [], {}, []
    if jobs > 1:
        from concurrent.futures import ProcessPoolExecutor
        ex = ProcessPoolExecutor(jobs); it = ex.map(_task, args)
    else: it = map(_task, args)
    for k, (i, rec, how, sec, mb) in enumerate(it, 1):
        rows.append(dict(id=i, **rec['row'])); say(f"[{k}/{len(todo)}] {i}: {rec['row']['status']}, {rec['row'].get('nodes', 0)} nodes, {how}, {sec:.2f} s, peak {mb:.0f} MB")
        for a, h in rec['hist'].items(): hists[a] = hists.get(a, 0) + np.bincount([x for x, _ in h], [y for _, y in h], len(HIST) - 1).astype(np.int64)
        looks += [(i, r, d) for r, d in enumerate(rec['look'], 1)]
    cols = list(dict.fromkeys(c for r in rows for c in r)); lines = [cols] + [[r.get(c, '') if r.get(c) is not None else '' for c in cols] for r in rows]; _csv(os.path.join(out, 'windings.csv'), lines)
    lc = ['rank', 'area_mm2', 'peak_deg', 'most_dome_deg', 'most_saddle_deg', 'down_mm', 'along_mm', 'row', 'col', 'x', 'y', 'z', 'height_mm', 'width_mm', 'peak_row', 'peak_col', 'loops', 'folded_cells', 'at_rim']
    _csv(os.path.join(out, 'look_first.csv'), [['id'] + lc] + [[i, r] + [d[c] for c in lc[1:]] for i, r, d in looks]); _write(os.path.join(out, 'look_first_points.json'), points_json(name, looks))
    good = [r for r in rows if r['status'] == 'ok']; tot = dict(name=name, meshes=len(rows), failed=len(rows) - len(good), nodes=sum(r['nodes'] for r in good), area_mm2=round(sum(r['area_mm2'] for r in good), 1), regions=sum(r['regions'] for r in good), parameters=par)
    for a, h in hists.items(): tot[('mean_turn_' + a[5:]) if a.startswith('mean_') else 'turn_' + a] = dict(loops=int(h.sum()), p50=pooled(h, .5), p95=pooled(h, .95), above_threshold=round(float(h[int(round(thr / .05)):].sum() / max(h.sum(), 1)), 5))
    _write(os.path.join(out, 'scroll.json'), json.dumps(tot, indent=1)); say(f"done: {len(good)} ok, {tot['failed']} failed, {tot['nodes']} nodes, {time.time() - t0:.1f} s"); log.close(); return tot, rows


def _csv(path, lines):
    s = io.StringIO(); csv.writer(s, lineterminator='\n').writerows(lines); _write(path, s.getvalue())


def _task(a):
    i, d, out, um, par, loops, thr, look_loop, look_deg, top, chunk, maps = a; t = time.time(); f = os.path.join(out, 'meshes', i); key = None
    try:
        key = hashlib.sha256((digest(d) + json.dumps(par, sort_keys=True)).encode()).hexdigest()
        if os.path.isfile(f + '.json') and (not maps or os.path.isfile(f + '.npz')):
            try:
                rec = json.load(open(f + '.json'))
                if rec['key'] == key: return i, rec, 'kept from an earlier run', time.time() - t, 0.0
            except (ValueError, KeyError): pass                          # a damaged record is made again
        row, look, hist, M = one(d, um * 1e-3, loops, thr, look_loop, look_deg, top, chunk, maps)
        if maps:
            np.savez_compressed(f + '.part.npz', **M); os.replace(f + '.part.npz', f + '.npz')
        rec = dict(key=key, row=row, look=look, hist={k: [[int(x), int(h[x])] for x in np.nonzero(h)[0]] for k, h in hist.items()})
    except (MeshError, MemoryError, OSError) as e: rec = dict(key=key, row=dict(status=f'failed: {e or type(e).__name__}'), look=[], hist={})
    if rec['row']['status'] == 'ok': _write(f + '.json', json.dumps(rec, indent=1))
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 if sys.platform != 'darwin' else 1048576); return i, rec, 'computed', time.time() - t, mb


def cli(p):
    p.add_argument('set'); p.add_argument('out'); p.add_argument('--voxel-um', type=float); p.add_argument('--loops', type=float, nargs='+', default=[1.5, 3.0, 6.0], help='loop sizes, mm'); p.add_argument('--threshold', type=float, default=10.0, help='degrees, for the "above" columns')
    p.add_argument('--look-loop', type=float, default=3.0); p.add_argument('--look-deg', type=float, default=10.0); p.add_argument('--top', type=int, default=10); p.add_argument('--chunk', type=int, default=512, help='rows held at once in double precision'); p.add_argument('--no-maps', action='store_true'); p.add_argument('--jobs', type=int, default=1); return p


def from_args(a): return 2 if run(a.set, a.out, a.voxel_um, a.loops, a.threshold, a.look_loop, a.look_deg, a.top, a.chunk, not a.no_maps, a.jobs)[0]['failed'] else 0


if __name__ == '__main__': sys.exit(from_args(cli(argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)).parse_args()))
