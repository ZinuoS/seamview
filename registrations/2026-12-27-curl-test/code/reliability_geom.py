#!/usr/bin/env python3
"""GEOMETRY ONLY. Reliability of two ways of summarising curl in a 10 mm square (3.0 mm loops). No ink value is read.
  A (registered on 27 Dec, first version): mean over the square of |turn of the one square loop centred on each node|
  B: mean over the square of |mean turn of all loops of that size that go round each node|   (the scale run's robust map)
Marks fixed before this was run: amend to B if it beats A by 0.10 or more on at least two of the three rows and is not worse on any.
    python code/reliability_geom.py SEGMENTS"""
import sys, os, json, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import curlink as cl
from scipy.ndimage import uniform_filter
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
seg = sys.argv[1]; G = json.load(open(os.path.join(os.path.dirname(HERE), 'inputs', 'geom.json'))); S = json.load(open(os.path.join(HERE, 'split.json'))); laid = S['laid']; rng = np.random.default_rng(41)
def mesh(w): return cl.load_mesh(glob.glob(os.path.join(seg, '*-%s_*' % w, 'mesh', '*.tifxyz'))[0])
def meanloops(hs, L):
    f = np.isfinite(hs); s = uniform_filter(np.where(f, hs, 0.0), L, mode='constant'); c = uniform_filter(f.astype(float), L, mode='constant')
    return np.where(c >= 0.5, s / np.maximum(c, 1e-9), np.nan)
def fields(P, cell):
    L = int(round(3.0 / cell)); hs = np.degrees(cl.boxsum(cl.angle_defect(P), L)); return np.abs(hs), np.abs(meanloops(hs, L))
def patchvals(F, rows):
    out = []
    for r in rows:
        if not r['use']: out.append(np.nan); continue
        x = F[r['r0']:r['r0'] + r['n'], r['c0']:r['c0'] + r['n']]; f = np.isfinite(x); out.append(x[f].mean() if f.mean() >= .8 else np.nan)
    return np.array(out)
def rho(a, b):
    f = np.isfinite(a) & np.isfinite(b); return spearmanr(a[f], b[f])[0] if f.sum() >= 8 else np.nan
P = {}; FA = {}; FB = {}; noise = {'A': [], 'B': []}; ab = []
for w in laid + list(S['aside']):
    P[w], cell = mesh(w); FA[w], FB[w] = fields(P[w], cell)
    if w in laid:
        rows = G['windings'][w]['p10']; a, b = patchvals(FA[w], rows), patchvals(FB[w], rows); ab.append(rho(a, b))
        Pn = P[w] + rng.normal(0, 2 * cl.MM_PER_VOXEL, P[w].shape); an, bn = fields(Pn, cell); noise['A'].append(rho(a, patchvals(an, rows))); noise['B'].append(rho(b, patchvals(bn, rows)))
def cross(wa, wb, rows, maxd):
    """patch values of wa against the same field of wb read at the wb nodes nearest to wa's nodes (within maxd mm)"""
    fb = np.isfinite(P[wb][..., 2]); ib = np.argwhere(fb); tree = cKDTree(P[wb][fb]); res = {}
    for name, Fa, Fb in (('A', FA, FB), ('B', FB, FB)):
        pass
    va, vb = {'A': [], 'B': []}, {'A': [], 'B': []}
    for r in rows:
        sl = (slice(r['r0'], r['r0'] + r['n']), slice(r['c0'], r['c0'] + r['n'])); pts = P[wa][sl].reshape(-1, 3); f = np.isfinite(pts[:, 2])
        if not r['use'] or f.sum() == 0: continue
        d, j = tree.query(pts[f], distance_upper_bound=maxd); hit = np.isfinite(d)
        if hit.mean() < 0.5: continue
        q = ib[j[hit]]
        for name, Fd in (('A', FA), ('B', FB)):
            x = Fd[wa][sl]; y = Fd[wb][q[:, 0], q[:, 1]]
            if np.isfinite(x).mean() >= .8 and np.isfinite(y).mean() >= .8: va[name].append(np.nanmean(x)); vb[name].append(np.nanmean(y))
            else: va[name].append(np.nan); vb[name].append(np.nan)
    return {k: (rho(np.array(va[k]), np.array(vb[k])), int(np.isfinite(va[k]).sum())) for k in va}
nxt = {'A': [], 'B': []}; npatch = []
for a, b in zip(laid[:-1], laid[1:]):
    if b == 'w045': continue                                              # a turn is reported untraced between w047 and w045
    r = cross(a, b, G['windings'][a]['p10'], 0.3)
    if r['A'][1] >= 8:
        nxt['A'].append(r['A'][0]); nxt['B'].append(r['B'][0]); npatch.append(r['A'][1])
pair = cross('w041', 'w042', G['windings']['w041']['p5'], 0.1)
m = lambda x: (float(np.nanmedian(x)), float(np.nanmin(x)), int(np.isfinite(x).sum()))
out = dict(note='geometry only; Spearman correlation of square values; 10 mm squares, 3.0 mm loops', A_against_B_same_winding=m(ab),
           noise_2_voxels=dict(A=m(noise['A']), B=m(noise['B'])), next_sheet_out=dict(A=m(nxt['A']), B=m(nxt['B']), squares_per_pair_median=float(np.median(npatch)) if npatch else None),
           w041_w042_5mm=dict(A=pair['A'], B=pair['B']))
json.dump(out, open(os.path.join(os.path.dirname(HERE), 'results', 'RELIABILITY_GEOM.json'), 'w'), indent=1); print(json.dumps(out, indent=1))
