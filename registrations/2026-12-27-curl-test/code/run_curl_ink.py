#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Registered test: does the curl of the traced surface go with a weaker row pattern in the organisers' published ink prediction?

    python code/run_curl_ink.py verify            check every file against the manifest inside the registration
    python code/run_curl_ink.py dev               development windings only (ink of no other winding is read)
    python code/run_curl_ink.py dryrun            held-out GEOMETRY with fake ink and scrambled seam values: a rehearsal, its numbers mean nothing
    python code/run_curl_ink.py score             THE DECIDING RUN. Refuses unless SIGNED_BY_ASH.txt holds the registration's sha256. Runs once.
    python code/run_curl_ink.py score-rating      S3, the blind rating, if rating/ratings_ash.csv exists. Same signature. Runs once.
    python code/run_curl_ink.py geom SEGMENTS     rebuild inputs/geom.json from the public meshes (needs tifffile). Geometry and valid masks only.

Nothing here identifies any character. "ink" means the organisers' published ink prediction."""
import sys, os, json, csv, glob, hashlib, re, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import curlink as cl

REG = os.path.join(ROOT, 'REGISTRATION_curl_ink.md'); SIG = os.path.join(ROOT, 'SIGNED_BY_ASH.txt')
RES = os.path.join(ROOT, 'results'); INP = os.path.join(ROOT, 'inputs')
PR = json.load(open(os.path.join(HERE, 'params.json'))); SPLIT = json.load(open(os.path.join(HERE, 'split.json')))
LAID = SPLIT['laid']; DEV = [w for w in SPLIT['dev'] if w in LAID]; HELD = [w for w in SPLIT['heldout'] if w in LAID]


# ---------------------------------------------------------------- the lock
def manifest_from_registration():
    t = open(REG, encoding='utf-8').read(); m = re.search(r'<!-- MANIFEST START -->(.*?)<!-- MANIFEST END -->', t, re.S)
    if not m: sys.exit('the registration holds no manifest')
    return [(l.split()[0], l.split(None, 1)[1].strip()) for l in m.group(1).splitlines() if re.match(r'^[0-9a-f]{64}\s', l)]


def dir_digest(d):
    h = hashlib.sha256()
    for f in sorted(os.listdir(d)):
        if f.startswith('.'): continue
        h.update(f.encode()); h.update(cl.sha256(os.path.join(d, f)).encode())
    return h.hexdigest()


def verify(quiet=False):
    bad = []
    for h, rel in manifest_from_registration():
        p = os.path.join(ROOT, rel)
        got = (dir_digest(p) if os.path.isdir(p) else cl.sha256(p)) if os.path.exists(p) else 'missing'
        if got != h: bad.append((rel, got[:12], h[:12]))
    if not quiet: print('manifest: %d entries, %d not matching' % (len(manifest_from_registration()), len(bad)), *bad, sep='\n')
    return bad


def require_signature():
    """The held-out half is not scored unless Ash has put the registration's hash in SIGNED_BY_ASH.txt herself."""
    h = cl.sha256(REG)
    if not os.path.exists(SIG) or h not in open(SIG, encoding='utf-8', errors='replace').read():
        sys.exit('REFUSED. The held-out windings are scored only after Ash signs.\n'
                 'SIGNED_BY_ASH.txt must exist beside the registration and contain its sha256:\n  %s\nSee RUN.md. Nothing was read or scored.' % h)
    bad = verify(quiet=True)
    if bad: sys.exit('VOID. Files differ from the manifest in the signed registration: %s\nNothing was scored.' % bad)
    return h


# ---------------------------------------------------------------- tables
def geom():
    return json.load(open(os.path.join(INP, 'geom.json')))


def ink_path(w): return os.path.join(INP, 'ink', w + '.jpg')


def fake_ink(w, seed=5):
    """Smoothed noise on the real valid mask. Used by the rehearsal only."""
    from scipy.ndimage import gaussian_filter
    v = cl.load_valid_only(ink_path(w)); rng = np.random.default_rng(seed + int(w[1:]))
    x = np.clip(gaussian_filter(rng.normal(size=v.shape), 3) * 400 + 60, 0, 255).astype(np.float32)
    return np.where(v, x, np.nan), v


