#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Check (b): the noise floor of the mean-of-loops map against a synthetic developable surface on each winding's own grid
(its smoothed cross-section, extruded, with the same untraced nodes), as on PHerc. 0139 (scale run of 27 Dec 2026).
Writes OUT/floor.csv: per winding and noise, rms turn of the synthetic surface over rms turn of the real mesh.

    python floor.py CONFIG.json OUT [--loops 3] [--jobs 2] [--budget SECONDS]"""
import argparse, csv, json, os, sys, time, zlib
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
import common as C
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('config'); ap.add_argument('out'); ap.add_argument('--loops', type=float, nargs='+', default=[1.5, 3.0, 6.0]); ap.add_argument('--jobs', type=int, default=2); ap.add_argument('--budget', type=float, default=1e9); ap.add_argument('--tool')
a = ap.parse_args(); T, cs, lc = C.tool(a.tool); cfg = json.load(open(a.config)); base = os.path.dirname(os.path.abspath(a.config)); MM = cfg['voxel_um'] * 1e-3; t0 = time.time()
rms = lambda x: float(np.sqrt(np.nanmean(x ** 2)))


def developable(p, cv, cu):
    H, W = p.shape[:2]; i = int(np.argmax(np.isfinite(p[..., 0]).sum(1))); row = p[i]; f = np.isfinite(row[:, 0]); j = np.nonzero(f)[0]
    xy = np.stack([np.interp(np.arange(W), j, gaussian_filter1d(row[f, k], 5)) for k in (0, 1)], 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]; t = np.arange(W) * cu
    Q = np.full((H, W, 3), np.nan); Q[:, :, :2] = np.stack([np.interp(t, s, xy[:, k]) for k in (0, 1)], 1)[None]; Q[..., 2] = (np.arange(H) * cv)[:, None]; Q[t[None].repeat(H, 0) > s[-1]] = np.nan; Q[~np.isfinite(p[..., 0])] = np.nan; return Q


def one(w):
    f = os.path.join(a.out, 'floor_parts', w['id'] + '.json'); q, (cv, cu) = cs.read_tifxyz(os.path.join(base, w['mesh'])); p = np.stack(q, -1).astype(np.float64); rng = np.random.default_rng(zlib.crc32(w['id'].encode())); out = []
    n = {L: int(round(L / (cv * MM))) for L in a.loops}; D = lambda P: lc.full(cs.defects(P)); TM = lambda d, L: cs.mean_turn_map(*lc.ints(d), n[L], n[L]).astype(np.float64)
    d0 = D(p); real = {L: rms(TM(d0, L)) for L in a.loops}; Q = developable(p, cv, cu); lost = 1 - np.isfinite(Q[..., 0]).sum() / np.isfinite(p[..., 0]).sum()
    def noise(c):
        e = rng.normal(0, 1, Q.shape)
        if c: e = gaussian_filter(e, (c, c, 0)); e /= e.std()
        return e
    def put(name, sig, d):
        for L in a.loops: x = rms(TM(d, L)); out.append(dict(id=w['id'], noise=name, sigma_voxels=sig, loop_mm=L, floor_rms_deg=x, real_rms_deg=real[L], ratio=x / real[L], nodes_lost=lost))
    put('none, stored as float32', 0, D(Q.astype(np.float32).astype(np.float64)))
    for c in (0, 2): put('1 voxel, ' + ('white' if not c else f'shared over {c} nodes'), 1.0, D(Q + noise(c)))
    tgt = rms(d0)
    for c in (0, 1, 2):
        e = noise(c); lo, hi = 1e-3, 300.0
        for _ in range(12):
            s = np.sqrt(lo * hi)
            if rms(D(Q + s * e)) < tgt: lo = s
            else: hi = s
        put('tuned, ' + ('white' if not c else f'shared over {c} nodes'), s, D(Q + s * e))
    C.write(f, json.dumps(out)); return w['id']


if __name__ == '__main__':
    os.makedirs(os.path.join(a.out, 'floor_parts'), exist_ok=True); W = [w for w in cfg['windings'] if not w.get('aside_of')]; todo = [w for w in W if not os.path.isfile(os.path.join(a.out, 'floor_parts', w['id'] + '.json'))]
    from multiprocessing import get_context
    with get_context('fork').Pool(a.jobs, maxtasksperchild=1) as pool:
        for r in pool.imap(one, todo):
            print(r, f'{time.time() - t0:.0f} s', flush=True)
            if time.time() - t0 > a.budget: pool.terminate(); print('budget reached; run the same command again to go on'); sys.exit(3)
    rows = [r for w in W for r in json.load(open(os.path.join(a.out, 'floor_parts', w['id'] + '.json')))]
    with open(os.path.join(a.out, 'floor.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows([{k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()} for r in rows])
    for k in dict.fromkeys(r['noise'] for r in rows): print(k, {L: round(float(np.median([r['ratio'] for r in rows if r['noise'] == k and r['loop_mm'] == L])), 3) for L in a.loops}, 'sigma', round(float(np.median([r['sigma_voxels'] for r in rows if r['noise'] == k])), 2))
