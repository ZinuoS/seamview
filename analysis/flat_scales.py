#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""flat_scales: the strain of a given grid and of the grid `flat` wrote, at eight spacings, and the strain of every triangle.

    python analysis/flat_scales.py SET FLAT_OUT OUT_PREFIX [SECONDS]

SET is the set file that `flat` was given, FLAT_OUT the folder it wrote (with relaxed/ID.tifxyz). Writes
OUT_PREFIX_scales.csv (id, nodes between the nodes used, mm, strain rms of the given and of the written grid, pooled
over every offset as flat.pooled does) and OUT_PREFIX_hist.csv (the number of triangles in each bin of strain, at the
spacing `flat` fits, given and written, summed over the set and over every offset; triangles above the tear limit are
left out, as in every other figure). Resumes; stops after SECONDS (default 150)."""
import csv, json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import curlset, flat
TEAR = 0.25; BINS = np.r_[0, np.logspace(-4, math.log10(TEAR), 97)]


def pooled(P, cv, cu, k, hist=None):
    s = a = 0.0
    for oa in range(k):
        for ob in range(k):
            _, X, q0, T, A, _ = flat.setup(P[oa:, ob:], cv, cu, k, TEAR)
            if len(T):
                d = flat.dens(flat.geom(q0, X, T)[2]); s += float((A * d).sum()); a += float(A.sum())
                if hist is not None: hist += np.histogram(np.sqrt(d), BINS)[0]
    return math.sqrt(s / a) if a else float('nan')


def main(setf, fout, prefix, budget=150):
    name, um, todo = curlset.mesh_list(setf, None); t0 = time.time(); sc, hs = prefix + '_scales.csv', prefix + '_hist.json'; done = {r[0] for r in csv.reader(open(sc))} if os.path.exists(sc) else set()
    H = json.load(open(hs)) if os.path.exists(hs) else dict(given=[0] * (len(BINS) - 1), written=[0] * (len(BINS) - 1)); left = 0
    for i, d in todo:
        if i in done: continue
        if time.time() - t0 > budget: left += 1; continue
        P = np.stack(curlset.read_tifxyz(d)[0], -1).astype(float); R3, (cv, cu) = curlset.read_tifxyz(os.path.join(fout, 'relaxed', i + '.tifxyz')); R = np.stack(R3, -1).astype(float); m = max(1, round(0.75 / (cu * um * 1e-3)))
        ks = (1, 2, 3, 4, 5, 6, 8, 12) if m == 4 else (1, 2, 3, 4, 5, 7, 10, 15) if m == 5 else tuple(sorted({1, 2, 3, m, 2 * m, 3 * m})); hg = np.zeros(len(BINS) - 1, np.int64); hw = hg.copy(); rows = []
        for k in ks: rows.append([i, k, '%.4f' % (k * cu * um * 1e-3), '%.6f' % pooled(P, cv, cu, k, hg if k == m else None), '%.6f' % pooled(R, cv, cu, k, hw if k == m else None)])
        H['given'] = [int(x + y) for x, y in zip(H['given'], hg)]; H['written'] = [int(x + y) for x, y in zip(H['written'], hw)]; json.dump(H, open(hs + '.part', 'w')); os.replace(hs + '.part', hs)
        with open(sc, 'a', newline='') as fh:
            w = csv.writer(fh, lineterminator='\n')
            if not done and not os.path.getsize(sc): w.writerow(['id', 'step_nodes', 'mm', 'strain_given', 'strain_written'])
            w.writerows(rows)
        done.add(i)
    if not left: csv.writer(open(prefix + '_hist.csv', 'w', newline=''), lineterminator='\n').writerows([['strain_from', 'strain_to', 'triangles_given', 'triangles_written']] + [['%.6g' % BINS[b], '%.6g' % BINS[b + 1], H['given'][b], H['written'][b]] for b in range(len(BINS) - 1)])
    print('left', left)


if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 150)