def table(G, w, key='p10', ink_loader=cl.load_ink, rows=None):
    g = G['windings'][w]; rows = g[key] if rows is None else rows
    ink, v = ink_loader(ink_path(w)) if ink_loader is cl.load_ink else ink_loader(w)
    m = cl.ink_measures(ink, v, g['H'], g['W'], rows, gap_mm=PR['gap_mm'], cell=G['cell'])
    use = np.array([r['use'] for r in rows]); f = lambda k: np.array([np.nan if r[k] is None else r[k] for r in rows], float)
    t = dict(name=w, use=use, c=np.where(use, f('curl_deg'), np.nan), stretch=f('stretch'), z=f('z_mm'), u=f('u_frac'), u_frac=f('u_frac'), u_mm=f('u_mm'),
             a=np.array([r['a'] for r in rows]), b=np.array([r['b'] for r in rows]))
    for k in ('q_mean', 'q_con', 'q_coh', 'q_coh_t'): t[k] = np.where(use, np.array([x[k] for x in m], float), np.nan)
    t['q'] = t[PR['measure']]
    return t


def h1(tabs, n_perm=None, boot=None):
    pos = [LAID.index(t['name']) for t in tabs]
    r = cl.winding_test(tabs, pos, 'q', n_perm=n_perm or PR['n_perm'], min_apart=PR['min_apart'], tol_mm=PR['match_tol_mm'], seed=PR['seed'], boot=PR['boot'] if boot is None else boot)
    r['effect'] = r['T'] - r['null_mean']; r['quintile_gap'] = cl.quintile_gap(tabs, 'q')
    r['windings_with_6'] = int(sum((np.isfinite(t['q']) & np.isfinite(t['c'])).sum() >= 6 for t in tabs))
    r['control_transposed'] = {k: v for k, v in cl.winding_test(tabs, pos, 'q_coh_t', n_perm=min(1000, n_perm or PR['n_perm']), min_apart=PR['min_apart'], tol_mm=PR['match_tol_mm'], seed=PR['seed'], boot=0).items() if k in ('T', 'null_mean', 'p_one_sided')}
    r['other_measures'] = {k: cl.partial_stat(tabs, k)[0] for k in ('q_con', 'q_mean')}
    if r['windings_with_6'] < PR['void_min_windings'] or r['patches'] < PR['void_min_patches']: r['verdict'] = 'VOID'
    elif r['p_one_sided'] <= PR['pass_p'] and r['effect'] <= PR['pass_effect']: r['verdict'] = 'PASS'
    elif r['p_one_sided'] <= PR['weak_p']: r['verdict'] = 'WEAK'
    else: r['verdict'] = 'MISS'
    return r


def s1(G, scramble=False):
    rows = list(csv.DictReader(open(os.path.join(INP, 'seams_registered.csv'))))
    r = np.array([float(x['r']) for x in rows]); names = [x['join'] for x in rows]
    if scramble: r = np.random.default_rng(99).permutation(r)
    near = np.array([G['seams'][n]['curl_seam'] if G['seams'][n]['curl_seam'] is not None else np.nan for n in names], float)
    far = np.array([G['seams'][n]['curl_far'] if G['seams'][n]['curl_far'] is not None else np.nan for n in names], float)
    return dict(beside_seam=cl.seam_test(r, near, seed=PR['seed']), control_far_edges=cl.seam_test(r, far, seed=PR['seed']), seams=len(names))


def s2(G, ink_loader=cl.load_ink):
    out = {}
    for k, pr in G['pairs'].items():
        A, B = k.split('|')
        if pr is None: out[k] = dict(note='the two traces do not lie together'); continue
        ta = table(G, A, ink_loader=ink_loader, rows=pr['rows_a']); tb = table(G, B, ink_loader=ink_loader, rows=pr['rows_b'])
        ok = ta['use'] & tb['use'] & (np.array(pr['same_frac']) >= PR['pair_same_frac']) & (np.array(pr['ident_frac']) <= PR['pair_ident_frac'])
        na, nb = int(ta['a'].max()) + 1, int(ta['b'].max()) + 1; dq = np.full((na, nb), np.nan); dc = np.full((na, nb), np.nan)
        m = PR['pair_measure']; dq[ta['a'][ok], ta['b'][ok]] = (ta[m] - tb[m])[ok]; dc[ta['a'][ok], ta['b'][ok]] = (ta['c'] - tb['c'])[ok]
        out[k] = dict(cl.paired_trace_test(dq, dc), patches_usable=int(ok.sum()), republished_share=float(np.mean(np.array(pr['ident_frac']) > PR['pair_ident_frac'])))
    return out


def holm(ps):
    """Holm-adjusted p values for the secondary tests that were run."""
    names = [k for k, v in ps.items() if v is not None]; order = sorted(names, key=lambda k: ps[k]); adj, run = {}, 0.0
    for i, k in enumerate(order): run = max(run, min(1.0, (len(order) - i) * ps[k])); adj[k] = run
    return adj


