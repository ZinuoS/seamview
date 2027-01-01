#!/usr/bin/env python3
"""bf_core.py : the arithmetic shared by bf_score.py (locked), bf_stageA.py (exploratory, development windings) and the dry run.

Library. It imports rowcal (statistic M, band, thresholds) and changes nothing in it. Nothing here identifies anything on the
papyrus: "rows" are rows in a model's output. Tested on synthetic maps only.

Maps are 58 um a pixel, uint8, each with its own coverage picture (255 = every 9.362 um pixel under the cell was rendered).
A reader's zero is a value; "no data" is coverage under one half."""
import json, os
import numpy as np

MM = 0.058                      # mm per pixel of every map the scorer reads
WIDTH_MM, BAND, P_FLAG = 20.0, 'narrow', 0.01
HALF_WINDOW = 8.5               # planes either side of an arm's centre
SHIFTS_MM = (6.25, 7.5, 8.75, 10.0)      # shifted control: candidates slid along the column axis; a quarter of a row period apart
BLUR_BLOCKS = 2.0               # second copy of each candidate, Gaussian sigma in blocks of 0.232 mm
MIN_AVAILABLE = 0.60            # a candidate counts in a patch if it covers this share of it
BOOT, BOOT_SEED = 2000, 139


def rowcal(path):
    """Import rowcal.py from its own folder, never from the working directory."""
    import importlib.util, sys
    sys.dont_write_bytecode = True                       # nothing is written beside rowcal.py
    spec = importlib.util.spec_from_file_location('rowcal', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


# ------------------------------------------------------------------ maps
def load_map(folder, w, arm):
    """(values float32 with NaN where under half covered, valid) or None if the arm was not made for this winding."""
    import tifffile
    p, c = os.path.join(folder, '%s__%s_58um.tif' % (w, arm)), os.path.join(folder, '%s__%s_cov58um.tif' % (w, arm))
    if not os.path.exists(p): return None
    x = tifffile.imread(p).astype(np.float32); v = tifffile.imread(c) >= 128
    if x.shape != v.shape: raise SystemExit('VOID: %s and its coverage differ in shape' % p)
    return np.where(v, x, np.nan).astype(np.float32), v


class Scorer:
    """Holds rowcal, the threshold table and one filter per patch height in blocks."""
    def __init__(self, rc, table=None):
        self.rc = rc; self.table = tuple(table) if table is not None else rc.TABLE[(BAND, int(WIDTH_MM))]; self.flt = {}

    def blocks(self, x):
        B, mm = self.rc.to_blocks(np.nan_to_num(x), np.isfinite(x), MM); self.mm = mm; return B

    def filter(self):
        n = int(round(self.rc.HEIGHT_MM / self.mm))
        if n not in self.flt: self.flt[n] = self.rc.Filter(n, self.mm, self.rc.band(BAND))
        return self.flt[n]

    def measure(self, B):
        """rowcal's own patch table: r, c, n, m, M, sd ... with p from the fixed table."""
        rows = self.rc.measure(B, self.mm, WIDTH_MM, self.filter())
        if rows:
            p = self.rc.cond_p([r['M'] for r in rows], [r['sd'] for r in rows], self.table)
            for r, q in zip(rows, p): r['p'] = float(q)
        return rows

    def residual_p(self, E, sd_raw):
        """M of what is left of a patch after the candidates are taken out, in units of the RAW patch's contrast, against the raw patch's threshold."""
        q = self.rc.patch_profile(E)
        if q is None: return 1.0, 0.0
        A = self.filter()(q[0][:, None], q[1])[0]; M = float(A[0] / sd_raw)
        return float(self.rc.cond_p([M], [sd_raw], self.table)[0]), M


# ------------------------------------------------------------------ neighbours (geometry fixed before any map: pre/nbr/)
def neighbour_picture(nbr, side, laid, get_w, shape):
    """The W map of whatever traced sheet lies next outward (side 'out') or inward ('in') of each pixel of this winding, brought onto
    this winding's 58 um pixel grid along the surface normal. nbr: pre/nbr/wNNN.npz. get_w(name) -> (map with NaN, node grid shape) or None.
    Also returns the distance to that sheet in planes (NaN where none is traced)."""
    Hg, Wg = [int(v) for v in nbr['shape']]; h, w = shape; hh, ww = Hg // 2 + 1, Wg // 2 + 1
    who = np.full((hh, ww), -1, np.int16); hit = np.full((hh, ww, 2), np.nan, np.float32); dist = np.full((hh, ww), np.nan, np.float32)
    i, j = nbr['row'] // 2, nbr['col'] // 2
    who[i, j] = nbr['who_' + side]; hit[i, j] = nbr['hit_' + side]; dist[i, j] = nbr['d_' + side].astype(np.float32)
    gy = (np.arange(h) + .5) * Hg / h - .5; gx = (np.arange(w) + .5) * Wg / w - .5                 # node coordinates of every pixel
    iy = np.clip(np.rint(gy / 2).astype(int), 0, hh - 1); ix = np.clip(np.rint(gx / 2).astype(int), 0, ww - 1)
    W_ = who[np.ix_(iy, ix)]; Hh = hit[np.ix_(iy, ix)]; D = dist[np.ix_(iy, ix)]
    tr = Hh[..., 0] + (gy - 2 * iy)[:, None]; tc = Hh[..., 1] + (gx - 2 * ix)[None, :]          # grids of neighbouring windings are parallel, same sense, same pitch
    out = np.full(shape, np.nan, np.float32)
    for t in np.unique(W_[W_ >= 0]):
        got = get_w(laid[int(t)])
        if got is None: continue
        m, (Ht, Wt) = got; sel = W_ == t
        py = np.rint((tr[sel] + .5) * m.shape[0] / Ht - .5).astype(int); px = np.rint((tc[sel] + .5) * m.shape[1] / Wt - .5).astype(int)
        ok = (py >= 0) & (py < m.shape[0]) & (px >= 0) & (px < m.shape[1]); val = np.full(sel.sum(), np.nan, np.float32); val[ok] = m[py[ok], px[ok]]
        out[sel] = val
    return out, np.where(W_ >= 0, D, np.nan)


def nan_blur(B, sigma):
    from scipy.ndimage import gaussian_filter
    f = np.isfinite(B); a = gaussian_filter(np.where(f, B, 0.0), sigma, mode='constant'); b = gaussian_filter(f.astype(float), sigma, mode='constant')
    return np.where(f & (b > 1e-6), a / np.maximum(b, 1e-6), np.nan)


def cut(B, r, c, n, m, shift=0):
    """Patch of a block map, slid down by shift blocks (up, if it would leave the map). None if neither fits."""
    if shift:
        if r + shift + n <= B.shape[0]: r = r + shift
        elif r - shift >= 0: r = r - shift
        else: return None
    return B[r:r + n, c:c + m]


def take_out(P, cands):
    """Non-negative least squares of patch P on the candidate patches (each centred; a missing block of a candidate counts as its mean),
    with a free constant. A face's output may be added, never subtracted: a candidate half a row period out of step cannot cancel rows.
    Returns the residual patch (NaN where P is), the share of P's variance removed, and the number of regressors offered."""
    from scipy.optimize import nnls
    v = np.isfinite(P); y = P[v]; yc = y - y.mean(); cols = []
    for C in cands:
        if C is None: continue
        x = C[v]; f = np.isfinite(x)
        if f.mean() < MIN_AVAILABLE or np.nanstd(x) < 1e-6: continue
        cols.append(np.where(f, x - x[f].mean(), 0.0))
    if not cols: return np.where(v, P - y.mean(), np.nan), 0.0, 0
    X = np.stack(cols, 1); X = X - X.mean(0); beta = nnls(X, yc, maxiter=50 * X.shape[1])[0]; e = yc - X @ beta
    E = np.full(P.shape, np.nan); E[v] = e
    return E, float(1 - e.var() / max(y.var(), 1e-12)), len(cols)


DEPTH_EDGES = (-8.5, -5.0, -2.0, 2.0, 5.0, 8.5)      # where the next sheet's face sits in the arm's window, planes from its centre; two more bins lie outside the window


def attribute(sc, B_arm, rows, cand_maps, depth_out=None, centre=0.0):
    """For each patch of an arm (rows from sc.measure): is its row structure still there once every available traced face is taken out?
    cand_maps: dict name -> block map on the same grid (None if absent), names among own, out, in.
    depth_out: block map of the distance (planes) to the next traced sheet outward; centre: the arm's offset. The outward candidate enters
    once per depth bin (DEPTH_EDGES), so that a reader may show a face strongly where it is near the middle of its window and weakly
    near the edge. The bins come from geometry, never from a map. Adds to each row:
      p_res, M_res   residual against all candidates          unexplained = p <= P_FLAG and p_res <= P_FLAG
      alone          {name: p_res with that candidate only}
      M_shift        list: residual M with every candidate's CONTENT slid by each of SHIFTS_MM, bins left in place (None where the slide does not fit)
      r2, n_cand     variance share removed, number of regressors used"""
    blur = {k: (nan_blur(v, BLUR_BLOCKS) if v is not None else None) for k, v in cand_maps.items()}
    for r in rows:
        a = (r['r'], r['c'], r['n'], r['m']); P = cut(B_arm, *a)
        u = (cut(depth_out, *a) - centre) if depth_out is not None else None
        masks = [np.ones(P.shape, bool)] if u is None else [m for m in ([(u < DEPTH_EDGES[0])] + [(u >= lo) & (u < hi) for lo, hi in zip(DEPTH_EDGES[:-1], DEPTH_EDGES[1:])] + [(u >= DEPTH_EDGES[-1])]) if m.mean() >= 0.02]
        def cands(names, shift=0):
            L = []
            for k in names:
                if cand_maps.get(k) is None: continue
                for M_ in (cand_maps[k], blur[k]):
                    c_ = cut(M_, *a, shift=shift)
                    if c_ is None: return None
                    if k != 'out' or np.isfinite(c_).mean() < MIN_AVAILABLE: L.append(c_)
                    else:
                        c0 = c_ - np.nanmean(c_)
                        L += [np.where(m, c0, 0.0) + np.where(np.isfinite(c_), 0.0, np.nan) for m in masks]       # the candidate, centred, inside one depth bin and zero elsewhere
            return L
        E, r2, nc = take_out(P, cands(cand_maps)); r['p_res'], r['M_res'] = sc.residual_p(E, r['sd']); r['r2'], r['n_cand'] = r2, nc
        r['own_unique_r2'] = (r2 - take_out(P, cands([k for k in cand_maps if k != 'own']))[1]) if cand_maps.get('own') is not None else float('nan')    # variance share only this sheet's own face accounts for
        r['alone'] = {k: sc.residual_p(take_out(P, cands([k]))[0], r['sd'])[0] for k in cand_maps if cand_maps[k] is not None}
        r['M_shift'] = []
        for s in SHIFTS_MM:
            L = cands(cand_maps, shift=int(round(s / sc.mm)))
            r['M_shift'].append(None if L is None else sc.residual_p(take_out(P, L)[0], r['sd'])[1])
        r['flag'] = r['p'] <= P_FLAG; r['unexplained'] = bool(r['flag'] and r['p_res'] <= P_FLAG)
    return rows


def patch_mean(field, r, shape_blocks, k):
    """Mean of a pixel field over a patch given in blocks (k pixels a block), ignoring NaN; NaN if empty."""
    a = field[r['r'] * k:(r['r'] + r['n']) * k, r['c'] * k:(r['c'] + r['m']) * k]; f = np.isfinite(a)
    return float(a[f].mean()) if f.any() else np.nan


# ------------------------------------------------------------------ one winding, all arms
def score_winding(sc, w, maps, nbr, laid, get_w, centres):
    """maps: dict arm -> (x, valid) or None, arms among W H O R X Xp Xb. centres: dict arm -> planes outward of the surface (H: h, O: T).
    Returns dict of per-patch lists; every share is formed later from these, so that windings can be resampled whole."""
    out = {}; k = max(1, int(round(sc.rc.BLOCK_MM / MM)))
    BW = sc.blocks(maps['W'][0]); out['W'] = sc.measure(BW); out['Wt'] = sc.measure(BW.T)
    cand_nb = {}
    for side in ('out', 'in'):
        pic, dist = neighbour_picture(nbr, side, laid, get_w, maps['W'][0].shape) if nbr is not None else (None, None)
        cand_nb[side] = (sc.blocks(pic) if pic is not None and np.isfinite(pic).any() else None, dist)
    for arm in ('H', 'O'):
        if maps.get(arm) is None: continue
        B = sc.blocks(maps[arm][0]); rows = sc.measure(B); c = centres[arm]; d_out = cand_nb['out'][1]
        depth = sc.rc.to_blocks(np.nan_to_num(d_out), np.isfinite(d_out), MM)[0] if d_out is not None else None
        attribute(sc, B, rows, dict(own=BW, out=cand_nb['out'][0], **{'in': cand_nb['in'][0]}), depth, c)
        for r in rows:
            if d_out is None: r['traced_out'] = 0.0; r['g_out'] = np.nan; continue
            a = d_out[r['r'] * k:(r['r'] + r['n']) * k, r['c'] * k:(r['c'] + r['m']) * k]; f = np.isfinite(a)
            r['traced_out'] = float(f.mean()); r['g_out'] = float((np.abs(a[f] - c) <= HALF_WINDOW).mean()) if f.any() else np.nan     # share of the patch whose window holds the next traced face
            r['g_own'] = float(abs(c) <= HALF_WINDOW); r['scored'] = bool(r['traced_out'] >= MIN_AVAILABLE)
        out[arm] = rows
    for arm in ('R', 'X', 'Xp', 'Xb'):
        if maps.get(arm) is None: continue
        B = sc.blocks(maps[arm][0]); out[arm] = sc.measure(B)
        if arm == 'R': out['Rt'] = sc.measure(B.T)
    return out


# ------------------------------------------------------------------ shares, marks, verdict
def share(L, key=lambda r: r['p'] <= P_FLAG, keep=lambda r: True):
    L = [r for r in L if keep(r)]; return (sum(bool(key(r)) for r in L) / len(L) if L else float('nan')), len(L)


def measures(res, names, o_kept=True):
    """res: dict winding -> output of score_winding. Every registered quantity for the windings in names (with repeats, for the bootstrap)."""
    pool = lambda arm: [r for w in names for r in res[w].get(arm, [])]
    m = {}
    for arm in ('W', 'Wt', 'R', 'Rt', 'X', 'Xp', 'Xb', 'H', 'O'):
        L = pool(arm); m['n_' + arm] = len(L); m['flag_' + arm] = share(L)[0]
    m['Wt_at_10'] = share(pool('Wt'), key=lambda r: r['p'] <= 0.10)[0]
    for arm in ('W', 'H', 'O', 'R', 'X'):
        m['at10_' + arm] = share(pool(arm), key=lambda r: r['p'] <= 0.10)[0]; m['at01_' + arm] = share(pool(arm), key=lambda r: r['p'] <= 0.001)[0]
    for arm in ('H', 'O'):
        L = pool(arm); sc_ = [r for r in L if r.get('scored')]; fl = [r for r in sc_ if r['flag']]
        m['n_scored_' + arm] = len(sc_); m['n_out_untraced_' + arm] = len(L) - len(sc_)
        m['U_' + arm] = share(sc_, key=lambda r: r['unexplained'])[0]
        m['flag_scored_' + arm] = share(sc_)[0]
        rem = lambda r, v: 1 - v / max(r['M'], 1e-9)
        sh = [np.median([rem(r, v) for v in r['M_shift'] if v is not None]) for r in fl if any(v is not None for v in r['M_shift'])]
        m['removed_by_slid_' + arm] = float(np.median(sh)) if sh else float('nan')                # of flagged patches: median share of the row amplitude that SLID candidates take out
        m['removed_by_real_' + arm] = float(np.median([rem(r, r['M_res']) for r in fl])) if fl else float('nan')
        for kname in ('own', 'out', 'in'):
            m['alone_%s_%s' % (kname, arm)] = share(fl, key=lambda r: r['alone'].get(kname, 0.0) > P_FLAG)[0]       # of flagged patches: that candidate alone removes the rows
        m['own_unique_r2_' + arm] = float(np.median([r['own_unique_r2'] for r in sc_])) if sc_ else float('nan')
        m['flag_%s_next_face_in_window' % arm] = share(sc_, keep=lambda r: r['g_out'] >= .5)[0]; m['flag_%s_next_face_outside' % arm] = share(sc_, keep=lambda r: r['g_out'] < .5)[0]
        m['n_%s_next_face_in_window' % arm] = share(sc_, keep=lambda r: r['g_out'] >= .5)[1]
    d = lambda a, b: (a / b) if b and b == b and b > 0 else float('nan')
    m['rot_ratio'] = d(m['flag_R'], m['flag_W']); m['rot_across_excess'] = m['flag_Rt'] - m['flag_Wt']
    m['strip_stay'] = m['flag_X'] - m['flag_Xp']; m['strip_follow_ratio'] = d(m['flag_Xb'], m['flag_W'])
    m['flag_ratio_H'] = d(m['flag_scored_H'], m['flag_W'])
    return m


MARKS = dict(min_patches=100, min_patches_rolled=60, sight=0.50, cal10=(0.05, 0.16), cal1=0.03, U=0.03, shift=0.40, rot_ratio=0.6, rot_across=0.03, strip_stay=0.05, strip_follow=0.6)


def verdict(m, o_kept=True, marks=MARKS, waive_calibration=False):
    """The rules of the registration, in order. Returns (verdict, list of reasons)."""
    arms = ['W', 'Wt', 'R', 'Rt', 'Xb']; small = [a for a in arms if m['n_' + a] < marks['min_patches']]
    small += [a for a in ('X', 'Xp') if m['n_' + a] < min(marks['min_patches'], marks['min_patches_rolled'])]       # the rolled coverage keeps fewer whole patches
    small += [a for a in (['H', 'O'] if o_kept else ['H']) if m['n_scored_' + a] < marks['min_patches']]
    if small: return 'VOID', ['too few patches (under %d; under %d for X and X\') in: %s' % (marks['min_patches'], marks['min_patches_rolled'], ', '.join(small))]
    if not m['flag_W'] >= marks['sight']: return 'NOT DECIDABLE', ['gate 1, sight: %.3f of W patches flagged, under %.2f' % (m['flag_W'], marks['sight'])]
    if not waive_calibration and not (marks['cal10'][0] <= m['Wt_at_10'] <= marks['cal10'][1] and m['flag_Wt'] <= marks['cal1']):
        return 'NOT DECIDABLE', ['gate 2, calibration: transposed W %.3f at 10 %% and %.3f at 1 %%' % (m['Wt_at_10'], m['flag_Wt'])]
    bad = []                                                    # rotation and strips do not lean on attribution: read them first
    if not m['rot_ratio'] >= marks['rot_ratio']: bad.append('rotation: R flagged %.3f of W, under %.2f' % (m['rot_ratio'], marks['rot_ratio']))
    if not m['rot_across_excess'] <= marks['rot_across']: bad.append('rotation: R across the rows exceeds transposed W by %.3f, over %.2f' % (m['rot_across_excess'], marks['rot_across']))
    if not m['strip_stay'] <= marks['strip_stay']: bad.append('strips: X minus X\' %.3f over %.2f' % (m['strip_stay'], marks['strip_stay']))
    if not m['strip_follow_ratio'] >= marks['strip_follow']: bad.append('strips: X with the slides undone flagged %.3f of W, under %.2f' % (m['strip_follow_ratio'], marks['strip_follow']))
    gate3 = []
    for a in (['H', 'O'] if o_kept else ['H']):
        s = m['removed_by_slid_' + a]
        if s == s and s > marks['shift']: gate3.append('gate 3, attribution: candidates slid along the column axis take out %.3f of the row amplitude of flagged %s patches (median), over %.2f: U cannot be read' % (s, a, marks['shift']))
    if not gate3:
        if not m['U_H'] <= marks['U']: bad.insert(0, 'U_H %.3f over %.2f' % (m['U_H'], marks['U']))
        if o_kept and not m['U_O'] <= marks['U']: bad.insert(1 if bad and bad[0].startswith('U_H') else 0, 'U_O %.3f over %.2f' % (m['U_O'], marks['U']))
    if bad: return 'MISS', bad + gate3
    if gate3: return 'NOT DECIDABLE', gate3
    return 'PASS', []


def depth_class(m):
    """Reported, no mark: does the reader still print THIS sheet's face when it is half a spacing off centre?"""
    r = m['own_unique_r2_H']
    return 'not defined' if r != r else 'centred: off the face it no longer prints this sheet (its own face accounts for under a tenth of the H output)' if r < 0.10 else 'depth-tolerant: half a spacing off, it still prints this sheet\'s face'


def bootstrap(res, names, keys, o_kept=True, n=BOOT, seed=BOOT_SEED):
    rng = np.random.default_rng(seed); names = list(names); D = []
    for _ in range(n):
        m = measures(res, [names[i] for i in rng.integers(0, len(names), len(names))], o_kept); D.append([m[k] for k in keys])
    D = np.array(D, float); lo, hi = np.nanquantile(D, [.025, .975], 0)
    return {k: [round(float(a), 4), round(float(b), 4)] for k, a, b in zip(keys, lo, hi)}


def clean(o):
    """JSON without NaN."""
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)): return None if o != o else round(float(o), 5)
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.bool_,)): return bool(o)
    return o
