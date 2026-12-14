# -*- coding: utf-8 -*-
import docx, json, re, unicodedata
F='/mnt/user-data/uploads/c273c17d-Galawezh_Vol11_Part1_Complete_Pages1_606.docx'

DROP=set('ًٌٍَُِّْـ‌‍')
MAP={'ە':'ه','ة':'ه','ي':'ی','ى':'ی','ێ':'ی','ك':'ک','ڕ':'ر','ڵ':'ل','ۆ':'و',
     'أ':'ا','إ':'ا','آ':'ا','ۊ':'و','ۇ':'و'}
def fold(s):
    s=unicodedata.normalize('NFKC',s or '')
    return re.sub(r'\s+',' ',''.join(MAP.get(c,c) for c in s if c not in DROP)).strip()

def load():
    d=docx.Document(F)
    return [(p.style.name,p.text.strip()) for p in d.paragraphs if p.text.strip()]

def biographies(ps):
    """Heading 3 entries inside the alphabetical biography part."""
    start=next(i for i,(s,t) in enumerate(ps) if s=='Heading 1' and 'ژیاننامەی ئەلفوبێیی' in t)
    end=next(i for i,(s,t) in enumerate(ps) if s=='Heading 1' and 'پێڕستی گشتیی' in t and i>start)
    out=[]; cur=None; letter=''
    for i in range(start+1,end):
        s,t=ps[i]
        if s=='Heading 2': letter=t; continue
        if s=='Heading 3':
            if cur: out.append(cur)
            names=[x.strip() for x in re.split(r'[،,]',t) if x.strip()]
            cur={'heading':t,'names':names,'letter':letter,'paras':[],'idx':i}
            continue
        if cur: cur['paras'].append(t)
    if cur: out.append(cur)
    for b in out:
        b['text']='\n'.join(b['paras']); del b['paras']
        b['fold']=[fold(n) for n in b['names']]
    return out

def penkey(ps):
    """Section 6: the key to pen names."""
    try:
        i=next(k for k,(s,t) in enumerate(ps) if s=='Heading 2' and t.startswith('٦.'))
        j=next(k for k,(s,t) in enumerate(ps) if s=='Heading 2' and t.startswith('٧.') and k>i)
    except StopIteration:
        return []
    return [t for s,t in ps[i+1:j]]

if __name__=='__main__':
    ps=load()
    bios=biographies(ps)
    json.dump(bios,open('vol11_bios.json','w'),ensure_ascii=False)
    print('biography entries:',len(bios))
    print('with text        :',sum(1 for b in bios if len(b['text'])>40))
    print('letters          :',len({b['letter'] for b in bios}))
    import statistics
    L=[len(b['text']) for b in bios]
    print('text length: median %d, max %d' % (statistics.median(L), max(L)))
    print()
    for b in bios[:3]:
        print('##',b['heading'],'|',b['letter']); print('  ',b['text'][:170].replace('\n',' | ')); print()
