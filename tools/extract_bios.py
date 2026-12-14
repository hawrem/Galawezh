# -*- coding: utf-8 -*-
"""Pull a contributor's biography out of Gelawej vol. 11 (pages 79-346)."""
import re, json, unicodedata

DROP = set('ًٌٍَُِّْـ‌‍')
MAP = {'ە':'ه','ة':'ه','ي':'ی','ى':'ی','ێ':'ی','ك':'ک','ڕ':'ر','ڵ':'ل',
       'ۆ':'و','أ':'ا','إ':'ا','آ':'ا'}

def fold_map(s):
    """Return (folded string, list mapping folded index -> original index)."""
    out, idx = [], []
    for i, ch in enumerate(unicodedata.normalize('NFKC', s)):
        if ch in DROP: continue
        c = MAP.get(ch, ch)
        if c.isspace():
            if out and out[-1] == ' ': continue
            c = ' '
        out.append(c); idx.append(i)
    return ''.join(out), idx

def fold(s):
    return fold_map(s)[0]

T = open('gelawej-vol11-FULLTEXT.txt', encoding='utf-8').read()
P = re.split(r'----- \[page (\d+)\] -----', T)
PAGES = {int(P[i]): P[i+1] for i in range(1, len(P), 2)}
BIOPAGES = [n for n in sorted(PAGES) if 79 <= n <= 346]

chunks, offsets, pos = [], [], 0
for n in BIOPAGES:
    chunks.append(PAGES[n]); offsets.append((pos, n)); pos += len(PAGES[n]) + 1
FLAT = '\n'.join(chunks)
FFLAT, IDXMAP = fold_map(FLAT)

def page_of(raw_idx):
    best = BIOPAGES[0]
    for off, n in offsets:
        if off <= raw_idx: best = n
        else: break
    return best

PEN = json.load(open('pennames.json'))
REAL2AL, AL2REAL = PEN['real2alias'], PEN['alias2real']

def resolve(name):
    f = fold(name)
    if f in AL2REAL: return AL2REAL[f]
    for al, real in AL2REAL.items():
        if al and (al == f or (len(al) > 4 and al in f) or (len(f) > 4 and f in al)):
            return real
    return None

BORN = re.compile(r'(1[89]\d\d)[^\n]{0,70}?(لهدایکبووه|لهدایک بووه|له دایک بووه)')

# Each biography opens with a short heading line: the name, sometimes followed
# by the pen-names it was signed with. Index those lines once.
HEADINGS = []   # (folded heading, char offset of the line in FLAT)
_pos = 0
for _line in FLAT.split('\n'):
    _s = _line.strip()
    if 1 < len(_s) <= 70 and not re.search(r'\d{3}', _s):
        _f = fold(_s)
        if _f and not _f.endswith('.') and len(_f.split()) <= 8:
            HEADINGS.append((_f, _pos))
    _pos += len(_line) + 1

# A real entry heading is a line that names a person: it matches the pen-name
# table, or looks like "Name، alias، alias". Body prose lines do not.
KNOWN = set()
for _r, _als in REAL2AL.items():
    KNOWN.add(fold(_r))
    KNOWN.add(fold(_r + '، ' + '، '.join(_als)))
def is_entry_heading(f):
    if f in KNOWN: return True
    parts = [p.strip() for p in f.split('،') if p.strip()]
    if len(parts) >= 2 and all(len(p.split()) <= 4 for p in parts):
        return any(fold(p) in AL2REAL for p in parts)
    return False

def heading_hit(name):
    f = fold(name)
    if len(f) < 3: return None
    best = None
    for h, off in HEADINGS:
        first = h.split('،')[0].strip()
        if h == f or first == f:
            score = 9
        elif first.startswith(f + ' ') or h.startswith(f + '،') or h.startswith(f + ' '):
            score = 7
        elif len(f) > 5 and f in [p.strip() for p in h.split('،')]:
            score = 8
        else:
            continue
        if best is None or score > best[0]: best = (score, off)
    return best

def bio_for(name, chars=1800):
    real = resolve(name)
    # 1. the person's own heading line is the most reliable anchor
    for probe in [n for n in (name, real) if n]:
        hh = heading_hit(probe)
        if hh:
            score, off = hh
            body = FLAT[off:off + chars]
            # stop before the next person's heading
            head_len = FLAT.find('\n', off) - off
            if head_len < 0: head_len = 0
            nxt = [o for _h, o in HEADINGS
                   if o > off + head_len + 1 and is_entry_heading(_h)]
            if nxt: body = FLAT[off:min(off + chars, nxt[0])]
            body = re.sub(r'\n\s*\(?[\u0600-\u06FF]\)?\s*\n', '\n', body)
            return {'real_name': real, 'match': 'heading', 'score': score,
                    'page': page_of(off), 'text': body.strip()}
    cands = []
    for probe, kind in ([(real, 'name')] if real else []) + [(name, 'name')]:
        if not probe: continue
        fp = fold(probe)
        if len(fp) < 4: continue
        for m in re.finditer(re.escape(fp), FFLAT):
            i = m.start()
            ctx = FFLAT[max(0, i - 120): i + 500]
            if BORN.search(ctx): cands.append((4, i, kind))
    if real and real in REAL2AL:
        als = [a for a in REAL2AL[real] if len(fold(a)) > 2]
        for a in als:
            for m in re.finditer(re.escape(fold(a)), FFLAT):
                i = m.start()
                ctx = FFLAT[max(0, i - 60): i + 260]
                if sum(1 for b in als if fold(b) in ctx) >= 2:
                    cands.append((5, i, 'alias-line'))
    return None   # only heading-anchored matches are trustworthy
    cands.sort(key=lambda c: (-c[0], c[1]))
    score, fi, kind = cands[0]
    raw_i = IDXMAP[fi] if fi < len(IDXMAP) else 0
    start = max(0, raw_i - 260)
    txt = FLAT[start:start + chars].strip()
    return {'real_name': real, 'match': kind, 'score': score,
            'page': page_of(start), 'text': txt}

def clean_author(a):
    a = re.sub(r'^(وەرگێڕانی|نووسینی|ئیدارە|سلێمانی|بەغداد|گێڵان غەرب|جەعفەرسان|ڕەنگەڕێژانی|شیوەگوێزان)\s*[:،]?\s*', '', a or '')
    a = re.sub(r'\([^)]*\)', ' ', a).replace('«','').replace('»','')
    a = re.sub(r'^.*?:\s*', '', a) if a.count(':') == 1 and len(a.split(':')[0]) < 14 else a
    return re.sub(r'\s+', ' ', a).strip(' /،')

if __name__ == '__main__':
    arts = json.load(open('gelawej-site/articles.json'))
    names, out = [], {}
    for a in arts:
        c = clean_author(a['a'])
        if c and c not in names: names.append(c)
    for nm in names:
        b = bio_for(nm)
        if b: out[nm] = b
        print('%-28s %s' % (nm[:26], ('p%-4d %-10s %s' % (b['page'], b['match'], b['real_name'] or '')) if b else '—'))
    json.dump(out, open('bios_matched.json','w'), ensure_ascii=False, indent=1)
    print('\nmatched %d of %d' % (len(out), len(names)))
