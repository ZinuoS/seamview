#!/usr/bin/env python3
# MIT License. Copyright (c) 2026 Zinuo Shi
"""Draws the seam measure of a `run` from its seams.csv: r at each seam beside the mean and 95 % point of its shifted control.
    python analysis/seam_chart.py examples/PHerc0139/seams.csv docs/fig_seams.png
Needs matplotlib, which is not in requirements.txt."""
import csv, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = list(csv.DictReader(open(sys.argv[1]))); x = range(len(R)); f = lambda k: [float(r[k]) for r in R]; r, cm, c95 = f('r'), f('control_mean'), f('control_p95')
col = ['#9a9a9a' if q['primary'] != '1' else '#1d4f9e' if float(q['p']) < .05 else '#b5491b' if float(q['r']) < float(q['control_mean']) else '#444444' for q in R]
fig, ax = plt.subplots(figsize=(11, 4.2), dpi=150); ax.vlines(x, cm, c95, color='#c9cfcc', lw=6, label='shifted control: mean to 95 % point'); ax.scatter(x, r, c=col, s=34, zorder=3)
for c, t in (('#1d4f9e', 'true join, p < 0.05 against its own control'), ('#444444', 'true join, above the mean of its control'), ('#b5491b', 'true join, below the mean of its control'), ('#9a9a9a', 'not counted')): ax.scatter([], [], c=c, s=34, label=t)
ax.axhline(0, color='k', lw=.5); ax.set_xticks(list(x)); ax.set_xticklabels([q['join'] for q in R], rotation=90, fontsize=7); ax.set_ylabel('r of the row profiles across the seam'); ax.set_xlabel('seam, outer end to inner end'); ax.legend(fontsize=8, frameon=False, ncol=2, loc='upper center', bbox_to_anchor=(.5, 1.2))
for s in ('top', 'right'): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(sys.argv[2], metadata={'Software': None}, pil_kwargs={'optimize': True})
