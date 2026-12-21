# -*- coding: utf-8 -*-
"""Deterministic modernisation over a whole year.

Ambiguous بو is decided by a classifier trained on the 241 instances of
year 8 issue 1 that were resolved by hand. Every machine decision is written
to pending_<year>.json with its confidence, so a later hand pass can find and
correct them without re-reading the whole year.
"""
import json, re, sys, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude')
import modernize as M
import decisions_y8i1 as D
import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression

YEAR = sys.argv[1] if len(sys.argv) > 1 else '7'
AR = M.AR
TOK = re.compile(r'[%s]+|[.،؛؟!:«»()]' % AR)
PUNC = set('.،؛؟!:«»()')

C = json.load(open('/home/claude/site2/corpus.json', encoding='utf-8'))


def feats(ws, i):
    def g(k):
        j = i + k
        return ws[j] if 0 <= j < len(ws) else '<E>'
    p1, p2, n1, n2 = g(-1), g(-2), g(1), g(2)
    return {'n1=' + n1: 1, 'n2=' + n2: 1, 'p1=' + p1: 1, 'p2=' + p2: 1,
            'n1p': n1 in PUNC, 'n2p': n2 in PUNC, 'p1p': p1 in PUNC,
            'n1_ez': n1.endswith('ی'), 'p1_ez': p1.endswith('ی'),
            'n1_ew': n1 in ('ئەوەی', 'ئەوە'),
            'p1_v': p1.startswith(('ئە', 'نە', 'بە')),
            'n1_v': n1.startswith(('ئە', 'ب', 'نە')),
            'bg=' + p1 + '|' + n1: 1}


# ---- train on the hand-resolved issue ----
T = [a for a in C['articles']
     if str(a.get('vol')) == '8' and str(a.get('issue')) == '1']
T.sort(key=lambda a: int(a['num']))
X = []
for a in T:
    ws = TOK.findall(M.tierA1(a['text_orig']))
    for i, w in enumerate(ws):
        if w == 'بو':
            X.append(feats(ws, i))
y = np.array(['بوو' if t == 'بوو' else 'بۆ' for t in D.BO])
assert len(X) == len(y), (len(X), len(y))
vec = DictVectorizer()
clf = LogisticRegression(max_iter=3000, C=2.0).fit(vec.fit_transform(X), y)
print('classifier trained on %d hand-resolved instances' % len(y))

# ---- inflected forms: defaults observed in the hand pass ----
INF_DEFAULT = {
    'بون': 'بوون', 'بوە': 'بووە', 'بوم': 'بووم', 'بویت': 'بوویت',
    'بومە': 'بوومە', 'بویە': 'بۆیە', 'بوی': 'بۆی', 'بویان': 'بۆیان',
    'بومان': 'بۆمان', 'بوتان': 'بۆتان',
    'بونەوە': 'بوونەوە', 'بوەوە': 'بووەوە', 'بوبو': 'ببوو',
    'بوبوەوە': 'ببووەوە', 'بوەکان': 'بووەکان', 'بونەیەوە': 'بۆنەیەوە',
}
# which of those are a judgement call rather than near-certain
INF_SOFT = {'بویە', 'بوی', 'بویان', 'بومان', 'بوم', 'بوتان'}

A = [a for a in C['articles']
     if str(a.get('vol')) == YEAR and a.get('text_orig', '').strip()]
A.sort(key=lambda a: (int(a['issue']), int(a['num'])))
print('records in year %s: %d' % (YEAR, len(A)))

pending = []
n_bo = n_inf = 0

for a in A:
    base = M.phrases(M.tierA1(a['text_orig']))
    ws = TOK.findall(base)
    # score every بو in this record in one batch
    idx = [i for i, w in enumerate(ws) if w == 'بو']
    if idx:
        P = clf.predict_proba(vec.transform([feats(ws, i) for i in idx]))
        lab = clf.classes_[P.argmax(1)]
        conf = P.max(1)
    else:
        lab, conf = [], []
    ctr = {'k': 0, 'seen': 0}

    def one(m):
        k = ctr['k']
        w = m.group(0)
        if w == 'بو':
            out, c = lab[k], float(conf[k])
            pending.append({'id': a['id'], 'issue': a['issue'],
                            'n': k, 'tok': 'بو', 'guess': out,
                            'conf': round(c, 3), 'soft': c < 0.9})
            ctr['k'] += 1
            return out
        if w in INF_DEFAULT:
            pending.append({'id': a['id'], 'issue': a['issue'],
                            'n': -1, 'tok': w, 'guess': INF_DEFAULT[w],
                            'conf': None, 'soft': w in INF_SOFT})
            ctr['seen'] += 1
            return INF_DEFAULT[w]
        return w

    resolved = re.sub('[%s]+' % AR, one, base)
    a['text_modern'] = M.spacing(M.tierA2(M.tierB(resolved)))
    a['text'] = a['text_modern']          # site reads `text`
    n_bo += ctr['k']
    n_inf += ctr['seen']

soft = sum(1 for p in pending if p['soft'])
print('بو decided by model : %d' % n_bo)
print('inflected defaulted : %d' % n_inf)
print('flagged for review  : %d (%.0f%% of %d)'
      % (soft, 100 * soft / max(1, len(pending)), len(pending)))
json.dump(pending, open('/home/claude/pending_y%s.json' % YEAR, 'w',
                        encoding='utf-8'), ensure_ascii=False)
json.dump(C, open('/home/claude/site2/corpus.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('written')
