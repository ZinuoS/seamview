#!/usr/bin/env python3
"""Draw the patches for the blind rating. Uses geometry (curl of held-out windings) and the ink valid masks to choose, then cuts
the chosen squares out of the ink images mechanically. No ink value enters the choice; no statistic of ink is computed.
    python code/rating_draw.py                 writes rating/images/, rating/order.json, rating_key_DO_NOT_OPEN/key.csv
    python code/rating_draw.py --fullres DIR   the same squares, ids and order, cut from the organisers' full-size public pictures in DIR
                                               (the ...ds8.jpg files; each is checked against inputs/public_ink_manifest.csv). Resolution is all that changes."""
import sys, os, json, csv, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import curlink as cl, run_curl_ink as R
from PIL import Image
PR = R.PR; G = R.geom(); rng = np.random.default_rng(PR['rating_seed'])
out_img = os.path.join(R.ROOT, 'rating', 'images'); out_key = os.path.join(R.ROOT, 'rating_key_DO_NOT_OPEN'); os.makedirs(out_img, exist_ok=True); os.makedirs(out_key, exist_ok=True)

FULL = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == '--fullres' else None; Image.MAX_IMAGE_PIXELS = None; _full = {}
if FULL:
    for l in open(os.path.join(R.INP, 'public_ink_manifest.csv')):
        w, kind, name, size, h = l.strip().split(','); p = os.path.join(FULL, name)
        if not os.path.exists(p): sys.exit('missing public picture: ' + name)
        if cl.sha256(p) != h: sys.exit('not the public file (sha256 differs): ' + name)
        _full[w] = p

def crop(w, r):
    g = G['windings'][w]; a = np.asarray(Image.open(_full[w] if FULL else R.ink_path(w)).convert('L')); ky, kx = a.shape[0] / g['H'], a.shape[1] / g['W']
    i0, i1 = int(round(r['r0'] * ky)), int(round((r['r0'] + r['n']) * ky)); j0, j1 = int(round(r['c0'] * kx)), int(round((r['c0'] + r['n']) * kx))
    b = a[i0:i1, j0:j1].astype(np.float32)
    if FULL: return Image.fromarray(b.astype(np.uint8)).resize((519, 519), Image.BILINEAR)                                # the published values as they are
    return Image.fromarray(np.clip((b - 60) * 255 / 195, 0, 255).astype(np.uint8)).resize((173, 173), Image.BILINEAR)      # ink 0..255, bright = stronger signal

chosen = []
for w in R.HELD:                                                           # the 20 held-out windings that are laid; the two set-aside twins are not used
    rows = [r for r in G['windings'][w]['p10'] if r['use']]; c = np.array([r['curl_deg'] for r in rows]); order = np.argsort(c, kind='stable'); n = len(rows)
    rank = np.empty(n); rank[order] = (np.arange(n) + .5) / n
    for t in range(3):
        idx = [i for i in range(n) if int(min(2, rank[i] * 3)) == t]; take = rng.permutation(idx)[:PR['rating_per_tercile']]
        for i in take: chosen.append(dict(winding=w, a=rows[i]['a'], b=rows[i]['b'], row=rows[i], tercile=t, curl_deg=float(c[i]), curl_rank_in_winding=float(rank[i]), patch_uid='%s_%d_%d' % (w, rows[i]['a'], rows[i]['b'])))
rep = []
for t in range(3):
    idx = [i for i, ch in enumerate(chosen) if ch['tercile'] == t]; rep += list(rng.permutation(idx)[:PR['rating_repeats_per_tercile']])
trials = [(i, 1) for i in range(len(chosen))] + [(int(i), 2) for i in rep]
for _ in range(10000):                                                     # random order; a repeated patch comes at least 20 trials after its first showing
    perm = rng.permutation(len(trials)); where = {}
    for k, j in enumerate(perm): where.setdefault(trials[j][0], []).append((k, trials[j][1]))
    if all(len(v) == 1 or (abs(v[0][0] - v[1][0]) >= 20) for v in where.values()): break
alphabet = 'abcdefghjkmnpqrstuvwxyz23456789'; ids = set()
while len(ids) < len(trials): ids.add(''.join(rng.choice(list(alphabet), 5)))
ids = list(rng.permutation(sorted(ids))); key = []; order = []
for k, j in enumerate(perm):
    i, pres = trials[j]; ch = chosen[i]; pid = str(ids[k]); crop(ch['winding'], ch['row']).save(os.path.join(out_img, pid + '.png'))
    key.append(dict(id=pid, trial=k + 1, patch_uid=ch['patch_uid'], winding=ch['winding'], a=ch['a'], b=ch['b'], tercile=ch['tercile'], curl_deg=round(ch['curl_deg'], 4), curl_rank_in_winding=round(ch['curl_rank_in_winding'], 4), presentation=pres)); order.append(pid)
import io
buf = io.StringIO(newline=''); wr = csv.DictWriter(buf, fieldnames=list(key[0]), lineterminator='\n'); wr.writeheader(); wr.writerows(key); kp = os.path.join(out_key, 'key.csv')
if os.path.exists(kp):
    if open(kp, newline='').read() != buf.getvalue(): sys.exit('the draw differs from the key already on file; nothing in the key was changed')
else: open(kp, 'w', newline='').write(buf.getvalue())
# practice patches: six squares from DEVELOPMENT windings, drawn at random, never scored
prac = []
for k in range(6 if R.DEV else 0):
    w = R.DEV[int(rng.integers(len(R.DEV)))]; rows = [r for r in G['windings'][w]['p10'] if r['use']]; r = rows[int(rng.integers(len(rows)))]
    name = 'practice%d' % (k + 1); crop(w, r).save(os.path.join(out_img, name + '.png')); prac.append(name)
json.dump(dict(order=order, practice=prac), open(os.path.join(R.ROOT, 'rating', 'order.json'), 'w'))
print('patches', len(chosen), 'by tercile', [sum(c['tercile'] == t for c in chosen) for t in range(3)], 'trials', len(order), 'windings', len(set(c['winding'] for c in chosen)))
