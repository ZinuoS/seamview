#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Controls of the curl lens: does the map repeat where the same papyrus was traced again? Geometry only; no image is read.

    python analysis/lens_controls.py CONFIG.json OUT.json [--second-set SET.json] [--loops 1.5 3 6]

CONFIG is a seamview config (ordered windings, `aside_of` for a second trace of a sheet, `untraced_before`).
(a) next sheet out: every laid winding against the next one, nodes within 0.3 mm
(b) two traces of one sheet: every `aside_of` pair, nodes within 15 voxels and within 0.04 mm along the normal
(c) with --second-set: another tracer's meshes (a `lens` set file) against the windings, matched as in (b)
For each: Pearson r of the signed maps at matched nodes, for one square loop ("square"), for the mean over all loops
round a place ("mean", what `lens` draws), and for a stretch map ("stretch"); and the same r with one map shifted by
40 or 60 nodes ("shifted", the control). Pairs are averaged by number of matched nodes. Pairs share windings, so they
are not independent and no p value is given."""
import argparse, json, os, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import rankdata
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import curlset as cs

NRM = {}; KEEP = []


def full(K): z = np.full((K.shape[0] + 2, K.shape[1] + 2), np.nan); z[1:-1, 1:-1] = K; return z
def ints(D): ok = np.isfinite(D); return np.rint(np.where(ok, D, 0) * cs.Q).astype(np.int64), ok


def maps(d, L, MM):
    a, (cv, cu) = cs.read_tifxyz(d); P = np.stack(a, -1).astype(float); n = int(round(L / (cv * MM))); K, ok = ints(full(cs.defects(P)))
    s1, s2, A = cs.triangle_metrics(P, cv, cu); g = np.isfinite(A) & (A > 0)
    l = np.where(g, np.log(np.where(g, s1, 1)) ** 2 + np.log(np.where(g & (s2 > 1e-9), s2, 1)) ** 2, np.nan) ** .5; l = np.minimum(l.mean(0), 2); c = np.full(P.shape[:2], np.nan); c[:-1, :-1] = l
    f = np.isfinite(c); q = np.rint(np.where(f, c, 0) * 2 ** 30).astype(np.int64); s, g = cs.boxsum_int(q, f, n, n); st = np.where(g, s / 2 ** 30 / n / n, np.nan)
    N = np.full_like(P, np.nan); N[1:-1, 1:-1] = np.cross(P[1:-1, 2:] - P[1:-1, :-2], P[2:, 1:-1] - P[:-2, 1:-1])
    with np.errstate(invalid='ignore'): N /= np.linalg.norm(N, axis=-1, keepdims=True)
    NRM[id(P)] = N; KEEP.append(P)
    return P, dict(square=cs.turn_map(K, ok, n, n).astype(float), mean=cs.mean_turn_map(K, ok, n, n).astype(float), stretch=st)


def tree(P): f = np.isfinite(P[..., 0]); return np.argwhere(f), cKDTree(P[f])


def compare(a, ta, b, maxd, off=None):
    """maxd: node to node; off: distance along the normal of a; both in voxels. Returns {map: (r, shifted r, rank r of sizes, nodes)}."""
    (Pa, A), (Pb, B) = a, b; ia, t = ta; o = {}
    for k in A:
        ib = np.argwhere(np.isfinite(B[k]))
        if len(ib) < 500: return None
        p = Pb[tuple(ib.T)]; d, q = t.query(p, distance_upper_bound=maxd); g = np.isfinite(d)
        if off:
            q0 = np.where(g, q, 0); e = np.abs(((p - Pa[tuple(ia[q0].T)]) * NRM[id(Pa)][tuple(ia[q0].T)]).sum(-1)); g &= e <= off
        if g.sum() < 500: return None
        x = B[k][tuple(ib[g].T)]; ja = ia[q[g]]
        def c(dy, dx, rank=False):
            y, z = ja[:, 0] + dy, ja[:, 1] + dx; f = (y >= 0) & (y < Pa.shape[0]) & (z >= 0) & (z < Pa.shape[1]); v = np.full(len(x), np.nan); v[f] = A[k][y[f], z[f]]; f = np.isfinite(v)
            if f.sum() < 500: return np.nan, 0
            u, w = (rankdata(np.abs(x[f])), rankdata(np.abs(v[f]))) if rank else (x[f], v[f]); return np.corrcoef(u, w)[0, 1], int(f.sum())
        ct = [c(dy, dx)[0] for dy in (-60, 60, -40, 40) for dx in (-60, 0, 60)]; r, n = c(0, 0)
        o[k] = (r, float(np.nanmean(ct)) if np.isfinite(ct).any() else np.nan, c(0, 0, True)[0], n)
    return o


def summary(rows):
    o = {}
    for k in ('square', 'mean', 'stretch'):
        v = np.array([r[k] for r in rows]).reshape(-1, 4); f = np.isfinite(v[:, 0]); w = v[f, 3]
        if not f.any(): o[k] = dict(pairs=0); continue
        o[k] = dict(pairs=int(f.sum()), mean_r=round(float(np.average(v[f, 0], weights=w)), 3), median_r=round(float(np.median(v[f, 0])), 3), lowest=round(float(v[f, 0].min()), 3), shifted=round(float(np.nanmean(v[f, 1])), 3),
                    rank_r_of_size=round(float(np.average(v[f, 2], weights=w)), 3), nodes=int(w.sum()))
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('config'); ap.add_argument('out'); ap.add_argument('--second-set'); ap.add_argument('--loops', type=float, nargs='+', default=[1.5, 3.0, 6.0])
    a = ap.parse_args(); cfg = json.load(open(a.config)); base = os.path.dirname(os.path.abspath(a.config)); MM = cfg['voxel_um'] * 1e-3
    path = {w['id']: (w['mesh'] if os.path.isabs(w['mesh']) else os.path.join(base, w['mesh'])) for w in cfg['windings']}; twins = [(w['aside_of'], w['id']) for w in cfg['windings'] if w.get('aside_of')]
    aside = {b for _, b in twins}; laid = [w['id'] for w in cfg['windings'] if w['id'] not in aside]; gap = set(cfg.get('untraced_before', [])); out = {}
    second = []
    if a.second_set:
        _, um2, second = cs.mesh_list(a.second_set, None)
        if abs(um2 - cfg['voxel_um']) > 1e-9: sys.exit('the second set must be traced on the same volume (voxel_um differs)')
    for L in a.loops:
        M = {k: maps(path[k], L, MM) for k in path}; TR = {k: tree(M[k][0]) for k in path}
        nb = [compare(M[x], TR[x], M[y], .3 / MM) for x, y in zip(laid[:-1], laid[1:]) if y not in gap]; o = out['%g mm' % L] = {'next sheet': summary([x for x in nb if x])}
        for x, y in twins:
            r = compare(M[x], TR[x], M[y], 15, .04 / MM)
            if r: o['%s against %s' % (x, y)] = {k: dict(r=round(float(v[0]), 3), shifted=round(float(v[1]), 3), rank_r_of_size=round(float(v[2]), 3), nodes=v[3]) for k, v in r.items()}
        rows = []; who = []
        for i, d in second:
            try: m = maps(d, L, MM)
            except cs.MeshError: continue
            c = m[0][np.isfinite(m[0][..., 0])][::50]
            for k in laid:
                dd, _ = TR[k][1].query(c, distance_upper_bound=15)
                if np.isfinite(dd).mean() > .1:
                    y = compare(M[k], TR[k], m, 15, .04 / MM)
                    if y and all(np.isfinite(y[q][0]) for q in y): rows.append(y); who.append((i, k))
        if second: o['second set against the windings'] = dict(pieces=len(set(x for x, _ in who)), windings=len(set(y for _, y in who)), **(summary(rows) if rows else {}))
        print('%g mm' % L, json.dumps(o), flush=True); NRM.clear(); KEEP.clear()
    json.dump(out, open(a.out, 'w'), indent=1)


if __name__ == '__main__': main()
