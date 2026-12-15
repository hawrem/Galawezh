# -*- coding: utf-8 -*-
"""Create placeholder issue records for the whole run, from the volume 11 index."""
import json,re,collections
R=json.load(open('gelawej_records.json'))
meta=collections.defaultdict(lambda:{'year':collections.Counter(),'month':collections.Counter()})
for rec in R:
    for f in rec['refs']:
        v=str(f.get('vol','')).strip(); i=str(f.get('issue','')).replace(' ','').strip()
        if not v.isdigit() or not i: continue
        if int(v)>10: continue                      # vol 12 entry is an index artifact
        k=(int(v),i)
        if f.get('year'): meta[k]['year'][str(f['year'])]+=1
        if f.get('month'): meta[k]['month'][str(f['month'])]+=1

def key(i):
    n=re.findall(r'\d+',i); return int(n[0]) if n else 999
C=json.load(open('site2/corpus.json'))
have={(i['vol'],str(i['issue'])) for i in C['issues']}
for it in C['issues']:
    it['status']='complete'
added=0
for (v,i) in sorted(meta,key=lambda k:(k[0],key(k[1]))):
    if (str(v),i) in have: continue
    m=meta[(v,i)]
    yr=m['year'].most_common(1)[0][0] if m['year'] else ''
    if yr=='1843': yr='1943'
    mo=m['month'].most_common(1)[0][0] if m['month'] else ''
    C['issues'].append({'vol':str(v),'issue':i,'year':yr,'month':mo,
      'label':f'ساڵی {v} — ژمارە {i}','source':'','status':'planned',
      'note':'هێشتا دەستنووسەکەی زیاد نەکراوە. ژمارەی بابەتەکانی بەپێی پێڕستی بەرگی ١١: %d'
             % sum(1 for rec in R for f in rec['refs']
                   if str(f.get('vol'))==str(v) and str(f.get('issue')).replace(' ','')==i)})
    added+=1
C['issues'].sort(key=lambda i:(int(i['vol']),key(str(i['issue']))))
# year-level record
yrs={}
for it in C['issues']:
    d=yrs.setdefault(it['vol'],{'vol':it['vol'],'total':0,'done':0,'years':set()})
    d['total']+=1; d['done']+= (it.get('status')=='complete')
    if it.get('year'): d['years'].add(it['year'])
C['volumes']=[{'vol':v,'issues_total':d['total'],'issues_done':d['done'],
   'years':'، '.join(sorted(d['years'])),
   'complete':d['done']==d['total'] and d['total']>0} for v,d in sorted(yrs.items(),key=lambda x:int(x[0]))]
json.dump(C,open('site2/corpus.json','w'),ensure_ascii=False)
print('placeholder issues added:',added,'| total issue records:',len(C['issues']))
for v in C['volumes']:
    print(f"  ساڵی {v['vol']:>2}  {v['issues_done']:>2}/{v['issues_total']:<2} {v['years']:<12}"
          + ('  ✓ تەواو' if v['complete'] else ''))
