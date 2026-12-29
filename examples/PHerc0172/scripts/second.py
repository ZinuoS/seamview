#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Secondary S2 (no pass mark): published traces that lie on the same sheet as a numbered winding (set-aside twins and
unnumbered pieces), nodes within 15 voxels and 0.04 mm along the normal. The tool's own functions. Writes OUT/second.json.

    python second.py CONFIG.json SET_OTHER.json OUT"""
import json, os, sys
import numpy as np
import common as C
T, cs, lc = C.tool(); cfg = json.load(open(sys.argv[1])); MM = cfg['voxel_um'] * 1e-3; L = 3.0; at = lambda f, m: os.path.join(os.path.dirname(os.path.abspath(f)), m); oth = {m['id']: at(sys.argv[2], m['mesh']) for m in json.load(open(sys.argv[2]))['meshes']}
oth.update({w['id']: at(sys.argv[1], w['mesh']) for w in cfg['windings'] if w.get('aside_of')}); M = {}; rows = []; who = []
for i, d in oth.items():
    try: M[i] = lc.maps(d, L, MM)
    except cs.MeshError: pass
for w in cfg['windings']:
    if w.get('aside_of') or not M: continue
    m = lc.maps(at(sys.argv[1], w['mesh']), L, MM); t = lc.tree(m[0])
    for i, o in M.items():
        c = o[0][np.isfinite(o[0][..., 0])][::50]; d, _ = t[1].query(c, distance_upper_bound=15)
        if np.isfinite(d).mean() <= .1: continue
        y = lc.compare(m, t, o, 15, .04 / MM)
        if y and all(np.isfinite(y[q][0]) for q in y): rows.append(y); who.append(dict(winding=w['id'], other=i, **{k: [round(float(z), 3) for z in v] for k, v in y.items()}))
    lc.NRM.pop(id(m[0]), None); lc.KEEP[:] = [q for q in lc.KEEP if q is not m[0]]; del m, t
C.write(os.path.join(sys.argv[3], 'second.json'), dict(pairs=len(rows), columns='r, shifted r, rank r of sizes, nodes', summary=lc.summary(rows) if rows else None, each=who)); print(len(rows), 'pairs', json.dumps(lc.summary(rows)) if rows else '')
