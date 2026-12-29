#!/usr/bin/env python3
"""End to end on one synthetic roll with known answers. No scroll data, no download. Under two minutes.
    python tests/test_end_to_end.py

The roll: a spiral sheet of 8 turns cut into 16 overlapping windings, turns 0.300 mm apart, with a row pattern of
period 2.60 mm planted in every ink image so that it continues across the seams, and one dent 0.9 mm deep pushed
into winding k05 at grid row 70, column 150. The three commands are then run as a user would run them:

    run      must lay 16 windings, say "rows continue", and recover the spacing (0.300 mm) and the row period (2.60 mm)
    lens     must list exactly one mesh with places to look at, k05, and put the largest at the dent
    rowcal   must mark the rows of the joined ink images, and must not mark the same picture turned sideways
"""
import csv, json, os, subprocess, sys, tempfile, time
import numpy as np, tifffile
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, ROOT)
import seamview as sv

N, DENT_W, DENT_ROW, DENT_COL, DENT_VOX, DENT_SIGMA_VOX = 16, 'k05', 70, 150, 90.0, 80.0
PITCH_MM, PERIOD_MM, STEP_VOX, VOX_MM = 0.300, 2.60, 20.0, 0.010


def plant_dent(folder):
    """Push the surface towards the axis of the roll by a Gaussian of DENT_VOX voxels at one node. z is untouched."""
    x, y = (tifffile.imread(os.path.join(folder, c + '.tif')).astype(np.float64) for c in 'xy')
    H, W = x.shape; jj, ii = np.meshgrid(np.arange(W), np.arange(H))
    h = DENT_VOX * np.exp(-(((jj - DENT_COL) * STEP_VOX) ** 2 + ((ii - DENT_ROW) * STEP_VOX) ** 2) / (2 * DENT_SIGMA_VOX ** 2))
    dx, dy = x - 4000.0, y - 4000.0; r = np.hypot(dx, dy); k = (r - h) / r                    # the axis of the synthetic roll is at (4000, 4000)
    tifffile.imwrite(os.path.join(folder, 'x.tif'), (4000 + dx * k).astype(np.float32)); tifffile.imwrite(os.path.join(folder, 'y.tif'), (4000 + dy * k).astype(np.float32))


def main():
    t0 = time.time(); py = sys.executable; tool = os.path.join(ROOT, 'seamview.py')
    with tempfile.TemporaryDirectory() as t:
        src, out = os.path.join(t, 'in'), os.path.join(t, 'out'); cfg = sv.synth(src, n=N); plant_dent(os.path.join(src, DENT_W + '.tifxyz'))

        # 1. run: joins, seam measure, page, page lenses
        subprocess.run([py, tool, 'run', cfg, out], check=True, stdout=subprocess.DEVNULL)
        s = json.load(open(os.path.join(out, 'seams.json')))['summary']['A_15mm']; L = json.load(open(os.path.join(out, 'lenses.json')))
        assert s['joins'] == N - 1 and s['verdict'] == 'rows continue' and s['mean_r'] > 0.9 and abs(s['control_mean']) < 0.1, s
        assert L['unseen']['ok'] and abs(L['unseen']['pitch_mean'] - PITCH_MM) < 0.006, L['unseen'].get('pitch_mean')
        assert L['rows_period']['ok'] and abs(L['rows_period']['median_mm'] - PERIOD_MM) < 0.05, L['rows_period']
        for f in ('joins.json', 'seams.csv', 'unroll_data.json'): assert os.path.getsize(os.path.join(out, f)) > 0, f
        assert os.path.getsize(os.path.join(out, 'unroll.html')) > 500000
        print('run: %d joins, mean r %.3f, control %.3f, verdict "%s"; spacing %.4f mm (%.3f planted); row period %.3f mm (%.2f planted)' % (s['joins'], s['mean_r'], s['control_mean'], s['verdict'], L['unseen']['pitch_mean'], PITCH_MM, L['rows_period']['median_mm'], PERIOD_MM))

        # 2. lens: the hardened curl lens on the same config; the dent must head the look-first list, and nothing else may be on it
        lo = os.path.join(out, 'lens'); subprocess.run([py, tool, 'lens', cfg, lo], check=True, stdout=subprocess.DEVNULL)
        W = list(csv.DictReader(open(os.path.join(lo, 'windings.csv')))); look = list(csv.DictReader(open(os.path.join(lo, 'look_first.csv'))))
        assert len(W) == N and all(w['status'] == 'ok' for w in W), [w['status'] for w in W]
        assert {w['id'] for w in W if int(w['regions']) > 0} == {DENT_W}, [(w['id'], w['regions']) for w in W]
        assert look and all(r['id'] == DENT_W for r in look); top = look[0]
        assert abs(int(top['row']) - DENT_ROW) <= 2 and abs(int(top['col']) - DENT_COL) <= 2, top
        assert all(abs(int(r['row']) - DENT_ROW) * 0.2 < 5 and abs(int(r['col']) - DENT_COL) * 0.2 < 5 for r in look), look
        clean = max(float(w['mean_turn_p95_3mm']) for w in W if w['id'] != DENT_W); assert clean < 0.05, clean
        P = json.load(open(os.path.join(lo, 'look_first_points.json'))); assert len(P['collections']) == len(look)
        print('lens: %d meshes ok; places to look at only on %s; the largest at row %s, column %s (dent planted at %d, %d), %s mm2, largest turn %s deg; every other mesh below %.3f deg' % (len(W), DENT_W, top['row'], top['col'], DENT_ROW, DENT_COL, top['area_mm2'], top['peak_deg'], clean))

        # 3. rowcal, through the same command: the joined ink images have rows; the same picture turned sideways has none across it
        c = json.load(open(cfg)); base = os.path.dirname(cfg); J = np.concatenate([np.asarray(Image.open(os.path.join(base, w['ink'])).convert('L')) for w in c['windings'][:8]], 1)
        px = STEP_VOX * VOX_MM / 3; band = '%.2f,%.2f' % (0.9 * PERIOD_MM, 1.1 * PERIOD_MM); share = {}
        for name, a in (('joined', J), ('turned', np.ascontiguousarray(J.T))):
            m = os.path.join(t, name + '.png'); Image.fromarray(a).save(m)
            subprocess.run([py, tool, 'rowcal', m, '--mm-per-px', '%.6f' % px, '--null', 'transpose', '--band', band, '--out', os.path.join(t, name)], check=True, stdout=subprocess.DEVNULL)
            r = list(csv.DictReader(open(os.path.join(t, name + '.csv')))); assert len(r) >= 20 and os.path.getsize(os.path.join(t, name + '.png')) > 0; share[name] = (np.mean([float(x['p']) <= 0.01 for x in r]), len(r))
        assert share['joined'][0] >= 0.8 and share['turned'][0] <= 0.05, share
        print('rowcal: %.0f %% of %d patches of the joined map at p <= 0.01; %.0f %% of %d patches of the map turned sideways (a weak check: the null of the turned map is made of the rows)' % (100 * share['joined'][0], share['joined'][1], 100 * share['turned'][0], share['turned'][1]))
    dt = time.time() - t0; assert dt < 120, 'took %.0f s; the limit is 120' % dt
    print('OK, %.0f s' % dt)


if __name__ == '__main__': main()
