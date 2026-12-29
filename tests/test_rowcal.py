"""python3 tests/test_rowcal.py : synthetic maps only, no data needed, about a minute."""
import os, sys, tempfile, unittest, csv, subprocess, zlib, struct
import numpy as np
from scipy.ndimage import gaussian_filter
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H)
import rowcal as rc
PX = 0.0577


def blobs(h_mm, w_mm, rng, size=0.45, dens=1.0):
    """Blob texture with no direction, on 0..255, at block resolution."""
    n, m = int(h_mm / .231), int(w_mm / .231); f = gaussian_filter(rng.normal(size=(n, m)), size / .231, mode='wrap'); f /= f.std()
    return np.clip(f - 1 + dens, 0, None) * 70 + 10


def rows(b, c, P=5.01):
    y = np.arange(b.shape[0])[:, None] * .231; return np.clip(b * (1 + c * np.cos(2 * np.pi * (y - 1.3) / P)), 0, 255)


class T(unittest.TestCase):
    def test_harmonic_exact(self):
        f = rc.Filter(87, .231, (4.5, 5.5)); k = len(f.P) // 2; p = 3 + .2 * f.y + 7 * np.cos(2 * np.pi * f.y / f.P[k] + 1); A, R, P, _ = f(p[:, None], np.ones(87))
        self.assertAlmostEqual(P[0], f.P[k], places=6); self.assertAlmostEqual(R[0], 1, places=6); self.assertTrue(6.3 < A[0] < 7.3)

    def test_phase_does_not_matter(self):
        f = rc.Filter(87, .231, (4.5, 5.5)); a = [f(np.cos(2 * np.pi * f.y / 5 + q)[:, None], np.ones(87))[0][0] for q in np.linspace(0, 6, 9)]; self.assertLess(np.ptp(a) / np.mean(a), .15)

    def test_no_rows_is_calibrated_by_own_nulls(self):
        rng = np.random.default_rng(1)
        for null in ('transpose', 'phase'):
            p = np.concatenate([[r['p'] for r in rc.calibrate(blobs(62, 105, rng), .231, 20, 'narrow', null, seed=i)[0]] for i in range(16)]); q = (p <= .1).mean()
            self.assertGreater(len(p), 200); self.assertTrue(.04 < q < .17, '%s: %.3f at nominal 0.10' % (null, q)); self.assertLess((p <= .01).mean(), .04)

    def test_column_shift_is_too_generous(self):
        rng = np.random.default_rng(2); p = np.concatenate([[r['p'] for r in rc.calibrate(blobs(62, 62, rng, .9), .231, 20, 'narrow', 'shift', draws=300, seed=i)[0]] for i in range(5)])
        self.assertGreater((p <= .1).mean(), .3)

    def test_planted_rows_found_and_turned_map_not(self):
        rng = np.random.default_rng(3); b = rows(blobs(105, 105, rng), .8)
        a = np.array([r['p'] for r in rc.calibrate(b, .231, 20, 'narrow', 'transpose')[0]]); self.assertGreater((a <= .001).mean(), .8)
        per = [r['period'] for r in rc.calibrate(b, .231, 20, 'broad', 'transpose')[0]]; self.assertLess(abs(np.median(per) - 5.01), .25)

    def test_missing_data(self):
        rng = np.random.default_rng(4); b = rows(blobs(62, 62, rng), .8); b[:, :40] = np.nan; b[100:104, 60:110] = np.nan; o, _ = rc.calibrate(b, .231, 20, 'narrow', 'table')
        self.assertTrue(o); self.assertTrue(all(np.isfinite(r['p']) and r['cover'] >= .9 for r in o)); self.assertEqual(rc.calibrate(np.full((90, 90), np.nan), .231)[0], [])

    def test_bh(self):
        p = np.r_[[1e-6] * 5, np.linspace(.2, 1, 95)]; self.assertEqual(rc.bh(p).sum(), 5); self.assertLessEqual(rc.bh(p, dependent=True).sum(), 5); self.assertEqual(rc.bh(np.array([])).sum(), 0)

    def test_png_filters(self):
        rng = np.random.default_rng(5); a = rng.integers(0, 255, (9, 11, 3)).astype(np.uint8)
        with tempfile.TemporaryDirectory(dir='/tmp') as d:
            rc.write_png(d + '/a.png', a); self.assertTrue(np.allclose(rc.read_png(d + '/a.png'), a.mean(-1)))
            try: from PIL import Image
            except ImportError: return
            g = gaussian_filter(rng.normal(size=(60, 80)), 3); g = ((g - g.min()) / np.ptp(g) * 255).astype(np.uint8); Image.fromarray(g).save(d + '/g.png', optimize=True); self.assertTrue((rc.read_png(d + '/g.png') == g).all())

    def test_command_line(self):
        rng = np.random.default_rng(6); b = rows(blobs(62, 62, rng), .9); x = np.kron(b, np.ones((4, 4))).astype(np.uint8)
        with tempfile.TemporaryDirectory(dir='/tmp') as d:
            rc.write_png(d + '/m.png', x); r = subprocess.run([sys.executable, H + '/rowcal.py', d + '/m.png', '--mm-per-px', str(PX), '--out', d + '/o'], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr); t = list(csv.DictReader(open(d + '/o.csv'))); self.assertEqual(len(t), 9); self.assertTrue(all(float(q['p']) < .01 for q in t)); self.assertTrue(os.path.getsize(d + '/o.png') > 1000)
            r = subprocess.run([sys.executable, H + '/rowcal.py', d + '/m.png', '--mm-per-px', str(PX), '--width', '15', '--out', d + '/o'], capture_output=True, text=True); self.assertNotEqual(r.returncode, 0); self.assertIn('No frozen table', r.stderr)


if __name__ == '__main__': unittest.main(verbosity=2)
