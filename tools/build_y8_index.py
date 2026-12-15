# -*- coding: utf-8 -*-
"""Year 8 issues 1-6: skeleton records built from volume 11's index only.
These carry NO text. They are marked src='t11' so the site can show them
as index-derived placeholders and keep them out of the transcribed counts."""
import json,re,collections

FIX={'مص.طهفا':'مستەفا','مصطهفا':'مستەفا','مص.طهفی':'مستەفی'}
def clean(s):
    s=s or ''
    for a,b in FIX.items(): s=s.replace(a,b)
    return s.strip()

# index entries the dedup could not merge because the title is misspelt in one of them
MERGE={('1','39-40','کااریکێیواسەربەستی؟'):('1','39-40','کاریکێیواسەربەستی؟!'),
       ('6','33-35','یاران'):('6','33-34','یاران')}

# page ranges volume 11 prints back to front
BAD_PAGES={'31 -24'}

NOTE=('ئەم تۆمارە تەنیا لە پێڕستی بەرگی ١١ەوە دروست کراوە — دەستنووسی ژمارەکە '
      'هێشتا نەهاتووە، بۆیە دەقی نییە و ناونیشان و ناوی نووسەر و لاپەڕەکانی '
      'پشکنینیان نەکراوەتەوە.')

def main():
    R=json.load(open('gelawej_records.json'))
    rows=collections.OrderedDict()
    for r in R:
        for f in r['refs']:
            if str(f.get('vol'))!='8': continue
            iss=str(f.get('issue')).replace(' ','')
            if iss not in ('1','2','3','4','5','6'): continue
            pg=(f.get('pages') or '').replace(' ','')
            key=(iss,pg,re.sub(r'\s+','',r['title']))
            key=MERGE.get(key,key)
            e=rows.setdefault(key,{'issue':iss,'pages':f.get('pages',''),
                'title':clean(r['title']),'month':f.get('month',''),
                'year':f.get('year',''),'authors':[],'subj':set(),'tr':False,
                'others':[],'unnamed_tr':False})
            a=clean(r.get('author') or '')
            if a=='][': a=''
            if a=='(ناوی وەرگێڕ نادیار)':
                e['unnamed_tr']=True; a=''
            if a and a not in e['authors']: e['authors'].append(a)
            e['subj'].update(x for x in (r.get('subjects') or []) if x)
            e['tr']=e['tr'] or bool(r.get('translated'))
            for o in (r.get('others') or []):
                o=clean(o)
                if o and o not in e['others']: e['others'].append(o)

    def pk(e):
        m=re.match(r'(\d+)',e['pages'].replace('ل','').strip())
        return int(m.group(1)) if m else 999
    byiss=collections.defaultdict(list)
    for e in rows.values(): byiss[e['issue']].append(e)

    C=json.load(open('site2/corpus.json'))
    nid=max(a['id'] for a in C['articles'])+1
    added=0; report=[]
    for iss in ('1','2','3','4','5','6'):
        L=sorted(byiss[iss],key=pk)
        month=next((e['month'] for e in L if e['month']),'')
        year=next((e['year'] for e in L if e['year']),'1947')
        # page coverage, to show how much of the issue the index accounts for
        covered=set()
        for e in L:
            p=[int(x) for x in re.findall(r'\d+',e['pages'])]
            if len(p)>=2 and p[0]<=p[1]: covered.update(range(p[0],p[1]+1))
            elif p: covered.add(p[0])
        hi=max(covered) if covered else 0
        gaps=[]; run0=None
        for n in range(1,(hi or 0)+1):
            if n not in covered:
                run0=run0 if run0 is not None else n
            elif run0 is not None:
                gaps.append((run0,n-1)); run0=None
        if run0 is not None: gaps.append((run0,hi))
        report.append((iss,month,len(L),len(covered),hi,gaps))

        for e in L:
            note=NOTE
            if e['pages'].strip() in BAD_PAGES:
                note+=' لاپەڕەکان لە پێڕستەکەدا بە پێچەوانەوە نووسراون (ل%s).'%e['pages'].strip()
            if e['unnamed_tr'] and not e['authors']:
                note+=' پێڕستەکە ئەڵێ ناوی وەرگێڕ نەناسراوە.'
            if e['others']:
                note+=' لە پێڕستەکەدا لەگەڵ ئەمانەدا هاتووە: '+'، '.join(e['others'])+'.'
            au=e['authors'][0] if e['authors'] else ''
            C['articles'].append(dict(id=nid+added,title=e['title'],author=au,
                author_key=au,parent='',num='',vol='8',issue=iss,year=year,
                month=month,pages=e['pages'].strip(),form=[],
                subj=sorted(e['subj']),dial='',
                tr=('بەڵێ' if (e['tr'] or e['unnamed_tr']) else ''),
                note=note,text='',t11=e['title'],pen='',orig='',src='t11',
                alt_names=e['authors'][1:]))
            added+=1

        for it in C['issues']:
            if it['vol']=='8' and it['issue']==iss:
                it.update({'month':month,'year':year,'status':'planned','indexed':True,
                  'note':('دەستنووسەکەی هێشتا نەهاتووە. ئەم پێڕستە تەنیا لە پێڕستی '
                          'بەرگی ١١ەوە دروست کراوە: %d بابەت، کە ل١–%d ئەگرنەوە. '
                          'بەرگی ١١ هەموو بابەتەکانی ژمارەیەک ناخاتە پێڕست، بۆیە '
                          'ئەم لیستە تەواو نییە.')%(len(L),hi)})
                break

    C['index_only']={'vol':'8','issues':['1','2','3','4','5','6'],
      'count':added,
      'note':('تۆمارەکانی ساڵی ٨، ژمارە ١–٦ تەنیا لە پێڕستی بەرگی ١١ەوە هاتوون. '
              'دەقیان نییە و پشکنینیان نەکراوەتەوە. کە دەستنووسەکان هاتن، '
              'ئەبێ یەک بە یەک بەراورد بکرێن.')}
    json.dump(C,open('site2/corpus.json','w'),ensure_ascii=False)

    print('index-only records added:',added)
    print()
    print('%-6s %-14s %5s %6s %5s  %s'%('ژمارە','مانگ','بابەت','لاپەڕە','تا','بۆشاییەکان'))
    for iss,month,n,cov,hi,gaps in report:
        g=' '.join('%d–%d'%x if x[0]!=x[1] else str(x[0]) for x in gaps)
        print('%-6s %-14s %5d %6d %5d  %s'%(iss,month,n,cov,hi,g or '—'))
    print()
    print('transcribed articles:',sum(1 for a in C['articles'] if a.get('src')!='t11'))
    print('total records       :',len(C['articles']))
main()
