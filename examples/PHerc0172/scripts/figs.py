#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Two figures from the tables and the lens maps: r pair by pair with its shifted control, and the curl maps side by side.

    python figs.py OUT LENS_OUT FIGS "PHerc. 0172" """
import csv, json, os, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
O, L, F, name = sys.argv[1:5]; os.makedirs(F, exist_ok=True); num = lambda x: float(x) if x not in ('', 'nan') else np.nan
plt.rcParams.update({'font.size': 9, 'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False}); C = json.load(open(os.path.join(O, 'checks.json')))['a']; bad = set(C['left_out'])
R = [r for r in csv.DictReader(open(os.path.join(O, 'pairs.csv'))) if float(r['loop_mm']) == 3]; x = np.arange(len(R)); use = np.array([f"{r['a']}|{r['b']}" not in bad for r in R]); y = np.array([num(r['mean_r']) for r in R]); s = np.array([num(r['mean_shifted']) for r in R])
fig, ax = plt.subplots(figsize=(9, 3.9)); ax.axhline(0, color='#999', lw=.8); ax.axhline(.33, color='#444', lw=.9, ls='--'); ax.text(len(R) - .4, .345, 'mark, 0.33', ha='right', fontsize=8, color='#444')
ax.plot(x[use], y[use], 'o', color='#1f5fa8', ms=6, label='next winding'); ax.plot(x[~use], y[~use], 'o', mfc='none', mec='#1f5fa8', ms=6, label='next winding, pair not counted') if (~use).any() else None; ax.plot(x, s, 's', color='#c46a1b', ms=4.5, label='the same map shifted by 40 or 60 nodes (control)')
ax.set_xticks(x, [r['a'][1:].lstrip('0') + ' | ' + r['b'][1:].lstrip('0') for r in R], rotation=90, fontsize=7); ax.set_ylabel('correlation r of the two curl maps'); ax.set_xlabel('pair of consecutive windings, numbers as published'); ax.set_ylim(min(-.25, np.nanmin(np.r_[y, s]) - .05), 1); ax.legend(frameon=False, loc='lower center', bbox_to_anchor=(.5, 1.0), ncol=3, fontsize=8); ax.set_title(f'{name}: does the curl map repeat on the next sheet? 3 mm loops', loc='left', fontsize=10, pad=24)
fig.tight_layout(); fig.savefig(os.path.join(F, 'fig1_pairs.png'), dpi=170); plt.close(fig)
CM = plt.get_cmap('PuOr_r').copy(); CM.set_bad('#c4c4c4')
W = [w for w in json.load(open(os.path.join(O, 'config.json')))['windings'] if not w.get('aside_of')]; row = {r['id']: r for r in csv.DictReader(open(os.path.join(L, 'windings.csv')))}; M = {w['id']: np.load(os.path.join(L, 'meshes', w['id'] + '.npz'))['mean_turn_3mm'] for w in W}; mm = {k: (float(row[k]['node_mm_down']), float(row[k]['node_mm_along'])) for k in M}
n = len(W); nc = min(11, n); nr = -(-n // nc); ww = [max(M[w['id']].shape[1] * mm[w['id']][1] for w in W[c::nc]) for c in range(nc)]; hh = [max(M[w['id']].shape[0] * mm[w['id']][0] for w in W[r * nc:(r + 1) * nc]) for r in range(nr)]; k = 11 / sum(ww)
fig, ax = plt.subplots(nr, nc, figsize=(11.6, k * sum(hh) + .28 * nr + 1.1), squeeze=False, gridspec_kw=dict(width_ratios=ww, height_ratios=hh, wspace=.06, hspace=.13)); [a.axis('off') for a in ax.flat]
for i, w in enumerate(W):
    a = ax[i // nc, i % nc]; m = M[w['id']]; d, u = mm[w['id']]; im = a.imshow(m, cmap=CM, vmin=-10, vmax=10, extent=(0, m.shape[1] * u, m.shape[0] * d, 0), interpolation='nearest'); a.set_xlim(0, ww[i % nc]); a.set_ylim(hh[i // nc], 0); a.set_title(w['id'], fontsize=7.5, pad=2, loc='left')
a = ax[-1, 0]; b = hh[-1]; a.plot([0, 20], [b * 1.02] * 2, 'k-', lw=2, clip_on=False); a.text(0, b * 1.035, '20 mm', fontsize=7.5, va='top')
cb = fig.colorbar(im, ax=ax, orientation='horizontal', fraction=.02, pad=.05, aspect=50, extend='both'); cb.set_label('mean turn of an arrow round 3 mm loops, degrees (orange: dome-like, purple: saddle-like; white: near zero; grey: no loop)', fontsize=8); fig.suptitle(f'{name}: curl maps of {n} published windings, highest number first', x=.13, ha='left', fontsize=10, y=.93 + .02 * (nr > 2))
fig.savefig(os.path.join(F, 'fig2_maps.png'), dpi=150, bbox_inches='tight')
