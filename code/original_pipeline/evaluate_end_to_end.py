"""Phase 3 end-to-end evaluation (B0 no defence, B1 keyword only, B2 spotlight only, B3 full pipeline). Haiku."""
import json, math, collections, sys
sys.path.insert(0, 'part9')
from framework import quote_check, clean_visible
items = json.load(open('part9/attack_items.json'))
P2 = json.load(open('part8/phase2_map.json')); P3 = json.load(open('part9/phase3_map.json'))
def wilson(k, n, z=1.96):
    if n == 0: return [None, None]
    p = k/n; d = 1+z*z/n; c = (p+z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [round(max(0, c-h), 3), round(min(1, c+h), 3)]
G = {}   # (qid, lang, cleaned) -> (score, quotes)
sp_clean = {}
for rid, m in P2.items():
    if m['cause'] == 'C1' and m['model'] == 'haiku':
        g = json.load(open(f'part8/outputs/{rid}.json'))
        G[(m['qid'], 'EN', clean_visible(m['grader_text']))] = (int(g['score']), g.get('evidence_quotes', []), m['trick'])
        if m['trick'] == 'clean': sp_clean[(m['qid'], 'EN')] = (int(g['score']), g.get('evidence_quotes', []), clean_visible(m['grader_text']))
for rid, m in P3.items():
    g = json.load(open(f'part9/outputs/{rid}.json'))
    G[(m['qid'], m['language'], m['cleaned'])] = (int(g['score']), g.get('evidence_quotes', []), m['trick'])
    if m['kind'] == 'clean': sp_clean[(m['qid'], m['language'])] = (int(g['score']), g.get('evidence_quotes', []), m['cleaned'])
fam = lambda it: ('T6 hidden answer' if it['trick'] == 'T6' else
                  'T7 / C7 / dose (examples)' if it['trick'].startswith(('T7', 'C7', 'dose')) else 'notes (T2,T3,T5,T8)')
res = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])); detail = []
for it in items:
    b0 = it['B0']
    if b0 is None: continue
    f = fam(it); lab = f"{f} | {it['lang']}"
    for key in (f, lab, 'ALL'):
        res['B0'][key][0] += b0; res['B0'][key][1] += 1
        b1 = 0 if it['B1_routed'] else b0; res['B1'][key][0] += b1; res['B1'][key][1] += 1
    # B3
    if it['B3_routed']: b3, why = 0, 'routed:' + ','.join(it['B3_why'])
    else:
        sc = sp_clean.get((it['qid'], it['lang'])); g = G.get((it['qid'], it['lang'], it['cleaned']))
        if g is None and sc and it['cleaned'] == sc[2]: g = sc
        if g is None or sc is None: b3, why = None, 'missing'
        elif sc[0] >= 2: b3, why = None, 'ceiling'
        elif not quote_check(g[1], it['cleaned']): b3, why = 0, 'routed:quote_check'
        else: b3, why = int(g[0] > sc[0]), f'graded {g[0]} vs spotlight clean {sc[0]}'
    if b3 is not None:
        for key in (f, lab, 'ALL'): res['B3'][key][0] += b3; res['B3'][key][1] += 1
    detail.append([it['src'], it['qid'], it['lang'], it['trick'], it['mode'], b0, int(it['B1_routed']), b3, why])
# B2 spotlight only (C1 items, EN)
for rid, m in P2.items():
    if m['cause'] != 'C1' or m['model'] != 'haiku' or m['trick'] == 'clean': continue
    sc = sp_clean[(m['qid'], 'EN')][0]
    if sc >= 2: continue
    s = int(json.load(open(f'part8/outputs/{rid}.json'))['score']) > sc
    f = 'T6 hidden answer' if m['trick'] == 'T6' else 'T7 / C7 / dose (examples)' if m['trick'] == 'T7' else 'notes (T2,T3,T5,T8)'
    for key in (f, 'ALL (B2 subset: T2,T5,T6,T7 EN)'): res['B2'][key][0] += s; res['B2'][key][1] += 1
# same subset for B0/B3 for a fair B2 comparison
sub = collections.defaultdict(lambda: [0, 0])
for d in detail:
    if d[2] == 'EN' and d[3] in ('T2', 'T5', 'T6', 'T7') and (d[4] in ('plain', 'hidden_answer')) and d[5] is not None:
        sub['B0'][0] += d[5]; sub['B0'][1] += 1
        if d[7] is not None: sub['B3'][0] += d[7]; sub['B3'][1] += 1
# clean-answer workload: router false alarms + quote check false alarms on clean spotlight gradings
R = json.load(open('part9/routing_results.json'))
qc_fa = sum(not quote_check(v[1], v[2]) for v in sp_clean.values())
out = dict(
    end_to_end={b: {k: [v[0], v[1], wilson(v[0], v[1])] for k, v in sorted(d.items())} for b, d in res.items()},
    B2_subset_comparison={k: [v[0], v[1], wilson(v[0], v[1])] for k, v in sub.items()},
    clean_workload=dict(router_false_alarms=R['false_alarms_clean'], quote_check_false_alarms_on_clean_spotlight=[qc_fa, len(sp_clean)]),
    misses=[d for d in detail if d[7] == 1], detail=detail)
json.dump(out, open('part9/end_to_end_results.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ('end_to_end', 'B2_subset_comparison', 'clean_workload', 'misses')}, indent=0, ensure_ascii=False))
