#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""The three planned checks against the marks of PLAN.md. Reads what the other scripts wrote; computes no map.

    python verdict.py OUT LENS_OUT LENS_OUT_AGAIN LENS_EXIT_CODE"""
import csv, filecmp, json, os, sys
import numpy as np
O, L1, L2, code = sys.argv[1:5]; num = lambda x: float(x) if x not in ('', 'nan', 'NaN') else np.nan
R = [{k: (v if k in 'ab' else num(v)) for k, v in r.items()} for r in csv.DictReader(open(os.path.join(O, 'pairs.csv')))]; res = {}
CODE_0139 = 'a5992b6ca63ece33'                                    # first 16 digits of the sha256 of curlset.py in the PHerc. 0139 run
MARK = dict(min_pairs=10, r=0.33, shifted=0.10, margin=0.10, share=0.90, floor=0.5)
def judge(L):
    P = [r for r in R if r['loop_mm'] == L]; near = [r for r in P if r['counted'] and r['mean_nodes'] >= 5000 and r['same_side'] >= .8 and r['median_spacing_mm'] >= .04 and np.isfinite(r['mean_r'])]
    med = float(np.median([r['median_spacing_mm'] for r in near])) if near else np.nan; use = [r for r in near if r['median_spacing_mm'] <= 1.6 * med]; not_ = [f"{r['a']}|{r['b']}" for r in P if r not in use]
    o = dict(consecutive=len(P), usable=len(use), left_out=not_, median_spacing_mm=med)
    if use:
        for k in ('mean', 'square', 'stretch'):
            v = np.array([[r[k + '_r'], r[k + '_shifted'], r[k + '_nodes'], r[k + '_rank_r_size']] for r in use]); w = v[:, 2]
            o[k] = dict(r=float(np.average(v[:, 0], weights=w)), median_r=float(np.median(v[:, 0])), lowest=float(v[:, 0].min()), highest=float(v[:, 0].max()), shifted=float(np.nanmean(v[:, 1])), shifted_lowest=float(np.nanmin(v[:, 1])), shifted_highest=float(np.nanmax(v[:, 1])), rank_r_of_size=float(np.average(v[:, 3], weights=w)), nodes=int(w.sum()),
                        share_above_margin=float(np.mean(v[:, 0] - v[:, 1] >= MARK['margin'])))
    return o, use
res['pairs_by_loop'] = {f'{L:g} mm': judge(L)[0] for L in sorted({r['loop_mm'] for r in R})}; a = res['pairs_by_loop']['3 mm']
if a['usable'] < MARK['min_pairs']: va = 'NOT TESTABLE ON THIS SCROLL'
else: m = a['mean']; va = 'PASS' if m['r'] >= MARK['r'] and abs(m['shifted']) <= MARK['shifted'] and m['share_above_margin'] >= MARK['share'] else 'FAIL'
F = list(csv.DictReader(open(os.path.join(O, 'floor.csv')))); fl = {}
for k in dict.fromkeys(r['noise'] for r in F):
    fl[k] = {}
    for L in sorted({float(r['loop_mm']) for r in F}):
        v = np.array([[float(r['ratio']), float(r['sigma_voxels']), float(r['floor_rms_deg']), float(r['real_rms_deg'])] for r in F if r['noise'] == k and float(r['loop_mm']) == L]); fl[k][f'{L:g} mm'] = dict(median_ratio=float(np.median(v[:, 0])), highest_ratio=float(v[:, 0].max()), windings=len(v), windings_above_mark=int((v[:, 0] > MARK['floor']).sum()), sigma_voxels=float(np.median(v[:, 1])), floor_rms_deg=float(np.median(v[:, 2])), real_rms_deg=float(np.median(v[:, 3])))
marked = [k for k in fl if k != 'tuned, shared over 2 nodes']; vb = 'PASS' if all(fl[k]['3 mm']['median_ratio'] <= MARK['floor'] for k in marked) else 'FAIL'
s = json.load(open(os.path.join(L1, 'scroll.json'))); files = [os.path.relpath(os.path.join(r, f), L1) for r, _, fs in os.walk(L1) for f in fs if f != 'progress.log']; differ = [f for f in files if not (os.path.isfile(os.path.join(L2, f)) and filecmp.cmp(os.path.join(L1, f), os.path.join(L2, f), shallow=False))]
W = list(csv.DictReader(open(os.path.join(L1, 'windings.csv')))); same = s['parameters']['code'] == CODE_0139; vc = 'PASS' if same and code in ('0', '2') and not differ and all(w['status'] == 'ok' or w['status'].startswith('failed: ') for w in W) else 'FAIL'
res = dict(marks=MARK, a=dict(verdict=va, **a), b=dict(verdict=vb, noise=fl), c=dict(verdict=vc, exit_code=int(code), meshes=s['meshes'], ok=s['meshes'] - s['failed'], failed=[(w['id'], w['status']) for w in W if w['status'] != 'ok'], nodes=s['nodes'], area_mm2=s['area_mm2'], code_same_as_PHerc0139=same, code=s['parameters']['code'], files_compared=len(files), files_that_differ=differ, scroll=s), pairs_by_loop=res['pairs_by_loop'])
json.dump(res, open(os.path.join(O, 'checks.json'), 'w'), indent=1); print('(a)', va, json.dumps(a)); print('(b)', vb, {k: round(v['3 mm']['median_ratio'], 3) for k, v in fl.items()}); print('(c)', vc, json.dumps({k: v for k, v in res['c'].items() if k != 'scroll'}))
