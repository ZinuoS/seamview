#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""seamview: lay consecutive traced windings of a rolled sheet edge to edge by surface geometry, measure whether the
row pattern of an ink prediction carries across each seam (with a shifted control), and write one offline 3D page.

    python seamview.py run CONFIG.json OUTDIR      joins.json, seams.json, seams.csv, unroll_data.json, unroll.html
    python seamview.py lens SET OUTDIR             the curl lens on any set of tifxyz meshes, unattended: windings.csv,
                                                   scroll.json, look_first.csv, look_first_points.json (see curlset.py)
    python seamview.py flat SET OUTDIR             relaxes the grid of each tifxyz surface in the plane: flat.csv, strain maps,
                                                   and the surface again on the relaxed grid as a tifxyz (see flat.py)
    python seamview.py rowcal MAP --mm-per-px X    row calibration of one ink-prediction map (see rowcal.py)
    python seamview.py page-lens CONFIG.json OUTDIR   adds the page lenses (curl, unseen turns, row period) to an OUTDIR
                                                   made by `run --no-lenses`; `run` does this itself by default
    python seamview.py batch MANIFEST OUTDIR       lens, run and rowcal over many scrolls or volumes, resumable and in shards (see batch.py)
    python seamview.py synth OUTDIR [--broken]     a synthetic roll with a planted row pattern, and its config

