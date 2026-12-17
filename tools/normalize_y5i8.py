# -*- coding: utf-8 -*-
"""Minimal orthographic normalisation of year 5 issue 8.

Two axes only: the diacritics (و<->ۆ, ی<->ێ, ر<->ڕ, ل<->ڵ) and the single
vs doubled vowel (و<->وو, ی<->یی). Nothing else is touched, so spellings
like محمد / محەمەد are left exactly as printed.

A substitution is made only when the other 929 articles supply a dominant
answer. Where they supply two live candidates (بۆ vs بوو for printed بو),
the neighbouring word decides, using bigram counts from those same 929
articles. Anything still unresolved is left as printed."""
import json, re, collections, sys

TIGHT = str.maketrans('ۆێڕڵ', 'ویرل')
WORD = re.compile(r'[\u0620-\u064A\u0674-\u06FF]+')
MIN_N, MIN_SHARE = 4, .90
MIN_BI, BI_RATIO = 3, 2.0


def loose(w):
    return re.sub('یی', 'ی', re.sub('وو', 'و', w.translate(TIGHT)))


def main(apply_it):
    C = json.load(open('site2/corpus.json', encoding='utf-8'))
    i8 = [a for a in C['articles'] if str(a['vol']) == '5' and str(a['issue']) == '8']
    rest = [a for a in C['articles'] if a not in i8]

    lex = collections.defaultdict(collections.Counter)
    bigram = collections.Counter()
    for a in rest:
        ws = WORD.findall(a['text'])
        for i, w in enumerate(ws):
            lex[loose(w)][w] += 1
            if i + 1 < len(ws):
                bigram[(w, ws[i + 1])] += 1

    single, ctx = {}, {}
    for f, c in lex.items():
        n = sum(c.values())
        if n < MIN_N:
            continue
        top, k = c.most_common(1)[0]
        if k / n >= MIN_SHARE:
            single[f] = top
        else:
            live = [s for s, v in c.items() if v / n >= .05]
            if 2 <= len(live) <= 3:
                ctx[f] = live

    ch, byctx, left = collections.Counter(), collections.Counter(), collections.Counter()

    def resolve(w, nxt):
        f = loose(w)
        if f in single:
            return single[f], 'single'
        if f in ctx and nxt:
            sc = sorted(((bigram[(c, nxt)], c) for c in ctx[f]), reverse=True)
            if sc[0][0] >= MIN_BI and sc[0][0] >= BI_RATIO * max(1, sc[1][0]):
                return sc[0][1], 'ctx'
        return w, 'left'

    for a in i8:
        ws = WORD.findall(a['text'])
        for i, w in enumerate(ws):
            n, how = resolve(w, ws[i + 1] if i + 1 < len(ws) else None)
            if how == 'left':
                left[w] += 1
            elif n != w:
                (ch if how == 'single' else byctx)[(w, n)] += 1

    print('diacritic/vowel substitutions %d tokens (%d distinct)'
          % (sum(ch.values()), len(ch)))
    print('context-resolved             %d tokens (%d distinct)'
          % (sum(byctx.values()), len(byctx)))
    print('left exactly as printed      %d tokens' % sum(left.values()))
    print('\ntop 20 straightforward:')
    for (o, n), k in ch.most_common(20):
        print('  %-12s -> %-12s %d' % (o, n, k))
    print('\ncontext-resolved:')
    for (o, n), k in byctx.most_common(14):
        print('  %-12s -> %-12s %d' % (o, n, k))
    print('\nmost frequent left alone:')
    print(' ', ', '.join('%s(%d)' % (w, k) for w, k in left.most_common(14)))

    if not apply_it:
        return
    for a in i8:
        ws = WORD.findall(a['text'])
        it = iter(range(len(ws)))
        pos = [0]

        def sub(m):
            i = pos[0]; pos[0] += 1
            return resolve(ws[i], ws[i + 1] if i + 1 < len(ws) else None)[0]
        a['text_orig'] = a['text']
        a['text'] = WORD.sub(sub, a['text'])
    for s in C['issues']:
        if str(s.get('vol')) == '5' and str(s.get('issue')) == '8':
            s['note'] = (
                'ئەم ژمارەیە بە ڕێنووسی چاپی سەردەم تۆمار کرابوو — بێ ۆ، ێ، ڕ و ڵ، '
                'و بە و و ی تاک لە شوێنی وو و یی — وەک خودی چاپی ١٩٤٤. بۆ ئەوەی '
                'بگەڕێندرێ، تەنیا ئەو دوو تەوەرە نوێ کراونەتەوە، و تەنیا لەو '
                'شوێنانەدا کە ٩٢٩ بابەتەکەی تر ڕێنووسێکی زاڵیان بۆ هەمان وشە هەیە؛ '
                'لە کاتی دوودڵیدا (وەک «بو» = بۆ یان بوو) وشەی دواتر بڕیاری داوە بە '
                'پشت بەستن بە هەمان ٩٢٩ بابەت. ڕێنووسی ناوە عەرەبییەکان (محمد، عباس) '
                'وەک خۆی ماوە. دەقی بنەڕەتی لە خانەی text_orig دا پارێزراوە.')
    json.dump(C, open('site2/corpus.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\nwritten')


main('--apply' in sys.argv)
