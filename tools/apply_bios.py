# -*- coding: utf-8 -*-
import json,sys,re,difflib
sys.path.insert(0,'/home/claude')
from vol11_docx import fold
BIO=json.load(open('bios_merged.json'))
C=json.load(open('site2/corpus.json'))
fk={fold(k).replace(' ',''):v for k,v in BIO.items()}
for k,v in list(BIO.items()):
    for n in v['names']: fk.setdefault(fold(n).replace(' ',''),v)

def clean(t):
    t='\n'.join(l.strip() for l in t.split('\n'))
    t=re.sub(r'^[؛,،]?\d{1,3}$','',t,flags=re.M)
    t=re.sub(r'[؛]\d{1,3}\b','',t)
    return re.sub(r'\n{3,}','\n\n',t).strip()

rows=[];flag=[]
for b in C['bios']:
    keys=[fold(b['author_key']).replace(' ','')]+[fold(n).replace(' ','') for n in b.get('names',[])]
    v=next((fk[k] for k in keys if k in fk),None)
    if not v: continue
    old=b['text']; new=clean(v['text'])
    if len(old)>500 and len(new)<0.45*len(old):
        flag.append((b['author_key'],len(old),len(new))); continue   # suspicious: keep docx
    ow,nw=old.split(),new.split()
    diff=[(a,c) for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,ow,nw).get_opcodes()
          if tag=='replace' for a,c in zip(ow[i1:i2],nw[j1:j2]) if a!=c]
    b['text']=new
    b['page']=f"بەرگی ١١، ل{v['page']}"
    b['source_note']='دەقەکە لە دەرھێنانی PDFی بەرگی ١١ەوەیە (نەک لە docxەکەوە، کە هەڵەی پیتی تێدایە).'
    if diff:
        b['decode_note']=('جیاوازیی نێوان دوو دەرھێنانەکە (docx / PDF): '
            +'، '.join('«%s» / «%s»'%(a,c) for a,c in diff[:6])
            +('، و %d شوێنی تر'%(len(diff)-6) if len(diff)>6 else ''))
    rows.append((b['author_key'],len(diff),len(old),len(new)))
json.dump(C,open('site2/corpus.json','w'),ensure_ascii=False)
print(f'replaced {len(rows)}; kept docx for {len(flag)}')
for k,lo,ln in flag: print('  KEPT DOCX (would truncate):',k,lo,'->',ln)
print(f'\n{"author":26} diffs  chars')
for k,d,lo,ln in sorted(rows,key=lambda x:-x[1])[:12]:
    print(f'{k[:26]:26} {d:4}  {lo:5} -> {ln}')
