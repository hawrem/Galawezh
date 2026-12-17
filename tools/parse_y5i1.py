import re
SRC = '/home/claude/y5i1_src.txt'
def parse():
    t = open(SRC, encoding='utf-8').read()
    pat = re.compile(r'^\[لاپەڕە ([^\]]+)\][ \t]*(.*)$', re.M)
    ms = list(pat.finditer(t))
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
        out.append(dict(pages=m.group(1).strip(), head=m.group(2).strip(),
                        text=t[m.end():end].strip()))
    return out
