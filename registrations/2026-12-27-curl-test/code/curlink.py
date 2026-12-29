#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""curlink: does the curl of a traced surface (holonomy of small loops) go with a weaker ink signal on that surface?

Library. Nothing here identifies any character; "ink" means the organisers' published ink prediction image.
Geometry functions (angle_defect, boxsum) follow seamview.py of 27 Dec 2026.
"""
import json, os, hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, uniform_filter, distance_transform_edt

Image.MAX_IMAGE_PIXELS = None
MM_PER_VOXEL = 9.362e-3


# ---------------------------------------------------------------- input
def load_mesh(d):
    """tifxyz folder -> (H, W, 3) float64 in mm, NaN where no node; mm per grid step."""
    import tifffile
    p = np.stack([tifffile.imread(os.path.join(d, c + '.tif')) for c in 'xyz'], -1).astype(np.float64)
    p[~(p[..., 2] > 0)] = np.nan
    meta = json.load(open(os.path.join(d, 'meta.json'))) if os.path.exists(os.path.join(d, 'meta.json')) else {}
    scale = float(meta.get('scale', [0.05])[0])
    return p * MM_PER_VOXEL, MM_PER_VOXEL / scale


def load_ink(path):
    """Reduced ink image as stored in the page of 27 Dec: 0 = no prediction, 60..255 = ink 0..255.
    Returns ink (float32, NaN where no prediction) and the valid mask."""
    a = np.asarray(Image.open(path).convert('L')).astype(np.float32)
    v = a > 30
    return np.where(v, np.clip((a - 60) * 255 / 195, 0, 255), np.nan).astype(np.float32), v


def load_valid_only(path):
    """The valid mask alone. Used where ink values must not be looked at."""
    return np.asarray(Image.open(path).convert('L')) > 30


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- geometry
def angle_defect(P):
    """Angle defect (rad) at each interior node of grid P (H, W, 3), triangulated with the diagonal (i,j)-(i+1,j+1).
    NaN where any of the six surrounding triangles is missing."""
    H, W = P.shape[:2]; c = P[1:-1, 1:-1]
    offs = [(0, 1), (1, 1), (1, 0), (0, -1), (-1, -1), (-1, 0)]
    R = [P[1 + a:H - 1 + a, 1 + b:W - 1 + b] - c for a, b in offs]
    tot = np.zeros(c.shape[:2])
    for k in range(6):
        u, v = R[k], R[(k + 1) % 6]
        tot += np.arctan2(np.linalg.norm(np.cross(u, v), axis=-1), (u * v).sum(-1))
    out = np.full((H, W), np.nan); out[1:-1, 1:-1] = 2 * np.pi - tot
    return out


def boxsum(a, n):
    """Sum over n x n windows, same shape, centred; NaN unless every term is finite."""
    f = np.isfinite(a); s = uniform_filter(np.where(f, a, 0.0), n, mode='constant') * n * n
    c = uniform_filter(f.astype(float), n, mode='constant'); s[c < 1 - 1e-9] = np.nan
    return s


def area_stretch(P, cell):
    """Area of the surface per grid cell, in units of the nominal cell area (1 = no stretch)."""
    Pu = (P[:, 2:] - P[:, :-2])[1:-1] / (2 * cell); Pv = (P[2:] - P[:-2])[:, 1:-1] / (2 * cell)
    a = np.linalg.norm(np.cross(Pu, Pv), axis=-1)
    return np.pad(a, 1, constant_values=np.nan)


def geometry_fields(P, cell, valid_ink, loop_mm):
    """Node-level fields from geometry and the ink VALID MASK only (no ink value is read)."""
    H, W = P.shape[:2]; L = max(2, int(round(loop_mm / cell)))
    hol = np.degrees(np.abs(boxsum(angle_defect(P), L)))                  # |turn| of an arrow round an L x L loop, degrees
    st = area_stretch(P, cell); geo_ok = np.isfinite(P[..., 2])
    h, w = valid_ink.shape                                               # ink mask on the node grid (nearest pixel)
    ii = np.minimum((np.arange(H) * h / H).astype(int), h - 1); jj = np.minimum((np.arange(W) * w / W).astype(int), w - 1)
    ok = geo_ok & valid_ink[np.ix_(ii, jj)]
    dist = distance_transform_edt(np.pad(ok, 1, constant_values=False))[1:-1, 1:-1] * cell     # mm to the nearest place without both
    return dict(hol=hol, st=st, geo_ok=geo_ok, ok=ok, dist=dist, z=P[..., 2], H=H, W=W, cell=cell)


def patch_row(F, r0, c0, n, margin_mm, a=-1, b=-1):
    H, W, cell = F['H'], F['W'], F['cell']
    if r0 < 0 or c0 < 0 or r0 + n > H or c0 + n > W:
        return dict(a=a, b=b, r0=int(r0), c0=int(c0), n=int(n), ok_frac=0.0, edge_mm=0.0, loops_frac=0.0, curl_deg=np.nan, stretch=np.nan, z_mm=np.nan,
                    u_frac=float((c0 + .5 * n) / W), u_mm=float((c0 + .5 * n) * cell), v_mm=float((r0 + .5 * n) * cell), use=False)
    sl = (slice(r0, r0 + n), slice(c0, c0 + n)); hh = F['hol'][sl]; fin = np.isfinite(hh); s = F['st'][sl]
    row = dict(a=a, b=b, r0=int(r0), c0=int(c0), n=int(n), ok_frac=float(F['ok'][sl].mean()), edge_mm=float(F['dist'][sl].min()), loops_frac=float(fin.mean()),
               curl_deg=float(hh[fin].mean()) if fin.mean() >= 0.8 else np.nan,
               stretch=float(np.nanmean(s)) if np.isfinite(s).mean() >= 0.8 else np.nan,
               z_mm=float(np.nanmedian(F['z'][sl])) if F['geo_ok'][sl].any() else np.nan,
               u_frac=float((c0 + .5 * n) / W), u_mm=float((c0 + .5 * n) * cell), v_mm=float((r0 + .5 * n) * cell))
    row['use'] = bool(row['ok_frac'] >= 0.999 and row['edge_mm'] >= margin_mm and np.isfinite(row['curl_deg']) and np.isfinite(row['stretch']))
    return row


def geometry_patches(P, cell, valid_ink, patch_mm, loop_mm, margin_mm, F=None):
    """Patch table from geometry and the ink VALID MASK only. Patches tile the node grid from its origin."""
    F = F or geometry_fields(P, cell, valid_ink, loop_mm); n = max(2, int(round(patch_mm / cell)))
    return [patch_row(F, a * n, b * n, n, margin_mm, a, b) for a in range(F['H'] // n) for b in range(F['W'] // n)]


def columns_extent(valid_ink, W):
    """First and last node column that carries a published prediction (columns with more than half the usual number of valid pixels)."""
    n = valid_ink.sum(0); c = np.nonzero(n > .5 * np.median(n[n > 0]))[0]; k = W / valid_ink.shape[1]
    return float(c[0] * k), float(c[-1] * k)


def strip_curl(F, c_from, c_to):
    """Mean |turn| over all nodes in node columns c_from..c_to (any row) that are valid."""
    c0, c1 = int(max(0, round(min(c_from, c_to)))), int(min(F['W'], round(max(c_from, c_to))))
    hh = F['hol'][:, c0:c1][F['ok'][:, c0:c1]]; hh = hh[np.isfinite(hh)]
    return float(hh.mean()) if len(hh) > 200 else np.nan


def pair_offset(PA, PB, same_mm=0.1, ident_mm=0.002):
    """Two traces A and B that may follow one sheet. Returns the offset (dv, du) of B's grid in A's grid (A node (r, c) lies
    at B node (r - dv, c - du)), and for every A node whether B passes within same_mm (same sheet) and within ident_mm
    (the same trace published twice)."""
    from scipy.spatial import cKDTree
    fa, fb = np.isfinite(PA[..., 2]), np.isfinite(PB[..., 2]); ia, ib = np.argwhere(fa), np.argwhere(fb)
    d, j = cKDTree(PB[fb]).query(PA[fa], distance_upper_bound=same_mm); hit = np.isfinite(d)
    if hit.sum() < 100: return None
    diff = ia[hit] - ib[j[hit]]; dv, du = int(np.round(np.median(diff[:, 0]))), int(np.round(np.median(diff[:, 1])))
    same = np.zeros(PA.shape[:2], bool); same[tuple(ia[hit].T)] = True
    ident = np.zeros(PA.shape[:2], bool); ident[tuple(ia[hit & (d <= ident_mm)].T)] = True
    return dict(dv=dv, du=du, same=same, ident=ident, matched=int(hit.sum()))


# ---------------------------------------------------------------- ink measures (these read ink values)
def _masked_gauss(x, m, sigma):
    return gaussian_filter(x * m, sigma, mode='constant') / np.maximum(gaussian_filter(m, sigma, mode='constant'), 1e-6)


def _bandpass_profile(p, px_mm, lo=0.3, hi=3.0):
    g = lambda s: gaussian_filter1d(p, s / px_mm, mode='nearest')
    return g(lo) - g(hi)


def ink_measures(ink, valid, H, W, patches, gap_mm=1.0, cell=None):
    """For each patch (node rows r0..r0+n, columns c0..c0+n): mean ink, stroke-band contrast, row coherence.
    row coherence: Pearson r between the band-passed row profiles of the left and the right part of the patch,
    with 2 * gap_mm left out between them, so that a single blob cannot sit in both. The transposed version
    (top against bottom, profiles along the sheet) is the built-in control: rows do not make it positive."""
    h, w = ink.shape; ky, kx = h / H, w / W; px = cell / ky                 # mm per pixel
    m = valid.astype(np.float32); x = np.where(valid, ink, 0).astype(np.float32)
    bp = _masked_gauss(x, m, 0.12 / px) - _masked_gauss(x, m, 0.8 / px)      # stroke band, 2D
    res = []
    for p in patches:
        i0, i1 = int(round(p['r0'] * ky)), int(round((p['r0'] + p['n']) * ky)); j0, j1 = int(round(p['c0'] * kx)), int(round((p['c0'] + p['n']) * kx))
        blk = x[i0:i1, j0:j1]; vb = valid[i0:i1, j0:j1]
        if vb.size == 0 or vb.mean() < 0.999:
            res.append(dict(q_mean=np.nan, q_con=np.nan, q_coh=np.nan, q_coh_t=np.nan)); continue
        g = int(round(gap_mm / px))
        def coh(B):
            mid = B.shape[1] // 2; Lp = B[:, :mid - g].mean(1); Rp = B[:, mid + g:].mean(1)
            a, b = _bandpass_profile(Lp, px), _bandpass_profile(Rp, px)
            if a.std() < 1e-9 or b.std() < 1e-9: return 0.0
            return float(np.corrcoef(a, b)[0, 1])
        res.append(dict(q_mean=float(blk.mean()), q_con=float(np.sqrt((bp[i0:i1, j0:j1] ** 2).mean())), q_coh=coh(blk), q_coh_t=coh(blk.T)))
    return res


# ---------------------------------------------------------------- statistics
def _rank01(x):
    """Ranks scaled to (0, 1), centred; ties get average ranks."""
    from scipy.stats import rankdata
    return (rankdata(x) - 0.5) / len(x) - 0.5


def _resid(y, X):
    b, *_ = np.linalg.lstsq(X, y, rcond=None); return y - X @ b


def partial_stat(tabs, qkey='q', min_patches=6):
    """tabs: list (one per winding) of dicts of equal-length arrays with keys q (ink measure), c (curl), stretch, z, u.
    Within each winding every variable is turned into centred ranks; ranks of q and of c are each regressed (pooled, no
    intercept needed) on the ranks of z, z^2, u, u^2 and stretch; T is the Pearson correlation of the two sets of
    residuals. Negative T: where curl is high the ink measure is low. Also returns the number of patches used."""
    Q, C, X = [], [], []
    for t in tabs:
        f = np.isfinite(t[qkey]) & np.isfinite(t['c']) & np.isfinite(t['stretch']) & np.isfinite(t['z'])
        if f.sum() < min_patches: continue
        q, c = _rank01(t[qkey][f]), _rank01(t['c'][f]); z, u, s = _rank01(t['z'][f]), _rank01(t['u'][f]), _rank01(t['stretch'][f])
        Q.append(q); C.append(c); X.append(np.c_[z, z * z - np.mean(z * z), u, u * u - np.mean(u * u), s])
    if not Q: return np.nan, 0
    Q, C, X = np.concatenate(Q), np.concatenate(C), np.concatenate(X)
    rq, rc = _resid(Q, X), _resid(C, X)
    d = np.sqrt((rq * rq).sum() * (rc * rc).sum())
    return (float((rq * rc).sum() / d) if d > 0 else np.nan), int(len(Q))


def match_patches(src, dst, tol_mm):
    """For every patch of winding src, the index of the patch of winding dst at the same height on the roll (z) and the
    same fraction of the way across the winding (u), or -1 if none lies within tol_mm."""
    width = float(np.nanmax(src['u_mm']) + np.nanmin(src['u_mm']))            # about the winding's width
    zs, us = src['z'], src['u_frac'] * width; zd, ud = dst['z'], dst['u_frac'] * width
    idx = np.full(len(zs), -1)
    for i in range(len(zs)):
        if not np.isfinite(zs[i]): continue
        d = np.hypot(zd - zs[i], ud - us[i]); d[~np.isfinite(d)] = np.inf
        j = int(np.argmin(d))
        if d[j] <= tol_mm: idx[i] = j
    return idx


def swapped(tabs, perm, tol_mm):
    """Winding i keeps its ink measure and its position, and takes curl and stretch from winding perm[i] at the matched place."""
    out = []
    for i, t in enumerate(tabs):
        s = tabs[perm[i]]; idx = match_patches(t, s, tol_mm); ok = idx >= 0
        c = np.where(ok, s['c'][np.maximum(idx, 0)], np.nan); st = np.where(ok, s['stretch'][np.maximum(idx, 0)], np.nan)
        out.append(dict(t, c=c, stretch=st))
    return out


def far_permutation(pos, rng, min_apart):
    """A random assignment i -> j: every winding takes its curl map from a winding drawn at random among those at least
    min_apart places away in the laid order (pos). Draws are independent, so two windings may take the same map."""
    pos = np.asarray(pos); out = np.empty(len(pos), int)
    for i in range(len(pos)):
        far = np.nonzero(np.abs(pos - pos[i]) >= min_apart)[0]
        if len(far) == 0: raise RuntimeError('winding at place %d has no winding %d places away' % (pos[i], min_apart))
        out[i] = far[rng.integers(len(far))]
    return out


def winding_test(tabs, pos, qkey='q', n_perm=5000, min_apart=6, tol_mm=None, seed=139, boot=2000, cache=None):
    """Primary test. T on the true pairing against T when every winding's ink is paired with the curl map of a far winding.
    One-sided p for T lower than the control. Also a bootstrap interval of T over windings."""
    rng = np.random.default_rng(seed)
    T, n = partial_stat(tabs, qkey)
    cache = {} if cache is None else cache
    def sw(i, j):
        if (i, j) not in cache:
            t, s = tabs[i], tabs[j]; idx = match_patches(t, s, tol_mm); ok = idx >= 0
            cache[i, j] = (np.where(ok, s['c'][np.maximum(idx, 0)], np.nan), np.where(ok, s['stretch'][np.maximum(idx, 0)], np.nan))
        return cache[i, j]
    null = np.empty(n_perm); nn = np.empty(n_perm)
    for k in range(n_perm):
        p = far_permutation(pos, rng, min_apart)
        tt = [dict(t, c=sw(i, p[i])[0], stretch=sw(i, p[i])[1]) for i, t in enumerate(tabs)]
        null[k], nn[k] = partial_stat(tt, qkey)
    null_f = null[np.isfinite(null)]
    pval = (1 + int((null_f <= T).sum())) / (1 + len(null_f))
    bs = np.full(max(boot, 1), np.nan)
    for k in range(boot):
        ii = rng.integers(0, len(tabs), len(tabs)); bs[k] = partial_stat([tabs[i] for i in ii], qkey)[0]
    return dict(T=T, patches=n, windings=len(tabs), null_mean=float(null_f.mean()), null_sd=float(null_f.std()), null_p05=float(np.percentile(null_f, 5)),
                null_p01=float(np.percentile(null_f, 1)), null_patches_mean=float(nn.mean()), p_one_sided=float(pval), n_perm=int(len(null_f)),
                boot_lo=float(np.nanpercentile(bs, 2.5)) if boot else None, boot_hi=float(np.nanpercentile(bs, 97.5)) if boot else None)


def quintile_gap(tabs, qkey='q'):
    """Plain-language effect size: mean within-winding rank (0..1) of the ink measure in the top fifth of curl minus that
    in the bottom four fifths, pooled over windings."""
    hi, lo = [], []
    for t in tabs:
        f = np.isfinite(t[qkey]) & np.isfinite(t['c'])
        if f.sum() < 6: continue
        q = _rank01(t[qkey][f]) + 0.5; c = _rank01(t['c'][f]) + 0.5
        hi += list(q[c > 0.8]); lo += list(q[c <= 0.8])
    return float(np.mean(hi) - np.mean(lo)) if hi and lo else np.nan


# ---------------------------------------------------------------- secondary tests
def _spearman(x, y):
    from scipy.stats import rankdata
    f = np.isfinite(x) & np.isfinite(y)
    if f.sum() < 5: return np.nan, int(f.sum())
    a, b = rankdata(x[f]), rankdata(y[f])
    if a.std() == 0 or b.std() == 0: return np.nan, int(f.sum())
    return float(np.corrcoef(a, b)[0, 1]), int(f.sum())


def seam_test(r, curl, n_perm=20000, seed=139):
    """S1. Spearman correlation of the registered seam r with the curl beside the seam; one-sided p (negative) by permuting seams."""
    r, curl = np.asarray(r, float), np.asarray(curl, float); f = np.isfinite(r) & np.isfinite(curl); r, curl = r[f], curl[f]
    rho, n = _spearman(r, curl); rng = np.random.default_rng(seed)
    null = np.array([_spearman(r, rng.permutation(curl))[0] for _ in range(n_perm)])
    return dict(rho=rho, n=n, p_one_sided=float((1 + (null <= rho).sum()) / (1 + n_perm)))


def paired_trace_test(dq, dc, min_shift=2, keep=0.35):
    """S2. dq, dc: 2D arrays over the patch grid of one sheet traced twice: difference of the ink measure and of curl between
    the two traces, NaN where a patch is not usable in both. Spearman correlation, and where it falls among the same
    correlation with the dq grid slid round the box that holds the usable patches (torus) by at least min_shift patches."""
    f = np.isfinite(dq) & np.isfinite(dc)
    if f.sum() < 5: return dict(rho=None, n=int(f.sum()), shifts=0, null_mean=None, p_one_sided=None)
    ra, rb = np.nonzero(f.any(1))[0], np.nonzero(f.any(0))[0]; sl = (slice(ra[0], ra[-1] + 1), slice(rb[0], rb[-1] + 1))
    dq, dc = np.where(f, dq, np.nan)[sl], np.where(f, dc, np.nan)[sl]
    T, n = _spearman(dq.ravel(), dc.ravel()); null = []
    A, B = dq.shape
    for sa in range(A):
        for sb in range(B):
            if max(min(sa, A - sa), min(sb, B - sb)) < min_shift: continue
            t, m = _spearman(np.roll(dq, (sa, sb), (0, 1)).ravel(), dc.ravel())
            if np.isfinite(t) and m >= keep * n: null.append(t)
    null = np.array(null)
    return dict(rho=T, n=n, shifts=int(len(null)), null_mean=float(null.mean()) if len(null) else None,
                p_one_sided=float((1 + (null <= T).sum()) / (1 + len(null))) if len(null) >= 20 and np.isfinite(T) else None)


def rating_test(rating, curl_rank, winding, n_perm=20000, seed=139):
    """S3. Pearson correlation between ratings and curl ranks, both centred within winding; p by shuffling curl ranks among
    the patches of each winding. One-sided: negative expected."""
    rating, curl_rank, winding = np.asarray(rating, float), np.asarray(curl_rank, float), np.asarray(winding)
    def centred(x):
        y = x.copy()
        for w in np.unique(winding): y[winding == w] -= x[winding == w].mean()
        return y
    a = centred(rating)
    def stat(cr):
        b = centred(cr); d = np.sqrt((a * a).sum() * (b * b).sum()); return float((a * b).sum() / d) if d > 0 else np.nan
    T = stat(curl_rank); rng = np.random.default_rng(seed); null = np.empty(n_perm)
    for k in range(n_perm):
        cr = curl_rank.copy()
        for w in np.unique(winding):
            i = np.nonzero(winding == w)[0]; cr[i] = cr[rng.permutation(i)]
        null[k] = stat(cr)
    return dict(r=T, n=int(len(rating)), windings=int(len(np.unique(winding))), p_one_sided=float((1 + (null <= T).sum()) / (1 + n_perm)))


# ---------------------------------------------------------------- a synthetic roll for the end-to-end test
def synth_roll(n_wind=12, mode='planted', seed=7, H=300, W=380, cell=0.18724, px_mm=0.0578, k=0.9):
    """mode 'planted': each winding has its own map of bumps (curl), and the ink is weak where that winding's bumps are strong.
       mode 'none':    bumps and ink strength are unrelated.
       mode 'shared':  bumps and ink strength both follow one map of position that every winding shares, with no link
                       inside a winding beyond it. The far-winding control must absorb this.
    Returns dicts of P (mm), ink (float32 with NaN outside valid), valid, and the cell."""
    rng = np.random.default_rng(seed); Ps, inks, valids = {}, {}, {}
    h, w = int(round(H * cell / px_mm)), int(round(W * cell / px_mm))
    def envelope(shape, sigma):
        e = gaussian_filter(rng.normal(size=shape), sigma, mode='wrap'); e = (e - e.min()) / (e.max() - e.min()); return e
    shared = envelope((H, W), 28)
    for i in range(n_wind):
        name = 's%02d' % i; R = 14.0 - 0.2 * i
        c = np.arange(W) * cell; r = np.arange(H) * cell
        own = envelope((H, W), 28); A = shared if mode == 'shared' else own
        bump = gaussian_filter(rng.normal(size=(H, W)), 5) * 5 * 2 * np.sqrt(np.pi)            # unit variance, smooth over about 1 mm
        d = 0.060 * (0.15 + A ** 2 * 3.0) * bump                                                # mm, normal displacement
        th = c[None, :] / R; rad = R + d
        P = np.stack([rad * np.cos(th), rad * np.sin(th), np.broadcast_to(r[:, None] + 5.0, (H, W))], -1).astype(np.float64)
        if mode == 'planted': S = own
        elif mode == 'shared': S = shared
        else: S = envelope((H, W), 28)
        from scipy.ndimage import zoom
        Sp = zoom(S, (h / H, w / W), order=1)[:h, :w]; Sp = np.pad(Sp, ((0, h - Sp.shape[0]), (0, w - Sp.shape[1])), mode='edge')
        y = np.arange(h) * px_mm; rows = (0.5 + 0.5 * np.cos(2 * np.pi * (y + rng.uniform(0, 4.84)) / 4.84)) ** 3
        blobs = np.clip(gaussian_filter(rng.normal(size=(h, w)), 2.5) * 12, 0, None)
        contrast = np.clip(1 - k * Sp ** 2 * 3.0 / 1.0, 0.03, 1)
        ink = 255 * np.clip(contrast * rows[:, None] * blobs + 0.25 * np.abs(gaussian_filter(rng.normal(size=(h, w)), 2.0)) * 6, 0, 1)
        valid = np.ones((h, w), bool); valid[:, :12] = False; valid[:, -12:] = False
        Ps[name] = P; inks[name] = np.where(valid, ink, np.nan).astype(np.float32); valids[name] = valid
    return Ps, inks, valids, cell
