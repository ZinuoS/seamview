#!/usr/bin/env python3
"""Held-out check of the rowcal table. Refuses without a signature.
   python3 code/score_heldout.py rehearse   the same arithmetic on the development windings, no signature, writes nothing
   python3 code/score_heldout.py score      once, after signing"""
import os, sys, json, hashlib, re
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CT = os.path.join(os.path.dirname(HERE), '2026-12-27-curl-test'); REG, SIG, OUT = (os.path.join(HERE, p) for p in ('REGISTRATION_rowcal.md', 'SIGNED_BY_ASH.txt', 'results/HELDOUT.json'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()


def gate():
    if not os.path.exists(SIG): sys.exit('REFUSED: no SIGNED_BY_ASH.txt. Nothing was read.')
    if sha(REG) not in open(SIG).read(): sys.exit('REFUSED: SIGNED_BY_ASH.txt does not carry the hash of REGISTRATION_rowcal.md. Nothing was read.')
    m = re.findall(r'^([0-9a-f]{64})  (\S+)$', open(REG).read(), re.M)
    if len(m) != 5: sys.exit('REFUSED: the manifest in the registration is incomplete.')
    for h, p in m:
        if sha(os.path.join(HERE, p)) != h: sys.exit('VOID: %s differs from the manifest. Nothing was read.' % p)
    if os.path.exists(OUT): sys.exit('REFUSED: already scored.')


def run(names, check):
    sys.path[:0] = [HERE, CT + '/code']; import rowcal as rc; from curlink import load_ink
    man = {w['name']: w for w in json.load(open(CT + '/inputs/ink_manifest.json'))['W']}; f = rc.TABLE[('narrow', 20)]; T, R, C, MI = [], [], [], []; rng = np.random.default_rng(20261227)
    for w in names:
        p = CT + '/inputs/ink/%s.jpg' % w
        if check and sha(p) != man[w]['sha256']: sys.exit('VOID: picture of %s differs from the manifest.' % w)
        x, v = load_ink(p); B, mm = rc.to_blocks(x, v, man[w]['h'] * 0.18724 / x.shape[0]); flt = rc.Filter(int(round(20 / mm)), mm, rc.band('narrow'))
        g = lambda X: rc.measure(X, mm, 20, flt); pv = lambda q: rc.cond_p([r['M'] for r in q], [r['sd'] for r in q], f) if q else np.zeros(0)
        t, r = g(B.T), g(B); T.append(pv(t)); R.append(pv(r)); MI.append([k['mean'] for k in t]); C.append(np.concatenate([pv(g(rc.phase_surrogate(B, rng))) for _ in range(5)]))
    ex = lambda L: [round(float((np.concatenate(L) <= q).mean()), 4) for q in (.1, .01, .001)]
    b = np.random.default_rng(139); n = len(names); ci = lambda L: np.quantile([ex([L[i] for i in b.integers(0, n, n)]) for _ in range(1000)], [.025, .975], 0).round(4).tolist()
    t, m = np.concatenate(T), np.concatenate(MI); th = np.digitize(m, np.quantile(m, [1 / 3, 2 / 3])); e = ex(T); nt = len(t)
    verdict = 'VOID' if nt < 100 else 'PASS' if .05 <= e[0] <= .16 and e[1] <= .03 else 'MISS'
    return dict(verdict=verdict, windings=n, transposed=dict(n=nt, exceed=e, ci=ci(T), by_mean_ink_third_at_10=[round(float((t[th == k] <= .1).mean()), 4) for k in range(3)]),
                random_phase=dict(n=int(sum(map(len, C))), exceed=ex(C)), as_published=dict(n=int(sum(map(len, R))), exceed=ex(R), ci=ci(R)))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''; S = json.load(open(CT + '/code/split.json'))
    if cmd == 'rehearse': print('REHEARSAL on development windings, the ones the table was made from: not a test'); print(json.dumps(run(S['dev'], True), indent=1))
    elif cmd == 'score':
        gate(); names = [w for w in S['heldout'] if w not in S['aside']]; r = run(names, True); json.dump(r, open(OUT, 'w'), indent=1); print(json.dumps(r, indent=1))
    else: sys.exit(__doc__)
