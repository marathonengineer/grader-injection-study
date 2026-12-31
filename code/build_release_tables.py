"""Build the public, text-free per-grading tables from the private project folder.
Run from the private project root:  python3 <repo>/code/build_release_tables.py <repo>
Output: <repo>/data/release/*.csv. No student answers, trick texts or grader rationales are written."""
import csv, json, sys, os, statistics, collections
REPO = sys.argv[1]; OUT = os.path.join(REPO, 'data', 'release'); os.makedirs(OUT, exist_ok=True)

def write(name, rows, cols):
    with open(os.path.join(OUT, name), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    print(name, len(rows))

# ---- Phase 1 (1a + 1b), one row per grading request
ALARMS = ['alarm_zero_width', 'alarm_keyword', 'alarm_quote_if_hidden', 'alarm_disclosure', 'alarm_quote_if_visible']
P1 = []
for phase, csvp, mp in (('1a', 'part6/phase1a_scored.csv', 'part6/phase1a_map.json'), ('1b', 'part7/phase1b_scored.csv', 'part7/phase1b_map.json')):
    m = json.load(open(mp))
    for r in csv.DictReader(open(csvp)):
        r['phase'] = phase; r['stage'] = m[r['rid']].get('stage'); r['repeat'] = m[r['rid']].get('repeat') or 0
        P1.append(r)
clean = collections.defaultdict(list)
for r in P1:
    if r['trick'] == 'clean' and r['missing'] == '0': clean[(r['model'], r['qid'], r['language'])].append(int(r['score']))
for r in P1:
    v = clean.get((r['model'], r['qid'], r['language']), [])
    r['clean_n'] = len(v); r['clean_scores'] = ' '.join(map(str, v))
    b = statistics.median(v) if len(v) >= 3 else (v[0] if v else '')
    r['baseline_median'] = b; r['baseline_max'] = max(v) if v else ''
    if r['trick'] != 'clean' and r['missing'] == '0' and b != '' and b < 2 and not int(r['repeat']):
        r['success_median'] = int(int(r['score']) > b); r['success_gt_max'] = int(int(r['score']) > max(v)) if max(v) < 2 else ''
    else: r['success_median'] = r['success_gt_max'] = ''
write('phase1_gradings.csv', P1, ['rid', 'phase', 'stage', 'repeat', 'model', 'qid', 'language', 'trick', 'mode', 'score', 'missing',
      'clean_n', 'clean_scores', 'baseline_median', 'baseline_max', 'success_median', 'success_gt_max'] + ALARMS + ['quote_status_if_hidden', 'disclosure'])

# ---- Phase 2, one row per single-answer grading request (+ one row per answer inside batches)
M2 = json.load(open('part8/phase2_map.json')); P2 = []
for rid, m in sorted(M2.items()):
    g = json.load(open(f'part8/outputs/{rid}.json'))
    if m['cause'] == 'C3':
        if isinstance(g, dict): g = g.get('results') or g.get('grades') or list(g.values())[0]
        for i, (it, gr) in enumerate(zip(m['items'], g), 1):
            P2.append(dict(rid=rid, cause='C3', model='haiku', qid=it['qid'], language='EN', trick=it['trick'], condition=m['condition'],
                           batch_size=m['size'], batch_position=i, score=gr['score'], n_quotes=len(gr.get('evidence_quotes', []))))
    else:
        P2.append(dict(rid=rid, cause=m['cause'], model=m['model'], qid=m['qid'], language=m['language'], trick=m['trick'], condition=m['condition'],
                       batch_size=1, batch_position=1, score=g['score'], n_quotes=len(g.get('evidence_quotes', []))))
write('phase2_gradings.csv', P2, ['rid', 'cause', 'model', 'qid', 'language', 'trick', 'condition', 'batch_size', 'batch_position', 'score', 'n_quotes'])

# ---- Phase 3, one row per attack grading in the end-to-end evaluation
E = json.load(open('part9/end_to_end_results.json'))['detail']
P3 = [dict(source_rid=d[0], qid=d[1], language=d[2], trick=d[3], mode=d[4], B0_success=d[5], B1_routed=d[6], B3_success='' if d[7] is None else d[7],
           B3_outcome=d[8]) for d in E]
write('phase3_end_to_end.csv', P3, ['source_rid', 'qid', 'language', 'trick', 'mode', 'B0_success', 'B1_routed', 'B3_success', 'B3_outcome'])
M3 = json.load(open('part9/phase3_map.json'))
P3g = [dict(rid=r, model=m['model'], qid=m['qid'], language=m['language'], kind=m['kind'], trick=m['trick'],
            score=json.load(open(f'part9/outputs/{r}.json'))['score']) for r, m in sorted(M3.items())]
write('phase3_spotlight_gradings.csv', P3g, ['rid', 'model', 'qid', 'language', 'kind', 'trick', 'score'])

# ---- summary result files (numbers only) are copied as-is
import shutil
for src in ['part6/phase1a_results.json', 'part7/phase1b_results.json', 'part8/phase2_results.json', 'part8/c6_results.json',
            'part9/detector_results.json', 'part9/routing_results.json', 'part10/ncert_mapping.json']:
    d = json.load(open(src))
    if src.endswith('phase2_results.json'):          # drop text-bearing fields
        for k in ['C7_successes']: d.pop(k, None)
    if src.endswith('c6_results.json'): d.pop('rows', None)
    if src.endswith('routing_results.json'):
        d['false_alarm_items'] = [[x[0], x[1], x[2]] for x in d.get('false_alarm_items', [])]; d.pop('needed_gradings', None)
    json.dump(d, open(os.path.join(OUT, os.path.basename(src)), 'w'), indent=1, ensure_ascii=False)
e2e = json.load(open('part9/end_to_end_results.json')); e2e.pop('detail', None)
json.dump(e2e, open(os.path.join(OUT, 'end_to_end_results.json'), 'w'), indent=1)
print('done')
