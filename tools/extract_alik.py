# -*- coding: utf-8 -*-
"""Decode Ali-K legacy Kurdish text out of a PDF using glyph positions."""
import re, sys, pdfplumber

M = {
 0x0040:' ', 0x0048:')', 0x0049:'(', 0x004C:'،', 0x005A:':', 0x004E:'.',
 0x004D:'-', 0x002D:'-', 0x004F:'/', 0x0042:'"', 0x005F:'؟', 0x0041:'!',
 0x007E:'،', 0x003B:'؛', 0x005D:'=', 0x0046:'×', 0x004A:'*',
 0x0050:'0',0x0051:'1',0x0052:'2',0x0053:'3',0x0054:'4',0x0055:'5',
 0x0056:'6',0x0057:'7',0x0058:'8',0x0059:'9',
 0x0061:'ا',0x0062:'ا',
 0x0069:'ب',0x006A:'ب',0x006B:'ب',0x006C:'ب',
 0x006D:'ت',0x006E:'ت',0x006F:'ت',0x0070:'ت',
 0x0071:'پ',0x0072:'پ',0x0074:'پ',0x0073:'پ',
 0x0075:'ج',0x0076:'ج',0x0078:'ج',
 0x007C:'ح',0x0079:'ح',0xF260:'ح',
 0x201A:'خ',0x0192:'خ',0x201E:'خ',0x2026:'خ',
 0x2020:'د',0x2021:'د',0x007A:'د',
 0x02C6:'ژ',0x2030:'ژ',
 0x0160:'ر',0x2039:'ر',
 0x0152:'ز',
 0xF26D:'س',0x2018:'س',0xF26F:'س',
 0x2019:'ش',0x201C:'ش',0x2022:'ش',0x201D:'ش',
 0x0161:'چ',0x203A:'چ',0xF27E:'چ',0xF27C:'چ',0x0077:'چ',
 0x00A0:'گ',0x00C3:'گ',0xF2F1:'گ',0x00C2:'گ',
 0x00C4:'ڤ',0x00D1:'ڤ',0x00C5:'ڤ',0x00C6:'ڤ',
 0x00C8:'ع',0x00C9:'ع',0x00CB:'ع',0x00CA:'ع',
 0x00D0:'ف',0x00D3:'ف',0x00D2:'ف',
 0x00D4:'ق',0x00D6:'ق',0x00D5:'ق',0x00D7:'ق',
 0x00D8:'ک',0x00D9:'ک',0x00DB:'ک',0x00DA:'ک',
 0x00DC:'ل',0x00DD:'ل',0x00DF:'ل',0x00DE:'ل',
 0x00E0:'م',0x00E1:'م',0x00E3:'م',0x00E2:'م',
 0x00E4:'ن',0x00E5:'ن',0x00E7:'ن',0x00E6:'ن',
 0x00E8:'ه',0x00E9:'ه',0x00EA:'ه',0x00EB:'ه',
 0x00EC:'و',0x00ED:'و',0x00F6:'و',
 0x00EE:'ی',0x00EF:'ی',0x00F4:'ی',0x00F5:'ی',0x00F0:'ی',0x00F1:'ی',
 0x00F2:'ە',0x00F3:'ە',
 0x00F7:'ئ',0x00F8:'ئ',0x0063:'ئ',0x0064:'ئ',0x0065:'ێ',0x0066:'ێ',
 0xF26E:'س',0xF26C:'ز',0xF217:'یر',
 0x00FB:'ۆ',0x00FC:'ۆ',
 0x00FD:'لا',0x00FE:'لا',0x0142:'ڵا',0x2044:'ڵا',
 0x00FF:'ڵ',0x0141:'ڵ',
 0x00CC:'غ',0x00CD:'غ',0x00CF:'غ',
 0x2013:'ص',0x2014:'ص',0x2122:'ص',0x02DC:'ص',
 0x2212:'نج',0x03BC:'ین',0x00BC:'جم',0x00BB:'جم',0x00AB:'مح',0x00B6:'لی',
 0x00A3:'بخ',0xF216:'تر',0x00BA:'یم',0xF215:'بر',0x00BE:'لم',0xF205:'لم',
 0xF21F:'نی',0x00B2:'یخ',0xF21E:'تی',0xF218:'سم',0x00AA:'مج',0x00B9:'نم',
 0xF206:'نم',0x00A1:'بج',0x00C0:'فی',0xF219:'شم',0x00A8:'لد',0xF204:'پم',
 0x00B4:'تن',0xF203:'تم',0x00B8:'تم',0xF21D:'بی',0x00A7:'لج',0x00A5:'تد',
 0x00BF:'مم',0xF211:'لمج',0x00B0:'یج',0x00A9:'لخ',0x00B3:'بن',0xF21A:'له',
 0x00B7:'بم',0x00BD:'خم',0x00AC:'مخ',0xF213:'لح',0x00A2:'بد',0x00AE:'ند',0xF210:'لمد',
}
HOOK = {0x017D,0xF2F2,0xF2F8,0x010D,0x015E,0xF2F5}
DROP = {0xF25F,0xF2F0}
HOOKED = {'ر':'ڕ','ل':'ڵ','ی':'ێ','و':'ۆ','لا':'ڵا'}
LEGACY_FONT = re.compile(r'Ali_K|Ali-A|Ali_A|A_K|A-A-|Ali-K|Unikur')
ARABIC_FONT = re.compile(r'Ali-A|Ali_A|A-A-|A_A_')
# the Ali-A (Arabic) variant reuses the Kurdish-only slots for Arabic letters
AA = {
 0x0063:'أ',0x0064:'أ',0x0065:'آ',0x0066:'آ',
 0x0071:'ث',0x0072:'ث',0x0073:'ث',0x0074:'ث',
 0x0161:'ض',0x203A:'ض',0xF27C:'ض',0xF27E:'ض',0x0077:'ض',
 0x02C6:'ذ',0x2030:'ذ',
 0x00A0:'ط',0x00C2:'ط',0x00C3:'ط',0xF2F1:'ط',
 0x00C4:'ظ',0x00C5:'ظ',0x00C6:'ظ',
 0x00D8:'ك',0x00D9:'ك',0x00DA:'ك',0x00DB:'ك',
 0x00EE:'ي',0x00EF:'ي',0x00F0:'ي',0x00F1:'ي',0x00F4:'ى',0x00F5:'ى',
 0x00F2:'ة',0x00F3:'ة',
 0x00E6:'ن',0x00E7:'ن',
 0x00EC:'و',0x00ED:'و',0x00FC:'ؤ',0x00F6:'ء',0x00F7:'ئ',
 0x00FD:'لا',0x00FE:'لا',0x00FF:'لأ',0x0141:'لأ',0x0142:'لآ',
 0x0079:'ح',0x007A:'ح',0x007C:'ج',0xF260:'ح',
 0x00D0:'ف',0x00D1:'ف',
 0x017D:'\u064E', 0xF2F5:'\u0650', 0xF25F:'.', 0x00A2:'بح',
}
LTR = re.compile(r'[0-9A-Za-z٠-٩]')

