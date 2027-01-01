#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""flat: relax the grid of a tifxyz surface in the plane, and write the surface again on the relaxed grid.

    python seamview.py flat SET OUT [options]        (or: python flat.py SET OUT [options])

SET is a folder or a JSON file, as `lens` takes. With a folder, --voxel-um is required.

What is done. A tifxyz grid is a flattening: node (i, j) sits at q = (j cu, i cv) in the plane and at X in the scan.
On every m-th node (m nodes are about --sub-mm, 0.75 mm) each triangle has a Green strain E = (J^T J - I) / 2,
J = dX/dq. The strain energy is the mean of |E|^2 over the triangles, weighted by their area on the surface, and
"strain rms" is its square root. The nodes are then moved in the plane, the points in the scan held fixed, until that
energy stops falling (Gauss-Newton; a step is taken only if the energy falls and no triangle turns over). The share
of the energy that goes is the removable share; what stays is the strain no move in the plane takes out on this
patch, at this spacing, with this energy. Triangles strained by more than --tear (0.25) are left out throughout.
Symmetric Dirichlet energy, which SLIM minimises, is 4 + 4 |E|^2 to second order in the strain.

OUT/flat.csv            one row per surface, also for one that failed (status says why)
OUT/scroll.json         the medians over the set, with the parameters
OUT/maps/ID.png         strain of each cell, as given (left) and relaxed (right), black 0 to white 8 %
OUT/relaxed/ID.tifxyz   the same surface on the relaxed grid: x.tif, y.tif, z.tif, meta.json, the step of the input
OUT/meshes/ID.json      per surface: the row and the key it was made under
OUT/progress.log        one line per surface (the only file with times and memory in it)

The relaxed tifxyz. Every node of it is a point of the input surface (the input grid taken as triangles, split as
`lens` splits it); only where the nodes sit on that surface has changed. It is read back with the reader of `lens`
and every node is checked against the input triangles: `on_surface_max_vox` is the largest distance found and
`off_surface_nodes` counts nodes with no input triangle under them (it must be 0). `strain_rms_relaxed_grid` is the
strain of the written grid, measured as the input was, on one offset of the sub-grid. `strain_given_*` and
`strain_written_*` are the strain of the input grid and of the written grid at four spacings (every node, every
second, every m-th, every 2m-th), pooled over all offsets, and `held_out_share` is 1 - (written / given)^2 at m:
the written nodes are not the ones that were fitted. At spacings below m the written grid can have MORE strain
than the input. Not written (`area_kept`): tears; a rim narrower than m nodes; cells lacking a traced corner
(`rim_nodes_left_out`); nodes that two places of the input would both claim (`overlap_nodes`); the nodes of
neighbour pairs that would bridge a tear or an overlap (`bridge_pairs_cut`) and of triangles turned over against
the input (`turned_triangles_cut`). If any bridge or turned triangle is left after that, nothing is written. Nothing in the scan is resampled and no ink image is made or moved.

