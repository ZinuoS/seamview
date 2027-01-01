#!/usr/bin/env python3
"""bf_score.py : the locked scorer of the blank-face control. PHerc. 0139, reader-v3, 9.362 um scan.

  python3 bf_score.py rehearse   the same arithmetic on the three development windings of stage A1; no signature; writes nothing
  python3 bf_score.py score      once, after Zinuo Shi has signed REGISTRATION_blankface.md

score refuses: without SIGNED_BY_ASH.txt carrying the sha256 of the registration; if the registration still holds an unfilled
value; if any file differs from the registration's manifest; if rowcal.py differs from the hash in REGISTRATION_rowcal.md;
if results/HELDOUT.json exists. It reads no map before those checks have passed. It was tested on synthetic maps only."""
import hashlib, json, os, re, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); FA = os.path.join(os.path.dirname(HERE), '2026-12-27-false-alarm')
REG, SIG, OUT, LOG, VAL = (os.path.join(HERE, p) for p in ('REGISTRATION_blankface.md', 'SIGNED_BY_ASH.txt', 'results/HELDOUT.json', 'results/RUN_LOG.txt', 'STAGE_A_VALUES.json'))
SPLIT_SHA = 'afc69e150d661e84fe50ecd8913e4c6ec1f698e8dd1f5067006179c60b580e47'
NEED = ['SPEC.md', 'bf_arms.py', 'bf_core.py', 'bf_score.py', 'pre/spacing.json', 'pre/NBR_HASHES.txt', 'split_copy.json', 'STAGE_A_VALUES.json', 'stageA/HASHES_stageA.txt', '../2026-12-27-false-alarm/rowcal.py']


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def listed(path, base):
    """Check every 'hash  name' line of a list file against the files beside base. Returns the names."""
    names = []
    for line in open(path):
        m = re.match(r'^([0-9a-f]{64})  (\S+)$', line.strip())
        if not m: continue
        p = os.path.join(base, m.group(2))
        if not os.path.exists(p) or sha(p) != m.group(1): sys.exit('VOID: %s differs from %s. No map was read.' % (m.group(2), os.path.basename(path)))
        names.append(m.group(2))
    return names


def gate():
    if not os.path.exists(SIG): sys.exit('REFUSED: no SIGNED_BY_ASH.txt. Nothing was read.')
    if not os.path.exists(REG): sys.exit('REFUSED: no REGISTRATION_blankface.md (stage A has not filled it). Nothing was read.')
    if sha(REG) not in open(SIG).read(): sys.exit('REFUSED: SIGNED_BY_ASH.txt does not carry the sha256 of REGISTRATION_blankface.md. Nothing was read.')
    text = open(REG).read()
    if re.search(r'\{\{[A-Z0-9_]+\}\}', text): sys.exit('REFUSED: the registration still holds an unfilled value. Nothing was read.')
    man = re.findall(r'^([0-9a-f]{64})  (\S+)$', text, re.M); got = {p: h for h, p in man}
    miss = [p for p in NEED if p not in got]
    if miss: sys.exit('REFUSED: the manifest in the registration lacks: %s. Nothing was read.' % ', '.join(miss))
    for h, p in man:
        q = os.path.join(HERE, p)
        if not os.path.exists(q) or sha(q) != h: sys.exit('VOID: %s differs from the manifest. No map was read.' % p)
    rr = re.findall(r'^([0-9a-f]{64})  rowcal\.py$', open(os.path.join(FA, 'REGISTRATION_rowcal.md')).read(), re.M)
    if len(rr) != 1 or rr[0] != sha(os.path.join(FA, 'rowcal.py')): sys.exit('VOID: rowcal.py is not the file registered on 27 Dec. No map was read.')
    if sha(os.path.join(HERE, 'split_copy.json')) != SPLIT_SHA: sys.exit('VOID: split_copy.json is not the split of 27 Dec. No map was read.')
    listed(os.path.join(HERE, 'pre/NBR_HASHES.txt'), os.path.join(HERE, 'pre')); listed(os.path.join(HERE, 'stageA/HASHES_stageA.txt'), os.path.join(HERE, 'stageA'))
    if os.path.exists(OUT): sys.exit('REFUSED: already scored (results/HELDOUT.json exists).')


