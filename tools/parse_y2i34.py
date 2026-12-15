# -*- coding: utf-8 -*-
import re
SRC='/mnt/user-data/uploads/1c9ffef9-code_artifact__10_.txt'
def parse():
    t=open(SRC,encoding='utf-8').read()
    heads=[(m.start(),m.group(1).strip(),m.group(2).strip())
           for m in re.finditer(r'^\[لاپەڕە\s*([^\]]+)\]\s*(.*)$',t,re.M)]
    out=[]
    for i,(pos,pg,title) in enumerate(heads):
        end=heads[i+1][0] if i+1<len(heads) else len(t)
        body=t[pos:end]
        body=body[body.index('\n')+1:]
        body=re.sub(r'={10,}','',body).strip()
        out.append({'pages':pg,'title':title,'text':body})
    return out
if __name__=='__main__':
    for x in parse():
        n=len(re.findall(r'[٠-٩]+|\d+',x['pages']))
        print(f"  ل{x['pages']:9s} {len(x['text']):6d}ch  {x['title'][:50]}")
