#!/usr/bin/env python3
"""Tests of the unattended curl lens where the right answer is known. No scroll data. About 15 s.
    python tests/test_curlset.py"""
import json, os, sys, tempfile, shutil, csv, filecmp
import numpy as np, tifffile
from scipy.ndimage import uniform_filter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import curlset as cs, seamview as sv
MM = 0.01; STEP = 20.0                                                # 10 um voxels, a node every 20 voxels: 0.2 mm
def save(d, P, scale=(1 / STEP, 1 / STEP)):
    os.makedirs(d, exist_ok=True)
    for k, c in enumerate('xyz'): tifffile.imwrite(os.path.join(d, c + '.tif'), np.where(np.isfinite(P[..., k]), P[..., k], -1).astype(np.float32))
    json.dump(dict(scale=list(scale), format='tifxyz'), open(os.path.join(d, 'meta.json'), 'w')); return d
def uv(H, W): return np.meshgrid(np.arange(W) * STEP, np.arange(H) * STEP)
C = 20000.0                                                           # keeps every coordinate positive
def cyl(H, W, R=1500.0, h=0): u, v = uv(H, W); r = R + h; return np.stack([C + r * np.cos(u / R), C + r * np.sin(u / R), 100 + v], -1)

with tempfile.TemporaryDirectory() as t:
    j = lambda *a: os.path.join(t, *a)
    # 1. bent flat sheets give nothing; float32 storage sets the floor
    row, look, _, M = cs.one(save(j('cyl'), cyl(120, 140)), MM); assert row['turn_p95_3mm'] < 0.02 and row['regions'] == 0 and row['ruler10_within_quarter_mm'] == 1.0; print('cylinder: 95 %% of 3 mm loops turn less than %.4f deg, no region, L2 %.5f' % (row['turn_p95_3mm'], row['l2_mean']))
    # 2. cone: 2 pi (1 - sin a) round the tip, nothing elsewhere. The grid is the plan view, so this also shows a stretched flattening with no curl
    u, v = uv(121, 121); al = np.radians(80); rr = np.hypot(u - 1200, v - 1200); P = np.stack([C + u, C + v, 5000 - rr / np.tan(al)], -1); row, look, _, M = cs.one(save(j('cone'), P), MM, look_deg=2.5); want = np.degrees(2 * np.pi * (1 - np.sin(al)))
    T = M['turn_3mm']; B = M['mean_turn_3mm']; assert abs(B[60, 60] - want) < .01 * want and abs(T[60, 60] - want) < .01 * want and np.nanmax(np.abs(T[:45])) < .03; assert len(look) == 1 and abs(look[0]['row'] - 60) <= 1 and abs(look[0]['col'] - 60) <= 1; print('cone: %.4f deg round the tip (%.4f expected), %.4f away from it; one region, at the tip' % (T[60, 60], want, np.nanmax(np.abs(T[:45]))))
    # 3. sphere cap (dome-like) and saddle: the integral of K over the loop, K known in closed form
    for name, z, K in (('sphere cap', lambda x, y: np.sqrt(4000.0 ** 2 - x * x - y * y), lambda x, y: np.full(x.shape, 1 / 4000.0 ** 2)), ('saddle', lambda x, y: (x * x - y * y) / 8000.0 + 3000, lambda x, y: -(1 / 4000.0 ** 2) / (1 + (x / 4000) ** 2 + (y / 4000) ** 2) ** 2)):
        x, y = u - 1200, v - 1200; row, look, _, M = cs.one(save(j(name.replace(' ', '')), np.stack([C + x, C + y, z(x, y)], -1)), MM); T = M['turn_3mm']; gy, gx = np.gradient(z(x, y), STEP); f = K(x, y) * np.sqrt(1 + gx ** 2 + gy ** 2) * STEP ** 2
        n = 15; want = np.degrees(f[60 - n // 2:60 + n // 2 + 1, 60 - n // 2:60 + n // 2 + 1].sum()); assert abs(T[60, 60] - want) < .01 * abs(want), (T[60, 60], want); print('%s: %.4f deg, integral of K %.4f' % (name, T[60, 60], want))
    # 4. a roll with one planted dent: a radial push of 0.6 mm, 0.8 mm wide (sigma), at row 70, column 150
    H, W, R = 160, 260, 1500.0; u, v = uv(H, W); amp, sg, r0, c0 = -60.0, 80.0, 70, 150; h = amp * np.exp(-((u - c0 * STEP) ** 2 + (v - r0 * STEP) ** 2) / (2 * sg ** 2)); P = cyl(H, W, R, h); row, look, _, M = cs.one(save(j('dent'), P), MM, look_deg=4)
    U, V = np.meshgrid(np.arange(W * 4) * STEP / 4, np.arange(H * 4) * STEP / 4); hh = amp * np.exp(-((U - c0 * STEP) ** 2 + (V - r0 * STEP) ** 2) / (2 * sg ** 2)); q = STEP / 4; X = np.stack([(R + hh) * np.cos(U / R), (R + hh) * np.sin(U / R), V], -1)     # a second route: K from the first and second fundamental forms on a grid four times finer
    d = lambda a, ax: np.gradient(a, q, axis=ax, edge_order=2); Xu, Xv = d(X, 1), d(X, 0); N = np.cross(Xu, Xv); W_ = np.linalg.norm(N, axis=-1); N /= W_[..., None]; dot = lambda a, b: (a * b).sum(-1); KdA = (dot(d(Xu, 1), N) * dot(d(Xv, 0), N) - dot(d(Xu, 0), N) ** 2) / W_ * q * q
    exp = np.degrees(uniform_filter(KdA, 61, mode='nearest')[::4, ::4] * 3600); T = M['turn_3mm']; f = np.isfinite(T); ex2 = np.degrees(uniform_filter(uniform_filter(KdA, 61, mode='nearest'), 61, mode='nearest')[::4, ::4] * 3600); f[:10] = f[-10:] = False; f[:, :10] = f[:, -10:] = False; print('dent map against the formula: r %.5f, largest difference %.3f deg, largest turn %.2f' % (np.corrcoef(T[f], exp[f])[0, 1], np.abs(T[f] - exp[f]).max(), np.abs(exp[f]).max())); assert np.corrcoef(T[f], exp[f])[0, 1] > .99
    B = M['mean_turn_3mm']; f &= np.isfinite(B); f[:16] = f[-16:] = False; f[:, :16] = f[:, -16:] = False; print('mean loop against the formula: r %.5f, largest difference %.3f deg, largest %.2f' % (np.corrcoef(B[f], ex2[f])[0, 1], np.abs(B[f] - ex2[f]).max(), np.abs(ex2[f]).max())); assert np.corrcoef(B[f], ex2[f])[0, 1] > .99; exp = ex2
    big = look[0]; hit = (np.abs(exp) >= 4) & f; rows, cols = np.nonzero(hit); want_h, want_w = (np.ptp(rows) + 1) * .2, (np.ptp(cols) + 1) * .2
    assert row['regions'] == 1 and abs(big['row'] - r0) <= 2 and abs(big['col'] - c0) <= 2, look; assert abs(big['height_mm'] - want_h) <= .6 and abs(big['width_mm'] - want_w) <= .6 and abs(big['area_mm2'] / (hit.sum() * .04) - 1) < .1
    print('planted dent at row 70, column 150: one region, at row %d, column %d; %.1f x %.1f mm (%.1f x %.1f from the formula), %.1f mm2 (%.1f); largest turn %.1f deg (%.1f)' % (big['row'], big['col'], big['height_mm'], big['width_mm'], want_h, want_w, big['area_mm2'], hit.sum() * .04, big['peak_deg'], exp[f][np.argmax(np.abs(exp[f]))]))
    assert np.abs(np.array([big['x'], big['y'], big['z']]) - P[big['row'], big['col']]).max() < .06
    # 5. the blind spot: a trace that slides from one sheet to the next along a straight line stays a bent flat sheet. No turn.
    s = 1 / (1 + np.exp(-(u - 2600) / 60)); row, look, _, M = cs.one(save(j('switch'), cyl(H, W, R, 20 * s)), MM); assert row['turn_p95_3mm'] < .05 and row['regions'] == 0; print('straight slide of 0.2 mm onto the next sheet: largest 3 mm turn %.4f deg. The lens does not see it' % np.nanmax(np.abs(M['turn_3mm'])))
    got = []
    for w in (60, 30, 20):                                            # the same slide, starting half way down, over ever shorter distances: 10 to 90 % in 4.4 w voxels
        q = lambda a, b: 1 / (1 + np.exp(-(a - b) / w)); row, look, _, M = cs.one(save(j('switchend'), cyl(H, W, R, 20 * q(u, 2600) * q(v, 1600))), MM); T = np.abs(M['turn_3mm']); k = np.unravel_index(np.nanargmax(T), T.shape); got.append(T[k]); assert abs(k[0] - 80) <= 12 and abs(k[1] - 130) <= 12
    assert got[0] < 1.5 and got[0] < got[1] < got[2] < 6; print('the same slide starting half way down, spread over 2.6, 1.3 and 0.9 mm: largest turn %.1f, %.1f, %.1f deg, where it starts. Easily lost in a real mesh' % tuple(got))
    # 6. the same numbers as the older lens code, and Gauss-Bonnet: the enclosed defects equal the turning of the boundary
    rng = np.random.default_rng(0); P = cyl(90, 100) + rng.normal(0, .5, (90, 100, 3)); P[20:24, 30:33] = np.nan; row, look, _, M = cs.one(save(j('noisy'), P), MM); P32 = np.stack(cs.read_tifxyz(j('noisy'))[0], -1).astype(float); K = sv.angle_defect(P32); old = np.degrees(sv._boxsum(K, 15)); T = M['turn_3mm']; f = np.isfinite(T)
    assert (f == np.isfinite(old)).all() and np.nanmax(np.abs(T - old)) < 1e-4; e = max(abs(np.degrees(sv.loop_turning(P32, i - 8, i + 8, k - 8, k + 8)) - T[i, k]) for i, k in np.argwhere(f)[::97]); assert e < 1e-4; print('same as the older lens; boundary turning against enclosed defects: largest difference %.1e deg' % e)
    # 7. a set: malformed meshes are reported, the rest is done, the output does not depend on strips, jobs or restarts
    S = j('set'); os.makedirs(S); [shutil.copytree(j(n), os.path.join(S, n)) for n in ('cyl', 'dent', 'noisy')]
    bad = {'nometa': lambda d: os.remove(d + '/meta.json'), 'noy': lambda d: os.remove(d + '/y.tif'), 'shape': lambda d: tifffile.imwrite(d + '/z.tif', np.zeros((5, 5), np.float32)), 'garbage': lambda d: open(d + '/x.tif', 'wb').write(b'not a tiff'), 'empty': lambda d: [tifffile.imwrite(d + f'/{c}.tif', -np.ones((9, 9), np.float32)) for c in 'xyz'],
           'scale': lambda d: json.dump(dict(scale=[0, 0]), open(d + '/meta.json', 'w')), 'specks': lambda d: save(d, np.where((np.indices((40, 40)).sum(0) % 2 == 0)[..., None], cyl(40, 40), np.nan))}
    for n, f_ in bad.items(): shutil.copytree(j('cyl'), os.path.join(S, 'x_' + n)); f_(os.path.join(S, 'x_' + n))
    kw = dict(voxel_um=10.0, quiet=True, look_deg=2.0); tot, rows = cs.run(S, j('o1'), **kw); assert tot['meshes'] == 10 and tot['failed'] == 7, tot; [print('   ', r['id'], '->', r['status']) for r in rows if r['status'] != 'ok']
    cs.run(S, j('o2'), chunk=17, jobs=2, **kw); cs.run(S, j('o1'), **kw); assert 'kept from an earlier run' in open(j('o1', 'progress.log')).read(); os.remove(j('o2', 'meshes', 'dent.json')); open(j('o2', 'meshes', 'noisy.json'), 'w').write('{"key"'); cs.run(S, j('o2'), **kw)
    names = [f for r, _, fs in os.walk(j('o1')) for f in (os.path.relpath(os.path.join(r, x), j('o1')) for x in fs) if not f.endswith('progress.log')]; diff = [n for n in names if not filecmp.cmp(j('o1', n), j('o2', n), shallow=False)]; assert not diff, diff; print('%d output files, byte for byte the same with other strips, two jobs, a deleted and a damaged record' % len(names))
    p = json.load(open(j('o1', 'look_first_points.json'))); rows = list(csv.DictReader(open(j('o1', 'look_first.csv')))); assert rows and p['vc_pointcollections_json_version'] == '1' and len(p['collections']) == len(rows) and all(len(q['p']) == 3 for c in p['collections'].values() for q in c['points'].values()); print('points file: %d places, version 1' % len(rows))
print('all curlset tests passed')
