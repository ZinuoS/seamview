#!/usr/bin/env python3
"""Tests of `flat` on synthetic surfaces. No scroll data. Under a minute.
    python tests/test_flat.py"""
import json, math, os, shutil, subprocess, sys, tempfile
import numpy as np, tifffile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT)
import curlset, flat, seamview as sv
T = tempfile.mkdtemp(); rd = lambda p: open(p, 'rb').read()


def save(d, P, step):
    os.makedirs(d, exist_ok=True); bad = ~np.isfinite(P).all(-1)
    for k, c in enumerate('xyz'):
        a = P[..., k].astype(np.float32); a[bad] = -1; tifffile.imwrite(os.path.join(d, c + '.tif'), a)
    json.dump(dict(format='tifxyz', scale=[1 / step, 1 / step], type='seg', bbox=[[0, 0, 0], [1, 1, 1]], area_vx2=1.0), open(os.path.join(d, 'meta.json'), 'w'))

# 1. a bent flat sheet (cylinder) under a bad grid: all of the strain goes, and the surface written again is the same surface
n, step, R = 161, 20.0, 1500.0; i, j = np.mgrid[0:n, 0:n]; u = step * j + 30 * np.sin(i / 25.0) + 0.0003 * step * i * j; v = step * i + 20 * np.cos(j / 30.0) + 0.02 * step * j
P = np.stack([R * np.cos(u / R) + 4000, R * np.sin(u / R) + 4000, v + 500], -1); d = os.path.join(T, 'cyl.tifxyz'); save(d, P, step)
r = flat.one(d, 0.01, os.path.join(T, 'o1'), 'cyl'); print('cylinder under a bad grid:', {k: r[k] for k in ('strain_rms_before', 'strain_rms_after', 'removable_share', 'strain_rms_relaxed_grid', 'on_surface_max_vox', 'off_surface_nodes', 'area_kept')})
assert r['sub_step'] == 4 and r['strain_rms_before'] > 0.03 and r['strain_rms_after'] < 1e-3 and r['removable_share'] > 0.99, r
assert r['off_surface_nodes'] == 0 and r['overlap_nodes'] == 0 and r['on_surface_max_vox'] < 0.01 and r['strain_rms_relaxed_grid'] < 0.1 * r['strain_rms_before'] and r['area_kept'] > 0.9, r
m = json.load(open(os.path.join(T, 'o1', 'relaxed', 'cyl.tifxyz', 'meta.json'))); Q, (cv, cu) = curlset.read_tifxyz(os.path.join(T, 'o1', 'relaxed', 'cyl.tifxyz'))
assert (cv, cu) == (step, step) and m['format'] == 'tifxyz' and 'Only the parametrisation moved' in m['seamview_flat']['note'] and m['bbox'][0][2] >= 500 - 1e-3 and m['area_vx2'] > 1e6
assert os.path.isfile(os.path.join(T, 'o1', 'maps', 'cyl.png')); print('the relaxed tifxyz is read by the reader of `lens`; step, format and note are in its meta.json')

# 2. the check itself: a node lifted off the surface by one voxel is seen, a node on it is not
Qs = np.stack(Q, -1).astype(float); g = np.isfinite(Qs).all(-1); pts = Qs[g][::50].copy(); rad = pts[:, :2] - 4000; pts[:, :2] += rad / np.linalg.norm(rad, axis=1)[:, None]
w0, off0 = flat.on_surface(Qs[g][::50], P); w1, off1 = flat.on_surface(pts, P); assert w0 < 0.01 and off0 == 0 and 0.9 < w1 < 1.1, (w0, w1); print('on-surface check: %.5f voxels on the surface, %.3f for nodes lifted by one voxel' % (w0, w1))

# 2b. the cuts: a bridge across a tear, a triangle turned over, and a cell lacking a corner are found and not written
si, sj = np.mgrid[0:30, 0:40].astype(float); src = np.stack([si, sj], -1); src[:, 20:, 1] += 10; src[10, 10, 1] += 0.6; src[10, 11, 1] -= 0.6
bridge, pairs, turned, nt = flat.faults(src); assert pairs == 30 and bridge.sum() == 60 and nt >= 1 and turned[10, 10] and turned[10, 11], (pairs, nt)
src[bridge | turned] = np.nan; assert flat.faults(src)[1] == 0 and flat.faults(src)[3] == 0
assert r['bridge_pairs_cut'] == 0 and r['turned_triangles_cut'] == 0 and r['rim_nodes_left_out'] == 0 and abs(r['held_out_share'] - 1) < 0.01 and r['strain_written_sub'] < 0.1 * r['strain_given_sub'], r
Ph = P.copy(); Ph[81, 82] = np.nan; rh = flat.relaxed(Ph, step, step, 4, 0.25); assert rh['rim'] > 0, rh['rim']; d2 = os.path.join(T, 'hole.tifxyz'); save(d2, Ph, step); r2 = flat.one(d2, 0.01, os.path.join(T, 'o2'), 'hole')
assert r2['rim_nodes_left_out'] == rh['rim'] and r2['off_surface_nodes'] == 0 and r2['relaxed_nodes'] < r['relaxed_nodes']; H2, _ = curlset.read_tifxyz(os.path.join(T, 'o2', 'relaxed', 'hole.tifxyz')); H2 = np.stack(H2, -1).astype(float)
inside = np.isfinite(H2).all(-1) & (np.linalg.norm(np.nan_to_num(H2, nan=1e9) - P[81, 82], axis=-1) < 0.9 * step)
assert not inside.any(), int(inside.sum()); print('cuts: 30 bridge pairs and the turned triangles of a made-up map are found and gone after the cut; %d nodes on cells lacking a corner are not written' % rh['rim'])

