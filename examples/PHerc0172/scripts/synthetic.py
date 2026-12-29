#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""A synthetic roll in the published folder layout, on the node spacing of PHerc. 0172 (20 voxels of 7.91 um), for the dry run.
Nested turns 0.15 mm apart. `shared`: every turn carries the same dents, plus its own. `own`: every turn has only its own.
It also plants what the rules must catch: a twin, a missing number, a mesh on another volume, a broken mesh, a tiny mesh, an unnumbered piece.

    python synthetic.py OUT shared|own"""
import json, os, sys
import numpy as np, tifffile
from scipy.ndimage import gaussian_filter
out, kind = sys.argv[1:3]; rng = np.random.default_rng(172); H, W, STEP = 260, 460, 20.0; u = np.arange(W) * STEP; v = np.arange(H) * STEP
def bumps(n, amp): z = np.zeros((H, W)); z[rng.integers(0, H, n), rng.integers(0, W, n)] = rng.normal(0, 1, n); z = gaussian_filter(z, 4); return amp * z / z.std()
common = bumps(300, 4.0)
def turn(k, extra=0.0, own=None):
    r0 = 1700.0 - 19.0 * k; th = u / r0; at = lambda z: np.stack([np.interp(th * 1700.0, u, q) for q in z]); h = (at(common) if kind == 'shared' else 0) + (bumps(300, 2.5 if kind == 'shared' else 4.7) if own is None else own) + gaussian_filter(rng.normal(0, 1, (H, W)), 2) * 1.0 + extra
    r = r0 + h; P = np.stack([4000 + r * np.cos(th)[None], 4000 + r * np.sin(th)[None], np.broadcast_to(1000 + v[:, None], (H, W))], -1); P[:3, :40] = np.nan; return P
def save(seg, name, P, meta=True, um='7.91', vol='20241024131838'):
    d = os.path.join(out, seg, 'mesh', f'{name}-on-{vol}-{um}um.tifxyz'); os.makedirs(d)
    for i, c in enumerate('xyz'): tifffile.imwrite(os.path.join(d, c + '.tif'), np.where(np.isfinite(P[..., i]), P[..., i], -1).astype(np.float32))
    if meta: json.dump(dict(format='tifxyz', scale=[1 / STEP] * 2, type='seg'), open(os.path.join(d, 'meta.json'), 'w'))
for k in range(16):
    if k == 9: continue                                              # number missing
    n = 40 - k; i = f'202512010000{n:02d}'; o = bumps(300, 2.5 if kind == 'shared' else 4.7); P = turn(k, own=o); save(f'{i}-w{n:03d}_{i}000_flatboi', i, P)
    if k == 4: Q = turn(k, own=o); Q[:, 380:] = np.nan; twin = Q
save('20251202000000-w099_20251202000000000_flatboi', '20251202000000', twin)                                   # a second trace of w036
save('20251203000000-w098_20251203000000000_flatboi', '20251203000000', turn(0), vol='20990101000000', um='3.24')
save('20251203000001-w097_20251203000001000_flatboi', '20251203000001', turn(0), meta=False)
save('20251203000002-w096_20251203000002000_flatboi', '20251203000002', turn(0)[100:120, 100:140])
P = turn(2); P[:, :100] = np.nan; P[:, 300:] = np.nan; save('20251115002740-auto_grown_20251115002740308_0_flatboi', '20251115002740', P)
