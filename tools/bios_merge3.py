# -*- coding: utf-8 -*-
"""Align docx heading list to the PDF text globally, then slice bodies."""
import re,json,sys,difflib,bisect
sys.path.insert(0,'/home/claude')
from vol11_docx import load,biographies,fold
from bios_from_pdf import PAGES,split_page

lines=[]
for n in sorted(PAGES):
    if not (79<=n<=346): continue
    b,_=split_page(PAGES[n])
    for ln in b:
        t=ln.strip()
        if t: lines.append((t,n))
NUM=re.compile(r'\d{1,4}$'); AR=re.compile(r'^[٠-٩۰-۹]+$')
keep=[(t,p) for t,p in lines if not NUM.fullmatch(t) and not AR.fullmatch(t)
      and not re.fullmatch(r'\(.{1,8}\)',t)]
F=[fold(t).replace(' ','').rstrip(':') for t,_ in keep]
SHORT=[i for i,(t,_) in enumerate(keep) if len(t)<=60]

D=biographies(load())
def best(target):
    t=fold(target).replace(' ','').rstrip(':')
    if not t: return (0,None)
    c0=t[0]; bs=(0.0,None)
    for i in SHORT:
        f=F[i]
        if not f or f[0]!=c0: continue
        if abs(len(f)-len(t))>max(6,len(t)*0.6): continue
        s=difflib.SequenceMatcher(None,t,f).ratio()
        if s>bs[0]: bs=(s,i)
    return bs

cand=[]
for d in D:
    s,i=best(d['heading'])
    cand.append((d,i,s))
got=[(d,i,s) for d,i,s in cand if i is not None and s>=0.78]
print(f'candidate matches: {len(got)}/{len(D)}')
# keep only a monotonically increasing run (longest increasing subsequence on index)
idxs=[i for _,i,_ in got]
tails=[];par=[None]*len(idxs);ti=[]
for k,v in enumerate(idxs):
    j=bisect.bisect_left(tails,v)
    if j==len(tails): tails.append(v); ti.append(k)
    else: tails[j]=v; ti[j]=k
    par[k]=ti[j-1] if j>0 else None
seq=[];k=ti[len(tails)-1]
while k is not None: seq.append(k); k=par[k]
seq.reverse()
final=[got[k] for k in seq]
print(f'after order check: {len(final)}')
starts=sorted(i for _,i,_ in final)
BIO={}
for d,i,s in final:
    nx=starts[bisect.bisect_right(starts,i)] if bisect.bisect_right(starts,i)<len(starts) else len(keep)
    body='\n'.join(t for t,_ in keep[i+1:nx]).strip()
    BIO[d['heading']]={'heading':d['heading'],'names':d['names'],'page':keep[i][1],
        'pdf_heading':keep[i][0],'score':round(s,3),'text':re.sub(r'\n{3,}','\n\n',body)}
json.dump(BIO,open('bios_merged.json','w'),ensure_ascii=False)
j=' '.join(b['text'] for b in BIO.values())
print('کوڕی:',j.count('کوڕی'),'| کووڕی:',j.count('کووڕی'))
for h in ['ڕەشید مەستی','ئیبراهیم ئەحمەد','گۆران','بێکەس','تۆفیق وەهبی']:
    m=[v for k,v in BIO.items() if fold(k).startswith(fold(h))]
    print(f'  {h}: ' + (f'{len(m[0]["text"])} chars p.{m[0]["page"]} score {m[0]["score"]}' if m else 'NOT MATCHED'))