# 3. a spherical cap cannot be laid flat: three grids end at one energy, a little under the first-order value K^2 a^4 / 192 of a disc
th = 0.5; e = []
for rmax, f in ((math.sin(th), lambda r: np.arcsin(np.clip(r, 0, 1))), (th, lambda r: r), (2 * math.tan(th / 2), lambda r: 2 * np.arctan(r / 2))):
    x, y = np.meshgrid(np.linspace(-rmax, rmax, 81), np.linspace(-rmax, rmax, 81)); r_ = np.hypot(x, y); t = f(r_); ph = np.arctan2(y, x)
    C = np.stack([np.sin(t) * np.cos(ph), np.sin(t) * np.sin(ph), np.cos(t) + 5], -1); C[r_ > rmax] = np.nan; h = 2 * rmax / 80
    _, X, q0, Tr, A, _ = flat.setup(C, h, h, 1, 0.25); e.append(flat.relax(q0, X, Tr, A)[1])
ana = th ** 4 / 192; assert max(e) / min(e) < 1.02 and 0.90 < min(e) / ana and max(e) / ana < 1.0, (e, ana); print('cap: energy after %s, %.2f to %.2f of the first-order value' % (['%.3e' % x for x in e], min(e) / ana, max(e) / ana))

# 3b. a flat sheet with random roughness under a regular grid: a large removable share with nothing wrong in the grid
g = np.random.default_rng(7); i, j = np.mgrid[0:97, 0:129]; F = np.stack([80.0 * j, 80.0 * i, 500 + 8 * g.standard_normal(i.shape)], -1); _, X, q0, Tr, A, _ = flat.setup(F, 80.0, 80.0, 1, 0.25)
e0 = flat.energy(q0, X, Tr, A); e1 = flat.relax(q0, X, Tr, A)[1]; assert 0.5 < 1 - e1 / e0 < 0.9, 1 - e1 / e0; print('flat rough sheet, regular grid: strain rms %.4f to %.4f, removable share %.2f' % (math.sqrt(e0), math.sqrt(e1), 1 - e1 / e0))

# 4. `batch --flat` in shards equals one call, and both equal `flat` run directly, byte for byte
sv.synth(os.path.join(T, 'B'), 3); man = os.path.join(T, 'm.json'); json.dump([dict(name='synthetic B', meshes='B/k*.tifxyz', voxel_um=10.0)], open(man, 'w'))
def call(*a): return subprocess.run([sys.executable, '-W', 'ignore', os.path.join(ROOT, 'seamview.py'), 'batch', *a], capture_output=True, text=True)
o1, o3 = os.path.join(T, 'one'), os.path.join(T, 'three'); r = call(man, o1, '--flat', '--workers', '2'); assert r.returncode == 0, r.stdout + r.stderr
assert len(call(man, os.path.join(T, 'x'), '--list').stdout.split()) == 3 and len(call(man, os.path.join(T, 'x'), '--flat', '--list').stdout.split()) == 6      # without --flat nothing changes
for s in '012': assert call(man, o3, '--flat', '--shard', s + '/3').returncode == 0
assert call(man, o3, '--flat', '--merge').returncode == 0; direct = os.path.join(T, 'direct'); flat.run(os.path.join(o1, 'synthetic_B', 'flat_set.json'), direct, quiet=True)
same = ['flat.csv', 'scroll.json'] + [os.path.join('relaxed', 'k%02d_tifxyz.tifxyz' % k, f) for k in range(3) for f in ('x.tif', 'y.tif', 'z.tif', 'meta.json')] + [os.path.join('maps', 'k%02d_tifxyz.png' % k) for k in range(3)]
for f in same:
    assert rd(os.path.join(o1, 'synthetic_B', 'flat', f)) == rd(os.path.join(o3, 'synthetic_B', 'flat', f)) == rd(os.path.join(direct, f)), f
for f in ('summary_flat.csv', 'summary_scrolls.csv', 'summary_meshes.csv'): assert rd(os.path.join(o1, f)) == rd(os.path.join(o3, f)), f
rows = open(os.path.join(o1, 'summary_flat.csv')).read().splitlines(); assert len(rows) == 4 and rows[0].startswith('scroll,volume,id,status')
r = call(man, o1, '--flat'); assert '0 done, 6 kept' in r.stdout, r.stdout; print('batch --flat: three shards and a merge equal one call and equal `flat` itself, %d files byte for byte; a second call keeps every unit' % (len(same) + 3))
shutil.rmtree(T); print('ok')
