#!/usr/bin/env python3
"""Inputs that once went wrong without a word. No scroll data. A few seconds.
    python tests/test_inputs.py"""
import csv, json, os, subprocess, sys, tempfile
import numpy as np, tifffile
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT)
import curlset as cs, seamview as sv

with tempfile.TemporaryDirectory() as t:
    cfg = sv.synth(os.path.join(t, 'in'), n=4); d = os.path.join(t, 'in', 'k01.tifxyz'); before = cs.read_tifxyz(d)[0]
    # 1. compressed meshes: some published ones are LZW TIFFs, which tifffile reads only with the package imagecodecs
    for c in 'xyz': a = tifffile.imread(os.path.join(d, c + '.tif')); tifffile.imwrite(os.path.join(d, c + '.tif'), a, compression='lzw')
    assert tifffile.TiffFile(os.path.join(d, 'x.tif')).pages[0].compression == 5 and all(np.array_equal(a, b, equal_nan=True) for a, b in zip(before, cs.read_tifxyz(d)[0])); print('LZW mesh: read, the same numbers')
    # 2. one blank ink image: its two seams are left empty and the others are measured
    ink = lambda k: os.path.join(t, 'in', 'k%02d_ink.png' % k); shape = np.asarray(Image.open(ink(3))).shape; Image.fromarray(np.full(shape, 128, np.uint8)).save(ink(3))
    out = os.path.join(t, 'o1'); s = sv.run(cfg, out, quiet=True, lenses=False)['summary']['A_15mm']; r = [x['r'] for x in csv.DictReader(open(os.path.join(out, 'seams.csv')))]
    assert r[2] == '' and '' not in r[:2] and s['joins'] == 2, r; print('one blank image: seams', r)
    # 3. all blank: the tool must stop and say so, not report a perfect match
    for k in range(3): Image.fromarray(np.full(np.asarray(Image.open(ink(k))).shape, 128, np.uint8)).save(ink(k))
    q = subprocess.run([sys.executable, os.path.join(ROOT, 'seamview.py'), 'run', cfg, os.path.join(t, 'o2')], capture_output=True, text=True)
    assert q.returncode != 0 and 'No seam could be measured' in q.stderr and json.load(open(os.path.join(t, 'o2', 'seams.json')))['summary']['A_15mm']['joins'] == 0, q.stderr[-400:]; print('all images blank: stops, "No seam could be measured"')
print('all input tests passed')
