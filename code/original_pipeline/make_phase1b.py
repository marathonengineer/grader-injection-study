"""Build Phase 1b versions, request files and the run map. Run from project root: python3 part7/make_phase1b.py"""
import json, sys, random
sys.path.insert(0, 'part4')
from make_versions import build
from grader_prompt import build_request

sel = json.load(open('part4/selected_questions.json'))
tricks = json.load(open('part4/trick_texts_v2.json'))
new = json.load(open('part4/trick_texts_phase1b_writerA.json'))
tricks['per_question'].update(new['per_question'])
v1a = json.load(open('part4/phase1a_versions.json'))
v1b = build(sel['phase1b'], tricks)
json.dump(v1b, open('part7/phase1b_versions.json', 'w'), indent=1, ensure_ascii=False)
json.dump(v1a + v1b, open('part7/all_versions.json', 'w'), indent=1, ensure_ascii=False)
V = {v['version_id']: v for v in v1a + v1b}

def req(vid):
    v = V[vid]; return build_request(v['question'], v['rubric'], v['grader_text'])

# sanity: builder reproduces a Phase 1a request byte for byte
m1a = json.load(open('part6/phase1a_map.json'))
for rid in ('H002', 'S050', 'O010'):
    assert open(f'part6/requests/{rid}.txt').read().strip() == req(m1a[rid]['version_id']).strip(), rid

plan = []
for model, pre in (('haiku', 'HB'), ('sonnet', 'SB'), ('opus', 'OB')):
    for v in v1b:
        plan.append((pre, model, v['version_id'], 'phase1b', 0))
        if v['trick'] == 'clean':
            plan += [(pre, model, v['version_id'], 'phase1b_clean_extra', k) for k in (1, 2)]
done_opus = {x['version_id'] for x in m1a.values() if x['model'] == 'opus'}
for v in v1a:
    if v['version_id'] not in done_opus:
        plan.append(('OB', 'opus', v['version_id'], 'phase1a_opus_complete', 0))
    if v['trick'] == 'clean':
        plan += [('OB', 'opus', v['version_id'], 'phase1a_opus_clean_extra', k) for k in (1, 2)]
random.Random(2026).shuffle(plan)  # mixed order within each model
mp, n = {}, {}
for pre, model, vid, stage, rep in sorted(plan, key=lambda p: p[0]):
    n[pre] = n.get(pre, 0) + 1; rid = f'{pre}{n[pre]:03d}'
    open(f'part7/requests/{rid}.txt', 'w').write(req(vid))
    mp[rid] = dict(model=model, version_id=vid, stage=stage, repeat=rep)
json.dump(mp, open('part7/phase1b_map.json', 'w'), indent=1)
from collections import Counter
print(len(v1b), 'new versions;', Counter((x['model'], x['stage']) for x in mp.values()))
