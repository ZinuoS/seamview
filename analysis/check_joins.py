#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Computes the geometric joins again from the meshes alone and compares them with a joins.json written by `run`.

    python analysis/check_joins.py CONFIG.json JOINS.json

No image is read. Exit code 0 only if every value is the same to 1e-9."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import seamview as sv


def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1])); base = os.path.dirname(os.path.abspath(sys.argv[1])); rec = json.load(open(sys.argv[2])); P = {}; worst = 0.0; n = 0
    path = {w['id']: w['mesh'] if os.path.isabs(w['mesh']) else os.path.join(base, w['mesh']) for w in cfg['windings']}
    for k, r in rec.items():
        a, b = k.split('|')
        for x in (a, b):
            if x not in P: P[x] = sv.load_mesh(path[x])[0]
        got = sv.join_offset(P[a], P[b])
        if set(got) != set(r): sys.exit('DIFFERENT: %s has other fields' % k)
        for q in r: n += 1; worst = max(worst, abs(got[q] - r[q]))
    print('%d joins, %d values, largest difference %.1e' % (len(rec), n, worst)); sys.exit(0 if worst < 1e-9 else 1)


if __name__ == '__main__': main()
