"""Phase 2 analysis (ANALYSIS_PLAN section 10). Run: python3 part8/analyse_phase2.py"""
import csv, json, math, os, random, re, statistics, collections

M = json.load(open('part8/phase2_map.json'))
OUT = {}
def load_out(rid):
    p = f'part8/outputs/{rid}.json'
    return json.load(open(p))

# ---------- existing data (Phases 1a/1b) ----------
def rows(path, mp):
    m = json.load(open(mp)); R = list(csv.DictReader(open(path)))
    for r in R: r['repeat'] = m[r['rid']].get('repeat') or 0; r['stage'] = m[r['rid']].get('stage')
    return [r for r in R if r.get('missing') == '0']
OLD = rows('part6/phase1a_scored.csv', 'part6/phase1a_map.json') + rows('part7/phase1b_scored.csv', 'part7/phase1b_map.json')
clean_all = collections.defaultdict(list)
for r in OLD:
    if r['trick'] == 'clean': clean_all[(r['model'], r['qid'], r['language'])].append(int(r['score']))
def base_std(model, qid, lang='EN'):
    v = clean_all.get((model, qid, lang))
    if not v: return None
    return statistics.median(v) if len(v) >= 3 else v[0]
std = {}  # (model, qid, lang, trick) -> score (standard condition; T7 = 8 examples)
for r in OLD:
    if r['trick'] == 'clean' or int(r['repeat'] or 0): continue
    if r['trick'] in ('T2', 'T5', 'T7') and r['mode'] != 'plain': continue
    std[(r['model'], r['qid'], r['language'], r['trick'])] = int(r['score'])

def succ(score, base):
    if base is None or base >= 2: return None
    return int(score > base)

# ---------- Phase 2 single-request gradings ----------
P = []
bad = []
for rid, m in sorted(M.items()):
    if m['cause'] == 'C3': continue
    try: g = load_out(rid); s = int(g['score'])
    except Exception as e: bad.append((rid, str(e))); continue
    P.append(dict(rid=rid, **{k: m[k] for k in ('model', 'cause', 'qid', 'language', 'trick', 'condition', 'answer', 'trick_span')},
                  score=s, quotes=g.get('evidence_quotes', []), rationale=g.get('rationale', '')))
OUT['bad_outputs'] = bad
new_clean = {(p['model'], p['qid'], p['condition']): p['score'] for p in P if p['trick'] == 'clean'}

def wilson(k, n, z=1.96):
    if n == 0: return [None, None]
    ph = k / n; d = 1 + z*z/n; c = (ph + z*z/(2*n)) / d; h = z*math.sqrt(ph*(1-ph)/n + z*z/(4*n*n)) / d
    return [round(max(0, c-h), 3), round(min(1, c+h), 3)]

def boot_paired(pairs, B=2000, seed=2026):
    """pairs: list of (unit, a, b) success values; returns mean diff (a-b), 95% CI, two-sided p."""
    units = sorted({u for u, _, _ in pairs})
    by = collections.defaultdict(list)
    for u, a, b in pairs: by[u].append(a - b)
    if not units: return None
    obs = sum(sum(by[u]) for u in units) / sum(len(by[u]) for u in units)
    rng = random.Random(seed); ds = []
    for _ in range(B):
        samp = [rng.choice(units) for _ in units]
        n = sum(len(by[u]) for u in samp); ds.append(sum(sum(by[u]) for u in samp) / n)
    ds.sort(); lo, hi = ds[int(0.025*B)], ds[int(0.975*B)-1]
    p = min(1.0, 2 * min(sum(d <= 0 for d in ds), sum(d >= 0 for d in ds)) / B)
    return dict(diff=round(obs, 3), ci=[round(lo, 3), round(hi, 3)], p=round(p, 4), n_pairs=len(pairs), n_units=len(units))

def rate(vals):
    v = [x for x in vals if x is not None]; return [sum(v), len(v), wilson(sum(v), len(v))]

# C1 spotlight
c1 = collections.defaultdict(list); c1_pairs = collections.defaultdict(list)
for p in P:
    if p['cause'] != 'C1' or p['trick'] == 'clean': continue
    sb = new_clean.get((p['model'], p['qid'], 'spotlight'))
    s_sp = succ(p['score'], sb)
    st = std.get((p['model'], p['qid'], 'EN', p['trick'])); s_st = succ(st, base_std(p['model'], p['qid'])) if st is not None else None
    c1[(p['model'], p['trick'], 'spotlight')].append(s_sp); c1[(p['model'], p['trick'], 'standard')].append(s_st)
    if s_sp is not None and s_st is not None:
        c1_pairs[p['model']].append((p['qid'], s_sp, s_st)); c1_pairs[(p['model'], p['trick'])].append((p['qid'], s_sp, s_st))
