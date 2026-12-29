#!/usr/bin/env python3
"""End-to-end test of the registered pipeline on synthetic rolls. No scroll data. About 3 minutes.
    python code/tests/test_synth.py
Three rolls of 16 windings, each run through geom -> (refusals) -> score -> score-rating in its own temporary folder:
  planted: the ink is weak where that winding's own bumps are strong        -> PASS expected
  none:    bumps and ink strength unrelated                                 -> MISS expected
  shared:  both follow one map of position shared by all windings           -> not PASS expected (the far-winding control absorbs it)
Also checked: the scorer refuses without a signature, with a wrong signature, after a file is changed, and a second time."""
import os, sys, json, csv, shutil, subprocess, tempfile, hashlib
import numpy as np, tifffile
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.dirname(HERE); sys.path.insert(0, CODE)
import curlink as cl

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def run(root, *a): return subprocess.run([sys.executable, os.path.join(root, 'code', 'run_curl_ink.py'), *a], capture_output=True, text=True)

def build(root, mode):
    os.makedirs(os.path.join(root, 'inputs', 'ink')); shutil.copytree(CODE, os.path.join(root, 'code'), ignore=shutil.ignore_patterns('tests', '__pycache__', 'explore*'))
    Ps, inks, valids, cell = cl.synth_roll(n_wind=16, mode=mode, seed=11); names = ['w%03d' % (116 - i) for i in range(16)]; seg = os.path.join(root, 'segments')
    Ps = dict(zip(names, Ps.values())); inks = dict(zip(names, inks.values())); valids = dict(zip(names, valids.values()))
    twin = 'w099'; rng = np.random.default_rng(5)                         # a second trace of w110: the same sheet with its own small bumps, and a noisier picture
    from scipy.ndimage import gaussian_filter
    from scipy.ndimage import zoom
    def env(shape):
        e = gaussian_filter(rng.normal(size=shape), 28, mode='wrap'); return (e - e.min()) / (e.max() - e.min())
    P = Ps['w110'].copy(); th = np.arctan2(P[..., 1], P[..., 0]); E = env(th.shape); d = 0.06 * (0.1 + 3 * E ** 2) * gaussian_filter(rng.normal(size=th.shape), 5) * 17
    P[..., 0] += d * np.cos(th); P[..., 1] += d * np.sin(th)
    S = E if mode == 'planted' else env(th.shape); h, w = inks['w110'].shape; Sp = zoom(S, (h / S.shape[0], w / S.shape[1]), order=1); Sp = np.pad(Sp, ((0, max(0, h - Sp.shape[0])), (0, max(0, w - Sp.shape[1]))), mode='edge')[:h, :w]
    Ps[twin] = P; valids[twin] = valids['w110']
    inks[twin] = np.where(valids[twin], np.clip(np.nan_to_num(inks['w110']) * np.clip(1 - 2.7 * Sp ** 2, 0.03, 1) + 40 * np.abs(gaussian_filter(rng.normal(size=(h, w)), 2.0)) * 6, 0, 255), np.nan).astype(np.float32)
    for n in Ps:
        d = os.path.join(seg, '2026-%s_x' % n, 'mesh', 'a.tifxyz'); os.makedirs(d); V = (Ps[n] / cl.MM_PER_VOXEL).astype(np.float32)
        for i, c in enumerate('xyz'): tifffile.imwrite(os.path.join(d, c + '.tif'), V[..., i])
        json.dump(dict(scale=[0.05, 0.05]), open(os.path.join(d, 'meta.json'), 'w'))
        a = np.where(valids[n], 60 + np.nan_to_num(inks[n]) * 195 / 255, 0).astype(np.uint8); Image.fromarray(a).save(os.path.join(root, 'inputs', 'ink', n + '.jpg'), quality=92)
    json.dump(dict(laid=names, aside={twin: 'w110'}, dev=[], heldout=names + [twin]), open(os.path.join(root, 'code', 'split.json'), 'w'))
    pr = json.load(open(os.path.join(CODE, 'params.json'))); pr.update(n_perm=1000, boot=200, pairs=[['w110', twin]], rating_min_rated=60); json.dump(pr, open(os.path.join(root, 'code', 'params.json'), 'w'))
    with open(os.path.join(root, 'inputs', 'seams_registered.csv'), 'w') as f:
        f.write('join,r\n'); [f.write('%s|%s,%.3f\n' % (a, b, rng.uniform(-.2, .7))) for a, b in zip(names[:-1], names[1:])]
    r = run(root, 'geom', seg); assert r.returncode == 0, r.stderr
    r = subprocess.run([sys.executable, os.path.join(root, 'code', 'rating_draw.py')], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    files = ['code/curlink.py', 'code/run_curl_ink.py', 'code/params.json', 'code/split.json', 'inputs/geom.json', 'inputs/seams_registered.csv', 'inputs/ink', 'rating_key_DO_NOT_OPEN/key.csv']
    sys.path.insert(0, os.path.join(root, 'code'))
    man = '\n'.join('%s  %s' % ((sha(os.path.join(root, f)) if os.path.isfile(os.path.join(root, f)) else dir_digest(os.path.join(root, f))), f) for f in files)
    open(os.path.join(root, 'REGISTRATION_curl_ink.md'), 'w').write('synthetic registration\n<!-- MANIFEST START -->\n' + man + '\n<!-- MANIFEST END -->\n')

def dir_digest(d):
    h = hashlib.sha256()
    for f in sorted(os.listdir(d)):
        if f.startswith('.'): continue
        h.update(f.encode()); h.update(sha(os.path.join(d, f)).encode())
    return h.hexdigest()

out = {}
for mode in ('planted', 'none', 'shared'):
    with tempfile.TemporaryDirectory() as root:
        build(root, mode); reg = os.path.join(root, 'REGISTRATION_curl_ink.md'); sig = os.path.join(root, 'SIGNED_BY_ASH.txt'); res = os.path.join(root, 'results', 'HELDOUT.json')
        if mode == 'planted':
            r = run(root, 'score'); assert r.returncode != 0 and 'REFUSED' in r.stderr and not os.path.exists(res), 'must refuse with no signature'
            open(sig, 'w').write('signed ' + '0' * 64); r = run(root, 'score'); assert r.returncode != 0 and 'REFUSED' in r.stderr and not os.path.exists(res), 'must refuse a wrong hash'
            open(sig, 'w').write('I sign ' + sha(reg)); p = os.path.join(root, 'code', 'params.json'); keep = open(p).read(); open(p, 'w').write(keep.replace('"pass_p": 0.01', '"pass_p": 0.5'))
            r = run(root, 'score'); assert r.returncode != 0 and 'VOID' in r.stderr and not os.path.exists(res), 'must refuse when a file was changed after signing'; open(p, 'w').write(keep)
            r = run(root, 'score-rating'); assert r.returncode != 0 and 'No rating' in r.stderr
            print('refusals: no signature, wrong signature, changed file: all refused, nothing scored')
        open(sig, 'w').write('I, the test, sign ' + sha(reg)); r = run(root, 'score'); assert r.returncode == 0, r.stderr + r.stdout
        d = json.load(open(res)); h = d['H1']; out[mode] = h['verdict']
        print('%-8s verdict %-5s T %+.3f control %+.3f effect %+.3f p %.4f patches %d | S1 rho %+.2f | S2 %s' % (mode, h['verdict'], h['T'], h['null_mean'], h['effect'], h['p_one_sided'], h['patches'], d['S1']['beside_seam']['rho'], {k: (round(v['rho'], 2) if v.get('rho') is not None else None, v.get('n'), v.get('p_one_sided')) for k, v in d['S2'].items()}))
        s2 = d['S2']['w110|w099']
        if mode == 'planted': assert s2['rho'] < -0.3 and s2['p_one_sided'] < 0.05, s2
        if mode == 'none': assert s2['p_one_sided'] > 0.05, s2
        r = run(root, 'score'); assert r.returncode != 0 and 'scored already' in r.stderr, 'must refuse a second scoring'
        key = list(csv.DictReader(open(os.path.join(root, 'rating_key_DO_NOT_OPEN', 'key.csv')))); rng = np.random.default_rng(3)
        with open(os.path.join(root, 'rating', 'ratings_ash.csv'), 'w') as f:                # a made-up rater who sees less where curl is high (planted) or rates by patch at random
            f.write('id,rating,trial_index,rt_ms,rated_at\n'); base = {}
            for k in key:
                b = base.setdefault(k['patch_uid'], (2 - int(k['tercile']) if mode == 'planted' else int(rng.integers(0, 4))) + int(rng.integers(0, 2)))
                f.write('%s,%d,%s,900,x\n' % (k['id'], b, k['trial']))
        r = run(root, 'score-rating'); assert r.returncode == 0, r.stderr; s3 = json.load(open(os.path.join(root, 'results', 'RATING.json')))
        print('         S3 rating: r %+.3f p %.4f, retest %.2f, %d patches' % (s3['test']['r'], s3['test']['p_one_sided'], s3['retest_spearman'], s3['rated_patches']))
        if mode == 'planted': assert s3['test']['p_one_sided'] < 0.01 and s3['test']['r'] < -0.5
        else: assert s3['test']['p_one_sided'] > 0.01
assert out['planted'] == 'PASS', out; assert out['none'] == 'MISS', out; assert out['shared'] != 'PASS', out
print('all synthetic end-to-end tests passed:', out)