A run that is stopped goes on where it was, as `lens` does. A surface that cannot be read is reported; exit code 2."""
import argparse, hashlib, json, math, os, resource, sys, time
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
import curlset
from curlset import MeshError, _csv, _write

VERSION = 'flat 2'
R2 = math.sqrt(2.0)
NOTE = 'Written by seamview flat. The surface in the scan is that of the source: every node lies on the source grid taken as triangles. Only the parametrisation moved (relaxed in the plane to lower strain). Tears, a narrow rim, cells lacking a traced corner and places where the relaxed grid would overlap, bridge or turn over are not written.'


# ---------------------------------------------------------------- strain
def grid_tris(valid):
    """Two triangles per cell, split along (i, j)-(i+1, j+1) as curlset.triangle_metrics: (a, b, c) and (a, c, d)."""
    H, W = valid.shape; idx = np.arange(H * W).reshape(H, W); a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    T = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]); return T[valid.ravel()[T].all(1)]


def geom(q, X, T):
    """Per triangle: the inverse of its plane edge matrix, its signed plane area, Green strain (xx, yy, xy), area on the surface."""
    D = np.stack([q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]]], -1); det = D[:, 0, 0] * D[:, 1, 1] - D[:, 0, 1] * D[:, 1, 0]
    with np.errstate(all='ignore'): Di = np.stack([np.stack([D[:, 1, 1], -D[:, 0, 1]], -1), np.stack([-D[:, 1, 0], D[:, 0, 0]], -1)], -2) / det[:, None, None]
    S = np.stack([X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]], -1); J = S @ Di; C = np.swapaxes(J, 1, 2) @ J
    return Di, det / 2, np.stack([(C[:, 0, 0] - 1) / 2, (C[:, 1, 1] - 1) / 2, C[:, 0, 1] / 2], -1), np.linalg.norm(np.cross(S[:, :, 0], S[:, :, 1]), axis=1) / 2


def dens(E): return E[:, 0] ** 2 + E[:, 1] ** 2 + 2 * E[:, 2] ** 2


def energy(q, X, T, A): return float((A * dens(geom(q, X, T)[2])).sum() / A.sum())


def step(q, X, T, A):
    """The plane displacement w that takes out most strain to first order: least squares of sym grad w = E, weights A."""
    Di, _, E, _ = geom(q, X, T); n, m = len(q), len(T); sw = np.sqrt(A); g = [-(Di[:, 0] + Di[:, 1]), Di[:, 0], Di[:, 1]]; r, c, v = [], [], []; t = np.arange(m)
    for k in range(3):
        nx, ny = 2 * T[:, k], 2 * T[:, k] + 1; gx, gy = g[k][:, 0] * sw, g[k][:, 1] * sw
        r += [3 * t, 3 * t + 1, 3 * t + 2, 3 * t + 2]; c += [nx, ny, nx, ny]; v += [gx, gy, gy / R2, gx / R2]
    B = sp.csr_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), shape=(3 * m, 2 * n)); rhs = (E * np.array([1, 1, R2]) * sw[:, None]).ravel()
    used = np.unique(T); cols = np.stack([2 * used, 2 * used + 1], -1).ravel(); Bu = B[:, cols]; N = (Bu.T @ Bu).tocsc(); N = N + sp.identity(N.shape[0], format='csc') * (1e-10 * N.diagonal().mean())
    w = np.zeros(2 * n); w[cols] = spl.spsolve(N, Bu.T @ rhs); return w.reshape(n, 2)


def relax(q0, X, T, A, steps=10, tol=1e-4):
    """Returns the relaxed plane positions, the energy there and the number of steps taken."""
    q = q0.copy(); e = energy(q, X, T, A); n = 0
    for _ in range(steps):
        w = step(q, X, T, A); al = 1.0; ok = False
        for _h in range(8):
            q2 = q + al * w
            if (geom(q2, X, T)[1] > 0).all():
                e2 = energy(q2, X, T, A)
                if e2 < e: ok = True; break
            al /= 2
        if not ok: break
        n += 1; fall = (e - e2) / e; q, e = q2, e2
        if fall < tol: break
    return q, e, n


def setup(P, cv, cu, m, tear):
    """Every m-th node: shape, points, plane positions (voxels), the triangles kept, their areas, the number left out as tears."""
    Ps = P[::m, ::m]; H, W = Ps.shape[:2]; valid = np.isfinite(Ps[..., 2]); X = np.nan_to_num(Ps.reshape(-1, 3)); ii, jj = np.mgrid[0:H, 0:W]
    q0 = np.stack([jj.ravel() * cu * m, ii.ravel() * cv * m], -1).astype(float); T = grid_tris(valid)
    if not len(T): return (H, W), X, q0, T, np.zeros(0), 0
    _, _, E, A = geom(q0, X, T); keep = np.sqrt(dens(E)) <= tear; return (H, W), X, q0, T[keep], A[keep], int((~keep).sum())


# ---------------------------------------------------------------- the relaxed surface
def regrid(P, shape, q0, q1, T, m, cv, cu, tear):
    """The input surface at the nodes of a regular grid in the relaxed plane. Returns (H', W', 3), NaN where nothing is
    written, and the number of nodes left out because two places of the input claim them (the relaxed mesh overlaps
    itself there). A node whose input triangle is itself a tear (strained by more than `tear`) is not written either."""
    H, W = P.shape[:2]; u = np.unique(T); lo = q1[u].min(0); o = np.floor(lo / (cu, cv)); n = np.ceil(q1[u].max(0) / (cu, cv)) - o + 1; Wn, Hn = int(n[0]), int(n[1])
    g1 = q1 / (cu, cv) - o; g0 = q0 / (cu, cv)                                   # both in nodes: relaxed (output index) and input (input index)
    a, b, c = g1[T[:, 0]], g1[T[:, 1]], g1[T[:, 2]]; mn = np.floor(np.minimum(np.minimum(a, b), c)).astype(int); K = int((np.ceil(np.maximum(np.maximum(a, b), c)) - mn).max()) + 1
    node, fi, fj = [], [], []; k = np.arange(K)
    for s in range(0, len(T), 20000):
        t = slice(s, s + 20000); px = mn[t, 0, None, None] + k[None, None, :]; py = mn[t, 1, None, None] + k[None, :, None]; A_, B_, C_ = a[t, None, None], b[t, None, None], c[t, None, None]
        d = (B_[..., 0] - A_[..., 0]) * (C_[..., 1] - A_[..., 1]) - (B_[..., 1] - A_[..., 1]) * (C_[..., 0] - A_[..., 0])
        l1 = ((px - A_[..., 0]) * (C_[..., 1] - A_[..., 1]) - (py - A_[..., 1]) * (C_[..., 0] - A_[..., 0])) / d; l2 = ((B_[..., 0] - A_[..., 0]) * (py - A_[..., 1]) - (B_[..., 1] - A_[..., 1]) * (px - A_[..., 0])) / d; l0 = 1 - l1 - l2
        ins = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9) & (px >= 0) & (px < Wn) & (py >= 0) & (py < Hn); ti, yy, xx = np.nonzero(ins); tt = T[t][ti]; w = np.stack([l0[ins], l1[ins], l2[ins]], -1)
        src = (w[:, :, None] * g0[tt]).sum(1); node.append(py[ti, yy, 0] * Wn + px[ti, 0, xx]); fj.append(src[:, 0]); fi.append(src[:, 1])
    node, fi, fj = np.concatenate(node), np.concatenate(fi), np.concatenate(fj); un, first, inv = np.unique(node, return_index=True, return_inverse=True)
    twice = np.zeros(len(un), bool); np.logical_or.at(twice, inv, (np.abs(fi - fi[first][inv]) > 1e-3) | (np.abs(fj - fj[first][inv]) > 1e-3)); over = int(twice.sum()); un, fi, fj = un[~twice], fi[first][~twice], fj[first][~twice]
    ci = np.clip(np.floor(fi).astype(int), 0, H - 2); cj = np.clip(np.floor(fj).astype(int), 0, W - 2); v = (fi - ci)[:, None]; uu = (fj - cj)[:, None]
    A_, B_, C_, D_ = P[ci, cj], P[ci, cj + 1], P[ci + 1, cj + 1], P[ci + 1, cj]; up = uu >= v                      # (a, b, c) holds u >= v; (a, c, d) the rest
    with np.errstate(invalid='ignore'):
        Su = np.where(up, B_ - A_, C_ - D_) / cu; Sv = np.where(up, C_ - B_, D_ - A_) / cv; Xn = A_ + uu * cu * Su + v * cv * Sv
        E, F, G = (Su * Su).sum(-1), (Su * Sv).sum(-1), (Sv * Sv).sum(-1); Xn[~(((E - 1) ** 2 + (G - 1) ** 2 + 2 * F * F) / 4 <= tear * tear)] = np.nan
        ok3 = np.isfinite(Xn).all(-1); full = np.isfinite(A_).all(-1) & np.isfinite(B_).all(-1) & np.isfinite(C_).all(-1) & np.isfinite(D_).all(-1); rim = int((ok3 & ~full).sum()); Xn[~full] = np.nan      # a cell counts when its four corners are traced, as a reader of quads takes it
    out = np.full((Hn * Wn, 3), np.nan); out[un] = Xn; src = np.full((Hn * Wn, 2), np.nan); src[un] = np.stack([fi, fj], -1); src[~np.isfinite(out).all(-1)] = np.nan
    return out.reshape(Hn, Wn, 3), src.reshape(Hn, Wn, 2), over, rim


def faults(src, lim=2.0):
    """Where the written grid does not follow the input grid. src (H, W, 2) holds the place (row, column, in input nodes) that
    each written node came from, NaN where none. Returns a mask of the nodes of neighbour pairs whose places lie more than
    `lim` input nodes apart (a bridge across a tear or an overlap), the number of such pairs, a mask of the nodes of written
    triangles that are turned over against the input grid, and the number of such triangles."""
    ok = np.isfinite(src).all(-1); bridge = np.zeros(ok.shape, bool); pairs = 0
    with np.errstate(invalid='ignore'):
        b = ok[1:] & ok[:-1] & (np.abs(src[1:] - src[:-1]).max(-1) > lim); bridge[1:] |= b; bridge[:-1] |= b; pairs += int(b.sum())
        b = ok[:, 1:] & ok[:, :-1] & (np.abs(src[:, 1:] - src[:, :-1]).max(-1) > lim); bridge[:, 1:] |= b; bridge[:, :-1] |= b; pairs += int(b.sum())
    T = grid_tris(ok & ~bridge); p = src.reshape(-1, 2)[:, ::-1]; e1, e2 = p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]; bad = T[e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] <= 0]
    turned = np.zeros(ok.size, bool); turned[bad.ravel()] = True; return bridge, pairs, turned.reshape(ok.shape), int(len(bad))


def pooled(P, cv, cu, k, tear):
    """Strain rms of the grid P on every k-th node, pooled over all k x k offsets (each node is used once)."""
    s = a = 0.0
    for oa in range(k):
        for ob in range(k):
            _, X, q0, T, A, _ = setup(P[oa:, ob:], cv, cu, k, tear)
            if len(T): s += float((A * dens(geom(q0, X, T)[2])).sum()); a += float(A.sum())
    return math.sqrt(s / a) if a else float('nan')


def relaxed(P, cv, cu, m, tear):
    """The whole of `flat` on one grid in memory: the fit on every m-th node and the surface on the relaxed grid, with the
    nodes of bridges and turned triangles taken out. Raises MeshError if any is left after that."""
    shape, X, q0, T, A, tears = setup(P, cv, cu, m, tear)
    if len(T) < 50: raise MeshError(f'only {len(T)} triangles at every {m}th node')
    e0 = energy(q0, X, T, A); q1, e1, n = relax(q0, X, T, A) if e0 > 0 else (q0, e0, 0); Xn, src, over, rim = regrid(P, shape, q0, q1, T, m, cv, cu, tear)
    bridge, pairs, _, _ = faults(src); Xn[bridge] = np.nan; src[bridge] = np.nan; _, _, turned, nt = faults(src); Xn[turned] = np.nan; src[turned] = np.nan; _, p2, _, t2 = faults(src)
    if p2 or t2: raise MeshError(f'the relaxed grid still has {p2} bridges and {t2} turned triangles after the cut; nothing is written')
    return dict(shape=shape, X=X, q0=q0, q1=q1, T=T, A=A, tears=tears, e0=e0, e1=e1, solves=n, Xn=Xn, overlap=over, rim=rim, bridge_pairs=pairs, turned=nt)


def write_tifxyz(d, Xn, meta):
    import tifffile
    os.makedirs(d, exist_ok=True); bad = ~np.isfinite(Xn).all(-1)
    for k, c in enumerate('xyz'):
        a = Xn[..., k].astype(np.float32); a[bad] = -1; tifffile.imwrite(os.path.join(d, c + '.tif.part'), a); os.replace(os.path.join(d, c + '.tif.part'), os.path.join(d, c + '.tif'))
    _write(os.path.join(d, 'meta.json'), json.dumps(meta, indent=4))


def on_surface(Q, P, near=8, chunk=20000):
    """Q (n, 3) against the triangles of the grid P: the largest distance to a triangle under the point, and how many
    points have no triangle under them. Search by the nearest nodes (8, then 64 for a point not placed within 0.01), so it
    shares nothing with regrid."""
    from scipy.spatial import cKDTree
    H, W = P.shape[:2]; ok = np.isfinite(P).all(-1); ij = np.argwhere(ok); tree = cKDTree(P[ok]); worst = 0.0; off = 0
    for s in range(0, len(Q), chunk):
        q = Q[s:s + chunk]; nn = ij[tree.query(q, k=near)[1]]; best = np.full(len(q), np.inf)
        for di in (-1, 0):
            for dj in (-1, 0):
                ci = np.clip(nn[..., 0] + di, 0, H - 2); cj = np.clip(nn[..., 1] + dj, 0, W - 2); A_, B_, C_, D_ = P[ci, cj], P[ci, cj + 1], P[ci + 1, cj + 1], P[ci + 1, cj]
                for a, b, c in ((A_, B_, C_), (A_, C_, D_)):
                    with np.errstate(all='ignore'):
                        e1, e2, r = b - a, c - a, q[:, None] - a; n = np.cross(e1, e2); nn2 = (n * n).sum(-1); l1 = (np.cross(r, e2) * n).sum(-1) / nn2; l2 = (np.cross(e1, r) * n).sum(-1) / nn2
                        dist = np.abs((r * n).sum(-1)) / np.sqrt(nn2); inside = (l1 >= -1e-3) & (l2 >= -1e-3) & (l1 + l2 <= 1 + 1e-3) & np.isfinite(dist)
                    best = np.minimum(best, np.where(inside, dist, np.inf).min(1))
        far = ~(best <= 0.01)                                        # where the surface lies folded on itself the nearest nodes may be those of another layer: look again, wider
        if far.any() and near < 64: w2, o2 = on_surface(q[far], P, 64, chunk); best = best[~far]; worst = max(worst, w2); off += o2
        off += int(np.isinf(best).sum()); worst = max(worst, float(best[np.isfinite(best)].max(initial=0.0)))
    return worst, off


def picture(path, shape, T, e0, e1, top=0.08, px=3):
    from PIL import Image
    H, W = shape; nc = (H - 1) * (W - 1); ci = (T[:, 0] // W) * (W - 1) + T[:, 0] % W; out = []
    for e in (e0, e1):
        s = np.zeros(nc); n = np.zeros(nc); np.add.at(s, ci, e); np.add.at(n, ci, 1); g = np.sqrt(s / np.maximum(n, 1)).reshape(H - 1, W - 1) / top
        rgb = np.stack([np.clip(1.6 * g, 0, 1), np.clip(1.6 * g - 0.5, 0, 1), np.clip(0.35 + 0.4 * g - 1.5 * (g - 0.5) ** 2, 0, 1) * (g > 0)], -1); rgb[g > 1] = 1; rgb[n.reshape(H - 1, W - 1) == 0] = 1
        out.append((255 * rgb).astype(np.uint8))
    im = np.concatenate([out[0], np.full((H - 1, 4, 3), 255, np.uint8), out[1]], 1); os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(im).resize((im.shape[1] * px, im.shape[0] * px), Image.NEAREST).save(path + '.part.png'); os.replace(path + '.part.png', path)


# ---------------------------------------------------------------- one surface
def one(d, mm, out, i, sub_mm=0.75, tear=0.25, maps=True, tifxyz=True):
    P3, (cv, cu) = curlset.read_tifxyz(d); P = np.stack(P3, -1).astype(np.float64); del P3; H, W = P.shape[:2]; m = max(1, round(sub_mm / (cu * mm)))
    r = relaxed(P, cv, cu, m, tear); shape, X, q0, q1, T, A, e0, e1 = (r[k] for k in ('shape', 'X', 'q0', 'q1', 'T', 'A', 'e0', 'e1'))
    row = dict(status='ok', rows=H, cols=W, node_mm=round(cu * mm, 6), sub_step=m, sub_mm=round(cu * mm * m, 6), nodes=int(len(np.unique(T))), triangles=int(len(T)), tears=r['tears'],
               strain_rms_before=round(math.sqrt(e0), 6), strain_rms_after=round(math.sqrt(e1), 6), removable_share=round(1 - e1 / e0, 4) if e0 > 0 else 0.0, solves=r['solves'])
    if maps: picture(os.path.join(out, 'maps', i + '.png'), shape, T, dens(geom(q0, X, T)[2]), dens(geom(q1, X, T)[2]))
    if tifxyz:
        Xn = r['Xn']; dd = os.path.join(out, 'relaxed', i + '.tifxyz'); src = json.load(open(os.path.join(d, 'meta.json'))); good = np.isfinite(Xn).all(-1)
        Tn = grid_tris(good); Xf = np.nan_to_num(Xn.reshape(-1, 3)); area = float((np.linalg.norm(np.cross(Xf[Tn[:, 1]] - Xf[Tn[:, 0]], Xf[Tn[:, 2]] - Xf[Tn[:, 0]]), axis=1) / 2).sum())
        Tf = grid_tris(np.isfinite(P).all(-1)); Pf = np.nan_to_num(P.reshape(-1, 3)); area0 = float((np.linalg.norm(np.cross(Pf[Tf[:, 1]] - Pf[Tf[:, 0]], Pf[Tf[:, 2]] - Pf[Tf[:, 0]]), axis=1) / 2).sum()); del Tf, Pf
        meta = dict(src)
        if 'bbox' in meta: meta['bbox'] = [[float(x) for x in Xn[good].min(0)], [float(x) for x in Xn[good].max(0)]]
        if 'area_vx2' in meta: meta['area_vx2'] = area
        if isinstance(meta.get('uuid'), str): meta['uuid'] = meta['uuid'] + '_flat'
        meta['seamview_flat'] = dict(note=NOTE, version=VERSION, source=os.path.basename(os.path.normpath(d)), source_sha256=curlset.digest(d), sub_step=m, tear=tear, strain_rms_before=row['strain_rms_before'], strain_rms_after=row['strain_rms_after'])
        write_tifxyz(dd, Xn, meta); del Xn, Xf
        R3, (rv, ru) = curlset.read_tifxyz(dd); R = np.stack(R3, -1).astype(np.float64); worst, off = on_surface(R[np.isfinite(R).all(-1)], P)        # read back with the reader of `lens`
        _, X2, p0, T2, A2, _ = setup(R, rv, ru, m, tear); back = math.sqrt(energy(p0, X2, T2, A2)) if len(T2) else float('nan')
        row.update(relaxed_rows=R.shape[0], relaxed_cols=R.shape[1], relaxed_nodes=int(np.isfinite(R).all(-1).sum()), area_kept=round(area / area0, 4), overlap_nodes=r['overlap'], rim_nodes_left_out=r['rim'], bridge_pairs_cut=r['bridge_pairs'], turned_triangles_cut=r['turned'],
                   strain_rms_relaxed_grid=round(back, 6), on_surface_max_vox=round(worst, 5), off_surface_nodes=off)
        for name, k in (('node', 1), ('2node', 2), ('sub', m), ('2sub', 2 * m)):                                   # the given grid and the written one at four spacings, every offset
            row['strain_given_' + name] = round(pooled(P, cv, cu, k, tear), 6); row['strain_written_' + name] = round(pooled(R, rv, ru, k, tear), 6)
        row['held_out_share'] = round(1 - (row['strain_written_sub'] / row['strain_given_sub']) ** 2, 4)
    return row


def _task(a):
    i, d, out, um, par = a; t = time.time(); f = os.path.join(out, 'meshes', i); key = None
    try:
        key = hashlib.sha256((curlset.digest(d) + json.dumps(par, sort_keys=True)).encode()).hexdigest()
        if os.path.isfile(f + '.json') and (not par['tifxyz'] or os.path.isfile(os.path.join(out, 'relaxed', i + '.tifxyz', 'meta.json'))):
            try:
                rec = json.load(open(f + '.json'))
                if rec['key'] == key: return i, rec, 'kept from an earlier run', time.time() - t, 0.0
            except (ValueError, KeyError): pass
        rec = dict(key=key, row=one(d, um * 1e-3, out, i, par['sub_mm'], par['tear'], par['maps'], par['tifxyz']))
    except (MeshError, MemoryError, OSError) as e: rec = dict(key=key, row=dict(status=f'failed: {e or type(e).__name__}'))
    if rec['row']['status'] == 'ok': _write(f + '.json', json.dumps(rec, indent=1))
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 if sys.platform != 'darwin' else 1048576); return i, rec, 'computed', time.time() - t, mb


def params(um, sub_mm=0.75, tear=0.25, maps=True, tifxyz=True):
    return dict(version=VERSION, code=hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16], voxel_um=um, sub_mm=sub_mm, tear=tear, maps=maps, tifxyz=tifxyz)


def run(src, out, voxel_um=None, sub_mm=0.75, tear=0.25, maps=True, tifxyz=True, jobs=1, quiet=False):
    name, um, todo = curlset.mesh_list(src, voxel_um); os.makedirs(os.path.join(out, 'meshes'), exist_ok=True); par = params(um, sub_mm, tear, maps, tifxyz); log = open(os.path.join(out, 'progress.log'), 'a')
    def say(s):
        log.write(time.strftime('%Y-%m-%dT%H:%M:%S ') + s + '\n'); log.flush()
        if not quiet: print(s, flush=True)
    t0 = time.time(); say(f'start: {name}, {len(todo)} surfaces, voxel {um} um'); args = [(i, d, out, um, par) for i, d in todo]; rows = []
    if jobs > 1:
        from concurrent.futures import ProcessPoolExecutor
        it = ProcessPoolExecutor(jobs).map(_task, args)
    else: it = map(_task, args)
    for k, (i, rec, how, sec, mb) in enumerate(it, 1):
        rows.append(dict(id=i, **rec['row'])); r = rec['row']; say(f"[{k}/{len(todo)}] {i}: {r['status']}, strain rms {r.get('strain_rms_before', '')} to {r.get('strain_rms_after', '')}, {how}, {sec:.2f} s, peak {mb:.0f} MB")
    cols = list(dict.fromkeys(c for r in rows for c in r)); _csv(os.path.join(out, 'flat.csv'), [cols] + [[r.get(c, '') if r.get(c) is not None else '' for c in cols] for r in rows])
    good = [r for r in rows if r['status'] == 'ok']; med = lambda k: round(float(np.median([r[k] for r in good])), 6) if good else None; rng = lambda k: [min(r[k] for r in good), max(r[k] for r in good)] if good else None
    tot = dict(name=name, surfaces=len(rows), failed=len(rows) - len(good), strain_rms_before_median=med('strain_rms_before'), strain_rms_after_median=med('strain_rms_after'), removable_share_median=med('removable_share'), removable_share_range=rng('removable_share'), parameters=par)
    if good and tifxyz: tot.update(on_surface_max_vox=max(r['on_surface_max_vox'] for r in good), off_surface_nodes=sum(r['off_surface_nodes'] for r in good), overlap_nodes=sum(r['overlap_nodes'] for r in good), rim_nodes_left_out=sum(r['rim_nodes_left_out'] for r in good), bridge_pairs_cut=sum(r['bridge_pairs_cut'] for r in good), turned_triangles_cut=sum(r['turned_triangles_cut'] for r in good), area_kept_median=med('area_kept'), strain_rms_relaxed_grid_median=med('strain_rms_relaxed_grid'),
                               held_out_share_median=med('held_out_share'), **{k + '_median': med(k) for k in good[0] if k.startswith(('strain_given_', 'strain_written_'))})
    _write(os.path.join(out, 'scroll.json'), json.dumps(tot, indent=1)); say(f"done: {len(good)} ok, {tot['failed']} failed, {time.time() - t0:.1f} s"); log.close(); return tot, rows


def cli(p):
    p.add_argument('set'); p.add_argument('out'); p.add_argument('--voxel-um', type=float); p.add_argument('--sub-mm', type=float, default=0.75, help='spacing of the nodes used, mm'); p.add_argument('--tear', type=float, default=0.25, help='triangles strained by more than this are left out')
    p.add_argument('--no-maps', action='store_true'); p.add_argument('--no-tifxyz', action='store_true', help='numbers and maps only'); p.add_argument('--jobs', type=int, default=1); return p


def from_args(a): return 2 if run(a.set, a.out, a.voxel_um, a.sub_mm, a.tear, not a.no_maps, not a.no_tifxyz, a.jobs)[0]['failed'] else 0


if __name__ == '__main__': sys.exit(from_args(cli(argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)).parse_args()))
