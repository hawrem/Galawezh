# -*- coding: utf-8 -*-
import sys,re
sys.path.insert(0,'/home/claude')
from vol11_docx import load
ps=load()
lines=[]; cur=''
for st,t in ps:
    t=t.strip()
    if not t: continue
    if t.startswith('-'):
        if cur: lines.append(cur)
        cur=t
    else:
        cur=(cur+' '+t) if cur else t
if cur: lines.append(cur)
MON=sys.argv[2] if len(sys.argv)>2 else ''
pat='ژمارە '+sys.argv[1]+'، ساڵی 1،'
hits=[l for l in lines if pat in l and (not MON or MON in l)]
print(len(hits),'entries\n')
for h in hits: print(h[:230],'\n')
