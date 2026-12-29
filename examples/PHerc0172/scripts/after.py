#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""NOT PLANNED. Written after the checks were computed, to look for ways in which check (a) could mislead. No verdict depends on it.
3 mm mean-of-loops maps, the same matching as check (a). For each pair: r over all matched nodes (must equal pairs.csv);
r without nodes where the two traces lie within 0.04 mm of each other (there they may be one sheet traced twice);
r of ranks (signed), so that a few large values cannot carry it; the largest |r| of the 12 single shifts.

    python after.py CONFIG.json OUT"""
import csv, json, os, sys
import numpy as np
from scipy.stats import rankdata
import common as C
T, cs, lc = C.tool(); cfg = json.load(open(sys.argv[1])); base = os.path.dirname(os.path.abspath(sys.argv[1])); MM = cfg['voxel_um'] * 1e-3; W = [w for w in cfg['windings'] if not w.get('aside_of')]; bad = set(json.load(open(os.path.join(sys.argv[2], 'checks.json')))['a']['left_out']); r_ = lambda a, b: float(np.corrcoef(a, b)[0, 1]) if len(a) >= 500 else np.nan; rows = []; prev = None
for w in W:
    P, m = lc.maps(os.path.join(base, w['mesh']), 3.0, MM); M = m['mean']; cur = (w['id'], P, M, lc.tree(P), lc.NRM[id(P)]); lc.NRM.clear(); lc.KEEP.clear()
    if prev:
        a, Pa, A, (ia, t), N = prev; ib = np.argwhere(np.isfinite(M)); p = P[tuple(ib.T)]; d, q = t.query(p, distance_upper_bound=.3 / MM); g = np.isfinite(d); x = M[tuple(ib[g].T)]; ja = ia[q[g]]; e = np.abs(((p[g] - Pa[tuple(ja.T)]) * N[tuple(ja.T)]).sum(-1)) * MM; v = A[tuple(ja.T)]; f = np.isfinite(v); far = f & (e > .04); sh = []
        for dy in (-60, -40, 40, 60):
            for dx in (-60, 0, 60):
                y, z = ja[:, 0] + dy, ja[:, 1] + dx; o = (y >= 0) & (y < A.shape[0]) & (z >= 0) & (z < A.shape[1]); u = np.full(len(x), np.nan); u[o] = A[y[o], z[o]]; h = np.isfinite(u); sh.append(r_(x[h], u[h]))
        rows.append(dict(a=a, b=w['id'], counted=int(f"{a}|{w['id']}" not in bad), nodes=int(f.sum()), r=r_(x[f], v[f]), nodes_apart=int(far.sum()), r_apart=r_(x[far], v[far]), r_of_ranks=r_(rankdata(x[f]), rankdata(v[f])), largest_abs_single_shift=float(np.nanmax(np.abs(sh)))))
    prev = cur
with open(os.path.join(sys.argv[2], 'after_not_planned.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows([{k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for r in rows])
U = [r for r in rows if r['counted']]; av = lambda k, n='nodes', R=U: round(float(np.average([r[k] for r in R], weights=[r[n] for r in R])), 4)
o = dict(note='not planned; computed after the verdicts', pairs=len(U), r_all=av('r'), r_apart_more_than_0p04mm=av('r_apart', 'nodes_apart'), share_of_nodes_closer=round(1 - sum(r['nodes_apart'] for r in U) / sum(r['nodes'] for r in U), 4), lowest_apart=round(min(r['r_apart'] for r in U), 4), r_of_ranks=av('r_of_ranks'), lowest_of_ranks=round(min(r['r_of_ranks'] for r in U), 4), r_with_every_consecutive_pair=av('r', R=rows), largest_single_shift=round(max(r['largest_abs_single_shift'] for r in U), 4), pairs_where_r_beats_every_single_shift=sum(r['r'] > r['largest_abs_single_shift'] for r in U)); C.write(os.path.join(sys.argv[2], 'after_not_planned.json'), o); print(json.dumps(o, indent=1))
