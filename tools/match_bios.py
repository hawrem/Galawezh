# -*- coding: utf-8 -*-
import json, re, importlib.util
spec=importlib.util.spec_from_file_location('v','/home/claude/vol11_docx.py')
V=importlib.util.module_from_spec(spec); spec.loader.exec_module(V)

def squash(s):
    s=V.fold(s)
    s=re.sub(r'(.)\1+', r'\1', s)          # ووو -> و, یی -> ی
    return s

BIOS=json.load(open('vol11_bios.json'))
for b in BIOS:
    b['sq']=[squash(n) for n in b['names']]
    b['sqhead']=squash(b['heading'])

# hand-checked links where the heading does not carry the signature used in print
MANUAL={
 'پرشنگ و نەشمیل':        ('قانع',            'کچانی قانعن؛ بەرگی ١١ «نەشمیل قانع» بە قانعی شاعیر ئەگەڕێنێتەوە'),
 'محەممەد مەزهەر':        ('محەمەد مەڤێهر',   'سەرەتای ژیاننامەکە «سەیید مەزهەر کووڕی سەیید عەبدولکەریم» ـە؛ ناونیشانەکە لە دەقەکەدا هەڵەی نووسینی تێدایە'),
}

def find(name):
    q=squash(name)
    if len(q)<2: return None,None
    for b in BIOS:
        if q in b['sq']: return b,'exact'
    for b in BIOS:
        if any(x and (x.startswith(q+' ') or q.startswith(x+' ')) for x in b['sq']): return b,'prefix'
    toks=[t for t in q.split() if len(t)>3]
    if toks:
        hit=[b for b in BIOS if all(any(t in x for x in b['sq']+[b['sqhead']]) for t in toks)]
        if len(hit)==1: return hit[0],'tokens'
        if hit: return hit[0],'tokens?'
    return None,None

def clean(a):
    a=re.sub(r'^(وەرگێڕانی|نووسینی|ئیدارە|سلێمانی|بەغداد|گێڵان غەرب|جەعفەرسان|ڕەنگەڕێژانی|شیوەگوێزان)\s*[:،]?\s*','',a or '')
    a=re.sub(r'\([^)]*\)',' ',a).replace('«','').replace('»','')
    return re.sub(r'\s+',' ',a).strip(' /،')

if __name__=='__main__':
    corpus=json.load(open('site2/corpus.json'))
    names=[]
    for a in corpus['articles']:
        c=clean(a['author'])
        if c and c not in names: names.append(c)
    out=[]; missing=[]
    for n in names:
        note=''
        if n in MANUAL:
            target,note=MANUAL[n]
            b=next((x for x in BIOS if squash(target) in x['sqhead']), None); how='manual'
        else:
            b,how=find(n)
        if b and len(b['text'])>8:
            out.append({'author_key':n,'heading':b['heading'],'names':b['names'],
                        'match':how,'note':note,'text':b['text']})
            print('%-26s %-8s %-34s %5d ch' % (n[:24],how,b['heading'][:32],len(b['text'])))
        else:
            missing.append(n); print('%-26s —' % n[:24])
    json.dump({'bios':out,'missing':missing}, open('bios_v2.json','w'), ensure_ascii=False, indent=1)
    print('\nmatched %d of %d; missing %d' % (len(out), len(names), len(missing)))
