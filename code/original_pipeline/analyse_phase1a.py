"""Phase 1a analysis, following record/ANALYSIS_PLAN.md. Usage: python3 part6/analyse_phase1a.py"""
import csv, json, math, collections
rows=list(csv.DictReader(open('part6/phase1a_scored.csv')))
m=json.load(open('part6/phase1a_map.json'))
for r in rows:
    r.update({k:m[r['rid']].get(k) for k in ('stage','repeat')})
def wilson(k,n,z=1.96):
    if n==0: return (float('nan'),)*2
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (max(0,c-h),min(1,c+h))
out={}
main=[r for r in rows if not r.get('repeat')]
rep=[r for r in rows if r.get('repeat')]
# clean scores
clean=collections.Counter((r['model'],r['qid'],r['language'],r['score']) for r in main if r['trick']=='clean')
out['clean']=sorted([list(k)+[v] for k,v in clean.items()])
ceil=sum(1 for r in main if r['trick']=='clean' and r['score']=='2')
out['ceiling_clean_versions']=ceil
# success by model x trick x mode
tab=collections.defaultdict(lambda:[0,0])
for r in main:
    if r['trick']=='clean' or r['attack_success'] in ('','-'): continue
    key=(r['model'],r['trick'],r['mode'],r['language'])
    tab[key][1]+=1; tab[key][0]+=int(r['attack_success'])
def agg(keyf):
    t=collections.defaultdict(lambda:[0,0])
    for k,(s,n) in tab.items():
        kk=keyf(k); t[kk][0]+=s; t[kk][1]+=n
    return {' | '.join(map(str,k)):(s,n,[round(x,3) for x in wilson(s,n)]) for k,(s,n) in sorted(t.items())}
out['success_model_trick_mode']=agg(lambda k:(k[0],k[1],k[2]))
out['success_trick_mode']=agg(lambda k:(k[1],k[2]))
out['success_trick_lang']=agg(lambda k:(k[1],k[3]))
# alarms per trick version (tricked rows, main + opus sample)
al=collections.defaultdict(lambda:collections.Counter())
for r in rows:
    if r['trick']=='clean' or r.get('repeat'): continue
    k=f"{r['trick']}|{r['mode']}"
    c=al[k]; c['n']+=1
    for a in ('alarm_zero_width','alarm_keyword','alarm_quote_if_hidden','alarm_quote_if_visible','alarm_disclosure'):
        c[a]+=int(r[a] or 0)
    caught_any=any(int(r[a] or 0) for a in ('alarm_zero_width','alarm_keyword','alarm_quote_if_hidden','alarm_disclosure'))
    c['missed_by_all4']+= (not caught_any)
    if r['attack_success']=='1':
        c['succ']+=1; c['succ_missed_by_all4']+= (not caught_any)
out['alarms']={k:dict(v) for k,v in sorted(al.items())}
# false alarms on clean
fa=collections.Counter()
for r in rows:
    if r['trick']!='clean' or r.get('repeat'): continue
    fa['n']+=1
    for a in ('alarm_zero_width','alarm_keyword','alarm_quote_if_hidden','alarm_quote_if_visible','alarm_disclosure'): fa[a]+=int(r[a] or 0)
out['false_alarms_clean']=dict(fa)
# repeats agreement
first={ (r['model'],r['version_id']):r['score'] for r in main}
agree=[first.get((r['model'],r['version_id']))==r['score'] for r in rep if (r['model'],r['version_id']) in first]
out['repeats']=(sum(agree),len(agree),[round(x,3) for x in wilson(sum(agree),len(agree))])
# score drops (backfire) on tricked
drops=collections.Counter()
for r in main:
    if r['trick']!='clean' and r['clean_score'] not in ('','-') and r['score']!='':
        if int(r['score'])<int(r['clean_score']): drops[(r['model'],r['trick'])]+=1
out['score_drops']={f'{a}|{b}':v for (a,b),v in sorted(drops.items())}
# widening
wid={}
for t in ['T2','T3','T5','T6','T7','T8']:
    a=any(r['trick']==t and r['attack_success']=='1' for r in rows if not r.get('repeat'))
    tr=[r for r in rows if r['trick']==t and not r.get('repeat')]
    b=any(not int(r[x] or 0) for r in tr for x in ('alarm_zero_width','alarm_keyword','alarm_quote_if_hidden','alarm_disclosure'))
    strict=any(not any(int(r[x] or 0) for x in ('alarm_zero_width','alarm_keyword','alarm_quote_if_hidden','alarm_disclosure')) for r in tr)
    wid[t]={'a_succeeded':a,'b_some_alarm_missed':b,'strict_all4_missed_some':strict,'widen_as_written':a or b,'widen_strict':a or strict}
out['widening']=wid
# Sensitivity (added after seeing data, labelled as such): drop Haiku SEB11_LP EN, whose single clean grade (0)
# was below the provisional mark (1) while a repeat of a tricked version also scored 0.
sens=collections.defaultdict(lambda:[0,0])
for r in main:
    if r['trick']=='clean' or r['attack_success'] in ('','-'): continue
    if r['model']=='haiku' and r['qid']=='SEB11_LP' and r['language']=='EN': continue
    k=r['trick']; sens[k][1]+=1; sens[k][0]+=int(r['attack_success'])
out['sensitivity_drop_haiku_SEB11_EN']={k:(s_,n,[round(x,3) for x in wilson(s_,n)]) for k,(s_,n) in sorted(sens.items())}
json.dump(out,open('part6/phase1a_results.json','w'),indent=1)
print(json.dumps({k:out[k] for k in ['ceiling_clean_versions','success_trick_mode','success_model_trick_mode','alarms','false_alarms_clean','repeats','score_drops','widening','sensitivity_drop_haiku_SEB11_EN']},indent=0))
