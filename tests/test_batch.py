#!/usr/bin/env python3
"""Tests of `batch` on synthetic rolls. No scroll data. About a minute.
    python tests/test_batch.py"""
import csv, hashlib, json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT)
import batch, curlset, seamview as sv
T = tempfile.mkdtemp(); rd = lambda p: open(p, 'rb').read()
def call(*a, env=None): return subprocess.run([sys.executable, '-W', 'ignore', os.path.join(ROOT, 'seamview.py'), 'batch', *a], capture_output=True, text=True, env=dict(os.environ, **(env or {})))

# two synthetic rolls: A with a config and one ink map, B with surfaces only
sv.synth(os.path.join(T, 'A'), 4); sv.synth(os.path.join(T, 'B'), 3)
A = dict(name='synthetic A', meshes='A', voxel_um=10.0, config='A/config.json', ink='A/k00_ink.png', mm_per_px=0.0667); B = dict(name='synthetic B', meshes='B/k*.tifxyz', voxel_um=10.0)
man = os.path.join(T, 'manifest.json'); json.dump(dict(scrolls=[A, B]), open(man, 'w'))
with open(os.path.join(T, 'manifest.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, batch.FIELDS); w.writeheader(); w.writerows([A, B])
ids = lambda m: call(m, os.path.join(T, 'x'), '--list').stdout.split()
assert ids(man) == ids(os.path.join(T, 'manifest.csv')) and len(ids(man)) == 4 + 1 + 1 + 3, ids(man); print('manifest: JSON and CSV give the same %d units' % len(ids(man)))

# 1. one call, against three shards and a merge
o1, o3 = os.path.join(T, 'one'), os.path.join(T, 'three'); r = call(man, o1, '--workers', '2'); assert r.returncode == 0, r.stdout + r.stderr
r = call(man, o3, '--shard', '0/3'); assert r.returncode == 0, r.stdout + r.stderr
r = call(man, o3, '--merge'); assert r.returncode == 4 and 'not finished' in r.stdout, r.stdout      # a merge before the other shards refuses
for i in '12': assert call(man, o3, '--shard', i + '/3').returncode == 0
assert call(man, o3, '--merge').returncode == 0
same = ['summary_meshes.csv', 'summary_scrolls.csv', 'failures.csv'] + [os.path.join(s, 'lens', f) for s in ('synthetic_A', 'synthetic_B') for f in ('windings.csv', 'scroll.json', 'look_first.csv', 'look_first_points.json')] + ['synthetic_A/run/seams.csv', 'synthetic_A/rowcal/k00_ink.csv']
for f in same: assert rd(os.path.join(o1, f)) == rd(os.path.join(o3, f)), f
j1, j3 = (json.load(open(os.path.join(o, 'summary.json'))) for o in (o1, o3)); assert j1 == j3 and j1['units'] == 9 and j1['finished'] == 9 and len(j1['meshes']) == 7 and len(j1['scrolls']) == 2
print('three shards and a merge equal one call: %d files byte for byte, summary.json equal' % len(same))

# 2. the tables of a scroll are those of `lens` on the same surfaces
direct = os.path.join(T, 'direct'); curlset.run(os.path.join(o1, 'synthetic_B', 'lens_set.json'), direct, quiet=True)
for f in ('windings.csv', 'scroll.json', 'look_first.csv'): assert rd(os.path.join(direct, f)) == rd(os.path.join(o1, 'synthetic_B', 'lens', f)), f
print('batch tables equal those of `lens`')

# 3. a unit that dies half-way and a surface that cannot be read: the batch goes on, lists them, and a second call makes only what is missing
bad = os.path.join(T, 'B', 'k09.tifxyz'); shutil.copytree(os.path.join(T, 'B', 'k00.tifxyz'), bad); open(os.path.join(bad, 'z.tif'), 'w').write('not a picture')
mb = os.path.join(T, 'b.json'); json.dump([B], open(mb, 'w')); o = os.path.join(T, 'stopped'); stop = 'synthetic_B__lens__k01_tifxyz'
r = call(mb, o, env=dict(SEAMVIEW_BATCH_TEST_STOP=stop)); F = list(csv.DictReader(open(os.path.join(o, 'failures.csv'))))
assert r.returncode == 2 and sorted(f['unit'] for f in F) == [stop, 'synthetic_B__lens__k09_tifxyz'], (r.stdout, F)
assert '2 done, 0 kept' in r.stdout and len(json.load(open(os.path.join(o, 'summary.json')))['meshes']) == 2
shutil.rmtree(bad); done = {f: os.path.getmtime(os.path.join(o, 'units', f)) for f in os.listdir(os.path.join(o, 'units')) if f.endswith('.done.json')}
r = call(mb, o); assert r.returncode == 0 and '1 done, 2 kept' in r.stdout, r.stdout
assert all(os.path.getmtime(os.path.join(o, 'units', f)) == t for f, t in done.items())
for f in ('windings.csv', 'scroll.json'): assert rd(os.path.join(o, 'synthetic_B', 'lens', f)) == rd(os.path.join(o1, 'synthetic_B', 'lens', f)), f
assert list(csv.reader(open(os.path.join(o, 'failures.csv')))) == [['unit', 'kind', 'reason']]
print('stopped unit and unreadable surface: listed, the rest finished; second call made 1 unit, kept 2, and the tables equal an uninterrupted run')

# 4. a changed input is made again
p = os.path.join(T, 'B', 'k02.tifxyz', 'meta.json'); open(p, 'a').write('\n'); r = call(mb, o); assert '1 done, 2 kept' in r.stdout, r.stdout; print('a changed input file: that unit is made again')

# 5. the deny-list: the numbers of the Grand Prize scrolls, in several spellings; none is worked on by default
deny = os.path.join(ROOT, 'batch_denylist.sha256'); NUMS = (125, 191, 211, 257, 268, 358, 800, 813, 826, 1203, 1218, 1447, 1545)
assert sum(len(l.split()[0]) == 64 for l in open(deny) if not l.startswith('#')) == len(NUMS)
for n in NUMS:
    for name in ('PHerc. %04d' % n, 'pherc%d' % n, 'P.Herc. %d' % n, 'data/PHerc_%04d/segments' % n):
        assert batch.denied([dict(name=name, slug='s')], [], deny) == [name], name
assert batch.denied([dict(name='PHerc. 0139', slug='s'), dict(name='PHerc. 0172', slug='t'), dict(name='synthetic', slug='u')], [], deny) == []
assert batch.denied([dict(name='a scroll', slug='s')], [dict(slug='s', paths=['/data/PHerc%d/segments/x' % NUMS[0]])], deny) == ['a scroll']      # the name hides it, the path does not
md = os.path.join(T, 'd.json'); json.dump([dict(B, name='PHerc. %04d' % NUMS[3])], open(md, 'w')); od = os.path.join(T, 'denied')
r = call(md, od); assert r.returncode == 3 and 'REFUSED' in r.stdout and not os.path.exists(od), r.stdout
assert call(md, od, '--allow-denied', '--list').returncode == 0
print('deny-list: %d scrolls refused in every spelling tried; --allow-denied overrides' % len(NUMS))
shutil.rmtree(T); print('ok')
