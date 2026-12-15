# -*- coding: utf-8 -*-
"""Compare the corpus against the journal's own year-end index (issue 11-12, pp.1-7)."""
import json,re,sys,difflib
sys.path.insert(0,'/home/claude')
from vol11_docx import fold
C=json.load(open('site2/corpus.json'))
F=[a for a in C['articles'] if a['num']=='31' and a['issue']=='11-12'][0]['text']
AR='٠١٢٣٤٥٦٧٨٩'
def west(s): return ''.join(str(AR.index(c)) if c in AR else c for c in str(s))
cur=None; ENT={}
for ln in F.split('\n'):
    ln=ln.strip()
    m=re.match(r'ژمارە\s*-\s*(.+)$',ln)
    if m:
        cur=west(m.group(1)).replace(' ','').replace('و','-'); ENT[cur]=[]; continue
    if ln.startswith('-') and cur and '|' in ln:
        p=[x.strip() for x in ln.lstrip('- ').split('|')]
        if len(p)>=3:
            pg=re.findall(r'\d+',west(p[2]))
            ENT[cur].append({'author':p[0],'title':p[1],'pg':int(pg[0]) if pg else None})
print('issues in the journal index:',list(ENT))
def sim(a,b): return difflib.SequenceMatcher(None,fold(a),fold(b)).ratio()
tot=dict(matched=0,page_ok=0,page_off=0,author_ok=0,author_off=0,unmatched=0)
for iss,ents in ENT.items():
    arts=[a for a in C['articles'] if a['issue']==iss]
    if not arts:
        print(f'\nژمارە {iss}: NOT IN CORPUS'); continue
    msgs=[]
    for e in ents:
        best=max(arts,key=lambda a:max(sim(e['title'],a['title']),sim(e['title'],a.get('t11') or '')))
        s=max(sim(e['title'],best['title']),sim(e['title'],best.get('t11') or ''))
        if s<0.55:
            tot['unmatched']+=1; msgs.append(f"   not in corpus: ل{e['pg']} «{e['title'][:40]}»"); continue
        tot['matched']+=1
        ap=re.findall(r'\d+',west(best['pages']))
        if ap and e['pg'] is not None:
            if int(ap[0])==e['pg']: tot['page_ok']+=1
            else:
                tot['page_off']+=1
                msgs.append(f"   PAGE  index ل{e['pg']} / corpus ل{ap[0]}  «{e['title'][:32]}»")
        ea=e['author'].strip('. ')
        if ea and ea!='....':
            ca=(best.get('author') or '')+' '+(best.get('pen') or '')
            if sim(ea,ca)>=0.55 or fold(ea).split()[-1] in fold(ca): tot['author_ok']+=1
            else:
                tot['author_off']+=1
                msgs.append(f"   AUTHOR index «{ea[:26]}» / corpus «{(best.get('author') or '—')[:26]}»  ({e['title'][:26]})")
    print(f"\nژمارە {iss}: {len(ents)} index entries vs {len(arts)} corpus items"+('  — clean' if not msgs else ''))
    for m in msgs: print(m)
print('\nTOTALS:',tot)
