#!/usr/bin/env python3
"""Tests of the lenses where the right answer is known. No scroll data. About 40 s.
    python tests/test_lens.py"""
import os, sys, tempfile, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import seamview as sv

def grid(f, n=61, h=0.05):
    u, v = np.meshgrid((np.arange(n) - n // 2) * h, (np.arange(n) - n // 2) * h); return np.stack(f(u, v), -1)

# 1. a bent flat sheet (a cylinder): every loop gives zero
P = grid(lambda u, v: (np.cos(u / 2.0) * 2.0, np.sin(u / 2.0) * 2.0, v)); K = sv.angle_defect(P)
assert np.nanmax(np.abs(K)) < 1e-9, np.nanmax(np.abs(K)); print('cylinder: largest defect %.1e rad (0 expected)' % np.nanmax(np.abs(K)))

# 2. a cap of a sphere of radius R: a loop turns an arrow by (enclosed area) / R^2. The nodes strictly inside the
#    rectangle r0..r1, c0..c1 own the area half a cell in from it
R = 3.0; P = grid(lambda u, v: (u, v, np.sqrt(R * R - u * u - v * v))); K = sv.angle_defect(P); r0, r1, c0, c1 = 20, 40, 18, 44
got = np.nansum(K[r0 + 1:r1, c0 + 1:c1]); a, b, c, d = P[r0:r1, c0:c1], P[r0:r1, c0 + 1:c1 + 1], P[r0 + 1:r1 + 1, c0:c1], P[r0 + 1:r1 + 1, c0 + 1:c1 + 1]
area = (np.linalg.norm(np.cross(b - a, d - a), axis=-1) + np.linalg.norm(np.cross(d - a, c - a), axis=-1)).sum() / 2; want = area / R ** 2 * (r1 - r0 - 1) * (c1 - c0 - 1) / ((r1 - r0) * (c1 - c0))
assert abs(got - want) < 0.02 * want, (got, want); print('sphere cap: loop holonomy %.5f rad, area / R^2 %.5f rad' % (got, want))

# 3. the same loop measured a second way, from the turning of its boundary: the two share no term and must agree exactly
t = sv.loop_turning(P, r0, r1, c0, c1); assert abs(t - got) < 1e-9, (t, got); print('sphere cap: boundary turning gives %.12f, enclosed defects %.12f' % (t, got))
rng = np.random.default_rng(0); Q = P + rng.normal(0, 0.004, P.shape); Kq = sv.angle_defect(Q)
assert abs(sv.loop_turning(Q, 7, 33, 11, 50) - np.nansum(Kq[8:33, 12:50])) < 1e-9; print('noisy surface: the two agree to 1e-9 as well')

# 4. a cone: a loop round the tip gives 2 pi (1 - sin(half angle)), a loop elsewhere gives zero
al = np.radians(60); P = grid(lambda u, v: (u, v, -np.hypot(u, v) / np.tan(al)), n=61); K = sv.angle_defect(P); tip = np.nansum(K[25:36, 25:36]); want = 2 * np.pi * (1 - np.sin(al))
assert abs(tip - want) < 2e-3 * want and abs(np.nansum(K[3:14, 3:14])) < 2e-3, (tip, want, np.nansum(K[3:14, 3:14])); print('cone: round the tip %.6f rad (%.6f expected), away from it %.1e' % (tip, want, abs(np.nansum(K[3:14, 3:14]))))

# 5. pooling keeps the sums: a loop on the reduced grid equals the same loop on the full grid
ri = np.unique(np.r_[np.arange(0, 61, 4), 60]); h = sv._pool(K, ri, ri); assert abs(np.nansum(h[6:9, 6:9]) - np.nansum(K[24:36, 24:36])) < 1e-9; print('pooled sums equal full sums')

# 6. the whole tool on a synthetic roll of 12 turns with a pitch of 0.300 mm: no curl, and the unseen model must find the pitch
with tempfile.TemporaryDirectory() as d:
    cfg = sv.synth(os.path.join(d, 'in'), n=24); data = sv.run(cfg, os.path.join(d, 'out'), quiet=True); cu, un, rp = data['curl'], data['unseen'], data['rows_period']
    assert cu['abs_deg_p99'] < 0.01, cu['abs_deg_p99']; print('synthetic roll: 99 %% of loops turn the arrow by less than %.4f deg' % cu['abs_deg_p99'])
    assert un['ok'] and abs(un['pitch_mean'] - 0.300) < 0.006, un.get('pitch_mean'); assert max(un['err_mm']) < 0.02, max(un['err_mm'])
    want = np.pi * un['r_inner'] ** 2 / 0.300; assert abs(un['inside_mm'] - want) < 0.03 * want, (un['inside_mm'], want)
    print('synthetic roll: pitch %.4f mm (0.300 planted), hidden-turn error at most %.4f mm, sheet inside %.0f mm (pi r^2 / pitch = %.0f)' % (un['pitch_mean'], max(un['err_mm']), un['inside_mm'], want))
    assert rp['ok'] and abs(rp['median_mm'] - 2.6) < 0.05, rp; print('synthetic roll: row period %.3f mm (2.600 planted)' % rp['median_mm'])
    assert 'aH' in open(os.path.join(d, 'out', 'unroll.html'), encoding='utf-8').read()
print('all lens tests passed')
