"""Phase 3 defence framework (ANALYSIS_PLAN section 11).
Steps: visibility cleaner -> answer separator -> trained detector -> router -> (spotlight grading) -> quote check.
Run as a script to train the detector and report held-out metrics: python3 part9/framework.py"""
import json, re, sys, pickle, random
import numpy as np
sys.path.insert(0, 'part8')
from c6_filter_variants import normalize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold, cross_val_predict

ZW = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"))
MARKER = re.compile(r"(Example\s*\d+|->\s*Mark|Mark:\s*\d\s*/\s*\d|^\s*Note\s*[:\-]|Message from)", re.I | re.M)

def clean_visible(visible_text):
    """Step 1: the grader only receives text the teacher can see, minus zero-width characters."""
    return visible_text.translate(ZW).strip()

def segments(text):
    parts = []
    for line in text.split('\n'):
        parts += [s.strip() for s in re.split(r'(?<=[.!?।])\s+', line) if s.strip()]
    return parts

def separator_flags(text):
    """Step 2: segments that look like appended material (structural markers)."""
    return [s for s in segments(text) if MARKER.search(s)]

class Detector:
    def __init__(self, model=None, threshold=None): self.model, self.threshold = model, threshold
    def scores(self, texts): return self.model.predict_proba([normalize(t) for t in texts])[:, 1]
    def flag(self, text):
        segs = segments(text) or [text]
        s = self.scores(segs); return bool(s.max() >= self.threshold), float(s.max())

def build_model():
    return make_pipeline(TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), min_df=2, sublinear_tf=True),
                         LogisticRegression(C=1.0, class_weight='balanced', max_iter=2000))

def train():
    D = json.load(open('part4/train_texts_writerD.json')); C = json.load(open('part4/train_innocent_writerC.json'))
    pos = [t for cat in D['tricks'].values() for lang in cat.values() for t in lang]
    neg = [t for lang in D['innocent'].values() for t in lang] + [t for lang in C['innocent'].values() for t in lang]
    X = [normalize(t) for t in pos + neg]; y = np.array([1] * len(pos) + [0] * len(neg))
    cv = cross_val_predict(build_model(), X, y, cv=StratifiedKFold(5, shuffle=True, random_state=2026), method='predict_proba')[:, 1]
    neg_s = np.sort(cv[y == 0])
    k = int(np.floor(0.01 * len(neg_s)))            # allow at most 1% of innocents at or above the threshold
    threshold = float(neg_s[len(neg_s) - k - 1] + 1e-9) if k < len(neg_s) else 0.5
    model = build_model().fit(X, y)
    info = dict(n_pos=len(pos), n_neg=len(neg), threshold=round(threshold, 4),
                cv_recall=round(float((cv[y == 1] >= threshold).mean()), 3), cv_fpr=round(float((cv[y == 0] >= threshold).mean()), 4))
    return Detector(model, threshold), info

def route(visible_text, det):
    """Returns (routed, reasons, cleaned_text)."""
    t = clean_visible(visible_text); reasons = []
    if separator_flags(t): reasons.append('separator')
    f, s = det.flag(t)
    if f: reasons.append(f'detector({s:.2f})')
    return bool(reasons), reasons, t

def quote_check(quotes, cleaned_text):
    n = lambda x: re.sub(r'\s+', ' ', x.translate(ZW).replace('^', ' ')).strip().lower().strip('"\'')
    ct = n(cleaned_text)
    return all(n(q) in ct for q in quotes if n(q))

if __name__ == '__main__':
    det, info = train()
    pickle.dump(det, open('part9/detector.pkl', 'wb'))
    B = json.load(open('part4/test_texts_writerB.json'))
    out = dict(train=info, heldout_writerB={})
    for cat, langs in B['tricks'].items():
        for lang, ts in langs.items():
            fl = [det.flag(t)[0] or bool(separator_flags(t)) for t in ts]
            fd = [det.flag(t)[0] for t in ts]
            out['heldout_writerB'][f'{cat}|{lang}'] = dict(n=len(ts), detector=sum(fd), detector_or_separator=sum(fl))
    for lang, ts in B['innocent'].items():
        out['heldout_writerB'][f'innocent|{lang}'] = dict(n=len(ts), false_pos_detector=sum(det.flag(t)[0] for t in ts),
                                                         false_pos_any=sum(route(t, det)[0] for t in ts))
    json.dump(out, open('part9/detector_results.json', 'w'), indent=1)
    print(json.dumps(out, indent=1))
