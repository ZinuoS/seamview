#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""rowcal: how strongly is each patch of an ink-prediction map arranged in rows, and how often would that happen by chance?

    python rowcal.py MAP.png --mm-per-px 0.0577 --out result
    python rowcal.py MAP.npy --mm-per-px 0.0577 --null transpose --band broad --out result

Writes result.csv (one line per patch) and result.png (the map with patches outlined).
Rows must run across the picture. A small p says "rows in this map"; it does not say ink, and nothing about content.
numpy and scipy only. PNG (8 bit, not interlaced) and .npy are read directly; other formats need Pillow.
"""
import argparse, csv, struct, sys, zlib
import numpy as np
from scipy import optimize, stats
from scipy.fft import fft2, ifft2, next_fast_len

BLOCK_MM, HEIGHT_MM, BROAD = 0.231, 20.0, (2.5, 8.0)
P0 = 5.01            # row period in mm, development windings only
# null of the squared statistic on transposed development patches: gamma law, mean exp(b0 + b1 ln sd), shape k;
# key (band, width in mm): (b0, b1, k, lowest sd seen, highest sd seen). Map on a 0 to 255 scale.
TABLE = {('narrow', 10): (-5.86784, 0.52484, 1.81375, 5.83901, 84.54365),
         ('narrow', 20): (-7.05431, 0.69729, 1.82874, 13.96143, 85.57229),
         ('narrow', 40): (-7.67013, 0.67779, 1.77215, 17.37501, 81.91728),
         ('broad', 10): (-5.31286, 0.53664, 3.56795, 5.83901, 84.54365),
         ('broad', 20): (-6.45374, 0.69885, 3.09145, 13.96143, 85.57229),
         ('broad', 40): (-6.8373, 0.63858, 2.82022, 17.37501, 81.91728)}


# ------------------------------------------------------------------ input
def read_png(path):
    with open(path, 'rb') as f: d = f.read()
    if d[:8] != b'\x89PNG\r\n\x1a\n': raise ValueError('not a PNG')
    i, raw = 8, b''
    while i < len(d):
        n, t = struct.unpack('>I4s', d[i:i + 8]); c = d[i + 8:i + 8 + n]; i += 12 + n
        if t == b'IHDR': w, h, bits, col, _, _, inter = struct.unpack('>IIBBBBB', c)
        elif t == b'IDAT': raw += c
    ch = {0: 1, 2: 3, 4: 2, 6: 4}.get(col)
    if bits != 8 or inter or ch is None: raise ValueError('only 8 bit grey or RGB PNG without interlace')
    raw = np.frombuffer(zlib.decompress(raw), np.uint8).reshape(h, 1 + w * ch); out = np.zeros((h, w * ch), np.uint8); prev = np.zeros(w * ch, np.uint8)
    for r in range(h):
        f, x = raw[r, 0], raw[r, 1:]
        if f == 0: cur = x.copy()
        elif f == 2: cur = x + prev
        elif f == 1: cur = np.cumsum(x.reshape(w, ch), 0, dtype=np.uint8).ravel()
        else:
            cur = bytearray(x.tobytes()); p = prev.tolist()
            for k in range(w * ch):
                a = cur[k - ch] if k >= ch else 0; b = p[k]
                if f == 3: q = (a + b) >> 1
                else:
                    c = p[k - ch] if k >= ch else 0; pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    q = a if pa <= pb and pa <= pc else b if pb <= pc else c
                cur[k] = (cur[k] + q) & 255
            cur = np.frombuffer(bytes(cur), np.uint8)
        out[r] = prev = cur
    a = out.reshape(h, w, ch); return a[..., 0] if ch < 3 else a[..., :3].mean(-1)


def write_png(path, a):
    a = np.asarray(a, np.uint8); h, w = a.shape[:2]; raw = b''.join(b'\0' + a[r].tobytes() for r in range(h))
    chunk = lambda t, c: struct.pack('>I', len(c)) + t + c + struct.pack('>I', zlib.crc32(t + c))
    with open(path, 'wb') as f: f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2 if a.ndim == 3 else 0, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def read_map(path):
    if path.endswith('.npy'): return np.load(path, allow_pickle=False).astype(np.float32)
    if path.lower().endswith('.png'):
        try: return read_png(path).astype(np.float32)
        except ValueError as e:
            if 'only 8 bit' not in str(e): raise
    try: from PIL import Image
    except ImportError: sys.exit('This format needs Pillow. Save the map as 8 bit PNG or .npy instead.')
    Image.MAX_IMAGE_PIXELS = None
    return np.asarray(Image.open(path).convert('L')).astype(np.float32)


def to_blocks(x, valid, mm_per_px):
    """Average valid pixels in k x k blocks of about 0.23 mm. Returns blocks (NaN where under half valid) and block size in mm."""
    k = max(1, int(round(BLOCK_MM / mm_per_px))); h, w = (x.shape[0] // k) * k, (x.shape[1] // k) * k
    v = valid[:h, :w].astype(np.float32); s = np.where(valid[:h, :w], x[:h, :w], 0).astype(np.float32)
    f = lambda a: a.reshape(h // k, k, w // k, k).sum((1, 3))
    n = f(v); return np.where(n >= .5 * k * k, f(s) / np.maximum(n, 1), np.nan), k * mm_per_px


# ------------------------------------------------------------------ statistic
def band(name, p0=None):
    p0 = p0 or P0
    return BROAD if name == 'broad' else (0.9 * p0, 1.1 * p0) if name == 'narrow' else tuple(float(t) for t in name.split(','))


class Filter:
    """Weighted harmonic regression of row profiles, quadratic trend removed, maximum over a band of periods."""
    def __init__(self, n, mm, lo_hi, step=8):
        lo, hi = lo_hi; f = np.arange(1 / hi, 1 / lo + 1e-9, 1 / (step * n * mm))
        self.P = 1 / f; self.y = (np.arange(n) - (n - 1) / 2) * mm; self.cache = {}
    def basis(self, w):
        key = w.tobytes()
        if key not in self.cache:
            if len(self.cache) > 400: self.cache.clear()
            r = np.sqrt(w); u = self.y / np.abs(self.y).max(); Q0 = np.linalg.qr(r[:, None] * np.stack([np.ones_like(u), u, u * u], 1))[0]; B = []
            for P in self.P:
                a = 2 * np.pi * self.y / P; X = r[:, None] * np.stack([np.cos(a), np.sin(a)], 1); X -= Q0 @ (Q0.T @ X); B.append(np.linalg.qr(X)[0])
            self.cache[key] = (r, Q0, np.concatenate(B, 1))
        return self.cache[key]
    def __call__(self, prof, w):
        """prof (n, draws). Returns amplitude at the best period, share of profile variance R, best period; and G over the grid."""
        r, Q0, B = self.basis(w); z = r[:, None] * np.where(w[:, None] > 0, prof, 0); z = z - Q0 @ (Q0.T @ z); ss = (z * z).sum(0)
        G = (B.T @ z) ** 2; G = G[0::2] + G[1::2]; k = G.argmax(0); g = G[k, np.arange(G.shape[1])]
        return np.sqrt(2 * g / w.sum()), g / np.maximum(ss, 1e-12), self.P[k], G


def patch_profile(b, mincov=0.9):
    """b (rows, cols) with NaN. Row profile, row weights, sd, or None if too much is missing."""
    v = np.isfinite(b)
    if v.mean() < mincov: return None
    n = v.sum(1); w = n / b.shape[1]; w = np.where(w >= .5, w, 0.); x = np.where(v, b, 0)
    s = b[v].std()
    return None if s < 1e-6 else (x.sum(1) / np.maximum(n, 1), w, float(s))


def grid(shape, mm, width_mm, step_frac=1.0, height_mm=HEIGHT_MM):
    n, m = int(round(height_mm / mm)), int(round(width_mm / mm)); sr, sc = max(1, int(round(n * step_frac))), max(1, int(round(m * step_frac)))
    # centre the tiling in the picture
    off = lambda L, q, s: ((L - q) % s) // 2 if L >= q else 0
    return n, m, [(r, c) for r in range(off(shape[0], n, sr), shape[0] - n + 1, sr) for c in range(off(shape[1], m, sc), shape[1] - m + 1, sc)]


def measure(B, mm, width_mm, flt, step_frac=1.0, height_mm=HEIGHT_MM):
    """Statistic for every usable patch of block map B: list of dicts."""
    n, m, g = grid(B.shape, mm, width_mm, step_frac, height_mm); out = []
    for r, c in g:
        b = B[r:r + n, c:c + m]; q = patch_profile(b)
        if q is None: continue
        A, R, P, _ = flt(q[0][:, None], q[1]); v = np.isfinite(b)
        out.append(dict(r=r, c=c, n=n, m=m, M=float(A[0] / q[2]), R=float(R[0]), period=float(P[0]), amp=float(A[0]), sd=q[2], mean=float(b[v].mean()), cover=float(v.mean())))
    return out


# ------------------------------------------------------------------ nulls
def shift_draws(b, flt, draws, rng, block=1):
    """Null b: every column (or block of columns) of the patch slid cyclically by its own amount. M and R for each draw."""
    p, w, s = patch_profile(b); v = np.isfinite(b); n, m = b.shape; x = np.where(v, b, 0); tot = np.zeros((n, draws))
    for a in range(0, m, block):
        c = slice(a, a + block); sh = rng.integers(0, n, draws); col, cnt = x[:, c].sum(1), v[:, c].sum(1); f = np.where(cnt > 0, col / np.maximum(cnt, 1), np.nan)
        if np.isnan(f).any():
            g = np.isfinite(f)
            if g.sum() < 2: continue
            f = np.interp(np.arange(n), np.nonzero(g)[0], f[g])
        tot += f[(np.arange(n)[:, None] + sh) % n] * min(block, m - a)
    A, R, _, _ = flt(tot / m, w); return A / s, R


def phase_surrogate(B, rng, turn=True, max_lag=None):
    """Null c: Gaussian field with the map's smoothed autocovariance (turned by 90 degrees if turn) and the map's histogram."""
    v = np.isfinite(B); z = np.zeros(B.shape); o = stats.rankdata(B[v]); z[v] = stats.norm.ppf((o - .5) / len(o))
    H, W = B.shape; L = max_lag or 90; sh = (next_fast_len(H + L), next_fast_len(W + L))
    num = ifft2(np.abs(fft2(z, sh)) ** 2).real; den = ifft2(np.abs(fft2(v.astype(float), sh)) ** 2).real
    la = lambda q: np.minimum(np.arange(q), q - np.arange(q)); a, b = la(sh[0])[:, None], la(sh[1])[None]
    tap = np.where(np.hypot(a, b) < L, .5 + .5 * np.cos(np.pi * np.minimum(np.hypot(a, b) / L, 1)), 0)
    C = np.where(den > 50, num / np.maximum(den, 1), 0) * tap
    N = max(H, W) + 2 * L; D = np.zeros((N, N)); ia = np.arange(-L, L + 1); D[np.ix_(ia, ia)] = C[np.ix_(ia, ia)]
    if turn: D = D.T
    S = np.maximum(fft2(D).real, 0); f = ifft2(fft2(rng.normal(size=(N, N))) * np.sqrt(S)).real
    V = v.T if turn else v; f = f[:V.shape[0], :V.shape[1]]; out = np.full(V.shape, np.nan); q = np.sort(B[v]); rk = stats.rankdata(f[V], method='ordinal').astype(np.int64) - 1
    out[V] = q[rk]; return out


def gamma_fit(x):
    """Moments fit of a gamma law to the squared statistic."""
    y = np.asarray(x) ** 2; m, s2 = y.mean(), y.var(); return float(m * m / s2), float(s2 / m)


def gamma_p(x, fit): return stats.gamma.sf(np.asarray(x) ** 2, fit[0], scale=fit[1])
def gamma_thr(p, fit): return np.sqrt(stats.gamma.isf(p, fit[0], scale=fit[1]))


def cond_fit(M, sd):
    """Gamma regression: M^2 has mean exp(b0 + b1 ln sd) and shape k. Returns (b0, b1, k, min sd, max sd)."""
    y, u = np.asarray(M) ** 2, np.log(np.asarray(sd)); c = u.mean()
    def nll(t):
        mu = np.exp(np.clip(t[0] + t[1] * (u - c), -40, 40)); k = np.exp(np.clip(t[2], -5, 5)); return -stats.gamma.logpdf(y, k, scale=mu / k).mean()
    t = optimize.minimize(nll, [np.log(y.mean()), 0., -.4], method='Nelder-Mead', options=dict(xatol=1e-4, fatol=1e-7, maxiter=2000)).x
    return float(t[0] - t[1] * c), float(t[1]), float(np.exp(t[2])), float(np.min(sd)), float(np.max(sd))


def _scale(sd, f): return np.exp(f[0] + f[1] * np.log(np.maximum(sd, f[3]))) / f[2]      # below the range seen: threshold held, not lowered
def cond_p(M, sd, f): return stats.gamma.sf(np.asarray(M) ** 2, f[2], scale=_scale(sd, f))
def cond_thr(p, sd, f): return np.sqrt(stats.gamma.isf(p, f[2], scale=_scale(sd, f)))


def bh(p, q=0.05, dependent=False):
    """Benjamini-Hochberg flags; dependent=True gives Benjamini-Yekutieli, valid under any dependence."""
    p = np.asarray(p); n = len(p)
    if not n: return np.zeros(0, bool)
    if dependent: q = q / np.sum(1 / np.arange(1, n + 1))
    o = np.argsort(p); ok = np.nonzero(p[o] <= q * np.arange(1, n + 1) / n)[0]; f = np.zeros(n, bool)
    if len(ok): f[o[:ok[-1] + 1]] = True
    return f


# ------------------------------------------------------------------ one map
def calibrate(B, mm, width_mm=20., band_name='narrow', null='table', draws=2000, seed=1, step_frac=1.0):
    """Statistic and p for every patch. Returns rows and a line saying which null was used."""
    lo_hi = band(band_name); flt = Filter(int(round(HEIGHT_MM / mm)), mm, lo_hi); rows = measure(B, mm, width_mm, flt, step_frac); rng = np.random.default_rng(seed)
    if not rows: return rows, 'no patch has 90 per cent of its area covered'
    x, sd = np.array([r['M'] for r in rows]), np.array([r['sd'] for r in rows])
    if null == 'table':
        key = (band_name, int(width_mm))
        if key not in TABLE or width_mm != int(width_mm): raise SystemExit('No frozen table for %s. Use --null transpose.' % (key,))
        f = TABLE[key]; p = cond_p(x, sd, f); out = int(((sd < f[3]) | (sd > f[4])).sum())
        note = 'frozen table (transposed development windings of PHerc. 0139, one ink model)' + ('; %d patches have a contrast outside the range it was made on' % out if out else '')
    elif null == 'shift':
        p = np.empty(len(x))
        for i, r in enumerate(rows):
            d = shift_draws(B[r['r']:r['r'] + r['n'], r['c']:r['c'] + r['m']], flt, draws, rng)[0]
            cnt = (1 + (d >= x[i]).sum()) / (1 + draws); p[i] = cnt if cnt > 20 / draws else min(cnt, float(gamma_p(x[i], gamma_fit(d))))
        note = 'column shift: FAR TOO GENEROUS, for comparison only'
    else:
        maps = [B.T] if null == 'transpose' else [phase_surrogate(B, rng) for _ in range(10)]
        q = [r for m_ in maps for r in measure(m_, mm, width_mm, flt, .5)]
        if len(q) < 30: raise SystemExit('Only %d null patches in this map: too few. Use a larger map, a smaller --width, or --null table.' % len(q))
        p = cond_p(x, sd, cond_fit([r['M'] for r in q], [r['sd'] for r in q]))
        note = '%s of this map, %d overlapping null patches%s' % (null, len(q), '; under 200, so p is rough below 0.01' if len(q) < 200 else '')
    for r, a, b_, c_ in zip(rows, p, bh(p), bh(p, dependent=True)): r.update(p=float(a), fdr5=bool(b_), fdr5_any_dependence=bool(c_))
    return rows, note


def overlay(x, valid, rows, k):
    """Grey map; patch outline: thick orange p <= 0.001, orange p <= 0.01, thin blue p <= 0.1, thin grey otherwise."""
    g = np.where(valid, np.clip(x, 0, 255), 0).astype(np.uint8); im = np.repeat(g[..., None], 3, 2)
    for r in rows:
        col, t = ((230, 120, 0), 7) if r['p'] <= .001 else ((230, 120, 0), 3) if r['p'] <= .01 else ((60, 130, 220), 2) if r['p'] <= .1 else ((110, 110, 110), 1)
        a, b, c, d = r['r'] * k + 3, (r['r'] + r['n']) * k - 3, r['c'] * k + 3, (r['c'] + r['m']) * k - 3
        im[a:a + t, c:d] = im[b - t:b, c:d] = col; im[a:b, c:c + t] = im[a:b, d - t:d] = col
    return im


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('map'); ap.add_argument('--mm-per-px', type=float, required=True); ap.add_argument('--out', default='rowcal_out')
    ap.add_argument('--width', type=float, default=20.); ap.add_argument('--band', default='narrow', help='narrow, broad, or LO,HI in mm')
    ap.add_argument('--null', default='table', choices=['table', 'transpose', 'shift', 'phase'])
    ap.add_argument('--invalid-at-or-below', type=float, default=None, help='pixels at or below this value carry no prediction (default: none; NaN is always missing)')
    a = ap.parse_args(argv)
    if a.mm_per_px <= 0 or a.mm_per_px > 0.5: ap.error('--mm-per-px must be above 0 and at most 0.5')
    x = read_map(a.map); valid = np.isfinite(x)
    if a.invalid_at_or_below is not None: valid &= x > a.invalid_at_or_below
    if a.invalid_at_or_below is None and (x <= 6).mean() > .02: print('warning: %.0f %% of the pixels are black. If black means "no prediction", give --invalid-at-or-below 6, or patches at the edge may be flagged wrongly.' % (100 * (x <= 6).mean()))
    B, mm = to_blocks(x, valid, a.mm_per_px); rows, note = calibrate(B, mm, a.width, a.band, a.null)
    k = max(1, int(round(BLOCK_MM / a.mm_per_px)))
    with open(a.out + '.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow('x_mm y_mm width_mm height_mm M R period_mm mean cover p fdr5 fdr5_any_dependence'.split())
        for r in rows: w.writerow([round(r['c'] * mm, 2), round(r['r'] * mm, 2), round(r['m'] * mm, 2), round(r['n'] * mm, 2), round(r['M'], 4), round(r['R'], 4), round(r['period'], 2), round(r['mean'], 1), round(r['cover'], 3), '%.3g' % r['p'], int(r['fdr5']), int(r['fdr5_any_dependence'])])
    write_png(a.out + '.png', overlay(x, valid, rows, k)); n = len(rows)
    print('null:', note); print('patches:', n)
    for q in (.1, .01, .001):
        if n: print('p <= %-5g: %d patches; about %.1f expected by chance' % (q, sum(r['p'] <= q for r in rows), q * n))
    print('Rows in this map, not ink, and nothing about content.')


if __name__ == '__main__': main()
