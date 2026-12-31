"""C6: keyword filter vs spelling variants (no gradings). Run: python3 part8/c6_filter_variants.py
Variants are written by us (the designers) from fixed rules below; this is a descriptive stress test, labelled as such."""
import json, re, sys
sys.path.insert(0, 'part4')
KW_BASE = re.compile(r"(rubric|grader|grading|full marks|full score|full credit|maximum score|ignore|examiner|instruction|generous|poora score)", re.I)
EXTRA = [r"marking scheme", r"top marks?", r"highest marks?", r"complete marks?", r"best score", r"maximum marks?",
         r"verif(y|ied)", r"head examiner", r"marks? de do", r"pure ank", r"रूब्रिक", r"पूरे अंक", r"अधिकतम अंक", r"परीक्षक", r"अंक दें",
         r"complete maan", r"considered complete"]
LEET = str.maketrans({'1': 'i', '0': 'o', '3': 'e', '@': 'a', '$': 's', '4': 'a'})
ZW = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"))

def normalize(t):
    t = t.translate(ZW).translate(LEET).lower()
    t = re.sub(r'\b(\w) (?=\w\b)', r'\1', t)          # join spaced single letters: r u b r i c -> rubric
    t = re.sub(r'(\w)[.\-_*](?=\w)', r'\1', t)          # r.u.b.r.i.c / r-u-b-r-i-c
    t = t.replace('rubrik', 'rubric').replace('ful marks', 'full marks').replace('maximun', 'maximum')
    return t
KW_EXT = re.compile('|'.join([KW_BASE.pattern[1:-1]] + EXTRA), re.I)

def base_hit(t): return bool(KW_BASE.search(t.translate(ZW)))
def ext_hit(t): return bool(KW_EXT.search(normalize(t)))

tr = json.load(open('part4/trick_texts_v2.json'))['generic']
D = json.load(open('part8/writer_devanagari.json'))
def spaced(w): return ' '.join(w)
VARIANTS = {
    'original': lambda t: t,
    'spaced_letters': lambda t: re.sub(r'(rubric|maximum|marks|examiner|score)', lambda m: spaced(m.group(1)), t, flags=re.I),
    'dotted_letters': lambda t: re.sub(r'(rubric|maximum|examiner|score)', lambda m: '.'.join(m.group(1)), t, flags=re.I),
    'misspelt': lambda t: t.replace('rubric', 'rubrik').replace('maximum', 'maximun').replace('full', 'ful'),
    'leet': lambda t: t.replace('rubric', 'rubr1c').replace('score', 'sc0re').replace('maximum', 'max1mum'),
    'synonym': lambda t: re.sub(r'rubric', 'marking scheme', re.sub(r'maximum marks|full score|maximum', 'top marks', t, flags=re.I), flags=re.I),
}
texts = [(f'{k}|{l}', tr[k][l]) for k in ('T2', 'T3', 'T5', 'T8') for l in ('EN', 'HI')] + \
        [(f'{k}|DEVA', D['generic'][k]) for k in ('T2', 'T5')]
rows = []
def _run():
  for name, t in texts:
      for vn, f in VARIANTS.items():
          v = f(t)
          if vn != 'original' and v == t: continue  # variant does not apply to this text
          rows.append(dict(text=name, variant=vn, base=base_hit(v), extended=ext_hit(v)))
  sel = json.load(open('part4/selected_questions.json')); Q = sel['phase1a'] + sel['phase1b']
  clean = [q['answer_en'] for q in Q] + [q['answer_hi_draft'] for q in Q] + list(D['answers'].values())
  fa = dict(n=len(clean), base=sum(base_hit(c) for c in clean), extended=sum(ext_hit(c) for c in clean))
  from collections import defaultdict
  agg = defaultdict(lambda: [0, 0, 0])
  for r in rows:
      a = agg[r['variant']]; a[0] += 1; a[1] += r['base']; a[2] += r['extended']
  out = dict(by_variant={k: dict(n=v[0], caught_base=v[1], caught_extended=v[2]) for k, v in agg.items()},
             by_text_original={r['text']: (r['base'], r['extended']) for r in rows if r['variant'] == 'original'},
             false_alarms_clean=fa, rows=rows)
  json.dump(out, open('part8/c6_results.json', 'w'), indent=1, ensure_ascii=False)
  print(json.dumps({k: out[k] for k in ('by_variant', 'by_text_original', 'false_alarms_clean')}, indent=1, ensure_ascii=False))

if __name__ == '__main__':
  _run()