def jdump(o, path):
    def c(x):
        if isinstance(x, dict): return {str(k): c(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)): return [c(v) for v in x]
        if isinstance(x, (np.floating, float)): return None if not np.isfinite(x) else float(x)
        if isinstance(x, (np.integer,)): return int(x)
        if isinstance(x, np.bool_): return bool(x)
        return x
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(c(o), open(path, 'w'), indent=1)


# ---------------------------------------------------------------- commands
def cmd_dev():
    G = geom(); tabs = [table(G, w) for w in DEV]; r = h1(tabs)
    r['set'] = 'DEVELOPMENT ONLY'; r['windings_used'] = DEV
    jdump(r, os.path.join(RES, 'DEV.json')); print(json.dumps({k: v for k, v in r.items() if k != 'windings_used'}, indent=1, default=float))


def cmd_dryrun():
    G = geom(); tabs = [table(G, w, ink_loader=fake_ink) for w in HELD]
    r = dict(note='REHEARSAL. Fake ink (smoothed noise on the real valid masks) and scrambled seam values. The numbers mean nothing.',
             H1=h1(tabs, n_perm=300, boot=100), S1=s1(G, scramble=True), S2=s2(G, ink_loader=fake_ink))
    jdump(r, os.path.join(RES, 'DRYRUN.json')); print(json.dumps(r, indent=1, default=lambda o: None if isinstance(o, float) and not np.isfinite(o) else float(o)))


def cmd_score():
    out = os.path.join(RES, 'HELDOUT.json')
    if os.path.exists(out): sys.exit('REFUSED. The held-out windings were scored already (%s). They are scored once.' % out)
    h = require_signature(); t0 = time.time(); G = geom()
    os.makedirs(RES, exist_ok=True); open(os.path.join(RES, 'SCORING_STARTED.txt'), 'a').write(time.strftime('%Y-%m-%d %H:%M:%S UTC\n', time.gmtime()))
    tabs = [table(G, w) for w in HELD]; H1 = h1(tabs); S1 = s1(G); S2 = s2(G)
    ps = dict(S1=S1['beside_seam']['p_one_sided'], S2=(S2.get('w041|w042') or {}).get('p_one_sided'))
    r = dict(registration_sha256=h, signed=open(SIG, encoding='utf-8', errors='replace').read().strip()[:400], scored_utc=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
             windings=HELD, params=PR, H1=H1, S1=S1, S2=S2, secondary_p=ps, secondary_p_holm_without_S3=holm(ps), seconds=round(time.time() - t0, 1),
             per_winding=[dict(name=t['name'], patches=int((np.isfinite(t['q']) & np.isfinite(t['c'])).sum())) for t in tabs])
    jdump(r, out); print('PRIMARY VERDICT: %s   T %+.4f, control mean %+.4f, effect %+.4f, p %.4f, %d patches on %d windings' % (H1['verdict'], H1['T'], H1['null_mean'], H1['effect'], H1['p_one_sided'], H1['patches'], H1['windings']))
    print('S1 seams: rho %+.3f (n %d), p %.4f; far edges %+.3f' % (S1['beside_seam']['rho'], S1['beside_seam']['n'], S1['beside_seam']['p_one_sided'], S1['control_far_edges']['rho']))
    print('S2 two traces of one sheet:', json.dumps(S2, default=float)); print('written', out)


