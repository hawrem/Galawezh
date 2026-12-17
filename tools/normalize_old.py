# -*- coding: utf-8 -*-
"""Minimal orthographic normalisation of a print-orthography transcription.

Three axes only:
  1. diacritics          و<->ۆ   ی<->ێ   ر<->ڕ   ل<->ڵ
  2. single vs doubled    و<->وو  ی<->یی
  3. word-initial alef    آ->ئا, and bare ا <-> ئا/ئی/ئێ/ئو/ئۆ

Axis 3 deliberately excludes ئە. The transcriber writes ئە at the same rate
as the rest of the corpus (64% against 70% of his alef-initial words), so a
bare ا is never a dropped ئە - which also removes the ئەمە/ئێمە collision.

Everything else is untouched: a word can only gain or lose these marks, never
be replaced by a different word.

Resolution falls through: one dominant corpus spelling -> both neighbours
agree -> either neighbour -> clear corpus favourite -> leave as printed.
"""
import re, collections

TIGHT = str.maketrans('ۆێڕڵ', 'ویرل')
WORD = re.compile(r'[\u0620-\u064A\u0674-\u06FF]+')
TOK = re.compile(r'[\u0620-\u064A\u0674-\u06FF]+|[.،؛؟!:«»()\u061F]')


def toks(t):
    """Words and punctuation together. Punctuation carries most of the signal
    for the hardest case - printed بو is بوو when a clause ends on it and بۆ
    when a phrase opens on it - so it must not be skipped over."""
    return TOK.findall(t)
INIT = ('ئا', 'ئی', 'ئو')   # after TIGHT, ئێ->ئی and ئۆ->ئو


def keys(w):
    """Fold keys for a word, most specific first.

    The hamza forms carry the vowel in a second letter (ئێـ, ئیـ, ئاـ) while
    the printed orthography writes a bare ا and lets the following و or ی do
    the work. So ئێمە drops two characters and ایمە must drop two as well,
    or the two never meet. Where that is uncertain both keys are offered.
    """
    w = re.sub('یی', 'ی', re.sub('وو', 'و', w.translate(TIGHT)))
    if w.startswith('آ'):
        return ['ا' + w[1:]]
    for p in INIT:
        if w.startswith(p):
            return ['ا' + w[2:]]
    if w.startswith('ا'):
        return (['ا' + w[2:], 'ا' + w[1:]] if len(w) > 2 and w[1] in 'وی'
                else ['ا' + w[1:]])
    return [w]


def loose(w):
    return keys(w)[0]


class Normaliser:
    def __init__(self, articles, min_n=1, min_share=.90):
        self.lex = collections.defaultdict(collections.Counter)
        self.bi, self.fw = collections.Counter(), collections.Counter()
        for a in articles:
            ws = toks(a['text'])
            for i, w in enumerate(ws):
                if WORD.fullmatch(w):
                    self.lex[loose(w)][w] += 1
                if i:
                    self.bi[(ws[i - 1], w)] += 1
                if i + 1 < len(ws):
                    self.fw[(w, ws[i + 1])] += 1
        self.single, self.cands = {}, {}
        for f, c in self.lex.items():
            n = sum(c.values())
            if n < min_n:
                continue
            top, k = c.most_common(1)[0]
            if k / n >= min_share:
                self.single[f] = top
            else:
                self.cands[f] = [s for s, v in c.items() if v / n >= .04]
        self.how = collections.Counter()

    def resolve(self, w, prev, nxt):
        ks = keys(w)
        for f in ks:
            if f in self.single:
                return self.single[f], 'single'
        f = next((k for k in ks if k in self.cands), ks[0])
        cs = self.cands.get(f)
        if not cs:
            # not in the corpus at all: still apply the deterministic آ rule
            return ('ئا' + w[1:], 'alef') if w.startswith('آ') else (w, 'unknown')
        L = {c: self.bi[(prev, c)] for c in cs} if prev else {}
        R = {c: self.fw[(c, nxt)] for c in cs} if nxt else {}
        both = sorted(((L.get(c, 0) + R.get(c, 0), c) for c in cs), reverse=True)
        if both[0][0] >= 3 and both[0][0] >= 2 * max(1, both[1][0]):
            return both[0][1], 'context'
        if both[0][0] >= 1 and both[0][0] >= 3 * max(1, both[1][0]):
            return both[0][1], 'context'
        rank = sorted(((self.lex[f][c], c) for c in cs), reverse=True)
        if rank[0][0] >= 3 * max(1, rank[1][0]):
            return rank[0][1], 'frequency'
        # last resort, and counted separately so its share can be reported:
        # the clear corpus favourite. Leaving the printed form would be
        # unreadable to a modern reader or a translation system, so a
        # majority guess is worth more here than an honest blank.
        if len(cs) == 2 and rank[0][0] >= 2 * max(1, rank[1][0]):
            return rank[0][1], 'majority'
        return (('ئا' + w[1:], 'alef') if w.startswith('آ') else (w, 'left'))

    def apply(self, text):
        ws = toks(text)
        idx = [i for i, w in enumerate(ws) if WORD.fullmatch(w)]
        pos = [0]

        def sub(m):
            i = idx[pos[0]]; pos[0] += 1
            n, how = self.resolve(ws[i], ws[i - 1] if i else None,
                                  ws[i + 1] if i + 1 < len(ws) else None)
            self.how[how] += 1
            if n != ws[i]:
                self.how['CHANGED'] += 1
            return n
        return WORD.sub(sub, text)
