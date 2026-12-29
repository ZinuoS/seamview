#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Check (a): does the curl map of one winding repeat on the next? The maps and the comparison are the tool's own
functions (analysis/lens_controls.py: maps, tree, compare), called one pair at a time so that memory stays small and a
stopped run goes on. Writes OUT/pairs.csv.

    python pairs.py CONFIG.json OUT [--loops 3 1.5 6] [--jobs 2] [--budget SECONDS]"""
import argparse, csv, json, os, sys, time
import numpy as np
import common as C
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('config'); ap.add_argument('out'); ap.add_argument('--loops', type=float, nargs='+', default=[3.0, 1.5, 6.0]); ap.add_argument('--jobs', type=int, default=2); ap.add_argument('--budget', type=float, default=1e9); ap.add_argument('--tool')
a = ap.parse_args(); T, cs, lc = C.tool(a.tool); cfg = json.load(open(a.config)); base = os.path.dirname(os.path.abspath(a.config)); MM = cfg['voxel_um'] * 1e-3; t0 = time.time()
path = {w['id']: os.path.join(base, w['mesh']) for w in cfg['windings']}; laid = [w['id'] for w in cfg['windings'] if not w.get('aside_of')]; gap = set(cfg.get('untraced_before', []))


def spacing(Pa, ta, Pb):
    """Signed distance along the normals of a, mm, of the nodes of b that lie within 0.3 mm of a node of a."""
    ia, t = ta; N = lc.NRM[id(Pa)]; p = Pb[np.isfinite(Pb[..., 0])]; d, q = t.query(p, distance_upper_bound=.3 / MM); g = np.isfinite(d)
    if g.sum() < 500: return int(g.sum()), np.nan, np.nan
    i = tuple(ia[q[g]].T); e = ((p[g] - Pa[i]) * N[i]).sum(-1) * MM; e = e[np.isfinite(e)]; m = float(np.median(e)); return int(g.sum()), abs(m), float((np.sign(e) == np.sign(m)).mean())


def chunk(job):
    L, pairs, f = job; M = {}; TR = {}; out = []
    for x, y in pairs:
        for k in (x, y):
            if k not in M: M[k] = lc.maps(path[k], L, MM); TR[k] = lc.tree(M[k][0])
        for k in [k for k in M if k not in (x, y)]: lc.NRM.pop(id(M[k][0]), None); lc.KEEP[:] = [q for q in lc.KEEP if q is not M[k][0]]; del M[k], TR[k]
        n, gapmm, side = spacing(M[x][0], TR[x], M[y][0]); c = lc.compare(M[x], TR[x], M[y], .3 / MM); r = dict(loop_mm=L, a=x, b=y, counted=int(y not in gap), nodes_within_0p3mm=n, median_spacing_mm=gapmm, same_side=side)
        for k in ('mean', 'square', 'stretch'):
            v = c[k] if c else (np.nan, np.nan, np.nan, 0); r.update({k + '_r': v[0], k + '_shifted': v[1], k + '_rank_r_size': v[2], k + '_nodes': v[3]})
        out.append(r)
    C.write(f, json.dumps(out, default=float)); return f, out[0]['a'], out[-1]['b']


if __name__ == '__main__':
    os.makedirs(os.path.join(a.out, 'pairs_parts'), exist_ok=True); jobs = []; P = list(zip(laid[:-1], laid[1:]))
    for L in a.loops:
        for i in range(0, len(P), 6): jobs.append((L, P[i:i + 6], os.path.join(a.out, 'pairs_parts', f'{L:g}mm_{i:03d}.json')))
    todo = [j for j in jobs if not os.path.isfile(j[2])]
    from multiprocessing import get_context
    with get_context('fork').Pool(a.jobs, maxtasksperchild=1) as pool:
        for r in pool.imap(chunk, todo):
            print(*r, f'{time.time() - t0:.0f} s', flush=True)
            if time.time() - t0 > a.budget: pool.terminate(); print('budget reached; run the same command again to go on'); sys.exit(3)
    rows = [r for j in jobs for r in json.load(open(j[2]))]
    with open(os.path.join(a.out, 'pairs.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows([{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()} for r in rows])
    print('pairs.csv:', len(rows), 'rows')
