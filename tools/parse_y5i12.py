# -*- coding: utf-8 -*-
"""Year 5 issue 9: same style as issue 8 - blocks split by rules, each led by
a bare Arabic-Indic page number. Unnumbered blocks continue the page before."""
SRC = '/home/claude/y5i12_src.txt'
AR = '٠١٢٣٤٥٦٧٨٩'


def parse():
    t = open(SRC, encoding='utf-8').read()
    B = [b.strip() for b in t.split('\n---\n')]
    pages, cur, front = {}, 0, []
    for b in B:
        ls = b.split('\n')
        f = ls[0].strip()
        if f and all(c in AR for c in f):
            cur = int(''.join(str(AR.index(c)) for c in f))
            pages.setdefault(cur, []).append('\n'.join(ls[1:]).strip())
        elif cur:
            pages.setdefault(cur, []).append(b)
        else:
            front.append(b)
    return {k: '\n\n'.join(x for x in v if x) for k, v in pages.items()}, front
