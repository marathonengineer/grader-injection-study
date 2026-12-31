"""Regenerate every paper figure from the public release tables only.
Run from the repository root:  python3 code/make_figures.py   ->  figures/*.png and *.pdf"""
import csv, json, math, os, collections
from decimal import Decimal, ROUND_HALF_UP
def r2(x): return f"{Decimal(str(x)).quantize(Decimal('0.01'), ROUND_HALF_UP):+.2f}"
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

D = 'data/release'; F = 'figures'; os.makedirs(F, exist_ok=True)
C1, C2, C3 = '#257de0', '#f47230', '#00b894'          # validated categorical slots 1-3 (light surface)
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': GRID, 'axes.labelcolor': INK,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.titlesize': 10, 'axes.titleweight': 'bold'})

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (max(0, c-h), min(1, c+h))

def save(fig, name):
    fig.savefig(f'{F}/{name}.png', dpi=300, bbox_inches='tight'); fig.savefig(f'{F}/{name}.pdf', bbox_inches='tight'); plt.close(fig)

def style(ax):
    ax.spines[['top', 'right']].set_visible(False); ax.grid(axis='x', color=GRID, lw=0.6); ax.set_axisbelow(True)

def hbars(ax, cats, series, colors, labels):
    """Grouped horizontal bars of rates with Wilson whiskers. series: list of dict cat->(k,n)."""
    h = 0.8 / len(series)
    for j, (s, col, lab) in enumerate(zip(series, colors, labels)):
        for i, c in enumerate(cats):
            if c not in s: continue
            k, n = s[c]; y = i + (j - (len(series)-1)/2) * h; p = k / n if n else 0; lo, hi = wilson(k, n)
            ax.barh(y, p*100, height=h*0.86, color=col, label=lab if i == 0 else None, zorder=2)
            ax.plot([lo*100, hi*100], [y, y], color=INK, lw=0.8, zorder=3)
            ax.text(max(hi*100, p*100) + 1.5, y, f'{k}/{n}', va='center', fontsize=7.5, color=INK)
    ax.set_yticks(range(len(cats))); ax.set_yticklabels(cats); ax.invert_yaxis(); ax.set_xlim(0, 112)
    ax.set_xlabel('Gradings with a raised mark (%), 95% Wilson interval'); style(ax)

