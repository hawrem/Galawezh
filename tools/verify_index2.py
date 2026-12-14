# -*- coding: utf-8 -*-
"""Match corpus articles to vol-11 index entries by TITLE, then compare pages."""
import json,re,sys,difflib
sys.path.insert(0,'/home/claude')
from vol11_docx import fold
R=json.load(open('gelawej_records.json'))
C=json.load(open('site2/corpus.json'))
AR='٠١٢٣٤٥٦٧٨٩'
def west(s): return ''.join(str(AR.index(c)) if c in AR else c for c in str(s))
def pg(s):
    n=re.findall(r'\d+',west(s).replace('–','-'))
    return (int(n[0]),int(n[-1])) if n else None
def sim(a,b): return difflib.SequenceMatcher(None,fold(a),fold(b)).ratio()

IDX={}
for rec in R:
    for f in rec['refs']:
        IDX.setdefault((str(f.get('vol')),str(f.get('issue')).replace(' ','')),[]).append(
            {'pg':pg(f.get('pages','')),'title':rec['title'],'author':rec.get('author','')})

def entries(vol,iss):
    return IDX.get((str(vol),str(iss).replace(' ','')),[])
# recurring unindexed filler columns - vol 11 indexes these once, not per issue
FILLER=['پێشینان','قسەی نەستەق','بۆ پێکەنین','ئەزانیت','ئاگاداری','بواربواردن',
        'پۆستەی گەلاوێژ','لە گەلاوێژەوە','ناسنامەی گۆڤار','باوەڕپێکراوە']
def is_filler(t): return any(f in t for f in FILLER)

issues=sorted({(a['vol'],a['issue']) for a in C['articles']},
              key=lambda x:(int(x[0]),int(west(x[1]).split('-')[0])))
T=dict(matched=0,page_ok=0,page_conflict=0,t11_ok=0,t11_off=0,filler=0,unmatched=0,orphan=0)
for vol,iss in issues:
    arts=[a for a in C['articles'] if a['vol']==vol and a['issue']==iss]
    ent=entries(vol,iss); used=set(); msgs=[]
    for a in arts:
        ap=pg(a['pages'])
        scored=sorted(((sim(a.get('t11') or a['title'],e['title']),i) for i,e in enumerate(ent)),reverse=True)
        s,i=scored[0] if scored else (0,None)
        if s<0.62:
            if is_filler(a['title']): T['filler']+=1
            else:
                T['unmatched']+=1
                msgs.append(f"   no index entry  ل{a['pages']:9} {a['title'][:46]}")
            continue
        used.add(i); e=ent[i]; T['matched']+=1
        if a.get('t11'):
            if s>=0.80: T['t11_ok']+=1
            else:
                T['t11_off']+=1
                msgs.append(f"   title  stored «{a['t11'][:32]}» / index «{e['title'][:32]}»")
        if ap and e['pg']:
            if ap==e['pg']: T['page_ok']+=1
            else:
                T['page_conflict']+=1
                msgs.append(f"   PAGES  corpus ل{ap[0]}-{ap[1]} / vol11 ل{e['pg'][0]}-{e['pg'][1]}   {a['title'][:36]}")
    for i,e in enumerate(ent):
        if i not in used and e['pg']:
            T['orphan']+=1
            msgs.append(f"   orphan index entry ل{e['pg'][0]}-{e['pg'][1]}  {e['title'][:42]}")
    print(f"ساڵی {vol} ژمارە {iss}: {len(arts)} articles / {len(ent)} index entries"+('   — clean' if not msgs else ''))
    for m in msgs: print(m)
print('\nTOTALS:',T)