Input per winding: a tifxyz surface (x.tif, y.tif, z.tif, meta.json) and one 8-bit ink prediction image that spans
the whole surface grid. Nothing here interprets the content of any image. See README.md for what is and is not shown."""
import argparse, base64, csv, glob, io, json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, uniform_filter, uniform_filter1d
from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
PX = 0.1          # mm, sampling of the row profiles
b64 = lambda a: base64.b64encode(a if isinstance(a, bytes) else np.ascontiguousarray(a).tobytes()).decode()


# ---------------------------------------------------------------- input
def load_mesh(d):
    import curlset
    try: a, _ = curlset.read_tifxyz(d)                                     # says what is wrong with a malformed mesh
    except curlset.MeshError as e: sys.exit(f'{d}: {e}')
    p = np.stack(a, -1)
    meta = json.load(open(os.path.join(d, 'meta.json'))) if os.path.exists(os.path.join(d, 'meta.json')) else {}
    return p, float(meta.get('scale', [0.05])[0])


class Ink:
    """Ink image with its map to the surface grid: pixel centre (i, j) sits at grid row i * H / h, column j * W / w."""
    def __init__(s, path, shape):
        a = np.asarray(Image.open(path).convert('L'))
        s.v = uniform_filter((a > 6).astype(np.float32), 25) > .5          # valid = a prediction was published here
        s.a = np.where(s.v, a, 0).astype(np.uint8)
        s.ky, s.kx = shape[0] / a.shape[0], shape[1] / a.shape[1]            # grid steps per pixel
        n = s.v.sum(0); c = np.nonzero(n > .5 * np.median(n[n > 0]))[0]; s.c0, s.c1 = c[0] * s.kx, c[-1] * s.kx

    def profile(s, u0, u1, cell, dv=0.0):
        """Band-passed row profile of grid columns u0..u1. Returns first bin, values on a PX mm grid, raw means."""
        j0, j1 = max(int(round(u0 / s.kx)), 0), min(int(round(u1 / s.kx)), s.a.shape[1]); want = (u1 - u0) / s.kx
        if j1 - j0 < 5: return 0, np.zeros(0), np.zeros(0)
        S, V = s.a[:, j0:j1].sum(1, dtype=np.float64) / 255, s.v[:, j0:j1].sum(1).astype(float)
        y = ((np.arange(len(S)) + .5) * s.ky + dv) * cell / PX; b = np.floor(y).astype(int); o = b.min(); b -= o; n = b.max() + 1
        S = np.bincount(b, S, n); V = np.bincount(b, V, n); C = np.bincount(b, minlength=n) * want
        ok = V >= .5 * C; p = np.where(ok, S / np.maximum(V, 1), 0); m = ok.astype(float)
        g = lambda sg: gaussian_filter1d(p * m, sg / PX, mode='constant') / np.maximum(gaussian_filter1d(m, sg / PX, mode='constant'), 1e-6)
        q = g(.3) - g(3.0); q[~ok] = np.nan
        return o, q, p


# ---------------------------------------------------------------- geometry of a join (no ink is used)
def _dense(P, c0, c1, F=6):
    c0 = max(c0, 0); c1 = min(c1, P.shape[1] - 1); Q = P[:, c0:c1 + 1]
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, :-1], Q[1:, 1:]
    ok = np.isfinite(a + b + c + d).all(-1); I, J = np.nonzero(ok); a, b, c, d = a[ok], b[ok], c[ok], d[ok]; q, uv = [], []
    for i in range(F):
        for j in range(F):
            s, t = (i + .5) / F, (j + .5) / F
            q.append(a * (1 - s) * (1 - t) + b * (1 - s) * t + c * s * (1 - t) + d * s * t); uv.append(np.stack([I + s, J + c0 + t], 1))
    return np.concatenate(q), np.concatenate(uv)


def join_offset(A, B, reach=3.0):
    """Where the left edge of B lies on the surface of A near A's right edge: offset (du, dv) of B in A's grid, in
    grid steps. Nodes of B's first 100 columns are matched to A's last 120 columns within `reach` voxels."""
    A = A.astype(np.float64); B = B.astype(np.float64)
    qa, ua = _dense(A, A.shape[1] - 120, A.shape[1]); r = dict(n=0)
    if len(qa) == 0: return r
    pts = B[:, :100]; I, J = np.nonzero(np.isfinite(pts[..., 0])); d, k = cKDTree(qa).query(pts[I, J], distance_upper_bound=reach); g = np.isfinite(d)
    du = ua[k[g], 1] - J[g]; dv = ua[k[g], 0] - I[g]; r['n'] = int(g.sum())
    if r['n'] > 30:
        f = np.abs(du - np.median(du)) < 12
        r.update(du=float(np.median(du[f])), dv=float(np.median(dv[f])), dv_iqr=float(np.subtract(*np.percentile(dv[f], [75, 25]))), share=float(f.mean()))
    return r


# ---------------------------------------------------------------- the measure
def corr(P, Q, s=0):
    (o, p), (t, q) = P, Q; t = t + s; lo, hi = max(o, t), min(o + len(p), t + len(q))
    if hi <= lo: return np.nan, 0
    x, y = p[lo - o:hi - o], q[lo - t:hi - t]; f = np.isfinite(x) & np.isfinite(y); n = int(f.sum())
    if n < 30: return np.nan, n
    x = x[f] - x[f].mean(); y = y[f] - y[f].mean(); den = np.sqrt((x * x).sum() * (y * y).sum())
    return (float((x * y).sum() / den) if den > 1e-12 * n else np.nan), n      # a blank strip has a profile of rounding errors, which must not be correlated

SHIFTS = [s for k in range(15, 201) for s in (k, -k)]       # 1.5 to 20 mm up and down, in 0.1 mm steps


def seam_test(P, Q, minmm):
    r0, n0 = corr(P, Q)
    if n0 * PX < minmm or not np.isfinite(r0): return None
    null = np.array([r for r, n in (corr(P, Q, s) for s in SHIFTS) if n >= .6 * n0]); null = null[np.isfinite(null)]
    if len(null) < 20: return None
    return dict(r=r0, common_mm=round(n0 * PX, 1), n_shifts=len(null), control_mean=float(null.mean()), control_p05=float(np.percentile(null, 5)),
                control_p95=float(np.percentile(null, 95)), p=float((1 + (null >= r0).sum()) / (1 + len(null))), percentile=float((null < r0).mean()), _null=null)


def group(T, rng):
    T = [t for t in T if t]
    if not T: return dict(joins=0, verdict='not measurable')
    r = np.mean([t['r'] for t in T]); D = np.zeros(10000)
    for t in T: D += rng.choice(t['_null'], 10000)
    D /= len(T); pc = float(np.mean([t['percentile'] for t in T])); p = float((1 + (D >= r).sum()) / 10001)
    return dict(joins=len(T), mean_r=float(r), median_r=float(np.median([t['r'] for t in T])), control_mean=float(D.mean()), control_p95=float(np.percentile(D, 95)), control_max=float(D.max()),
                joint_p=p, mean_percentile=pc, joins_p_below_0p05=int(sum(t['p'] < .05 for t in T)), joins_r_above_control_mean=int(sum(t['r'] > t['control_mean'] for t in T)),
                verdict='rows continue' if p < .01 and pc >= .75 else 'weak' if p < .01 else 'at chance')


def half(o, q):          # profiles for the page: 0.2 mm bins, null where there is no valid data
    if o % 2: o, q = o - 1, np.r_[np.nan, q]
    if len(q) % 2: q = np.r_[q, np.nan]
    m = q.reshape(-1, 2).mean(1) if len(q) else q
    return int(o // 2), [None if not np.isfinite(x) else round(float(x), 4) for x in m]


# ---------------------------------------------------------------- run
def run(cfg_path, out, factor=4, tex=3, quality=60, rows=5, width=15.0, minmm=25.0, seed=139, quiet=False, lenses=True):
    cfg = json.load(open(cfg_path)); base = os.path.dirname(os.path.abspath(cfg_path)); os.makedirs(out, exist_ok=True)
    say = (lambda *a: None) if quiet else print
    rp = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    Wd = cfg['windings']; ids = [w['id'] for w in Wd]; MM = cfg['voxel_um'] * 1e-3
    laid = [w['id'] for w in Wd if not w.get('aside_of')]; aside = {w['id']: w['aside_of'] for w in Wd if w.get('aside_of')}
    untraced = set(cfg.get('untraced_before', []))
    P, scale = {}, None
    for w in Wd:
        P[w['id']], sc = load_mesh(rp(w['mesh'])); scale = sc if scale is None else scale
        if abs(sc - scale) > 1e-9: sys.exit('windings with different grid scales are not supported')
    STEP = 1.0 / scale; CELL = STEP * MM                                   # voxels and mm per grid step
    I = {w['id']: Ink(rp(w['ink']), P[w['id']].shape[:2]) for w in Wd}
    ext = {k: (I[k].c0, I[k].c1) for k in ids}
    joins = list(zip(laid[:-1], laid[1:])); primary = [(a, b) for a, b in joins if b not in untraced]
    pred = {t: laid[laid.index(tw) - 1] for t, tw in aside.items() if laid.index(tw) > 0}       # a set-aside winding is placed from its twin's outer neighbour
    J = {}
    for a, b in joins + [(p, t) for t, p in pred.items()]:
        J[a, b] = join_offset(P[a], P[b])
        if 'du' not in J[a, b]: sys.exit(f'{a} | {b}: the surfaces do not meet within 3 voxels on more than 30 nodes, so this pair cannot be laid as a join')
        say(f'join {a} | {b}: {J[a, b]["n"]} matched nodes, du {J[a, b]["du"]:.1f}, dv {J[a, b]["dv"]:.1f}')
    json.dump({f'{a}|{b}': v for (a, b), v in J.items()}, open(os.path.join(out, 'joins.json'), 'w'), indent=1)

    # ---- the measure: 15 mm either side of the seam, 1 mm left out each side, height from the geometry alone
    def sides(a, b):
        du, dv = J[a, b]['du'], J[a, b]['dv']; seam = .5 * (ext[a][1] + ext[b][0] + du); g, w = 1.0 / CELL, width / CELL
        o, p, _ = I[a].profile(seam - g - w, seam - g, CELL); t, q, _ = I[b].profile(seam - du + g, seam - du + g + w, CELL, dv)
        return seam, (o, p), (t, q)
    rng = np.random.default_rng(seed)
    S = {k: sides(*k) for k in joins}; T = {k: seam_test(S[k][1], S[k][2], minmm) for k in joins}
    summary = {'A_15mm': group([T[k] for k in primary], rng)}
    F = {}
    for w in laid:                                                          # ceiling: a fake seam through the middle of each winding
        x = .5 * (ext[w][0] + ext[w][1]); g, ww = 1 / CELL, width / CELL
        F[w] = seam_test(I[w].profile(x - g - ww, x - g, CELL)[:2], I[w].profile(x + g, x + g + ww, CELL)[:2], minmm)
    summary['A_15mm_ceiling'] = group(list(F.values()), rng)
    V = {laid[0]: 0.0}
    for a, b in joins: V[b] = V[a] + J[a, b]['dv']
    SS = {k: ((S[k][1][0] + int(round(V[k[0]] * CELL / PX)), S[k][1][1]), (S[k][2][0] + int(round(V[k[0]] * CELL / PX)), S[k][2][1])) for k in primary}
    wr = {k: [r for r, n in (corr(SS[k][0], SS[l][1]) for l in primary if l != k) if n * PX >= minmm and np.isfinite(r)] for k in primary}
    allw = np.concatenate([wr[k] for k in primary if wr[k]]) if any(wr.values()) else np.zeros(0)
    summary['A_15mm_wrong_neighbour'] = dict(pairs=len(allw), mean_r=float(allw.mean()) if len(allw) else None)
    ov = {}
    for a, b in joins:                                                      # same sheet predicted twice inside the overlap: checks the geometric offset
        A, B = I[a], I[b]; du, dv = J[a, b]['du'], J[a, b]['dv']; u0, u1 = B.c0 + du + 1, A.c1 - 1
        if (u1 - u0) * CELL < 1.5: continue
        uu = np.arange(u0, u1, .2); vv = np.arange(0, P[a].shape[0] - 1, .2)
        def samp(X, r, c):
            i = np.floor(r / X.ky).astype(int); j = np.floor(c / X.kx).astype(int); fi = (i >= 0) & (i < X.a.shape[0]); fj = (j >= 0) & (j < X.a.shape[1])
            i = np.clip(i, 0, X.a.shape[0] - 1); j = np.clip(j, 0, X.a.shape[1] - 1); return X.a[np.ix_(i, j)].astype(np.float32), X.v[np.ix_(i, j)] & fi[:, None] & fj[None]
        def n(dy):
            x, vx = samp(A, vv, uu); y, vy = samp(B, vv - dv + dy, uu - du); f = vx & vy
            return float(np.corrcoef(x[f], y[f])[0, 1]) if f.sum() > 500 and x[f].std() > 0 and y[f].std() > 0 else np.nan
        ov[a, b] = dict(r=n(0), r_shifted=float(np.nanmean([n(d / CELL) for d in (-6.5, -4.5, -2.5, 2.5, 4.5, 6.5)])))
    x = [ov[k] for k in primary if k in ov and np.isfinite(ov[k]['r'])]
    summary['A_overlap_same_papyrus'] = dict(joins=len(x), mean_r=float(np.mean([o['r'] for o in x])) if x else None, mean_r_shifted=float(np.mean([o['r_shifted'] for o in x])) if x else None)
    strip = lambda t: None if t is None else {k: (round(v, 4) if isinstance(v, float) else v) for k, v in t.items() if k != '_null'}
    json.dump(dict(scroll=cfg.get('name'), laid=laid, primary=[f'{a}|{b}' for a, b in primary], width_mm=width, min_common_mm=minmm, seed=seed, summary=summary,
                   seams={f'{a}|{b}': strip(T[a, b]) for a, b in joins}, ceiling={w: strip(v) for w, v in F.items()}), open(os.path.join(out, 'seams.json'), 'w'), indent=1)
    with open(os.path.join(out, 'seams.csv'), 'w', newline='') as fh:
        cw = csv.writer(fh); cw.writerow('join primary r control_mean control_p95 percentile p common_mm matched_nodes r_overlap_same_sheet'.split())
        for k in joins:
            t = T[k]; o = ov.get(k)
            cw.writerow([f'{k[0]}|{k[1]}', int(k in primary)] + ([round(t[c], 3) for c in ('r', 'control_mean', 'control_p95', 'percentile', 'p', 'common_mm')] if t else [''] * 6) + [J[k]['n'], round(o['r'], 3) if o and np.isfinite(o['r']) else ''])
    for k, v in summary.items(): say(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()})

    if not summary['A_15mm']['joins']: sys.exit('No seam could be measured: too few common rows, or ink images without any pattern (blank images are not a stand-in for a prediction). joins.json, seams.json and seams.csv are written; no page is made.')

    # ---- layout of the flat sheet, from the geometry only
    U = {laid[0]: 0.0}; seam = {}
    for a, b in joins: seam[a, b] = S[a, b][0]; U[b] = U[a] + J[a, b]['du']
    left = {b: seam[a, b] - J[a, b]['du'] for a, b in joins}; right = {a: seam[a, b] for a, b in joins}
    left[laid[0]] = ext[laid[0]][0]; right[laid[-1]] = ext[laid[-1]][1]
    turns = {}
    for a, b in joins:
        if b in untraced:                                                  # one untraced turn: drawn as wide as the mean of its two neighbours, a guess
            turns[b] = .5 * ((right[a] - left[a]) + (right[b] - left[b]))
            for w in laid[laid.index(b):]: U[w] += turns[b]
    for t, p in pred.items():
        U[t] = U[p] + J[p, t]['du'] + sum(v for g, v in turns.items() if laid.index(g) > laid.index(p) and laid.index(g) <= laid.index(aside[t])); V[t] = V[p] + J[p, t]['dv']
    for t in aside:
        if t not in U: U[t], V[t] = U[aside[t]], V[aside[t]]
    x0 = left[laid[0]]; total = (U[laid[-1]] + right[laid[-1]] - x0) * CELL
    turn3 = np.array([MM, -MM, -MM], np.float32)                           # scan frame turned by half a turn about x: a proper rotation, nothing mirrored
    Pm = {k: P[k] * turn3 for k in ids}
    zz = np.concatenate([Pm[w][::9, ::9, 2].ravel() for w in laid]); zmid = .5 * (np.nanmin(zz) + np.nanmax(zz))
    dz = {w: float(np.nanmean(Pm[w][..., 2] + (np.arange(Pm[w].shape[0])[:, None] + V[w]) * CELL)) for w in laid}; const = float(np.mean(list(dz.values())))
    cen = np.array([np.nanmean(Pm[laid[-1]][..., i]) for i in (0, 1)])
    items = [(w, (right[w] - left[w]) * CELL + turns.get(w, 0) * CELL) for w in laid]; tail = sum((ext[w][1] - ext[w][0]) * CELL + 14 for w in aside)
    def cut(lim):
        r, cur, n = [], [], 0.0
        for w, l in items:
            if cur and n + l > lim: r.append((cur, n)); cur, n = [], 0.0
            cur.append(w); n += l
        r.append((cur, n)); return r
    lim = next(l for l in np.arange(50, 20000, 5.0) if len(cut(l)) <= rows and cut(l)[-1][1] + tail <= l + 1)
    rowsl = cut(lim); lo, hi = [], []
    for w in laid:
        r = np.nonzero(np.isfinite(Pm[w][..., 2]).sum(1) > .3 * Pm[w].shape[1])[0]; hi.append(-(r[0] + V[w]) * CELL + const); lo.append(-(r[-1] + V[w]) * CELL + const)
    zlo, zhi = min(lo) - zmid, max(hi) - zmid; pitch = float(np.ceil(zhi - zlo + 11)); rowx = {}
    for r, (ws, l) in enumerate(rowsl):
        x = (U[ws[0]] + left[ws[0]] - x0) * CELL - turns.get(ws[0], 0) * CELL
        for w in ws: rowx[w] = (r, x)
    rowlen = float(max(l for _, l in (rowsl[:-1] or rowsl))); parkx = rowsl[-1][1] + 14
    allpos = max(float(np.nanmax(np.abs(Pm[w] - np.array([cen[0], cen[1], zmid], np.float32)))) for w in ids); ps = allpos / 32000
    code = {k: i for i, k in enumerate(ids)}; Wout = []; nv = nq = 0; ext_xy = [np.inf, -np.inf, np.inf, -np.inf]
    for k in ids:
        p = Pm[k] - np.array([cen[0], cen[1], zmid], np.float32); H, Wn = p.shape[:2]
        ri = np.unique(np.r_[np.arange(0, H, factor), H - 1]); ci = np.unique(np.r_[np.arange(0, Wn, factor), Wn - 1]); q = p[np.ix_(ri, ci)]; ok = np.isfinite(q[..., 0])
        qi = np.where(ok[..., None], np.rint(np.nan_to_num(q) / ps), -32768).astype('<i2')
        ext_xy = [min(ext_xy[0], np.nanmin(q[..., 0])), max(ext_xy[1], np.nanmax(q[..., 0])), min(ext_xy[2], np.nanmin(q[..., 1])), max(ext_xy[3], np.nanmax(q[..., 1]))]
        small = np.asarray(Image.fromarray(I[k].a).reduce(tex), np.float32); sv = np.asarray(Image.fromarray((I[k].v * 255).astype(np.uint8)).reduce(tex), np.float32) / 255
        val = np.where(sv > .5, 60 + np.clip(small / np.maximum(sv, .5), 0, 255) * 195 / 255, 0).astype(np.uint8)      # 0 = no prediction, 60..255 = ink 0..255
        bio = io.BytesIO(); Image.fromarray(val).save(bio, 'JPEG', quality=quality, optimize=True)
        nv += int(ok.sum()); nq += int((ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]).sum())
        if k in aside:
            r = len(rowsl) - 1; sh = [parkx - ((U[k] + ext[k][0] - x0) * CELL), -r * pitch]; parkx += (ext[k][1] - ext[k][0]) * CELL + 14; L_, R_ = ext[k]
        else: r, x = rowx[k]; sh = [-x, -r * pitch]; L_, R_ = left[k], right[k]
        ra = np.nonzero(np.isfinite(Pm[k][:, Wn // 2, 0]))[0]
        if len(ra) == 0: ra = np.nonzero(np.isfinite(Pm[k][..., 0]).any(1))[0]
        Wout.append(dict(w=code[k], name=k, twin=aside.get(k, None), ri=ri.tolist(), ci=ci.tolist(), h=H, wd=Wn, x=(U[k] - x0) * CELL, z=-V[k] * CELL + const - zmid, l=(U[k] + L_ - x0) * CELL, r=(U[k] + R_ - x0) * CELL,
                         top=-(ra[0] + V[k]) * CELL + const - zmid, bot=-(ra[-1] + V[k]) * CELL + const - zmid, row=r, shift=sh, pos=b64(qi), tex=b64(bio.getvalue())))
    for w in Wout: w['twin'] = code[w['twin']] if w['twin'] is not None else -1
    jl = []
    for a, b in joins:
        t = T[a, b]; o = ov.get((a, b))
        if t is None: t = dict(r=None, control_mean=None, control_p05=None, control_p95=None, percentile=None, p=None, common_mm=0)
        oa, pa = half(*S[a, b][1]); ob, pb = half(*S[a, b][2])
        jl.append(dict(k=f'{a}|{b}', a=code[a], b=code[b], x=(U[a] + seam[a, b] - x0) * CELL, primary=(a, b) in primary, r=t['r'], cm=t['control_mean'], c05=t['control_p05'], c95=t['control_p95'],
                       oa=oa, pa=pa, ob=ob, pb=pb, pct=t['percentile'], p=t['p'], mm=t['common_mm'], n=J[a, b]['n'], ov=o and (o['r'] if np.isfinite(o['r']) else None)))
    gaps = []
    for g in turns:
        a = laid[laid.index(g) - 1]; g0, g1 = (U[a] + right[a] - x0) * CELL, (U[g] + left[g] - x0) * CELL
        gaps.append(dict(x=[g0, g1], w=code[g], row=rowx[g][0], shift=[-rowx[g][1], -rowx[g][0] * pitch]))
    clean = lambda d: {k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in d.items()}
    data = dict(name=cfg.get('name', 'scroll'), credits=cfg.get('credits', ''), ink_label=cfg.get('ink_label', 'The ink prediction'), cell=CELL, pos_scale=ps, total=total, z=[zlo, zhi], rows=len(rowsl), rowlen=max(rowlen, parkx - 14), pitch=pitch,
                gaps=gaps, W=Wout, joins=[clean(j) for j in jl], summary={k: clean(v) for k, v in summary.items()}, width_mm=width,
                stats=dict(verts=nv, quads=nq, nodes=int(sum(np.isfinite(P[w][..., 0]).sum() for w in ids)), factor=factor, tex=tex, node_mm=CELL * factor,
                           dia=float(max(ext_xy[1] - ext_xy[0], ext_xy[3] - ext_xy[2])), height=float(zhi - zlo)))
    txt = json.dumps(data, separators=(',', ':'), default=lambda o: o.item())
    open(os.path.join(out, 'unroll_data.json'), 'w').write(txt)
    say(f'{cfg.get("name")}: {len(laid)} windings laid, {len(primary)} primary joins, strip {total:.0f} mm in {len(rowsl)} rows; page {os.path.join(out, "unroll.html")}')
    return lens(cfg_path, out, quiet, data, P) if lenses else (write_page(txt, os.path.join(out, 'unroll.html')), data)[1]


# ---------------------------------------------------------------- lenses: curl (holonomy), the unseen turns, the row period
def angle_defect(P):
    """Angle defect (radians) at every interior node of a grid of 3D points, triangulated with the diagonal
    (i, j)-(i+1, j+1): 2 pi minus the six triangle angles that meet there. By the discrete Gauss-Bonnet theorem the
    sum of the defects inside a closed loop is the holonomy of that loop: the angle by which a direction carried
    round it without twisting comes back turned. A sheet that was only bent, never stretched, gives zero."""
    H, W = P.shape[:2]; c = P[1:-1, 1:-1]; offs = [(0, 1), (1, 1), (1, 0), (0, -1), (-1, -1), (-1, 0)]
    R = [P[1 + a:H - 1 + a, 1 + b:W - 1 + b] - c for a, b in offs]; tot = np.zeros(c.shape[:2])
    for k in range(6):
        u, v = R[k], R[(k + 1) % 6]; tot += np.arctan2(np.linalg.norm(np.cross(u, v), axis=-1), (u * v).sum(-1))
    out = np.full((H, W), np.nan); out[1:-1, 1:-1] = 2 * np.pi - tot; return out


def loop_turning(P, r0, r1, c0, c1):
    """Independent check of a loop's holonomy: 2 pi minus the sum over the boundary nodes of (pi - interior angle),
    for the rectangle of nodes rows r0..r1, columns c0..c1. It uses only triangles that touch the boundary from
    inside, so it shares no term with the defects of the enclosed nodes. The two agree exactly on a full mesh."""
    def ang(i, j, a, b): u, v = P[i + a[0], j + a[1]] - P[i, j], P[i + b[0], j + b[1]] - P[i, j]; return np.arctan2(np.linalg.norm(np.cross(u, v)), (u * v).sum())
    E, NE, N, Wd, SW, S_ = (0, 1), (1, 1), (1, 0), (0, -1), (-1, -1), (-1, 0); ring = [E, NE, N, Wd, SW, S_]
    def inside(i, j, d): return r0 <= i + d[0] <= r1 and c0 <= j + d[1] <= c1
    tot = 0.0; b = [(r0, j) for j in range(c0, c1)] + [(i, c1) for i in range(r0, r1)] + [(r1, j) for j in range(c1, c0, -1)] + [(i, c0) for i in range(r1, r0, -1)]
    for i, j in b:
        th = sum(ang(i, j, ring[k], ring[(k + 1) % 6]) for k in range(6) if inside(i, j, ring[k]) and inside(i, j, ring[(k + 1) % 6]))
        tot += np.pi - th
    return 2 * np.pi - tot


def _boxsum(a, n):
    f = np.isfinite(a); s = uniform_filter(np.where(f, a, 0.0), n, mode='constant') * n * n; c = uniform_filter(f.astype(float), n, mode='constant'); s[c < 1 - 1e-9] = np.nan; return s


def _pool(K, ri, ci):
    """Sum of the defects of the full grid inside each cell of the reduced grid (rows ri[r]..ri[r+1]-1, same for
    columns). Sums are kept, so a loop drawn on the reduced grid has exactly the holonomy of the full mesh."""
    K = K[:ri[-1], :ci[-1]]; f = np.isfinite(K)                              # the last row and column of the grid belong to no cell
    a = np.add.reduceat(np.add.reduceat(np.where(f, K, 0.0), ri[:-1], 0), ci[:-1], 1); bad = np.add.reduceat(np.add.reduceat((~f).astype(int), ri[:-1], 0), ci[:-1], 1)
    a[bad > 0] = np.nan; return a


def curl(data, Pmm, laid, say=print, n=8, seed=139):
    """Adds to every winding its pooled defects, and to the data a summary: how large the holonomy of small loops
    is, whether its map repeats on the neighbouring sheet (against the same map shifted), and how far a 10 mm ruler
    laid on the flat grid differs from its length on the surface."""
    CELL = data['cell']; K = {}; rms = {2: [], 4: [], 8: []}; absn = []; rul = []
    for w in data['W']:
        P = Pmm[w['name']]; K[w['name']] = angle_defect(P); ri, ci = np.array(w['ri']), np.array(w['ci']); h = _pool(K[w['name']], ri, ci)
        w['hol'] = b64(h.astype('<f4')); w['hol_n'] = [len(ri) - 1, len(ci) - 1]                         # radians; NaN where any node of the cell is untraced
        for m in rms: x = _boxsum(h, m); rms[m].append(x[np.isfinite(x)])
        x = _boxsum(K[w['name']], n); absn.append(np.abs(x[np.isfinite(x)]))
        nr = int(round(10 / CELL))
        for ax in (0, 1):
            dl = np.linalg.norm(np.diff(P, axis=ax), axis=-1); f = np.isfinite(dl); from scipy.ndimage import uniform_filter1d
            s_ = uniform_filter1d(np.where(f, dl, 0), nr, axis=ax, mode='constant') * nr; c_ = uniform_filter1d(f.astype(float), nr, axis=ax, mode='constant'); rul.append(s_[c_ > 1 - 1e-9] - nr * CELL)
    def pair(a, b, maxd):                                                  # does the map of b repeat the map of a where the two surfaces lie together?
        Ha, Hb = _boxsum(K[a], n), _boxsum(K[b], n); fa = np.isfinite(Pmm[a][..., 0]); ia = np.argwhere(fa); t = cKDTree(Pmm[a][fa])
        fb = np.isfinite(Hb); ib = np.argwhere(fb); d, k = t.query(Pmm[b][fb], distance_upper_bound=maxd); g = np.isfinite(d); ib = ib[g]; ja = ia[k[g]]; x = Hb[ib[:, 0], ib[:, 1]]
        def r(dy, dx):
            yy, xx = ja[:, 0] + dy, ja[:, 1] + dx; ok = (yy >= 0) & (yy < Ha.shape[0]) & (xx >= 0) & (xx < Ha.shape[1]); y = np.full(len(x), np.nan); y[ok] = Ha[yy[ok], xx[ok]]; f = np.isfinite(y)
            return float(np.corrcoef(x[f], y[f])[0, 1]) if f.sum() > 2000 else np.nan
        ctl = np.array([r(dy, dx) for dy in (-60, -40, -25, 25, 40, 60) for dx in (-60, -40, -25, 0, 25, 40, 60)]); ctl = ctl[np.isfinite(ctl)]
        return r(0, 0), (float(ctl.mean()) if len(ctl) else np.nan), (float(np.abs(ctl).max()) if len(ctl) else np.nan)
    gapw = {data['W'][[x['w'] for x in data['W']].index(g['w'])]['name'] for g in data.get('gaps', [])}
    nb = [pair(a, b, 0.30) for a, b in zip(laid[:-1], laid[1:]) if b not in gapw]; nb = np.array([x for x in nb if np.isfinite(x[0])]).reshape(-1, 3)
    far = {}
    for sep in (2, 3, 5):
        v = [pair(a, b, 0.15 * sep + 0.25)[0] for a, b in zip(laid[:-sep:3], laid[sep::3])]; v = [x for x in v if np.isfinite(x)]; far[sep] = float(np.mean(v)) if v else None
    tw = {}
    for w in data['W']:
        if w['twin'] >= 0:
            a = data['W'][[x['w'] for x in data['W']].index(w['twin'])]['name']; r0, cm, cx = pair(a, w['name'], 0.04); tw[a + '|' + w['name']] = dict(r=r0, control_mean=cm, control_max_abs=cx)
    al = np.concatenate(absn) if absn else np.zeros(1); e = np.concatenate(rul) if rul else np.zeros(1); deg = lambda x: float(np.degrees(x))
    data['curl'] = dict(cell_mm=CELL * data['stats']['factor'], loop_nodes=n, loop_mm=n * CELL,
                        rms_deg={str(m): deg(np.sqrt(np.mean(np.concatenate(v) ** 2))) for m, v in rms.items() if len(v) and sum(map(len, v))},
                        abs_deg_p50=deg(np.percentile(al, 50)), abs_deg_p90=deg(np.percentile(al, 90)), abs_deg_p95=deg(np.percentile(al, 95)), abs_deg_p99=deg(np.percentile(al, 99)),
                        neighbour=dict(pairs=int(len(nb)), mean_r=float(nb[:, 0].mean()) if len(nb) else None, median_r=float(np.median(nb[:, 0])) if len(nb) else None, min_r=float(nb[:, 0].min()) if len(nb) else None,
                                       control_mean=float(nb[:, 1].mean()) if len(nb) else None, control_max_abs=float(nb[:, 2].max()) if len(nb) else None, apart={str(k): v for k, v in far.items()}),
                        retrace=tw, ruler10=dict(median=float(np.median(e)), p05=float(np.percentile(e, 5)), p95=float(np.percentile(e, 95)), p01=float(np.percentile(e, 1)), p99=float(np.percentile(e, 99)), share_over_quarter_mm=float(np.mean(np.abs(e) > .25))))
    c = data['curl']; say('curl: |holonomy| of %.1f mm loops, median %.2f deg, 95 %% point %.2f deg; neighbouring sheets r %.3f over %d pairs (same map shifted: %.3f)' % (c['loop_mm'], c['abs_deg_p50'], c['abs_deg_p95'], c['neighbour']['mean_r'] or float('nan'), c['neighbour']['pairs'], c['neighbour']['control_mean'] or float('nan')))


def unseen(data, Ppage, laid, say=print, nb=72, slab=1.5, max_ghost=40):
    """A model of the turns that were not traced. The traced windings give radius against turn number in 72
    directions about the roll's axis. An unseen turn is the last traced turn made smaller, by one mean pitch a turn,
    keeping its shape. How good that is, is measured by hiding inner turns that were traced and predicting them from outer ones."""
    CELL = data['cell']; Wd = {w['name']: w for w in data['W']}
    zlo = max(np.nanpercentile(Ppage[n][..., 2], 2) for n in laid); zhi = min(np.nanpercentile(Ppage[n][..., 2], 98) for n in laid); zm = .5 * (zlo + zhi)
    S, XY = [], []
    for n in laid:
        p = Ppage[n]; m = (p[..., 2] >= zm - slab) & (p[..., 2] <= zm + slab); q = np.where(m[..., None], p, np.nan)
        import warnings
        with warnings.catch_warnings(): warnings.simplefilter('ignore'); xy = np.nanmedian(q[..., :2], axis=0)
        s = Wd[n]['x'] + np.arange(p.shape[1]) * CELL; ok = (m.sum(0) >= 3) & (s >= Wd[n]['l']) & (s <= Wd[n]['r']); S.append(s[ok]); XY.append(xy[ok])
    S = np.concatenate(S); XY = np.concatenate(XY); o = np.argsort(S); S, XY = S[o], XY[o]
    if len(S) < 200: data['unseen'] = dict(ok=False, why='too few nodes at mid height'); return
    c = XY.mean(0)
    for _ in range(4):                                                     # the axis: the middle of the innermost full turn, direction by direction
        ph = np.unwrap(np.arctan2(XY[:, 1] - c[1], XY[:, 0] - c[0])); ph = np.abs(ph - ph[0]); f = ph > ph.max() - 2 * np.pi; an = np.arctan2(XY[f, 1] - c[1], XY[f, 0] - c[0]); bb = np.minimum(((an + np.pi) / (2 * np.pi) * 24).astype(int), 23)
        if len(np.unique(bb)) < 20: break
        c = np.array([np.mean([XY[f][bb == i, k].mean() for i in np.unique(bb)]) for k in (0, 1)])
    r = np.linalg.norm(XY - c, axis=1); a0 = np.arctan2(XY[0, 1] - c[1], XY[0, 0] - c[0]); phi = np.unwrap(np.arctan2(XY[:, 1] - c[1], XY[:, 0] - c[0])); sg = 1.0 if phi[-1] >= phi[0] else -1.0; phi = sg * (phi - phi[0])
    if r[-1] > r[0]: data['unseen'] = dict(ok=False, why='the windings are not listed from the outer end inwards'); return
    for g in data.get('gaps', []): phi[S > g['x'][0] + 1] += 2 * np.pi                 # one untraced turn at each place the config names
    turns = phi / (2 * np.pi); M = int(np.floor(turns.max())) + 1; b = np.minimum((phi % (2 * np.pi) / (2 * np.pi) * nb).astype(int), nb - 1); m = np.floor(turns).astype(int)
    T = np.full((nb, M), np.nan)
    for i in range(nb):
        for j in range(M):
            f = (b == i) & (m == j)
            if f.sum() >= 2: T[i, j] = np.median(r[f])
    full = [j for j in range(M) if np.isfinite(T[:, j]).mean() >= .9]
    if len(full) < 6: data['unseen'] = dict(ok=False, why='fewer than six full turns traced, so the model is not fitted', turns=float(turns.max())); return
    def slope(cols):
        v = []
        for i in range(nb):
            y = T[i, cols]; f = np.isfinite(y)
            if f.sum() >= 4: v.append(np.polyfit(np.array(cols)[f], y[f], 1)[0])
        return np.array(v)
    sl = slope(list(range(M))); pbar = float(-sl.mean()); err = {}
    polar_area = lambda rr: float(.5 * np.sum(rr ** 2) * 2 * np.pi / nb)
    s_at = lambda j: float(np.interp(j, turns, S))                          # place on the laid strip (mm) where turn j begins
    fill = lambda j: np.where(np.isfinite(T[:, j]), T[:, j], np.nanmean(T[:, j]))
    dens = lambda j0, j1: (s_at(j1) - s_at(j0)) / max(polar_area(fill(j0)) - polar_area(fill(j1)), 1e-9)   # mm of sheet per mm2 of cross-section
    ratio = []
    for k in range(min(8, max(4, M // 2)), M - 1):                         # hide every turn from k inwards; predict from the outer k
        if k - 1 not in full: continue
        pk = -slope(list(range(k))).mean(); base = T[:, k - 1]; bm = np.nanmean(base)
        for h in range(1, M - k + 1):
            e = T[:, k - 1 + h] - base * (1 - h * pk / bm); e = e[np.isfinite(e)]                # the model: the same shape, smaller by one mean pitch a turn
            if len(e) >= nb // 2: err.setdefault(h, []).append(float(np.sqrt(np.mean(e ** 2)))); err.setdefault(-h, []).append(float(np.sqrt(np.nanmean((T[:, k - 1 + h] - base) ** 2))))
        if full[-1] - (k - 1) >= min(4, M // 4) and k - 1 - full[0] >= 4: ratio.append(dens(k - 1, full[-1]) / dens(full[0], k - 1))  # packing of the hidden part against the part used
    H = sorted(h for h in err if h > 0 and len(err[h]) >= min(3, max(1, M // 6))); ecurve = [float(np.median(err[h])) for h in H]; ebase = [float(np.median(err[-h])) for h in H]
    last = full[-1]; base = T[:, last].copy(); fit = np.array([np.polyfit(np.arange(M)[np.isfinite(T[i])], T[i][np.isfinite(T[i])], 1) if np.isfinite(T[i]).sum() >= 4 else [np.nan, np.nan] for i in range(nb)])
    miss = ~np.isfinite(base); base[miss] = fit[miss, 0] * last + fit[miss, 1]
    if not np.isfinite(base).all(): base = np.where(np.isfinite(base), base, np.nanmean(base))
    th = a0 + sg * (np.arange(nb) + .5) / nb * 2 * np.pi; ring = lambda rr: np.stack([c[0] + rr * np.cos(th), c[1] + rr * np.sin(th)], 1)
    area = polar_area(base); bm = float(base.mean()); to_centre = bm / pbar; lam = dens(full[0], last)
    ng = int(max(0, min(max_ghost, H[-1] if H else 0, np.floor(to_centre - 2)))); ghosts = [np.round(ring(base * (1 - j * pbar / bm)), 3).ravel().tolist() for j in range(1, ng + 1)]
    q = np.percentile(ratio, [10, 50, 90]) if len(ratio) >= 3 else np.array([.75, 1, 1.25]); inside = area * lam
    gaps = []
    for g in data.get('gaps', []):                                         # the untraced turn: the mean of the turns either side of it, an interpolation
        j = int(np.floor(turns[S > g['x'][0] + 1][0])) - 1
        if 0 < j < M - 1:
            rr = np.full(nb, np.nan)                                       # in each direction the missing sheet is the one absent entry of that direction's series
            for i in range(nb):
                for jj in (j, j + 1):
                    if jj + 1 < M and not np.isfinite(T[i, jj]) and np.isfinite(T[i, jj - 1]) and np.isfinite(T[i, jj + 1]): rr[i] = .5 * (T[i, jj - 1] + T[i, jj + 1]); break
            if np.isfinite(rr).mean() > .8:
                ii = np.arange(nb); f = np.isfinite(rr); rr = np.interp(ii, ii[f], rr[f], period=nb); gaps.append(dict(turn=j, ring=np.round(ring(rr), 3).ravel().tolist()))
    zz = Ppage[laid[-1]][..., 2]; z0, z1 = float(np.nanpercentile(zz, 3)), float(np.nanpercentile(zz, 97))
    cz = []                                                                # the roll leans: where the middle of the innermost windings sits at each height
    for zc in np.arange(z0, z1, 2.0):
        pts = np.concatenate([Ppage[n][(Ppage[n][..., 2] >= zc) & (Ppage[n][..., 2] < zc + 2.0)][:, :2] for n in laid[-3:]])
        if len(pts) > 200: a_ = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0]); hb = np.histogram(a_, 24, (-np.pi, np.pi))[0]
        if len(pts) > 200 and (hb > 0).all(): cz.append([zc + 1.0] + [float(np.mean([pts[(a_ >= lo_) & (a_ < lo_ + np.pi / 12)][:, k_].mean() for lo_ in np.linspace(-np.pi, np.pi, 25)[:-1]])) for k_ in (0, 1)])
    cz = np.array(cz); lean = [float(np.polyfit(cz[:, 0], cz[:, k_], 1)[0]) for k_ in (1, 2)] if len(cz) >= 4 else [0.0, 0.0]
    data['unseen'] = dict(ok=True, centre=[float(c[0]), float(c[1])], z=[z0, z1], slab_z=[float(zm - slab), float(zm + slab)], nb=nb, turns_traced=float(turns.max()), full_turns=len(full),
                          pitch_mean=pbar, pitch_dir_min=float(-sl.max()), pitch_dir_max=float(-sl.min()), r_outer=float(np.nanmean(T[:, full[0]])), r_inner=bm, area_inner=area,
                          sheet_per_mm2=lam, inside_mm=inside, inside_lo=inside * float(min(q[0], 1.0)), inside_hi=inside * float(max(q[2], 1.0)), packing_ratio_p10_p50_p90=[float(x) for x in q], splits=len(ratio),
                          turns_to_centre=to_centre, ghost_turns=ng, lean=lean, zm=float(zm), horizons=H, err_mm=ecurve, err_no_model_mm=ebase, ghosts=ghosts, last_ring=np.round(ring(base), 3).ravel().tolist(), gaps=gaps)
    u = data['unseen']; say('unseen: %.1f turns traced, mean pitch %.3f mm; hidden-turn error %.2f mm at 1 turn, %.2f mm at %d turns (no model: %.2f); %d ghost turns of about %.0f to the centre; sheet inside at the traced packing %.0f mm (%.0f to %.0f)'
                            % (u['turns_traced'], pbar, ecurve[0] if ecurve else float('nan'), ecurve[-1] if ecurve else float('nan'), H[-1] if H else 0, ebase[-1] if ebase else float('nan'), ng, to_centre, u['inside_mm'], u['inside_lo'], u['inside_hi']))


def row_period(data, laid, say=print, block=20.0, lo=1.5, hi=10.0, seed=139):
    """The period of the ink signal down the sheet, from the autocorrelation of its row profile in blocks 20 mm long,
    with the same blocks after every pixel column has been slid by a random amount as the control. Descriptive only."""
    CELL = data['cell']; rng = np.random.default_rng(seed); Wd = {w['name']: w for w in data['W']}; out = []; ctl = []; hts = []
    def prof(a, px):
        v = a > 30; s = np.where(v, a, 0).sum(1); c = v.sum(1); ok = c >= .5 * a.shape[1]; p = np.where(ok, s / np.maximum(c, 1), 0); m = ok.astype(float)
        g = lambda sg: gaussian_filter1d(p * m, sg / px, mode='constant') / np.maximum(gaussian_filter1d(m, sg / px, mode='constant'), 1e-6); q = g(.15) - g(6.0); q[~ok] = np.nan; return q
    def peak(q, px):
        f = np.isfinite(q); x = np.where(f, q - np.nanmean(q) if f.any() else 0, 0); i0, i1 = int(lo / px), int(hi / px); ac = np.full(i1 + 1, np.nan)
        for k in range(i0 - 1, i1 + 1):
            ff = f[:len(x) - k] & f[k:]
            if ff.sum() > 40: a, b_ = x[:len(x) - k][ff], x[k:][ff]; d = np.sqrt((a * a).sum() * (b_ * b_).sum()); ac[k] = (a * b_).sum() / d if d > 0 else np.nan
        seg = ac[i0:i1]
        if not np.isfinite(ac[i0 - 1:i1 + 1]).all(): return np.nan, np.nan
        top = seg.max(); loc = [k for k in range(1, len(seg) - 1) if seg[k] >= seg[k - 1] and seg[k] > seg[k + 1] and seg[k] >= .8 * top and seg[k] > 0]
        if not loc: return np.nan, float(top)
        k = loc[0]; y0, y1, y2 = seg[k - 1], seg[k], seg[k + 1]; return float((i0 + k + .5 * (y0 - y2) / (y0 - 2 * y1 + y2)) * px), float(y1)     # the first clear peak: the period, not a multiple of it
    for n in laid:
        w = Wd[n]; a = np.asarray(Image.open(io.BytesIO(base64.b64decode(w['tex']))).convert('L')).astype(np.float32); ht, wt = a.shape; pxv, pxu = w['h'] * CELL / ht, w['wd'] * CELL / wt; bw = int(block / pxu)
        for j0 in range(0, wt - bw + 1, bw):
            blk = a[:, j0:j0 + bw]
            if (blk > 30).mean() < .5: continue
            p, h = peak(prof(blk, pxv), pxv); sh = blk.copy()
            for jj in range(bw): sh[:, jj] = np.roll(sh[:, jj], rng.integers(0, ht))
            ps, hs = peak(prof(sh, pxv), pxv); out.append((w['x'] + (j0 + bw / 2) * pxu, p, h)); ctl.append(hs)
    if not out: data['rows_period'] = dict(ok=False); return
    R = np.array(out); cs = np.array(ctl); thr = float(np.nanpercentile(cs, 95)) if np.isfinite(cs).any() else 1.0; g = np.isfinite(R[:, 1]) & (R[:, 2] > thr)
    if g.sum() < 5: data['rows_period'] = dict(ok=False, blocks=len(R), clear=int(g.sum()), control_p95=thr); say('row period: no clear period'); return
    p = R[g, 1]; med = float(np.median(p)); core = np.abs(p / med - 1) < .15; med = float(np.median(p[core])); core = np.abs(p / med - 1) < .15; pc = p[core]
    data['rows_period'] = dict(ok=True, blocks=len(R), clear=int(g.sum()), near_median=int(core.sum()), control_p95=thr, median_mm=med, sd_mm=float(pc.std()), p05=float(np.percentile(pc, 5)), p95=float(np.percentile(pc, 95)),
                               peak_height_median=float(np.nanmedian(R[:, 2])), control_height_median=float(np.nanmedian(cs)), drift_mm_per_m=float(np.polyfit(R[g, 0][core] / 1000, pc, 1)[0]) if np.ptp(R[g, 0][core]) > 100 else None,
                               series=[[round(float(x), 1), round(float(y), 3)] for x, y in R[g, :2]])
    d = data['rows_period']; say('row period: %.2f mm (sd %.2f) in %d of %d blocks; %d blocks have a peak above the 95 %% point of the shuffled control, %d of them within 15 %% of the median' % (d['median_mm'], d['sd_mm'], d['near_median'], d['blocks'], d['clear'], d['near_median']))


def lens(cfg_path, out, quiet=False, data=None, P=None):
    """Adds the three lenses to OUT/unroll_data.json (made by `run`) from the meshes alone, and rewrites the page."""
    cfg = json.load(open(cfg_path)); base = os.path.dirname(os.path.abspath(cfg_path)); rp = lambda p: p if os.path.isabs(p) else os.path.join(base, p); say = (lambda *a: None) if quiet else print
    if data is None: data = json.load(open(os.path.join(out, 'unroll_data.json')))
    MM = cfg['voxel_um'] * 1e-3; ids = [w['id'] for w in cfg['windings']]
    if P is None: P = {w['id']: load_mesh(rp(w['mesh']))[0] for w in cfg['windings']}
    Pmm = {k: P[k].astype(np.float64) * MM for k in ids}; laid = [w['name'] for w in data['W'] if w['twin'] < 0]
    turn3 = np.array([1.0, -1.0, -1.0]); w0 = data['W'][0]; q = np.frombuffer(base64.b64decode(w0['pos']), '<i2').reshape(len(w0['ri']), len(w0['ci']), 3); i, j = np.argwhere(q[..., 0] != -32768)[0]
    off = Pmm[w0['name']][w0['ri'][i], w0['ci'][j]] * turn3 - q[i, j] * data['pos_scale']                     # the page's origin, recovered from one stored node
    Ppage = {k: Pmm[k] * turn3 - off for k in ids}
    curl(data, Pmm, laid, say); unseen(data, Ppage, laid, say); row_period(data, laid, say)
    small = {k: data[k] for k in ('curl', 'rows_period') if k in data}; small['unseen'] = {k: v for k, v in data.get('unseen', {}).items() if k not in ('ghosts', 'last_ring', 'gaps')}
    small['unseen']['gaps'] = [{k: v for k, v in g.items() if k != 'ring'} for g in data.get('unseen', {}).get('gaps', [])]
    json.dump(small, open(os.path.join(out, 'lenses.json'), 'w'), indent=1, default=lambda o: o.item())
    txt = json.dumps(data, separators=(',', ':'), default=lambda o: o.item()); open(os.path.join(out, 'unroll_data.json'), 'w').write(txt); write_page(txt, os.path.join(out, 'unroll.html')); return data


def write_page(data_json, path):
    t = open(os.path.join(HERE, 'page', 'template.html'), encoding='utf-8').read()
    font = b64(open(os.path.join(HERE, 'page', 'vendor', 'literata-latin-wght-normal.woff2'), 'rb').read())
    three = open(os.path.join(HERE, 'page', 'vendor', 'three-0.160.0.bundle.min.js'), encoding='utf-8').read()
    t = t.replace('/*__FONT__*/', '@font-face{font-family:"Literata";font-style:normal;font-weight:200 900;font-display:swap;src:url(data:font/woff2;base64,%s) format("woff2");}' % font)
    t = t.replace('/*__DATA__*/', data_json.replace('</', '<\\/')).replace('<!--__THREE__-->', '<script>' + three.replace('</script', '<\\/script') + '</script>')
    open(path, 'w', encoding='utf-8').write(t)


# ---------------------------------------------------------------- a synthetic roll, for testing without scroll data
def synth(out, n=6, broken=False, seed=7):
    """A spiral sheet cut into n overlapping windings, with a planted pattern of horizontal rows. With broken=True
    every winding gets its own unrelated rows, so nothing should carry across a seam."""
    import tifffile
    rng = np.random.default_rng(seed); os.makedirs(out, exist_ok=True); step = 20.0; vox_um = 10.0; mm = vox_um * 1e-3
    H = 300; r0, pitch_v = 1700.0, 30.0                                   # voxels; the sheet spirals inwards by 30 voxels a turn
    ink_px = 3                                                             # ink pixels per grid step
    def arc_xy(s):                                                         # position at arc length s (voxels), by numerical integration
        th = np.zeros_like(s); r = np.full_like(s, r0)
        ss = np.linspace(0, s.max(), 20000); t = np.zeros_like(ss); rr = np.zeros_like(ss); rr[0] = r0
        for i in range(1, len(ss)): t[i] = t[i - 1] + (ss[i] - ss[i - 1]) / rr[i - 1]; rr[i] = r0 - pitch_v * t[i] / (2 * np.pi)
        th = np.interp(s, ss, t); r = np.interp(s, ss, rr); return r * np.cos(th) + 4000, r * np.sin(th) + 4000
    turn_len = 2 * np.pi * r0; over = 40                                   # grid columns shared by neighbours
    def rows_img(hpx, wpx, s0px, phase, pitch_mm):
        yy = (np.arange(hpx) + .5) / ink_px * step * mm; xx = (np.arange(wpx) + s0px)
        line = (np.cos(2 * np.pi * (yy + phase) / pitch_mm) > 0.55).astype(float)[:, None]
        g = np.random.default_rng(seed + 1); blob = uniform_filter(g.random((hpx, 40000))[:, :], (3, 9))
        tex = blob[:, (xx % 40000).astype(int)]
        return np.clip(40 + 200 * line * (tex > 0.5) + 25 * g.random((hpx, wpx)), 7, 255).astype(np.uint8)
    wl = []; s = 0.0
    for k in range(n):
        ncol = int(turn_len * (1 - 0.02 * k) / step) // 2                  # half a turn each keeps the test small
        cols = np.arange(-over if k else 0, ncol + over); sx = (s / step + cols) * step; x, y = arc_xy(np.maximum(sx, 0))
        z = 500 + np.arange(H)[:, None] * step + np.zeros((1, len(cols)))
        d = os.path.join(out, f'k{k:02d}.tifxyz'); os.makedirs(d, exist_ok=True)
        for nm, a in (('x', np.broadcast_to(x, z.shape)), ('y', np.broadcast_to(y, z.shape)), ('z', z)): tifffile.imwrite(os.path.join(d, nm + '.tif'), a.astype(np.float32))
        json.dump(dict(format='tifxyz', scale=[1 / step, 1 / step], type='seg'), open(os.path.join(d, 'meta.json'), 'w'))
        s0px = int(round((s / step + cols[0]) * ink_px))
        img = rows_img(H * ink_px, len(cols) * ink_px, s0px if not broken else int(rng.integers(0, 30000)), 0.0 if not broken else float(rng.uniform(0, 5)), 2.6 if not broken else float(rng.uniform(2.0, 3.4)))
        Image.fromarray(img).save(os.path.join(out, f'k{k:02d}_ink.png'))
        wl.append(dict(id=f'k{k:02d}', mesh=f'k{k:02d}.tifxyz', ink=f'k{k:02d}_ink.png')); s += ncol * step
    cfg = dict(name='synthetic roll' + (' (unrelated rows)' if broken else ''), voxel_um=vox_um, windings=wl, credits='Synthetic data made by seamview.py synth. No scroll data.')
    json.dump(cfg, open(os.path.join(out, 'config.json'), 'w'), indent=1); return os.path.join(out, 'config.json')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run'); r.add_argument('config'); r.add_argument('out'); r.add_argument('--factor', type=int, default=4); r.add_argument('--tex', type=int, default=3); r.add_argument('--quality', type=int, default=60)
    r.add_argument('--rows', type=int, default=5); r.add_argument('--width', type=float, default=15.0); r.add_argument('--min-common-mm', type=float, default=25.0); r.add_argument('--seed', type=int, default=139)
    r.add_argument('--no-lenses', action='store_true')
    import curlset
    curlset.cli(sub.add_parser('lens', help='the curl lens (mean of loops) on a folder or list of tifxyz meshes: tables and the look-first list'))
    curlset.cli(sub.add_parser('lens-set', help='the earlier name of `lens`; kept so that old command lines still work'))
    import flat
    flat.cli(sub.add_parser('flat', help='relax the grid of each tifxyz surface in the plane: strain before and after, maps, and the surface on the relaxed grid as a tifxyz'))
    l = sub.add_parser('page-lens', help='adds the page lenses to an OUTDIR made by `run --no-lenses`'); l.add_argument('config'); l.add_argument('out')
    sub.add_parser('rowcal', help='row calibration of one ink-prediction map; every option of rowcal.py is passed through', add_help=False)
    s = sub.add_parser('synth'); s.add_argument('out'); s.add_argument('--broken', action='store_true'); s.add_argument('-n', type=int, default=6)
    sub.add_parser('batch', help='many scrolls or volumes from a manifest; every option of batch.py is passed through', add_help=False)
    if len(sys.argv) > 1 and sys.argv[1] == 'batch':
        import batch
        return sys.exit(batch.main(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] == 'rowcal':                      # rowcal.py is kept byte for byte as registered; its own parser reads the rest
        import rowcal
        return rowcal.main(sys.argv[2:])
    a = ap.parse_args()
    if a.cmd == 'run': run(a.config, a.out, a.factor, a.tex, a.quality, a.rows, a.width, a.min_common_mm, a.seed, lenses=not a.no_lenses)
    elif a.cmd == 'page-lens': lens(a.config, a.out)
    elif a.cmd in ('lens', 'lens-set'): sys.exit(curlset.from_args(a))
    elif a.cmd == 'flat': sys.exit(flat.from_args(a))
    else: print(synth(a.out, a.n, a.broken))

if __name__ == '__main__': main()
