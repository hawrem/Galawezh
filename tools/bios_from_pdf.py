# -*- coding: utf-8 -*-
"""Biographies from the PDF decode (vol 11, pp. 79-346). Footnote zones stripped."""
import re,json,unicodedata
DROP=set('ًٌٍَُِّْـ‌‍')
MAP={'ە':'ه','ة':'ه','ي':'ی','ى':'ی','ێ':'ی','ك':'ک','ڕ':'ر','ڵ':'ل','ۆ':'و',
     'أ':'ا','إ':'ا','آ':'ا','ۊ':'و','ۇ':'و'}
def fold(s):
    s=unicodedata.normalize('NFKC',s or '')
    return re.sub(r'\s+',' ',''.join(MAP.get(c,c) for c in s if c not in DROP)).strip()

T=open('gelawej-vol11-FULLTEXT.txt',encoding='utf-8').read()
P=re.split(r'----- \[page (\d+)\] -----',T)
PAGES={int(P[i]):P[i+1] for i in range(1,len(P),2)}
NUM=re.compile(r'\d{1,4}$')
AR=re.compile(r'^[٠-٩۰-۹]+$')

def split_page(raw):
    """Return (body_lines, footnote_lines) for one page."""
    L=raw.split('\n')
    cut=len(L)
    for i,ln in enumerate(L):
        if NUM.fullmatch(ln.strip()):
            nxt=next((L[j] for j in range(i+1,len(L)) if L[j].strip()),'')
            if nxt.startswith((' ','\t')):
                cut=i; break
    return L[:cut],L[cut:]

def parse():
    lines=[];notes=[]
    for n in sorted(PAGES):
        if not (79<=n<=346): continue
        body,fnotes=split_page(PAGES[n])
        for ln in body: lines.append((ln.rstrip(),n))
        if fnotes: notes.append((n,'\n'.join(x for x in fnotes if x.strip())))
    bios=[];cur=None;blank=True
    for txt,pg in lines:
        s=txt.strip()
        if not s:
            blank=True
            if cur: cur['body'].append('')
            continue
        if NUM.fullmatch(s) or AR.fullmatch(s) or re.fullmatch(r'\(.{1,6}\)',s):
            continue                                   # markers, page nos, dividers
        head = blank and len(s)<=50 and not s[-1] in '.،:؛'
        if head:
            cur={'heading':s,'page':pg,'body':[]}; bios.append(cur)
        elif cur:
            cur['body'].append(s)
        blank=False
    out=[]
    for b in bios:
        body=re.sub(r'\n{2,}','\n\n','\n'.join(b['body'])).strip()
        if not body: continue
        names=[x.strip() for x in re.split(r'[،,]',b['heading']) if x.strip()]
        out.append({'heading':b['heading'],'names':names,'page':b['page'],
                    'text':body,'fold':[fold(x) for x in names]})
    return out,dict(notes)

if __name__=='__main__':
    B,N=parse()
    print(len(B),'biographies,',len(N),'pages with footnotes')
    j=' '.join(x['text'] for x in B)
    print('کوڕی:',j.count('کوڕی'),'| کووڕی:',j.count('کووڕی'))
    for x in B:
        if x['heading'].startswith('ڕەشید مەستی'):
            print('\n--',x['heading'],'(p.',x['page'],')\n',x['text'])
    json.dump(B,open('bios_pdf.json','w'),ensure_ascii=False)