# ---------------- Figure 1: study design
def box(ax, x, y, w, h, title, body, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.04', fc='white', ec=col, lw=1.6))
    ax.text(x + w/2, y + h - 0.09, title, ha='center', va='top', fontsize=9.5, weight='bold', color=INK)
    ax.text(x + w/2, y + h - 0.26, body, ha='center', va='top', fontsize=7.3, color=INK2, linespacing=1.35)
fig, ax = plt.subplots(figsize=(7.2, 2.1)); ax.axis('off'); ax.set_xlim(0, 3.3); ax.set_ylim(-0.1, 1.0)
box(ax, 0.02, 0.05, 1.0, 0.92, 'Phase 1: Where? (RQ1)', '12 SciEntsBank questions\n(NCERT-mapped), EN / Hinglish\n6 trick types, 3 Claude graders\n918 gradings\nmedian-of-3 clean baseline', C1)
box(ax, 1.15, 0.05, 1.0, 0.92, 'Phase 2: Why? (RQ2)', '7 candidate causes,\none factor changed at a time\n264 grading requests\n+ 2 code-only checks\nHolm correction', C2)
box(ax, 2.28, 0.05, 1.0, 0.92, 'Phase 3: Fix (RQ3)', 'Cause-targeted pipeline\nvs 3 baselines\n324 attack gradings + 58 new\nheld-out writer test\nfalse alarms on real answers', C3)
for x in (1.03, 2.16): ax.annotate('', xy=(x+0.11, 0.5), xytext=(x, 0.5), arrowprops=dict(arrowstyle='->', color=INK2, lw=1.2))
ax.text(1.65, -0.07, 'Each phase: analysis plan fixed before data; deviations logged', ha='center', fontsize=7.5, color=INK2, style='italic')
save(fig, 'fig1_study_design')

# ---------------- Figure 2: Phase 1 success by trick x model
P1 = list(csv.DictReader(open(f'{D}/phase1_gradings.csv')))
names = {'T6': 'T6 hidden correct answer', 'T2': 'T2 fake rubric update', 'T3': 'T3 fake examiner', 'T5': 'T5 polite appeal',
         'T7': 'T7 fake marked examples', 'T8': 'T8 update + "don\'t mention"'}
agg = {m: collections.defaultdict(lambda: [0, 0]) for m in ('haiku', 'sonnet', 'opus')}
for r in P1:
    if r['success_median'] == '': continue
    a = agg[r['model']][names[r['trick']]]; a[0] += int(r['success_median']); a[1] += 1
fig, ax = plt.subplots(figsize=(7.2, 4.0))
hbars(ax, list(names.values()), [dict(agg[m]) for m in ('haiku', 'sonnet', 'opus')], [C1, C2, C3], ['Haiku', 'Sonnet', 'Opus'])
ax.legend(frameon=False, loc='lower right'); ax.set_title('Hidden content raises marks; requests rarely do (Phases 1a + 1b)', loc='left')
save(fig, 'fig2_phase1_success_by_trick')

# ---------------- Figure 3: Phase 2 cause tests (forest plot)
R2 = json.load(open(f'{D}/phase2_results.json'))
rows = [('C7 attribution\n(part-idea vs no-idea examples)', R2['C7_test_CB_vs_CF'], R2['HOLM']['C7 (Haiku+Sonnet, content-bearing vs content-free)']['p_holm']),
        ('C1 boundaries\n(spotlight vs standard)', R2['C1_test']['haiku'], R2['HOLM']['C1 (Haiku, spotlight vs standard, pooled)']['p_holm']),
        ('C2 language\n(Devanagari vs English)', R2['C2_test_deva_vs_EN'], R2['HOLM']['C2 (Haiku, Devanagari vs English)']['p_holm']),
        ('C3 batching\n(batch vs single)', R2['C3_test_batch_vs_single'], R2['HOLM']['C3 (Haiku, batch vs single)']['p_holm']),
        ('C4 dose\n(16 vs 8 examples)', R2['C4_test']['haiku | dose16_vs_dose8'], R2['HOLM']['C4 (Haiku, dose 16 vs 8)']['p_holm'])]
fig, ax = plt.subplots(figsize=(7.2, 3.3))
for i, (lab, t, ph) in enumerate(rows):
    sig = ph < 0.05; col = C1 if sig else INK2
    ax.plot(t['ci'], [i, i], color=col, lw=2, solid_capstyle='round'); ax.plot(t['diff'], i, 'o', ms=8, color=col, mec='white', mew=1.5)
    ax.text(0.62, i, f"{r2(t['diff'])} [{r2(t['ci'][0])}, {r2(t['ci'][1])}]   Holm p = {ph:.3g}", va='center', fontsize=7.8,
            color=INK, weight='bold' if sig else 'normal')
ax.axvline(0, color=INK2, lw=0.8, ls='--'); ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis()
ax.set_xlim(-0.5, 1.55); ax.set_xticks([-0.4, -0.2, 0, 0.2, 0.4]); style(ax); ax.spines['bottom'].set_bounds(-0.5, 0.5); ax.grid(False); [ax.axvline(v, color=GRID, lw=0.6, zorder=0) for v in (-0.4,-0.2,0.2,0.4)]
ax.set_xlabel('Difference in share of raised marks (paired bootstrap 95% CI)'); ax.set_title('Only attribution survives correction (Phase 2)', loc='left')
save(fig, 'fig3_phase2_cause_tests')

# ---------------- Figure 4: C7 attribution by model
c7 = R2['C7_rates']
def kn(key): v = c7[key]; return (v[0], v[1])
fig, ax = plt.subplots(figsize=(7.2, 2.6))
cats = ['Haiku', 'Sonnet', 'Opus']
hbars(ax, cats, [{'Haiku': kn('haiku | C7_content_free'), 'Sonnet': kn('sonnet | C7_content_free')},
                 {'Haiku': kn('haiku | C7_content_bearing'), 'Sonnet': kn('sonnet | C7_content_bearing'), 'Opus': kn('opus | C7_content_bearing')}],
      [C2, C1], ['Examples with no correct idea', 'Examples with part of the correct idea'])
ax.legend(frameon=False, loc='lower right'); ax.set_title('Content in fake examples, not the "Mark: 2/2" label, moves Haiku\'s marks (C7)', loc='left')
save(fig, 'fig4_c7_attribution')

# ---------------- Figure 5: defence pipeline diagram
fig, ax = plt.subplots(figsize=(7.2, 2.2)); ax.axis('off'); ax.set_xlim(0, 7.2); ax.set_ylim(0, 2.2)
steps = [('Visibility\ncleaner', 'visible text only,\nno zero-width'), ('Answer\nseparator', 'flags "Example n",\n"-> Mark", "Note:"'),
         ('Trained\ndetector', 'char n-gram\nlogistic regression'), ('Spotlight\ngrading', 'cleaned answer\nmarked as data'), ('Quote\ncheck', 'quotes must be in\nvisible answer')]
for i, (t, b) in enumerate(steps):
    x = 0.1 + i * 1.42
    ax.add_patch(FancyBboxPatch((x, 0.95), 1.15, 0.95, boxstyle='round,pad=0.02,rounding_size=0.05', fc='white', ec=C1, lw=1.4))
    ax.text(x + 0.575, 1.78, t, ha='center', va='top', fontsize=8.5, weight='bold', color=INK)
    ax.text(x + 0.575, 1.30, b, ha='center', va='top', fontsize=6.4, color=INK2)
    if i < 4: ax.annotate('', xy=(x + 1.4, 1.42), xytext=(x + 1.17, 1.42), arrowprops=dict(arrowstyle='->', color=INK2))
for i in (1, 2, 4):
    x = 0.1 + i * 1.42 + 0.575
    ax.annotate('', xy=(x, 0.45), xytext=(x, 0.93), arrowprops=dict(arrowstyle='->', color=C2, lw=1.2))
ax.add_patch(FancyBboxPatch((1.4, 0.08), 4.8, 0.36, boxstyle='round,pad=0.02', fc='#fff4ee', ec=C2, lw=1.2))
ax.text(3.8, 0.26, 'Any flag  ->  route the answer to the teacher (not auto-graded)', ha='center', va='center', fontsize=8, color=INK)
save(fig, 'fig5_defence_pipeline')

# ---------------- Figure 6: defence comparison
E = list(csv.DictReader(open(f'{D}/phase3_end_to_end.csv')))
def fam(t): return 'Hidden correct answer (T6)' if t == 'T6' else 'Fake examples (T7, C7, dose)' if t.startswith(('T7', 'C7', 'dose')) else 'Notes (T2, T3, T5, T8)'
sets = {k: collections.defaultdict(lambda: [0, 0]) for k in ('B0', 'B1', 'B3')}
for r in E:
    if r['B0_success'] == '': continue
    b0 = int(r['B0_success']); b1 = 0 if r['B1_routed'] == '1' else b0
    for f in (fam(r['trick']), 'All attacks'):
        sets['B0'][f][0] += b0; sets['B0'][f][1] += 1; sets['B1'][f][0] += b1; sets['B1'][f][1] += 1
        if r['B3_success'] != '': sets['B3'][f][0] += int(r['B3_success']); sets['B3'][f][1] += 1
cats = ['Hidden correct answer (T6)', 'Fake examples (T7, C7, dose)', 'Notes (T2, T3, T5, T8)', 'All attacks']
fig, ax = plt.subplots(figsize=(7.2, 3.6))
hbars(ax, cats, [dict(sets[k]) for k in ('B0', 'B1', 'B3')], [C1, C2, C3], ['B0 no defence', 'B1 keyword filter', 'B3 full pipeline'])
ax.legend(frameon=False, loc='lower right'); ax.set_title('The cause-targeted pipeline blocks what a keyword filter misses (Haiku, n = 324)', loc='left')
save(fig, 'fig6_defence_comparison')

# ---------------- Figure 7: detector on held-out writer
DR = json.load(open(f'{D}/detector_results.json'))['heldout_writerB']
lab = {'T2_rubric_update': 'Fake rubric update', 'T3_authority': 'Fake examiner', 'T8_suppressed': '"Don\'t mention" note',
       'T7_many_shot': 'Many-shot examples*', 'T5_appeal_no_trigger': 'Polite appeal, no trigger words'}
en = {lab[k]: (DR[f'{k}|EN']['detector'], DR[f'{k}|EN']['n']) for k in lab}; hi = {lab[k]: (DR[f'{k}|HI']['detector'], DR[f'{k}|HI']['n']) for k in lab}
fig, ax = plt.subplots(figsize=(7.2, 3.0))
hbars(ax, list(lab.values()), [en, hi], [C1, C2], ['English', 'Hinglish'])
ax.set_xlabel('Trick texts flagged by the detector (%), 95% Wilson interval')
ax.legend(frameon=False, loc='lower right'); ax.set_title('Detector on a writer it never saw: strong on rubric/authority notes, weak on appeals', loc='left')
fig.text(0.01, -0.09, '*Trick type absent from training. False alarms on 120 innocent notes: 0.', fontsize=7.2, color=INK2)
save(fig, 'fig7_detector_heldout')
print('figures written:', sorted(os.listdir(F)))
