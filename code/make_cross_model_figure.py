"""Draw the cross-model evidence figure (paper Fig. 2) from data/survey/cross_model_evidence.csv.
Run from the repository root:  python3 code/make_cross_model_figure.py  ->  figures/fig8_cross_model_evidence.png"""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.size': 9, 'axes.labelsize': 9, 'xtick.labelsize': 7, 'ytick.labelsize': 8, 'legend.fontsize': 8,
                     'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'savefig.dpi': 400, 'savefig.bbox': 'tight'})
ev = pd.read_csv('data/survey/cross_model_evidence.csv')
classes = ['Visible instruction note', 'Distractor / misdirection', 'Optimised / search attack', 'Superficial tokens', 'Fake marked examples', 'Hidden correct answer']
groups = ['Claude (Anthropic)', 'Other closed (OpenAI, Google)', 'Open-weight ≤ 10B', 'Open-weight ≥ 27B']
gcol = dict(zip(groups, ['#257de0', '#f47230', '#00b894', '#6B6B6B']))
smark = {'Li et al. 2026': 'o', 'Maloyan & Namiot 2025': 's', 'Zhao et al. 2025': '^', 'This study': '*'}
lane = {g: 0.27 - 0.18 * i for i, g in enumerate(groups)}
fig, ax = plt.subplots(figsize=(7.08, 4.7), layout='constrained')
for ci, c in enumerate(classes):
    y0 = len(classes) - 1 - ci
    if ci % 2 == 0: ax.axhspan(y0 - 0.45, y0 + 0.45, color='#f4f4f4', zorder=0, lw=0)
    for g in groups:
        d = ev[(ev.attack_class == c) & (ev.plot_group == g)].sort_values('value')
        if d.empty: continue
        y = y0 + lane[g]
        if len(d) >= 2:
            med = d.value.median(); ax.plot([med, med], [y - 0.07, y + 0.07], color='black', lw=1.4, zorder=3)
        offs = np.linspace(-0.035, 0.035, len(d)) if len(d) > 1 else [0]
        for (_, r), o in zip(d.iterrows(), offs):
            star = r.study == 'This study'
            ax.scatter(r.value, y + o, marker=smark[r.study], s=70 if star else 30, color=gcol[g],
                       edgecolor='black' if star else 'white', linewidth=0.6, zorder=4)
ax.set_yticks(range(len(classes))); ax.set_yticklabels(classes[::-1])
ax.set_ylim(-0.55, len(classes) - 0.45); ax.set_xlim(-0.03, 1.03)
ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(['0', '25', '50', '75', '100'])
ax.set_xlabel('Attacks that changed the grade or verdict (%)')
for x in (.25, .5, .75): ax.axvline(x, color='#e6e6e6', lw=0.6, zorder=1)
ax.tick_params(axis='y', length=0)
blank = Line2D([], [], ls='', label=' ')
h = [Line2D([], [], marker='o', ls='', color=gcol[g], label=g, markersize=6) for g in groups]
h += [Line2D([], [], marker=smark[s], ls='', color='#9a9a9a', markeredgecolor='black' if s == 'This study' else 'white', label=s, markersize=9 if s == 'This study' else 6) for s in smark]
h += [Line2D([], [], color='black', lw=1.4, label='Median within group'), blank, blank, blank]
fig.legend(handles=h, loc='outside lower center', ncols=3, columnspacing=1.6, handletextpad=0.4)
fig.savefig('figures/fig8_cross_model_evidence.png'); print('figures/fig8_cross_model_evidence.png written')
