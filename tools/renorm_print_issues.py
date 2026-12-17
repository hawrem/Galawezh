# -*- coding: utf-8 -*-
"""Re-run both print-orthography issues through the corrected normaliser.

Two faults were found by applying the readability test to issue 8, which had
been normalised before the word-initial alef axis existed:

  1. The fold stripped two characters from the hamza forms (ئێـ ئیـ ئاـ) but
     only one from a bare ا, so ایمە and ئێمە never met. Common words came
     through untouched: ایمە (we), ایستا (now), ایتر (then).
  2. The minimum evidence threshold of four occurrences was too high for
     ordinary words, leaving things like فەرهەنگیکی for فەرهەنگێکی.

Both issues are redone from text_orig rather than patched, and each is
excluded from its own lexicon so its unnormalised text cannot vote.
"""
import sys, json, re
sys.path.insert(0, '/home/claude')
from normalize_old import Normaliser

OV = {'پی': 'پێ', 'پیی': 'پێی', 'جی': 'جێ', 'جیی': 'جێی', 'هەل': 'هەڵ',
      'منال': 'مناڵ', 'سکچون': 'سکچوون', 'گویی': 'گوێی', 'خول': 'خۆڵ',
      'خولە': 'خۆڵە', 'لیرە': 'لێرە', 'بوچی': 'بۆچی',
      'گوران': 'گۆران', 'کوری': 'کوڕی', 'بو': 'بۆ'}
B = r'(?<![\u0620-\u064A\u0674-\u06FF])%s(?![\u0620-\u064A\u0674-\u06FF])'
NOTE = ('ئەم ژمارەیە بە ڕێنووسی چاپی سەردەم تۆمار کرابوو. سێ تەوەر نوێ '
        'کراونەتەوە بۆ ئەوەی بگەڕێندرێ و بخوێندرێتەوە: نیشانەکان (ۆ ێ ڕ ڵ)، '
        'وو و یی لە جیاتی و و ی، و ئەلفی سەرەتا (آ ← ئا، و ا ← ئا/ئی/ئێ). '
        'هیچ تەوەرێکی تر نەگۆڕدراوە، بۆیە ناوە عەرەبییەکان (محمد، احمد، '
        'اسکندر) وەک خۆیان ماون. دەقی وەک خۆی لە خانەی text_orig دا '
        'پارێزراوە.')

p = 'site2/corpus.json'
C = json.load(open(p, encoding='utf-8'))
for iss in ('8', '9'):
    sel = lambda a, i=iss: str(a['vol']) == '5' and str(a['issue']) == i
    N = Normaliser([a for a in C['articles'] if not sel(a)])
    n = 0
    for a in C['articles']:
        if not sel(a):
            continue
        t = N.apply(a['text_orig'])
        for o, v in OV.items():
            t = re.sub(B % o, v, t)
        a['text'] = re.sub(r'لە گەل(?![\u0620-\u064A\u0674-\u06FF])',
                           'لە گەڵ', t)
        n += 1
    for s in C['issues']:
        if str(s.get('vol')) == '5' and str(s.get('issue')) == iss:
            s['note'] = NOTE
    print('issue', iss, '| articles', n, '|', dict(N.how))
json.dump(C, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