def run(names, folder_of, check_b):
    import numpy as np
    sys.path.insert(0, HERE); import bf_core as C
    rc = C.rowcal(os.path.join(FA, 'rowcal.py')); V = json.load(open(VAL)); S = json.load(open(os.path.join(HERE, 'split_copy.json'))); laid = S['laid']
    sc = C.Scorer(rc, V['table']); o_kept = bool(V['o_kept']); nb = lambda w: np.load(os.path.join(HERE, 'pre', 'nbr', w + '.npz'))
    if check_b:
        for w in names:
            p = os.path.join(HERE, 'stageB', w + '.sha256')
            if not os.path.exists(p): sys.exit('VOID: no stageB/%s.sha256.' % w)
            have = listed(p, os.path.join(HERE, 'stageB')); want = ['W', 'R', 'X', 'Xp', 'Xb'] + (['H'] if w in V['h'] else []) + (['O'] if o_kept else [])
            lack = [a for a in want for f in ('%s__%s_58um.tif' % (w, a), '%s__%s_cov58um.tif' % (w, a)) if f not in have]
            if lack: sys.exit('VOID: stage B maps missing for %s: %s.' % (w, ', '.join(sorted(set(lack)))))
    cache = {}
    def get_w(n):
        if n not in cache:
            got = C.load_map(folder_of(n), n, 'W'); cache[n] = None if got is None else (got[0], tuple(int(v) for v in nb(n)['shape']))
        return cache[n]
    res = {}
    for w in names:
        maps = {a: C.load_map(folder_of(w), w, a) for a in ('W', 'H', 'O', 'R', 'X', 'Xp', 'Xb')}
        if maps['W'] is None: sys.exit('VOID: no W map for %s.' % w)
        if w not in V['h']: maps['H'] = None                       # dropped from arm H by the rule fixed before any map (pre/spacing.json)
        if not o_kept: maps['O'] = None
        res[w] = C.score_winding(sc, w, maps, nb(w), laid, get_w, dict(H=V['h'].get(w), O=V['T']))
    m = C.measures(res, names, o_kept); v, why = C.verdict(m, o_kept)
    keys = ['flag_W', 'Wt_at_10', 'flag_Wt', 'flag_scored_H', 'U_H', 'flag_O', 'U_O', 'flag_R', 'rot_ratio', 'rot_across_excess', 'flag_X', 'flag_Xp', 'strip_stay', 'strip_follow_ratio', 'alone_own_H', 'alone_out_H', 'alone_in_H', 'own_unique_r2_H', 'removed_by_slid_H', 'removed_by_real_H']
    return C.clean(dict(verdict=v, reasons=why, windings=len(names), o_kept=o_kept, depth=C.depth_class(m), measures=m, intervals_95_over_windings=C.bootstrap(res, names, keys, o_kept),
                        patches_per_winding={w: {a: len(res[w].get(a, [])) for a in ('W', 'H', 'O', 'R', 'X')} for w in names}, marks=C.MARKS,
                        note='Rows in the output of one model. Nothing here says ink, and nothing is identified.'))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'rehearse':
        V = json.load(open(VAL)); print('REHEARSAL on development windings %s, seen in stage A: not a test' % ', '.join(V['a1']))
        print(json.dumps(run(V['a1'], lambda n: os.path.join(HERE, 'stageA'), False), indent=1))
    elif cmd == 'score':
        gate(); S = json.load(open(os.path.join(HERE, 'split_copy.json'))); held = [w for w in S['laid'] if w not in S['dev'] and w not in S['aside']]; dev = set(S['dev'])
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(LOG, 'a') as f: f.write('started, registration %s\n' % sha(REG))
        r = run(held, lambda n: os.path.join(HERE, 'stageA' if n in dev else 'stageB'), True); r['registration_sha256'] = sha(REG)
        json.dump(r, open(OUT + '.tmp', 'w'), indent=1); os.replace(OUT + '.tmp', OUT)
        with open(LOG, 'a') as f: f.write('wrote results/HELDOUT.json: %s\n' % r['verdict'])
        print(json.dumps(r, indent=1))
    else: sys.exit(__doc__)
