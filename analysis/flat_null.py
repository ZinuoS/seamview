#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""flat_null: what `flat` reports on a flat sheet that has nothing wrong with its grid, only roughness.

    python analysis/flat_null.py make OUT.csv [SECONDS]            the sheets (resumes; stops after SECONDS, default 150)
    python analysis/flat_null.py score OUT.csv FLAT.csv [...]      each surface of FLAT.csv against the sheets: prints JSON

A sheet: 240 x 320 nodes, step 20 voxels, X = (20 j, 20 i, 1000 + s g). g is independent standard normal at every node
("white"), or the same smoothed by a Gaussian of 2 nodes ("smooth"). s is set so that the strain rms of the sheet at
node spacing equals a level: 1, 1.5, 2, 3, 4, 6, 8, 12 per cent. Seeds 0 to 19, for sub-grid steps 4 and 5. Each sheet
goes through flat.relaxed, as a scroll surface does, and its held-out share is 1 - (written / given)^2 at the sub-grid
step, pooled over all offsets (flat.pooled). The threshold of a surface is the largest white share among the 20 sheets
at the level nearest, in the logarithm, to its own strain at node spacing, at its sub-grid step."""
import csv, json, math, os, sys, time
import numpy as np
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import flat
LEVELS = (0.01, 0.015, 0.02, 0.03, 0.04, 0.06, 0.08, 0.12); SEEDS = range(20); STEPS = (4, 5); H, W, STEP, TEAR = 240, 320, 20.0, 0.25


def sheet(kind, level, seed):
    g = np.random.default_rng(seed).standard_normal((H, W)); g = gaussian_filter(g, 2) if kind == 'smooth' else g; g /= g.std(); i, j = np.mgrid[0:H, 0:W]; s = STEP * math.sqrt(level)
    for _ in range(3): P = np.stack([STEP * j, STEP * i, 1000 + s * g], -1); s *= math.sqrt(level / flat.pooled(P, STEP, STEP, 1, TEAR))
    return np.stack([STEP * j, STEP * i, 1000 + s * g], -1)


def make(out, budget):
    t0 = time.time(); done = {tuple(r[:4]) for r in csv.reader(open(out))} if os.path.exists(out) else set(); left = 0
    with open(out, 'a', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        if not done: w.writerow(['kind', 'sub_step', 'level', 'seed', 'strain_given_node', 'strain_given_sub', 'strain_written_sub', 'held_out_share', 'in_sample_share'])
        for kind in ('white', 'smooth'):
            for m in STEPS:
                for L in LEVELS:
                    for seed in SEEDS:
                        k = (kind, str(m), str(L), str(seed))
                        if k in done: continue
                        if time.time() - t0 > budget: left += 1; continue
                        P = sheet(kind, L, seed); r = flat.relaxed(P, STEP, STEP, m, TEAR); a, b = flat.pooled(P, STEP, STEP, m, TEAR), flat.pooled(r['Xn'], STEP, STEP, m, TEAR)
                        w.writerow(list(k) + ['%.6f' % flat.pooled(P, STEP, STEP, 1, TEAR), '%.6f' % a, '%.6f' % b, '%.4f' % (1 - (b / a) ** 2), '%.4f' % (1 - r['e1'] / r['e0'])]); fh.flush()
    print('left', left)


def score(null, files):
    N = list(csv.DictReader(open(null))); out = {}
    for f in files:
        R = [r for r in csv.DictReader(open(f)) if r['status'] == 'ok']; rows = []
        for r in R:
            L = min(LEVELS, key=lambda x: abs(math.log(x / float(r['strain_given_node'])))); pick = lambda kind: [float(n['held_out_share']) for n in N if n['kind'] == kind and n['sub_step'] == r['sub_step'] and float(n['level']) == L]
            wh, sm = pick('white'), pick('smooth'); assert len(wh) == len(sm) == len(SEEDS), (r['id'], len(wh)); h = float(r['held_out_share']); rows.append(dict(id=r['id'], level=L, held_out_share=h, white_max=max(wh), white_median=float(np.median(wh)), smooth_median=float(np.median(sm)), smooth_max=max(sm), above_white=h > max(wh), above_smooth=h > max(sm)))
        md = lambda k: round(float(np.median([x[k] for x in rows])), 4); n = sum(x['above_white'] for x in rows)
        out[f] = dict(surfaces=len(rows), above_white_threshold=n, share_above=round(n / len(rows), 4), verdict='PASS' if n >= 0.9 * len(rows) else 'FAIL', held_out_share_median=md('held_out_share'), white_null_median=md('white_median'), white_threshold_median=md('white_max'), smooth_null_median=md('smooth_median'), above_largest_smooth=sum(x['above_smooth'] for x in rows), rows=rows)
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'make': make(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 150)
    else: print(json.dumps(score(sys.argv[2], sys.argv[3:]), indent=1))
