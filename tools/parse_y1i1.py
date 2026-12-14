# -*- coding: utf-8 -*-
"""Parse the Year 1 Issue 1 (Dec 1939) markdown transcription into article records."""
import re, json
SRC='/mnt/user-data/uploads/d9185670-_______________-______________________________________'
AR='٠١٢٣٤٥٦٧٨٩'
def a2e(s): return ''.join(str(AR.index(c)) if c in AR else c for c in s)

def parse():
    t=open(SRC,encoding='utf-8').read().replace('\\!','!').replace('\\+','+').replace('\\[','[').replace('\\]',']')
    # index table
    rows=[]
    for m in re.finditer(r'^\|\s*([٠-٩]+)\s*\|([^|]*)\|([^|]*)\|([^|]*)\|',t,re.M):
        n,title,auth,pg=[x.strip() for x in m.groups()]
        rows.append({'num':a2e(n),'title':title,'auth':auth,'pages':pg.replace('لاپەڕە','').strip()})
    # bodies: "# **[لاپەڕە A–B] TITLE**"
    heads=[(m.start(),m.group(1).strip(),m.group(2).strip())
           for m in re.finditer(r'^#\s+\*\*\[لاپەڕە\s*([^\]]+)\]\s*(.*?)\*\*\s*$',t,re.M)]
    bodies=[]
    for i,(pos,pg,title) in enumerate(heads):
        end=heads[i+1][0] if i+1<len(heads) else len(t)
        body=t[pos:end]
        body=body[body.index('\n')+1:].strip()
        bodies.append({'pages':pg.strip(),'title':title,'text':body})
    return rows,bodies

if __name__=='__main__':
    r,b=parse()
    print('index rows:',len(r),' bodies:',len(b))
    for x in b: print(f"  ل{x['pages']:10s} {len(x['text']):6d}ch  {x['title'][:52]}")
