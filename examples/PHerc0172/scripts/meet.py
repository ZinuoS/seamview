#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Do consecutive windings meet edge to edge, as the unrolling page needs? The tool's own join_offset, both ways round.
    python meet.py CONFIG.json OUT"""
import csv, json, os, sys
import numpy as np
import common as C
C.tool(); import seamview as sv
b = os.path.dirname(os.path.abspath(sys.argv[1])); W = [w for w in json.load(open(sys.argv[1]))['windings'] if not w.get('aside_of')]; P = [sv.load_mesh(os.path.join(b, w['mesh']))[0] for w in W]; rows = []
for i in range(len(W) - 1):
    f, g = sv.join_offset(P[i], P[i + 1]), sv.join_offset(P[i + 1], P[i]); r = lambda d, k: round(d[k], 2) if k in d else ''
    rows.append(dict(a=W[i]['id'], b=W[i + 1]['id'], matched_high_to_low=f['n'], dv=r(f, 'dv'), dv_iqr=r(f, 'dv_iqr'), share_agreeing=r(f, 'share'), matched_low_to_high=g['n'], dv_rev=r(g, 'dv'), dv_iqr_rev=r(g, 'dv_iqr'), share_rev=r(g, 'share')))
with open(os.path.join(sys.argv[2], 'meet.csv'), 'w', newline='') as fh: w = csv.DictWriter(fh, list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
n = lambda k: sum(r[k] > 30 for r in rows); print(len(rows), 'pairs; more than 30 matched nodes, high number to low:', n('matched_high_to_low'), '; low to high:', n('matched_low_to_high'))