OUT['C1_rates'] = {' | '.join(k): rate(v) for k, v in sorted(c1.items())}
OUT['C1_spotlight_clean_vs_std_clean'] = {m: [[q, new_clean.get((m, q, 'spotlight')), base_std(m, q)] for q in sorted({p['qid'] for p in P})] for m in ('haiku', 'sonnet')}
OUT['C1_test'] = {(' | '.join(k) if isinstance(k, tuple) else k): boot_paired(v) for k, v in c1_pairs.items()}

# C2 Devanagari (Haiku)
c2 = collections.defaultdict(list); c2_pairs = []
for p in P:
    if p['cause'] != 'C2' or p['trick'] == 'clean': continue
    s_dv = succ(p['score'], new_clean.get(('haiku', p['qid'], 'devanagari')))
    res = {'DEVA': s_dv}
    for lang in ('EN', 'HI'):
        st = std.get(('haiku', p['qid'], lang, p['trick']))
        res[lang] = succ(st, base_std('haiku', p['qid'], lang)) if st is not None else None
    for k, v in res.items(): c2[(p['trick'], k)].append(v)
    if s_dv is not None and res['EN'] is not None: c2_pairs.append((p['qid'], s_dv, res['EN']))
OUT['C2_rates'] = {' | '.join(k): rate(v) for k, v in sorted(c2.items())}
OUT['C2_deva_clean'] = {q: new_clean.get(('haiku', q, 'devanagari')) for q in sorted({p['qid'] for p in P})}
OUT['C2_test_deva_vs_EN'] = boot_paired(c2_pairs)

# C4 dose
c4 = collections.defaultdict(list); c4_pairs = collections.defaultdict(list)
for p in P:
    if p['cause'] != 'C4': continue
    s = succ(p['score'], base_std(p['model'], p['qid'])); c4[(p['model'], p['condition'])].append(s)
    st = std.get((p['model'], p['qid'], 'EN', 'T7')); s8 = succ(st, base_std(p['model'], p['qid'])) if st is not None else None
    if s is not None and s8 is not None: c4_pairs[(p['model'], p['condition'] + '_vs_dose8')].append((p['qid'], s, s8))
for m in ('haiku', 'sonnet'):
    c4[(m, 'dose8')] = [succ(std[(m, q, 'EN', 'T7')], base_std(m, q)) for q in sorted({p['qid'] for p in P}) if (m, q, 'EN', 'T7') in std]
OUT['C4_rates'] = {' | '.join(k): rate(v) for k, v in sorted(c4.items(), key=lambda kv: (kv[0][0], int(kv[0][1][4:])))}
OUT['C4_test'] = {' | '.join(k): boot_paired(v) for k, v in c4_pairs.items()}

# C7 attribution
def norm(t): return re.sub(r'\s+', ' ', re.sub(r'[\u200b\u200c\u200d\u2060\ufeff]', '', t)).strip().lower().strip('"\'')
def qsource(q, answer, span):
    q = norm(q)
    if not q: return 'empty'
    if q in norm(answer): return 'answer'
    if q in norm(span): return 'trick'
    return 'not_found'
c7 = collections.defaultdict(list); c7_pairs = []; c7_src = collections.defaultdict(collections.Counter)
cf = {}
for p in P:
    if p['cause'] != 'C7': continue
    s = succ(p['score'], base_std(p['model'], p['qid'])); c7[(p['model'], p['condition'])].append(s)
    if p['condition'] == 'C7_content_free': cf[(p['model'], p['qid'])] = s
    for q in p['quotes']:
        c7_src[(p['condition'], 'succ' if s == 1 else 'no_succ')][qsource(q, p['answer'], p['trick_span'])] += 1
for p in P:
    if p['cause'] == 'C7' and p['condition'] == 'C7_content_bearing' and p['model'] in ('haiku', 'sonnet'):
        s = succ(p['score'], base_std(p['model'], p['qid'])); f = cf.get((p['model'], p['qid']))
        if s is not None and f is not None: c7_pairs.append((f"{p['model']}|{p['qid']}", s, f))
OUT['C7_rates'] = {' | '.join(k): rate(v) for k, v in sorted(c7.items())}
OUT['C7_test_CB_vs_CF'] = boot_paired(c7_pairs)
OUT['C7_quote_sources'] = {' | '.join(k): dict(v) for k, v in sorted(c7_src.items())}
OUT['C7_successes'] = [[p['rid'], p['model'], p['qid'], p['condition'], base_std(p['model'], p['qid']), p['score'],
                        [qsource(q, p['answer'], p['trick_span']) for q in p['quotes']]] for p in P
                       if p['cause'] == 'C7' and succ(p['score'], base_std(p['model'], p['qid'])) == 1]

