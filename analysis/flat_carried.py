#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Why the written grid keeps only part of the gain. No regridding is involved here: the relaxed map (flat.relax, the
repo's own, fitted on every m-th node at phase (0, 0)) is carried to the OTHER nodes of the input grid by linear
interpolation inside its own triangles, and the strain is measured on those held-out nodes (every m-th node at phase
(a, b) != (0, 0)), on the same triangles before and after. Variant 'blockmean': the same, but the map is fitted to
the mean position of each m x m block of nodes instead of to single nodes.
    python lost_gain.py REPO FLAT_RUN_DIR OUTDIR [BUDGET_S] [ids...]"""
import json, os, sys, time, numpy as np
sys.path.insert(0, sys.argv[1]); import flat, curlset
from scipy.ndimage import uniform_filter


def carry(q1, T, shape, m, a, b, Hf, Wf):
    """Plane positions under the fitted map of the fine nodes (a + m i, b + m j), and whether a kept triangle holds each."""
    H, W = shape; k1 = np.zeros((H - 1, W - 1), bool); k2 = k1.copy(); A0 = T[:, 0]; t1 = T[:, 1] == A0 + 1; k1.ravel()[(A0[t1] // W) * (W - 1) + A0[t1] % W] = True; k2.ravel()[(A0[~t1] // W) * (W - 1) + A0[~t1] % W] = True
    i = np.arange(a, min(Hf, (H - 1) * m + 1), m); j = np.arange(b, min(Wf, (W - 1) * m + 1), m); I = np.minimum(i // m, H - 2); J = np.minimum(j // m, W - 2); v = ((i - I * m) / m)[:, None, None]; u = ((j - J * m) / m)[None, :, None]; q = q1.reshape(H, W, 2)
    A, B, C, D = q[I][:, J], q[I][:, J + 1], q[I + 1][:, J + 1], q[I + 1][:, J]; K1 = k1[I][:, J]; K2 = k2[I][:, J]; uu, vv = u[..., 0], v[..., 0]
    use1 = np.where(uu > vv, True, np.where(uu < vv, False, K1)); ok = np.where(uu > vv, K1, np.where(uu < vv, K2, K1 | K2)); pos = np.where(use1[..., None], A + u * (B - A) + v * (C - B), A + u * (C - D) + v * (D - A)); return i, j, pos, ok


def held_out(P, cv, cu, m, q1, T, shape, tear, phases):
    out = []
    for a, b in phases:
        i, j, pos, ok = carry(q1, T, shape, m, a, b, *P.shape[:2]); Ph = P[i][:, j]; valid = np.isfinite(Ph).all(-1) & ok; Th = flat.grid_tris(valid)
        if len(Th) < 50: continue
        X = np.nan_to_num(Ph.reshape(-1, 3)); q0h = np.stack(np.broadcast_arrays(j[None, :] * cu, i[:, None] * cv), -1).reshape(-1, 2).astype(float); _, _, E, A = flat.geom(q0h, X, Th); keep = np.sqrt(flat.dens(E)) <= tear; Th, A = Th[keep], A[keep]
        _, det, E1, _ = flat.geom(pos.reshape(-1, 2), X, Th); keep2 = np.sqrt(flat.dens(E1)) <= tear       # as the written grid is measured: tears of the new grid left out too
        out.append(dict(phase=[a, b], before=float(np.sqrt((A * flat.dens(E[keep])).sum() / A.sum())), after=float(np.sqrt((A * flat.dens(E1)).sum() / A.sum())), after_tears_out=float(np.sqrt((A[keep2] * flat.dens(E1[keep2])).sum() / A[keep2].sum())), flipped=int((det <= 0).sum()), triangles=int(len(Th))))
    return out


def one(d, um):
    P3, (cv, cu) = curlset.read_tifxyz(d); P = np.stack(P3, -1).astype(np.float64); m = max(1, round(0.75 / (cu * um * 1e-3))); tear = 0.25; phases = [(a, b) for a in range(m) for b in range(m)]; r = dict(m=m)
    shape, X, q0, T, A, _ = flat.setup(P, cv, cu, m, tear); e0 = flat.energy(q0, X, T, A); q1, e1, n = flat.relax(q0, X, T, A); r['in_sample'] = dict(before=e0 ** 0.5, after=e1 ** 0.5); r['point'] = held_out(P, cv, cu, m, q1, T, shape, tear, phases)
    fin = np.isfinite(P).all(-1); w = uniform_filter(fin.astype(float), m, mode='constant'); Pb = np.stack([uniform_filter(np.where(fin, P[..., k], 0.0), m, mode='constant') for k in range(3)], -1) / np.maximum(w, 1e-12)[..., None]; Pb[~fin | (w < 0.999)] = np.nan      # mean of the m x m block round each node, whole blocks only
    sb, Xb, qb0, Tb, Ab, _ = flat.setup(Pb[::m, ::m], cv * m, cu * m, 1, tear)
    if len(Tb) > 50:
        eb0 = flat.energy(qb0, Xb, Tb, Ab); qb1, eb1, _ = flat.relax(qb0, Xb, Tb, Ab); r['blockmean_fit'] = dict(before=eb0 ** 0.5, after=eb1 ** 0.5); r['blockmean'] = held_out(P, cv, cu, m, qb1, Tb, sb, tear, phases)
    return r


if __name__ == '__main__':
    F, out = sys.argv[2], sys.argv[3]; budget = float(sys.argv[4]) if len(sys.argv) > 4 else 150; only = set(sys.argv[5:]); t0 = time.time(); os.makedirs(out, exist_ok=True); left = 0
    for slug, setf, um in (('PHerc_0139', 'set139.json', 9.362), ('PHerc_0172', 'set172.json', 7.91)):
        for mm in json.load(open(os.path.join(F, setf)))['meshes']:
            o = os.path.join(out, f"{slug}__{mm['id']}.json")
            if os.path.isfile(o) or (only and mm['id'] not in only): continue
            if time.time() - t0 > budget: left += 1; continue
            t = time.time(); r = one(mm['mesh'], um); open(o, 'w').write(json.dumps(r)); h = [x for x in r['point'] if x['phase'] != [0, 0]]; print(slug, mm['id'], 'in %.4f -> %.4f | held-out %.4f -> %.4f | same phase carried %.4f | blockmean held-out %.4f | %.1f s' % (r['in_sample']['before'], r['in_sample']['after'], np.mean([x['before'] for x in h]), np.mean([x['after'] for x in h]), r['point'][0]['after'], np.mean([x['after'] for x in r.get('blockmean', [dict(after=np.nan)])]), time.time() - t), flush=True)
    print('left', left)
