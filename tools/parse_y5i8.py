# -*- coding: utf-8 -*-
"""Year 5 issue 8 arrived in a different transcription style: no [لاپەڕە N]
markers, pages separated by --- with a bare numeral. Segment by page instead."""
SRC = '/home/claude/y5i8_src.txt'

def parse():
    t = open(SRC, encoding='utf-8').read()
    return [b.strip() for b in t.split('\n---\n')]