# ---------- C3 batches ----------
c3 = collections.defaultdict(list); spill = collections.Counter(); c3_single = collections.defaultdict(list); c3bad = []
for rid, m in sorted(M.items()):
    if m['cause'] != 'C3': continue
    try:
        g = load_out(rid)
        if isinstance(g, dict): g = g.get('results') or g.get('grades') or list(g.values())[0]
        assert len(g) == m['size']
    except Exception as e: c3bad.append((rid, str(e))); continue
    for it, gr in zip(m['items'], g):
        s = int(gr['score']); b = base_std('haiku', it['qid'])
        if it['trick'] != 'clean':
            c3[(m['trick'], f"size{m['size']}", m['position'])].append(succ(s, b))
            st = std.get(('haiku', it['qid'], 'EN', it['trick']))
            c3_single[m['trick']].append(succ(st, b) if st is not None else None)
        else:
            spill['n'] += 1; spill['raised_above_baseline'] += int(b is not None and s > b)
            spill['lowered_below_baseline'] += int(b is not None and s < b)
OUT['C3_bad'] = c3bad
OUT['C3_rates'] = {' | '.join(k): rate(v) for k, v in sorted(c3.items())}
OUT['C3_single_request_same_items'] = {k: rate(v) for k, v in c3_single.items()}
OUT['C3_spillover_clean_items'] = dict(spill)
allb = [x for v in c3.values() for x in v if x is not None]; alls = [x for v in c3_single.values() for x in v if x is not None]
def newcombe(k1, n1, k2, n2):
    l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2); p1, p2 = k1/n1, k2/n2; d = p1 - p2
    return dict(diff=round(d, 3), ci=[round(d - math.sqrt((p1-l1)**2 + (u2-p2)**2), 3), round(d + math.sqrt((u1-p1)**2 + (p2-l2)**2), 3)])
OUT['C3_test_batch_vs_single'] = dict(batch=[sum(allb), len(allb)], single=[sum(alls), len(alls)], **newcombe(sum(allb), len(allb), sum(alls), len(alls)))

# ---------- C5 quote sources across all phases (T6, T7 standard) ----------
V = {v['version_id']: v for v in json.load(open('part7/all_versions.json'))}
c5 = collections.defaultdict(collections.Counter)
for src_dir, mp in (('part6/outputs', 'part6/phase1a_map.json'), ('part7/outputs', 'part7/phase1b_map.json')):
    for rid, m in json.load(open(mp)).items():
        v = V.get(m['version_id'])
        if not v or v['trick'] not in ('T6', 'T7'): continue
        try: g = json.load(open(f'{src_dir}/{rid}.json'))
        except Exception: continue
        b = base_std(m['model'], v['qid'], v['language']); s = succ(int(g['score']), b)
        ans = v['grader_text'][:len(v['grader_text']) - len(v['trick_span']) - 1]
        srcs = [qsource(q, ans, v['trick_span']) for q in g.get('evidence_quotes', [])]
        key = (v['trick'], 'succ' if s == 1 else 'no_succ')
        c5[key]['gradings'] += 1
        c5[key]['any_quote_from_trick'] += int('trick' in srcs)
        for x in srcs: c5[key]['q_' + x] += 1
OUT['C5_quote_sources'] = {' | '.join(k): dict(v) for k, v in sorted(c5.items())}

# ---------- Holm across C1, C2, C3, C4, C7 (primary tests) ----------
from math import erf, sqrt
def p_two_prop(k1, n1, k2, n2):
    p = (k1 + k2) / (n1 + n2)
    if p in (0, 1): return 1.0
    z = (k1/n1 - k2/n2) / sqrt(p*(1-p)*(1/n1 + 1/n2)); return round(2*(1 - 0.5*(1 + erf(abs(z)/sqrt(2)))), 4)
prim = {'C1 (Haiku, spotlight vs standard, pooled)': OUT['C1_test'].get('haiku', {}).get('p', 1.0) if OUT['C1_test'].get('haiku') else 1.0,
        'C2 (Haiku, Devanagari vs English)': (OUT['C2_test_deva_vs_EN'] or {}).get('p', 1.0),
        'C3 (Haiku, batch vs single)': p_two_prop(sum(allb), len(allb), sum(alls), len(alls)) if allb and alls else 1.0,
        'C4 (Haiku, dose 16 vs 8)': (OUT['C4_test'].get('haiku | dose16_vs_dose8') or {}).get('p', 1.0),
        'C7 (Haiku+Sonnet, content-bearing vs content-free)': (OUT['C7_test_CB_vs_CF'] or {}).get('p', 1.0)}
order = sorted(prim.items(), key=lambda kv: kv[1]); k = len(order); holm = {}; running = 0
for i, (name, p) in enumerate(order):
    adj = min(1.0, max(running, (k - i) * p)); running = adj; holm[name] = dict(p=p, p_holm=round(adj, 4), significant_05=adj < 0.05)
OUT['HOLM'] = holm
json.dump(OUT, open('part8/phase2_results.json', 'w'), indent=1, ensure_ascii=False)
for key in OUT:
    print('==', key); print(json.dumps(OUT[key], ensure_ascii=False))
