#!/usr/bin/env python3
"""The tables of the second scroll, PHerc. 0172, against the plan and against each other. No scroll data. A second.
    python tests/test_second_scroll.py
Does not run the lens on the scroll: examples/PHerc0172/README.md says how."""
import csv, hashlib, json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = os.path.join(ROOT, 'examples', 'PHerc0172'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_numbers as cn
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); J = lambda p: json.load(open(os.path.join(D, p)))

# 1. the plan and its scripts are the files that were hashed before the meshes were opened, and the lens is the code the plan names
changed = []; n = 0
for l in open(os.path.join(D, 'PLAN.sha256')):
    if l.startswith('#'): continue
    h, p = l.split(); f = os.path.join(ROOT, p[5:]) if p.startswith('tool/') else os.path.join(D, p); n += 1
    if p == 'PLAN.md' and not os.path.exists(f): print('plan: the text is not included in this repository; its sha256 is %s' % h); continue
    if sha(f) != h: changed.append(p)
assert set(changed) <= {'tool/seamview.py'}, changed; print('plan: %d files, changed since: %s' % (n, changed or 'none'))

# 2. the marks, applied again to the tables of pairs and floors
c = J('results/checks.json'); m = c['marks']; a = cn.next_sheet('examples/PHerc0172/results/pairs.csv', c['a']['left_out'])
assert abs(a['mean_r'] - c['a']['mean']['r']) < 1e-3 and a['pairs'] == c['a']['usable'] >= m['min_pairs'] and a['mean_r'] >= m['r'] and abs(a['mean_shifted']) <= m['shifted'] and a['beat'] >= m['share'] * a['pairs']
fl = {}
for r in csv.DictReader(open(os.path.join(D, 'results', 'floor.csv'))):
    if float(r['loop_mm']) == 3: fl.setdefault(r['noise'], []).append(float(r['ratio']))
med = {k: cn.statistics.median(v) for k, v in fl.items()}; six = 'tuned, shared over 2 nodes'
assert len(med) == 6 and all(v <= m['floor'] for k, v in med.items() if k != six) and med[six] > 1; print('marks: r %.3f, shifted %.3f, %d pairs; floors up to %.2f; the sixth kind %.2f, above the signal' % (a['mean_r'], a['mean_shifted'], a['pairs'], max(v for k, v in med.items() if k != six), med[six]))

# 3. configs, manifest and lens table speak of the same surfaces, one version of each
A = json.load(open(os.path.join(ROOT, 'configs', 'PHerc0172_all.json'))); A = A.get('meshes') or A['windings']; W = json.load(open(os.path.join(ROOT, 'configs', 'PHerc0172.json')))['windings']; M = {r['file'] for r in csv.DictReader(open(os.path.join(D, 'data_manifest.csv')))}
rows = [r['id'] for r in csv.DictReader(open(os.path.join(D, 'results', 'lens', 'windings.csv')))]; assert [x['id'] for x in A] == rows and len(set(x['mesh'] for x in A)) == 53 and {x['id'] for x in W} <= set(rows) and len(W) == 44
assert {x['mesh'].split('/segments/')[1] + '/' + f for x in A for f in ('x.tif', 'y.tif', 'z.tif', 'meta.json')} == M; print('configs: %d surfaces, %d windings; manifest: %d files' % (len(A), len(W), len(M)))
print('all second-scroll tests passed')
