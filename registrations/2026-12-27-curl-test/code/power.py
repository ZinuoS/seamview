#!/usr/bin/env python3
"""Power of the primary test on the held-out windings, by simulation. Uses the held-out GEOMETRY tables (curl, position; no ink)
and a noise model whose neighbour correlation is measured on the DEVELOPMENT windings' ink measure. No held-out ink is read.
    python code/power.py [sims_per_effect] [n_perm]"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import curlink as cl, run_curl_ink as R
from scipy.ndimage import gaussian_filter
sims = int(sys.argv[1]) if len(sys.argv) > 1 else 60; n_perm = int(sys.argv[2]) if len(sys.argv) > 2 else 400
G = R.geom(); PR = R.PR
# neighbour correlation of the ink measure on development windings (within-winding ranks, patches side by side)
xs, ys = [], []
for w in R.DEV:
    t = R.table(G, w); f = np.isfinite(t['q']); q = np.full(len(t['q']), np.nan); q[f] = cl._rank01(t['q'][f])
    idx = {(a, b): i for i, (a, b) in enumerate(zip(t['a'], t['b']))}
    for (a, b), i in idx.items():
        for nb in ((a, b + 1), (a + 1, b)):
            j = idx.get(nb)
            if j is not None and np.isfinite(q[i]) and np.isfinite(q[j]): xs.append(q[i]); ys.append(q[j])
phi = float(np.corrcoef(xs, ys)[0, 1]); sigma = float(np.sqrt(-1 / (4 * np.log(max(phi, 0.05)))))
print('development: correlation of the ink measure between neighbouring patches %.3f (%d pairs); noise smoothing %.2f patches' % (phi, len(xs), sigma), flush=True)
# held-out geometry only
def geo_table(w):
    rows = G['windings'][w]['p10']; use = np.array([r['use'] for r in rows]); f = lambda k: np.array([np.nan if r[k] is None else r[k] for r in rows], float)
    return dict(name=w, c=np.where(use, f('curl_deg'), np.nan), stretch=f('stretch'), z=f('z_mm'), u=f('u_frac'), u_frac=f('u_frac'), u_mm=f('u_mm'), a=np.array([r['a'] for r in rows]), b=np.array([r['b'] for r in rows]), use=use)
tabs = [geo_table(w) for w in R.HELD]; pos = [R.LAID.index(w) for w in R.HELD]; cache = {}
rng = np.random.default_rng(2027); out = {}
for rho in (0.0, 0.05, 0.08, 0.10, 0.12, 0.15, 0.20):
    res = []
    for s in range(sims):
        tt = []
        for t in tabs:
            na, nb = t['a'].max() + 1, t['b'].max() + 1; e = gaussian_filter(rng.normal(size=(na + 8, nb + 8)), sigma)[4:-4, 4:-4]; e = (e / e.std())[t['a'], t['b']]
            f = t['use']; c = np.zeros(len(f)); c[f] = cl._rank01(t['c'][f]); c[f] = c[f] / c[f].std()
            q = np.where(f, -rho * c + np.sqrt(1 - rho * rho) * e, np.nan); tt.append(dict(t, q=q))
        r = cl.winding_test(tt, pos, 'q', n_perm=n_perm, min_apart=PR['min_apart'], tol_mm=PR['match_tol_mm'], seed=int(rng.integers(1 << 30)), boot=0, cache=cache)
        eff = r['T'] - r['null_mean']; res.append((r['T'], eff, r['p_one_sided'], r['null_sd']))
    a = np.array(res); passed = (a[:, 2] <= PR['pass_p']) & (a[:, 1] <= PR['pass_effect']); weak = a[:, 2] <= PR['weak_p']
    out[rho] = dict(planted_partial_correlation=-rho, sims=sims, mean_T=float(a[:, 0].mean()), sd_T=float(a[:, 0].std()), mean_null_sd=float(a[:, 3].mean()), power_pass=float(passed.mean()), share_weak_or_pass=float(weak.mean()))
    print(rho, out[rho], flush=True)
json.dump(dict(note='simulation on held-out geometry; noise from development ink; no held-out ink read', neighbour_correlation_dev=phi, n_perm=n_perm, results={str(k): v for k, v in out.items()}), open(os.path.join(R.RES, 'POWER.json'), 'w'), indent=1)
