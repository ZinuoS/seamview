#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Checks the registered files against their hashes and computes the two registered results of 27 Dec 2026 again.

    python registrations/reproduce.py hashes     every file named in HASHES.sha256 that is in this repository; the registration texts are not, and are listed by hash
    python registrations/reproduce.py curl       the curl-against-ink test (about a minute), compared with its results file
    python registrations/reproduce.py rowcal     the row calibration check (about a minute), compared with its results file
    python registrations/reproduce.py all        the three lines above
    python registrations/reproduce.py offface    the off-face control of 30 Dec (several minutes), compared with its results file

This is a reproduction, not a second scoring: the registered code is imported unchanged, its lock is not touched,
nothing is written into the registration folders, and the numbers printed are compared with the files written by the
one registered run. Inputs are the 58 um copies of the organisers' ink prediction and the geometry tables shipped here.
Exit code 0 only if everything asked for matches."""
import hashlib, importlib, importlib.util, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CT = os.path.join(HERE, '2026-12-27-curl-test'); FA = os.path.join(HERE, '2026-12-27-false-alarm')
NOT_SHIPPED = ('rating/order.json', 'rating_key_DO_NOT_OPEN/key.csv')      # the rating files of the optional secondary test S3, which was never run
WITHHELD = ('2026-12-27-curl-test/REGISTRATION_curl_ink.md', '2026-12-27-curl-test/SIGNED_BY_ASH.txt', '2026-12-27-false-alarm/REGISTRATION_rowcal.md', '2026-12-27-false-alarm/SIGNED_BY_ASH.txt', 'join_continuity/registration.md')      # texts not included in this repository; their hashes are
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()


def worst(a, b, path=''):
    """Largest absolute difference between two nested results; strings and lengths must be equal."""
    if isinstance(a, dict): return max([worst(a[k], b[k], path + '/' + k) for k in a] + [0.0])
    if isinstance(a, (list, tuple)):
        if len(a) != len(b): raise SystemExit('DIFFERENT: %s has another length' % path)
        return max([worst(x, y, path + '/%d' % i) for i, (x, y) in enumerate(zip(a, b))] + [0.0])
    if isinstance(a, bool) or isinstance(a, str) or a is None:
        if a != b: raise SystemExit('DIFFERENT: %s is %r, recorded %r' % (path, a, b))
        return 0.0
    return abs(float(a) - float(b))


def hashes():
    """Every file named in HASHES.sha256 that is in this repository is checked. The texts of the registrations and the
    signature files are not included here; they are listed with the sha256 that a copy shown later must have."""
    bad = 0; n = 0; held = []
    for line in open(os.path.join(HERE, 'HASHES.sha256')):
        h, rel = line.split(None, 1); rel = rel.strip(); n += 1; p = os.path.join(HERE, rel)
        if not os.path.exists(p) and rel in WITHHELD: held.append((h, rel)); continue
        ok = os.path.exists(p) and sha(p) == h; bad += not ok
        if not ok: print('DIFFERENT:', rel)
    print('HASHES.sha256: %d files, %d checked here, %d not matching, %d not included in this repository' % (n, n - len(held), bad, len(held)))
    for h, rel in held: print('  not included, sha256 %s  %s' % (h, rel))
    if held: print('  the manifests inside the registration texts cannot be read here; every file they name is in HASHES.sha256 and was checked above (%s were never shipped)' % ', '.join(NOT_SHIPPED))
    return bad


def curl():
    sys.path.insert(0, os.path.join(CT, 'code')); R = importlib.import_module('run_curl_ink'); rec = json.load(open(os.path.join(CT, 'results', 'HELDOUT.json')))
    G = R.geom(); tabs = [R.table(G, w) for w in R.HELD]; got = json.loads(json.dumps(dict(H1=R.h1(tabs), S1=R.s1(G), S2=R.s2(G)), default=float)); w = worst(got, {k: rec[k] for k in got}); h = got['H1']
    print('curl against ink, held-out windings: verdict %s; T %+.4f, control mean %+.4f, effect %+.4f, p %.4f, %d squares on %d windings' % (h['verdict'], h['T'], h['null_mean'], h['effect'], h['p_one_sided'], h['patches'], h['windings']))
    print('largest difference from the recorded results/HELDOUT.json over H1, S1 and S2: %.2e' % w); return 0 if w < 1e-6 else 1


def rowcal():
    sys.path.insert(0, os.path.join(FA, 'code')); S = importlib.import_module('score_heldout'); rec = json.load(open(os.path.join(FA, 'results', 'HELDOUT.json')))
    split = json.load(open(os.path.join(CT, 'code', 'split.json'))); names = [w for w in split['heldout'] if w not in split['aside']]
    try: got = S.run(names, True); how = 'rowcal.py as registered'
    except IndexError:                                                    # SciPy 1.18 returns ordinal ranks as floats (1.15 to 1.17 return integers); the registered file indexes with them in its random-phase line
        sp = importlib.util.spec_from_file_location('rowcal', os.path.join(os.path.dirname(HERE), 'rowcal.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sys.modules['rowcal'] = m
        got = S.run(names, True); how = 'the rowcal.py at the top of the repository (one integer cast added; the registered file stops under this SciPy)'
    w = worst(got, rec); t, p = got['transposed'], got['as_published']
    print('row calibration, held-out windings, with %s: verdict %s; transposed %d patches, %.1f and %.1f per cent at nominal 10 and 1; as published %.0f, %.0f, %.0f per cent' % (how, got['verdict'], t['n'], 100 * t['exceed'][0], 100 * t['exceed'][1], *[100 * x for x in p['exceed']]))
    print('largest difference from the recorded results/HELDOUT.json: %.2e' % w); return 0 if w < 1e-6 else 1


def offface():
    """The off-face control: the maps are checked against the hash lists written where they were made, then the registered
    arithmetic (bf_score.run, imported unchanged) is run on them and compared with the one recorded result. One map is shipped
    packed (bz2); it is unpacked into a temporary folder and checked against its hash like the rest. Nothing is written here."""
    import bz2, shutil, tempfile
    OF = os.path.join(HERE, '2026-12-28-off-face'); B, A = os.path.join(OF, 'stageB'), os.path.join(OF, 'stageA'); rec = json.load(open(os.path.join(OF, 'results', 'HELDOUT.json')))
    S = json.load(open(os.path.join(OF, 'split_copy.json'))); dev = set(S['dev']); held = [w for w in S['laid'] if w not in dev and w not in S['aside']]; bad = n = 0; packed = {}
    for w in held:
        for line in open(os.path.join(B, w + '.sha256')):
            h, name = line.split(); q = os.path.join(B, name); n += 1
            if os.path.exists(q): ok = sha(q) == h
            elif os.path.exists(q + '.bz2'): data = bz2.decompress(open(q + '.bz2', 'rb').read()); ok = hashlib.sha256(data).hexdigest() == h; packed[name] = data
            else: ok = False
            bad += not ok
            if not ok: print('DIFFERENT:', name)
    want = {l.split()[1]: l.split()[0] for l in open(os.path.join(A, 'HASHES_stageA.txt')) if re.match(r'^[0-9a-f]{64}  \S+$', l.strip())}
    for name in sorted(os.listdir(A)):
        if name.endswith('.tif'): n += 1; ok = sha(os.path.join(A, name)) == want.get(name); bad += not ok
    print('off-face control: %d map and record files checked against the hash lists, %d not matching' % (n, bad))
    if bad: return 1
    with tempfile.TemporaryDirectory() as tmp:
        moved = {name[:4] for name in packed}
        for name, data in packed.items(): open(os.path.join(tmp, name), 'wb').write(data)
        for w in moved:
            for name in os.listdir(B):
                if name.startswith(w + '__') and name.endswith('.tif'): shutil.copy(os.path.join(B, name), os.path.join(tmp, name))
        sys.path.insert(0, OF); R = importlib.import_module('bf_score')
        got = json.loads(json.dumps(R.run(held, lambda k: A if k in dev else tmp if k in moved else B, False)))
    w = worst(got, rec); m = got['measures']
    print('off-face control, %d held-out windings: verdict %s; W flagged %.3f; turned W %.1f and %.1f per cent at nominal 10 and 1; rotation ratio %.3f; strips %.3f and %.3f; slid control %.3f and %.3f; U %.4f (H) and %.4f (O)' % (got['windings'], got['verdict'], m['flag_W'], 100 * m['Wt_at_10'], 100 * m['flag_Wt'], m['rot_ratio'], m['strip_stay'], m['strip_follow_ratio'], m['removed_by_slid_H'], m['removed_by_slid_O'], m['U_H'], m['U_O']))
    print('largest difference from the recorded results/HELDOUT.json: %.2e' % w); return 0 if w < 1e-6 else 1


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c not in ('hashes', 'curl', 'rowcal', 'all', 'offface'): sys.exit(__doc__)
    sys.dont_write_bytecode = True; bad = 0
    for name, f in (('hashes', hashes), ('curl', curl), ('rowcal', rowcal)):
        if c in (name, 'all'): bad += f()
    if c == 'offface': bad += offface()
    sys.exit(1 if bad else 0)
