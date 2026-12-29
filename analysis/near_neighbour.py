#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""The seam measure against the NEAREST wrong neighbours. Exploratory: added after the registered result was known.

    python analysis/near_neighbour.py PAGE.html JOINS.json OUT.json

The registered wrong-neighbour figure is the mean over all pairs, most of them many windings apart. The mistake a person
could really make is to skip one winding, or to stay one behind. So: the outer side of every counted seam against the
inner side of the seam `step` places further in (+) or out (-), at the height the chained offsets give. Pairs that reach
across an untraced turn are left out. Reads the row profiles (0.2 mm bins) and the offsets already in this repository; no image."""
import json, re, sys
import numpy as np
BIN = 0.2


def r_of(A, B):
    (o, p), (t, q) = A, B; lo, hi = max(o, t), min(o + len(p), t + len(q))
    if hi <= lo: return np.nan, 0
    x, y = p[lo - o:hi - o], q[lo - t:hi - t]; f = np.isfinite(x) & np.isfinite(y); n = int(f.sum())
    return (float(np.corrcoef(x[f], y[f])[0, 1]), n) if n > 10 else (np.nan, n)


def main():
    if len(sys.argv) != 4: sys.exit(__doc__)
    m = re.search(r'<script id="data" type="application/json">(.*?)</script>', open(sys.argv[1], encoding='utf-8').read(), re.S); D = json.loads(m.group(1).replace('<\\/', '</')); J = json.load(open(sys.argv[2]))
    S = D['joins']; arr = lambda q: np.array([np.nan if v is None else v for v in q], float); h = [0.0]
    for s in S: h.append(h[-1] + J[s['k']]['dv'] * D['cell'] / BIN)                       # height of the outer winding of each seam, in bins
    A = [(s['oa'] + int(round(h[i])), arr(s['pa'])) for i, s in enumerate(S)]; B = [(s['ob'] + int(round(h[i])), arr(s['pb'])) for i, s in enumerate(S)]
    true = [r_of(A[i], B[i])[0] for i in range(len(S))]; gap = [i for i, s in enumerate(S) if not s['primary']]; rng = np.random.default_rng(139); out = {}
    for step in (-3, -2, -1, 1, 2, 3):
        R = []
        for i in range(len(S)):
            j = i + step
            if not 0 <= j < len(S) or any(min(i, j) <= g <= max(i, j) for g in gap): continue
            r, n = r_of(A[i], B[j])
            if n * BIN >= 25: R.append((true[i], r))
        R = np.array(R); d = R[:, 0] - R[:, 1]; bs = d[rng.integers(0, len(d), (10000, len(d)))].mean(1)
        out['%+d' % step] = dict(pairs=len(R), true_r=round(float(R[:, 0].mean()), 3), wrong_r=round(float(R[:, 1].mean()), 3), difference=round(float(d.mean()), 3), low=round(float(np.quantile(bs, .025)), 3), high=round(float(np.quantile(bs, .975)), 3), true_is_higher=int((d > 0).sum()))
        print('step %+d: %2d pairs, true join %.3f, wrong neighbour %.3f, difference %.3f (%.3f to %.3f), true higher in %d' % ((step,) + tuple(out['%+d' % step].values())))
    json.dump(dict(note='exploratory, added 28 Dec 2026 after the registered result; interval resamples pairs', steps=out), open(sys.argv[3], 'w'), indent=1)


if __name__ == '__main__': main()