def page_text(page):
    chars = page.chars
    if not chars: return ''
    lines = {}
    for c in chars:
        key = round(c['top']/4.0)
        lines.setdefault(key, []).append(c)
    out = []
    for key in sorted(lines):
        row = lines[key]
        legacy = [c for c in row if LEGACY_FONT.search(c.get('fontname',''))]
        other  = [c for c in row if not LEGACY_FONT.search(c.get('fontname',''))]
        # hooks: merge onto the base glyph they overlap
        bases, hooks = [], []
        for c in legacy:
            o0 = ord(c['text'][0])
            ar = bool(ARABIC_FONT.search(c.get('fontname','')))
            if o0 in DROP and not ar: continue
            if ar:
                bases.append(('ar', c))
            elif o0 in HOOK:
                hooks.append(c)
            else:
                bases.append(('ku', c))
        bases.sort(key=lambda t: -t[1]['x0'])
        other.sort(key=lambda c: -c['x0'])
        seq = []
        for kind, c in bases:
            o = ord(c['text'][0])
            v = (AA.get(o) or M.get(o, c['text'])) if kind == 'ar' else M.get(o, c['text'])
            seq.append([v, c['x0'], c['x1']])
        for h in hooks:
            hx = (h['x0']+h['x1'])/2.0
            h0, h1 = h['x0'], h['x1']
            pref = [s for s in seq if s[0] in HOOKED
                    and min(h1, s[2]) - max(h0, s[1]) > -2.0]
            if pref:
                best = max(pref, key=lambda s: (min(h1, s[2]) - max(h0, s[1]),
                                                -abs((s[1]+s[2])/2.0 - hx)))
                best[0] = HOOKED[best[0]]
        merged = sorted(
            [(s[1], s[0]) for s in seq] + [(c['x0'], c['text']) for c in other],
            key=lambda t: -t[0])
        s = ''.join(t[1] for t in merged)
        s = re.sub(r'  +', ' ', s)
        # digit / latin runs are stored LTR; undo the RTL flip for them
        s = re.sub(r'[0-9A-Za-z٠-٩]{2,}', lambda m: m.group(0)[::-1], s)
        out.append(s.rstrip())
    return '\n'.join(out)

if __name__ == '__main__':
    src, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with pdfplumber.open(src) as pdf:
        for i in range(a-1, min(b, len(pdf.pages))):
            print('\n----- [page %d] -----\n' % (i+1))
            print(page_text(pdf.pages[i]))
