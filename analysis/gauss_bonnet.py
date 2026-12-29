#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Gauss-Bonnet on real meshes: for random rectangular loops, the sum of the angle defects inside against the turning
of the loop's boundary, which shares no term with it. The two must agree to rounding. Geometry only.

    python analysis/gauss_bonnet.py SET [--voxel-um X] [--per-mesh 400] [--seed 5]

SET is a seamview config, a `lens` set file or a folder of tifxyz meshes. Prints one JSON line."""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import curlset as cs, seamview as sv


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('set'); ap.add_argument('--voxel-um', type=float, default=1.0); ap.add_argument('--per-mesh', type=int, default=400); ap.add_argument('--seed', type=int, default=5)
    a = ap.parse_args(); _, _, todo = cs.mesh_list(a.set, a.voxel_um); rng = np.random.default_rng(a.seed); e = []; big = []; used = 0
    for i, d in todo:
        P = np.stack(cs.read_tifxyz(d)[0], -1).astype(np.float64); D = np.full(P.shape[:2], np.nan); D[1:-1, 1:-1] = cs.defects(P); ok = np.isfinite(D); H, W = ok.shape; used += 1
        for _ in range(a.per_mesh):
            n, m = rng.integers(3, 40, 2); i0, j0 = rng.integers(0, H - n - 1), rng.integers(0, W - m - 1)
            if not np.isfinite(P[i0:i0 + n + 1, j0:j0 + m + 1, 0]).all() or not ok[i0 + 1:i0 + n, j0 + 1:j0 + m].all(): continue
            x = D[i0 + 1:i0 + n, j0 + 1:j0 + m].sum(); y = sv.loop_turning(P, i0, i0 + n, j0, j0 + m); e.append(abs(np.degrees(x - y))); big.append(abs(np.degrees(x)))
    print(json.dumps(dict(meshes=used, loops=len(e), largest_difference_deg=float(max(e)), median_turn_deg=float(np.median(big)), largest_turn_deg=float(max(big)))))


if __name__ == '__main__': main()
