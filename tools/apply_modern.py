# -*- coding: utf-8 -*-
"""Apply the modernisation pipeline to one issue and write `text_modern`."""
import json, re, sys
sys.path.insert(0, '/home/claude')
import modernize as M
import decisions_y8i1 as D

VOL, ISSUE = '8', '1'
AR = r'\u0620-\u064A\u0674-\u06FF'
TOK = re.compile('[%s]+' % AR)

C = json.load(open('/home/claude/site2/corpus.json', encoding='utf-8'))
A = [a for a in C['articles']
     if str(a.get('vol')) == VOL and str(a.get('issue')) == ISSUE]
A.sort(key=lambda a: int(a['num']))

bo = iter(D.BO)
inf = iter(D.INFLECTED)
used = {'bo': 0, 'inf': 0, 'fixed': 0}


def resolve(t):
    """replace context-ambiguous tokens from the decision queues"""
    def one(m):
        w = m.group(0)
        if w == 'بو':
            used['bo'] += 1
            return next(bo, w)
        if w in D.INFLECTED_TYPES:
            used['inf'] += 1
            return next(inf, w)
        if w in D.FIXED:
            used['fixed'] += 1
            return D.FIXED[w]
        return w
    return TOK.sub(one, t)


n = 0
for a in A:
    src = a['text_orig']
    out = M.modernise(src, resolve)
    a['text_modern'] = out
    n += 1

print('records written: %d' % n)
print('ambiguous resolved: بو=%d inflected=%d fixed=%d'
      % (used['bo'], used['inf'], used['fixed']))
left_bo = sum(len(re.findall(M.B('بو'), a['text_modern'])) for a in A)
print('residual bare بو after pass: %d' % left_bo)

json.dump(C, open('/home/claude/site2/corpus.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
