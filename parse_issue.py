# -*- coding: utf-8 -*-
import docx, re, json, unicodedata, sys, zipfile

AR='٠١٢٣٤٥٦٧٨٩'
def ar2en(s):
    return ''.join(str(AR.index(c)) if c in AR else c for c in s)
def norm(s):
    s=unicodedata.normalize('NFKC',s).replace('ي','ی').replace('ك','ک')
    s=re.sub(r'[ً-ْ]','',s)
    return re.sub(r'\s+',' ',s).strip()

def toc_from_xml(path):
    x=zipfile.ZipFile(path).read('word/document.xml').decode('utf-8','replace')
    t=re.sub(r'</w:p>','\n',x); t=re.sub(r'<[^>]+>','',t)
    lines=[l.strip() for l in t.split('\n') if l.strip()]
    try: i=[k for k,l in enumerate(lines) if 'پێڕستی بابەتەکان' in l][0]
    except IndexError: return {}, {}
    nums={}; subs={}; key=None
    for l in lines[i+1:i+90]:
        m=re.fullmatch(r'([٠-٩\d]+)\.', l)
        if m: key=('n', ar2en(m.group(1))); continue
        if l == '•': key=('s', None); continue
        if key is None: continue
        t_,a_ = l, ''
        if '—' in l: t_,a_=[y.strip() for y in l.split('—',1)]
        if key[0]=='n': nums[key[1]]=(t_.rstrip(':'), a_)
        else: subs[norm(t_)]=a_
        key=None
    return nums, subs

def parse(path, vol, issue, year, month):
    TOC_N, TOC_S = toc_from_xml(path)
    d=docx.Document(path)
    ps=[(p.style.name, p.text.strip()) for p in d.paragraphs if p.text.strip()]
    # table of contents -> number: (title, author)
    toc={}; in_toc=False; pending=None
    for st,tx in ps:
        if st=='Heading 1' and 'پێڕست' in tx: in_toc=True; continue
        if in_toc and st=='Heading 1': in_toc=False
        if not in_toc: continue
        m=re.match(r'^([٠-٩\d]+)\.\s*$', tx)
        if m: pending=ar2en(m.group(1)); continue
        if tx.startswith('•') or pending=='SUB':
            body=tx.lstrip('•').strip()
            if body and body!='•':
                t,a=body,''
                if '—' in body: t,a=[x.strip() for x in body.split('—',1)]
                toc.setdefault('_subs',[]).append((norm(t),a))
            pending=None; continue
        if pending:
            t,a=tx,''
            if '—' in tx: t,a=[x.strip() for x in tx.split('—',1)]
            elif ':' in tx and len(tx.split(':')[0])<40: t,a=[x.strip() for x in tx.split(':',1)]
            toc[pending]=(t,a); pending=None
    subs_toc = TOC_S
    def sub_author(t):
        n=norm(t)
        for k,v in subs_toc.items():
            a,b=n.split('(')[0].strip(), k.split('(')[0].strip()
            if a and b and (a.startswith(b[:12]) or b.startswith(a[:12])): return v
        return ''
    arts=[]; cur=None
    for st,tx in ps:
        if st=='Heading 1':
            if 'پێڕست' in tx: cur=None; continue
            if cur: arts.append(cur)
            m=re.match(r'^([٠-٩\d]+)\.\s*(.+)$', tx)
            num=ar2en(m.group(1)) if m else ''
            title=(m.group(2) if m else tx).strip()
            title=re.sub(r'\s*\([٠-٩\d]+\)\s*$','',title)
            t_toc,a_toc=TOC_N.get(num,toc.get(num,('','')))
            if '—' in title: title,extra=[x.strip() for x in title.split('—',1)]
            else: extra=''
            cur={'num':num,'title':title,'author':a_toc or extra,'paras':[],'subs':[]}
            continue
        if cur is None: continue
        if st=='Heading 2':
            s=re.sub(r'^[•\-\s]+','',tx).strip()
            sa=''
            if '—' in s: s,sa=[x.strip() for x in s.split('—',1)]
            cur['subs'].append({'title':s,'author':sa,'paras':[]})
            continue
        if cur['subs']: cur['subs'][-1]['paras'].append(tx)
        else:
            if (not cur['author'] and not cur['paras'] and len(tx) < 50
                    and not tx.startswith('•') and not tx.endswith('.')
                    and (':' in tx or len(tx.split()) <= 4)):
                cur['author'] = tx.split(':')[-1].strip(); continue
            cur['paras'].append(tx)
    if cur: arts.append(cur)
    out=[]
    for a in arts:
        body='\n'.join(a['paras']).strip()
        out.append({'vol':vol,'issue':issue,'year':year,'month':month,
                    'num':a['num'],'title':a['title'],'author':a['author'],
                    'text':body,'nt':norm(a['title']),
                    'subs':[{'title':s['title'],'author':s['author'] or sub_author(s['title']),
                             'text':'\n'.join(s['paras']).strip(),
                             'nt':norm(s['title'])} for s in a['subs']]})
    return out

if __name__=='__main__':
    arts=parse('/mnt/user-data/uploads/926b36b3-Galawezh_1944_Year5_Issue6.docx',
               '5','6','1944','حوزەیران')
    json.dump(arts, open('articles_raw.json','w'), ensure_ascii=False, indent=1)
    print('articles:',len(arts),' sub-items:',sum(len(a['subs']) for a in arts))
    for a in arts:
        print(' %-3s %-52s %-22s %5d ch  subs=%d'%(a['num'],a['title'][:50],a['author'][:20],len(a['text']),len(a['subs'])))
