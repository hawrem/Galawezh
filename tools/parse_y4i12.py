# -*- coding: utf-8 -*-
"""Split the year 4 issue 9 transcription into page blocks."""
import re

SRC = '/home/claude/y4i12_src.txt'


def parse():
    t = open(SRC, encoding='utf-8').read()
    pat = re.compile(r'^\[لاپەڕە ([^\]]+)\][ \t]*(.*)$', re.M)
    ms = list(pat.finditer(t))
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
        out.append(dict(pages=m.group(1).strip(),
                        head=m.group(2).strip(),
                        text=t[m.end():end].strip()))
    return out


if __name__ == '__main__':
    B = parse()
    print('blocks', len(B))
    tot = 0
    for b in B:
        tot += len(b['text'])
        print('%-10s %6d  %s' % (b['pages'], len(b['text']), b['head'][:70]))
    print('total body chars', tot)
    # front matter (index) is everything before the first page marker
    head = open(SRC, encoding='utf-8').read().split('[لاپەڕە')[0]
    print('front matter chars', len(head))