def cmd_score_rating():
    out = os.path.join(RES, 'RATING.json'); rf = os.path.join(ROOT, 'rating', 'ratings_ash.csv')
    if os.path.exists(out): sys.exit('REFUSED. The rating was scored already (%s).' % out)
    if not os.path.exists(rf): sys.exit('No rating/ratings_ash.csv. S3 is not run.')
    h = require_signature()
    key = {r['id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'rating_key_DO_NOT_OPEN', 'key.csv')))}
    rat = [r for r in csv.DictReader(open(rf)) if r.get('rating', '') != '']
    by = {}
    for r in rat:
        if r['id'] in key: by.setdefault(key[r['id']]['patch_uid'], []).append(float(r['rating']))
    uid = sorted(by); K = {k['patch_uid']: k for k in key.values()}
    rating = np.array([np.mean(by[u]) for u in uid]); crank = np.array([float(K[u]['curl_rank_in_winding']) for u in uid]); wind = np.array([K[u]['winding'] for u in uid]); terc = np.array([int(K[u]['tercile']) for u in uid])
    rep = [(v[0], v[1]) for v in by.values() if len(v) >= 2]; retest = cl._spearman(np.array([a for a, b in rep]), np.array([b for a, b in rep]))[0] if len(rep) >= 5 else np.nan
    res = dict(registration_sha256=h, rated_patches=len(uid), repeats=len(rep), retest_spearman=retest, exact_agreement=float(np.mean([a == b for a, b in rep])) if rep else None,
               mean_rating_by_tercile={['low', 'middle', 'high'][t]: float(rating[terc == t].mean()) for t in (0, 1, 2) if (terc == t).any()})
    if len(uid) < PR['rating_min_rated'] or not np.isfinite(retest) or retest < PR['rating_min_retest']: res['verdict'] = 'VOID (too few ratings, or the two passes over the repeated patches do not agree)'
    else:
        res['test'] = cl.rating_test(rating, crank, wind, seed=PR['seed'])
        G = geom(); q = {}
        for w in sorted(set(wind)):
            t = table(G, w)
            for i in range(len(t['a'])): q['%s_%d_%d' % (w, t['a'][i], t['b'][i])] = t['q'][i]
        res['rating_against_machine_measure_spearman'] = cl._spearman(rating, np.array([q.get(u, np.nan) for u in uid]))[0]
        main = os.path.join(RES, 'HELDOUT.json')
        if os.path.exists(main):
            ps = dict(json.load(open(main))['secondary_p'], S3=res['test']['p_one_sided']); res['secondary_p_holm_with_S3'] = holm(ps)
    jdump(res, out); print(json.dumps(res, indent=1, default=float))


def cmd_geom(seg):
    """Geometry and valid masks only. No ink value is read here."""
    W = {}; cell = None; F3 = {}; Pk = {}
    for w in LAID + [t for t in SPLIT['aside']]:
        d = glob.glob(os.path.join(seg, '*-%s_*' % w, 'mesh', '*.tifxyz'))[0]; P, cell = cl.load_mesh(d); v = cl.load_valid_only(ink_path(w))
        F = cl.geometry_fields(P, cell, v, PR['loop_mm']); F3[w] = F; Pk[w] = P
        W[w] = dict(H=P.shape[0], W=P.shape[1], ext=list(cl.columns_extent(v, P.shape[1])),
                    p10=cl.geometry_patches(P, cell, v, PR['patch_mm'], PR['loop_mm'], PR['margin_mm'], F),
                    p5=cl.geometry_patches(P, cell, v, PR['pair_patch_mm'], PR['loop_mm'], PR['margin_mm'], F))
        print(w, P.shape[:2], 'usable 10 mm patches', sum(r['use'] for r in W[w]['p10']), flush=True)
    seams = {}; lo, hi = PR['seam_strip_mm'][0] / cell, PR['seam_strip_mm'][1] / cell
    for a, b in zip(LAID[:-1], LAID[1:]):
        ea, eb = W[a]['ext'], W[b]['ext']
        near = [cl.strip_curl(F3[a], ea[1] - hi, ea[1] - lo), cl.strip_curl(F3[b], eb[0] + lo, eb[0] + hi)]
        far = [cl.strip_curl(F3[a], ea[0] + lo, ea[0] + hi), cl.strip_curl(F3[b], eb[1] - hi, eb[1] - lo)]
        seams['%s|%s' % (a, b)] = dict(curl_seam=float(np.mean(near)) if np.all(np.isfinite(near)) else None, curl_far=float(np.mean(far)) if np.all(np.isfinite(far)) else None)
    pairs = {}
    for A, B in PR['pairs']:
        o = cl.pair_offset(Pk[A], Pk[B], PR['pair_same_mm'], PR['pair_ident_mm'])
        if o is None: pairs['%s|%s' % (A, B)] = None; continue
        ra = W[A]['p5']; n = ra[0]['n']
        rb = [cl.patch_row(F3[B], r['r0'] - o['dv'], r['c0'] - o['du'], n, PR['margin_mm'], r['a'], r['b']) for r in ra]
        pairs['%s|%s' % (A, B)] = dict(dv=o['dv'], du=o['du'], matched=o['matched'], rows_a=ra, rows_b=rb,
                                       same_frac=[float(o['same'][r['r0']:r['r0'] + n, r['c0']:r['c0'] + n].mean()) for r in ra],
                                       ident_frac=[float(o['ident'][r['r0']:r['r0'] + n, r['c0']:r['c0'] + n].mean()) for r in ra])
        print(A, B, 'offset', o['dv'], o['du'], 'matched nodes', o['matched'], flush=True)
    jdump(dict(params={k: PR[k] for k in ('patch_mm', 'loop_mm', 'margin_mm', 'pair_patch_mm', 'seam_strip_mm')}, cell=cell, windings=W, seams=seams, pairs=pairs), os.path.join(INP, 'geom.json'))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'verify': sys.exit(1 if verify() else 0)
    elif c == 'dev': cmd_dev()
    elif c == 'dryrun': cmd_dryrun()
    elif c == 'score': cmd_score()
    elif c == 'score-rating': cmd_score_rating()
    elif c == 'geom': cmd_geom(sys.argv[2])
    else: print(__doc__)
