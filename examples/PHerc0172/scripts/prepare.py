#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Rules 1 to 7 of PLAN.md, applied by machine. Writes OUT/manifest.csv, segments.csv (one row per mesh with the reason
if it is left out), set_all.json (input of `seamview.py lens`), config.json (ordered windings) and set_other.json.

    python prepare.py SEGMENTS_FOLDER OUT [--um 7.91] [--volume 20241024131838] [--names names172.csv] [--name "PHerc. 0172"]"""
import argparse, csv, itertools, json, os, re
import numpy as np
from scipy.spatial import cKDTree
import common as C

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--um', type=float, default=7.91); ap.add_argument('--volume', default='20241024131838'); ap.add_argument('--names'); ap.add_argument('--name', default='PHerc. 0172')
ap.add_argument('--min-area', type=float, default=1000.0); ap.add_argument('--tool'); a = ap.parse_args()
T, cs, lc = C.tool(a.tool); os.makedirs(a.out, exist_ok=True); MM = a.um * 1e-3; src = os.path.abspath(a.src)
rel_ = lambda m: os.path.relpath(os.path.join(src, m), os.path.abspath(a.out))
index = {r['id']: r for r in csv.DictReader(open(a.names))} if a.names else {}

# every tifxyz folder there is
found = []
for r, ds, fs in os.walk(src):
    ds.sort()
    if any(c + '.tif' in fs for c in 'xyz'): found.append(r)
found.sort(); rows = []; man = []; bad = []; ok_names = {'x.tif', 'y.tif', 'z.tif', 'meta.json'}
for d in found:
    f = set(os.listdir(d)); lack = sorted(ok_names - f); odd = sorted(x for x in f if re.search(r'\.(tif|json)\.', x))
    if lack or odd: bad.append(f"{os.path.relpath(d, src)}: missing {lack}, temporary {odd}")
for d in found:
    rel = os.path.relpath(d, src); seg = rel.split(os.sep)[0]; base = os.path.basename(d); sid = re.match(r'(\d{14})', seg); w = re.search(r'-(w\d{3})(?=[_-])', seg)
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if os.path.isfile(p): man.append([os.path.join(rel, f), os.path.getsize(p), C.sha(p)])
    um = re.search(r'(\d+(?:\.\d+)?)um', base); vol = re.search(r'-on-(\d{14})', base); ev = 'mesh folder name'
    try: meta = json.load(open(os.path.join(d, 'meta.json')))
    except Exception: meta = {}
    if not um and not vol:                                    # rule 2: name, then meta.json, then the organisers' index, in that order
        s = json.dumps(meta); um = re.search(r'(\d+(?:\.\d+)?)um', s); vol = re.search(r'(2024102413183\d)', s); ev = 'meta.json'
        if not um and not vol and sid and sid.group(1) in index: um = re.match(r'([\d.]+)', index[sid.group(1)]['um']); ev = 'organisers\' index (segment level)'
    rows.append(dict(id=w.group(1) if w else (sid.group(1) if sid else seg), segment=seg, mesh=rel, number=int(w.group(1)[1:]) if w else '', stated_um=um.group(1) if um else '', stated_volume=vol.group(1) if vol else '', evidence=ev if um or vol else 'none', status='', reason=''))
rows = [r for r in rows]
def out(r, why): r['status'] = r['status'] or 'left out'; r['reason'] = r['reason'] or why
P = {}
for r in rows:
    if r['stated_um'] and abs(float(r['stated_um']) - a.um) > .005: out(r, f"traced on a {r['stated_um']} um volume"); continue
    if r['stated_volume'] and r['stated_volume'] != a.volume: out(r, f"traced on volume {r['stated_volume']}"); continue
    if not r['stated_um'] and not r['stated_volume']: out(r, 'no statement of the volume it was traced on'); continue
    try: q, (cv, cu) = cs.read_tifxyz(os.path.join(src, r['mesh']))
    except cs.MeshError as e: out(r, f'malformed: {e}'); continue
    p = np.stack(q, -1).astype(np.float64); f = np.isfinite(p[..., 0]); s1, s2, A = cs.triangle_metrics(p, cv, cu); area = float(np.nansum(A)) * MM * MM
    with np.errstate(invalid='ignore'): st = [float(np.nanmedian(np.linalg.norm(np.diff(p, axis=ax), axis=-1))) / s for ax, s in ((0, cv), (1, cu))]
    r.update(nodes=int(f.sum()), rows=p.shape[0], cols=p.shape[1], step_down_vox=cv, step_along_vox=cu, spacing_ratio_down=round(st[0], 4), spacing_ratio_along=round(st[1], 4), area_mm2=round(area, 1), zmin=round(float(np.nanmin(p[..., 2])), 1), zmax=round(float(np.nanmax(p[..., 2])), 1))
    if max(abs(st[0] - 1), abs(st[1] - 1)) > .05: out(r, 'median node spacing differs from the stated grid step by more than 5 per cent'); continue
    if area < a.min_area: out(r, f'area under {a.min_area:g} mm2'); continue
    P[r['mesh']] = p
by = {r['mesh']: r for r in rows}
# rule 3: more than one mesh for one segment on the volume: the most nodes, then the first by name
for seg, g in itertools.groupby(sorted(P, key=lambda m: (by[m]['segment'], -by[m]['nodes'], m)), key=lambda m: by[m]['segment']):
    for m in list(g)[1:]: out(by[m], 'a second mesh of the same segment'); del P[m]
steps = {(by[m]['step_down_vox'], by[m]['step_along_vox']) for m in P}
# rule 4: twins, by geometry. Share of the smaller mesh lying within 15 voxels of a node of the other and within 0.04 mm along its normal
TR = {}; ov = []
for m, p in P.items(): f = np.isfinite(p[..., 0]); TR[m] = (np.argwhere(f), cKDTree(p[f]), C.normals(p))
def share(m, k):
    p = P[m][::5, ::5]; p = p[np.isfinite(p[..., 0])]; ia, t, N = TR[k]; d, q = t.query(p, distance_upper_bound=15); g = np.isfinite(d)
    if not g.any(): return 0.0
    i = tuple(ia[q[g]].T); e = np.abs(((p[g] - P[k][i]) * N[i]).sum(-1)); return float((e <= .04 / MM).sum() / len(p))
box = {m: (np.nanmin(p, (0, 1)), np.nanmax(p, (0, 1))) for m, p in P.items()}
for m, k in itertools.combinations(sorted(P), 2):
    if (box[m][0] > box[k][1] + 15).any() or (box[k][0] > box[m][1] + 15).any(): continue
    s, b = (m, k) if by[m]['nodes'] <= by[k]['nodes'] else (k, m); x = share(s, b)
    if x > .01: ov.append((s, b, x))
twin = {}
for s, b, x in sorted(ov, key=lambda o: -o[2]):
    if x > .5 and s not in twin and b not in twin:
        if by[b]['number'] == '' and by[s]['number'] != '': s, b = b, s                 # a numbered winding is kept before an unnumbered piece
        twin[s] = b; by[s]['status'] = 'set aside'; by[s]['reason'] = f"second trace of {by[b]['id']} ({x:.2f} of the smaller lies on the larger)"
C.write(os.path.join(a.out, 'overlaps.json'), [dict(smaller=by[s]['id'], larger=by[b]['id'], share=round(x, 4)) for s, b, x in ov])
# rules 5 and 6: numbered windings are ordered by number, highest first; a number that is missing altogether is a gap
seen = {}
for m in sorted(P, key=lambda m: (-by[m]['nodes'], m)):
    if by[m]['number'] != '' and m not in twin:
        if by[m]['number'] in seen: out(by[m], f"a second mesh numbered {by[m]['id']}")
        else: seen[by[m]['number']] = m; by[m]['status'] = 'winding'
for m in P:
    if by[m]['number'] == '' and m not in twin: by[m]['status'] = 'unnumbered piece'; by[m]['reason'] = 'no winding number, so not in check (a)'
nums = sorted(seen, reverse=True); have = {by[m]['number'] for m in P if by[m]['number'] != ''}; W = []; gaps = []
for i, n in enumerate(nums):
    W.append(dict(id=by[seen[n]]['id'], mesh=rel_(by[seen[n]]['mesh'])))
    if i and any(x not in have for x in range(n + 1, nums[i - 1])): gaps.append(by[seen[n]]['id'])
for s, b in twin.items():
    if by[s]['number'] != '' and by[b]['number'] != '': W.append(dict(id=by[s]['id'], mesh=rel_(by[s]['mesh']), aside_of=by[b]['id']))
cr = 'Data: Vesuvius Challenge, CT Scans of Herculaneum Papyri (scrollprize.org). Surface meshes published by the Vesuvius Challenge. Licence: CC BY-NC 4.0.'
C.write(os.path.join(a.out, 'config.json'), dict(name=a.name, voxel_um=a.um, windings=W, untraced_before=gaps, credits=cr))
def uid(r, seen=set()):
    i = r['id']; k = i; n = 1
    while k in seen: n += 1; k = f'{i}_{n}'
    seen.add(k); return k
C.write(os.path.join(a.out, 'set_all.json'), dict(name=a.name, voxel_um=a.um, meshes=[dict(id=uid(r), mesh=rel_(r['mesh'])) for r in rows if 'um volume' not in r['reason'] and 'traced on volume' not in r['reason'] and 'no statement' not in r['reason']]))
C.write(os.path.join(a.out, 'set_other.json'), dict(name=a.name + ', unnumbered pieces', voxel_um=a.um, meshes=[dict(id=r['id'], mesh=rel_(r['mesh'])) for r in rows if r['status'] in ('unnumbered piece',) or (r['mesh'] in twin and r['number'] == '')]))
cols = 'id segment mesh number status reason stated_um stated_volume evidence nodes rows cols step_down_vox step_along_vox spacing_ratio_down spacing_ratio_along area_mm2 zmin zmax'.split()
with open(os.path.join(a.out, 'segments.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, cols, lineterminator='\n'); w.writeheader(); w.writerows(rows)
with open(os.path.join(a.out, 'manifest.csv'), 'w', newline='') as fh: w = csv.writer(fh, lineterminator='\n'); w.writerow(['file', 'bytes', 'sha256']); w.writerows(man)
got = {r['segment'][:14] for r in rows}; miss = [f"{r['label']} ({i})" for i, r in index.items() if i not in got]
s = dict(tifxyz_folders=len(rows), incomplete=bad, segments=len({r['segment'] for r in rows}), files=len(man), bytes=sum(m[1] for m in man), windings=len(seen), numbers=[f'w{n:03d}' for n in nums], gaps_before=gaps, set_aside={by[k]['id']: by[v]['id'] for k, v in twin.items()}, unnumbered=sum(r['status'] == 'unnumbered piece' for r in rows),
         left_out=[f"{r['mesh']}: {r['reason']}" for r in rows if r['status'] == 'left out'], grid_steps_voxels=sorted(steps), in_index_not_here=miss, not_in_index=sorted(got - set(index)) if index else None)
C.write(os.path.join(a.out, 'prepare.json'), s); print(json.dumps(s, indent=1))
