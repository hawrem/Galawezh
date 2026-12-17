# -*- coding: utf-8 -*-
import json
p = 'site2/authors.json'
D = json.load(open(p, encoding='utf-8'))
by = {r['key']: r for r in D['authors']}

def blank(key, **kw):
    r = {'key': key, 'variants': [], 'real_name': None, 'dates': None,
         'status': 'unidentified', 'articles_so_far': 0, 'facts': [],
         'in_journal': [], 'links': [], 'open': [], 'cross_refs': [], 't11': None}
    r.update(kw); return r

# research targets that are not article authors in their own right
for key, opn, note in [
 ('پەریخان یا ملک',
  ['گەلاوێژ ئەڵێ کچێکی کوردی خوێندەوارە و ئەم چیرۆکەی بە ئینگلیزی لە کتێبە چاپ '
   'کراوەکەیدا نووسیوە (ساڵ ٥ ژمارە ٥، ل٥٥). هیچ پشتڕاستکردنەوەیەک بۆ بوونی '
   'نووسەرێکی ژنی کورد بەو ناوە لەو سەردەمەدا نەدۆزرایەوە.',
   'ئەگەرەکان: (١) ناوەکە شێواوە؛ (٢) سەرچاوەکە ناکوردییە و چوارچێوەکە دروست '
   'کراوە؛ (٣) کتێبێکی ونبوو هەیە. ئەگەر سێیەم ڕاست بێ، یەکەم کتێبی ئینگلیزیی '
   'ژنێکی کوردە.'],
  'وەرگێڕ: قادر صالح خەفاف'),
]:
    if key not in by:
        by[key] = blank(key, open=opn, status='unidentified')
        by[key]['cross_refs'] = [{'ref': 'ساڵ ٥ ژمارە ٥، ل٥٥–٧١', 'what': note}]
        D['authors'].append(by[key])

# ---- worked example: A. B. Hewri, from sources Harem supplied 2026-12-16
h = by.get('ئ. ب. هەوری')
if h:
    SRC = 'ckb.wikipedia + zaniary'
    h['real_name'] = 'ئەبووبەکر کوڕی شێخ جەلالی شێخ تەها'
    h['dates'] = '١٩١٢–١٩٧٩'
    h['status'] = 'identified'
    h['facts'] = [
     {'fact': 'لەدایکبووی ١٩١٢ لە گوندی چنارە، نزیک دەربەندیخان', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'سەرەتای فێربوونی نووسینی لای باوکی بووە', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'ساڵی ١٩٢٥ ماڵیان گواستووەتەوە سلێمانی', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'ساڵی ١٩٢٦ لە قوتابخانەی زانستیی شەوان، پاشان قوتابخانەی سەرەتایی و ناوەندی', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'ساڵی ١٩٣٥ چووەتە خانەی مامۆستایانی سەرەتایی لە بەغدا؛ ١٩٣٨ تەواوی کردووە', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'مامۆستایی لە هەڵەبجە دەست پێ کردووە', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'لە قوتابخانەکانی ئەیووبییە و فەیسەڵییەی سلێمانی کاری کردووە', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'بەڕێوەبەری قوتابخانەی سوورداش بووە', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'ساڵی ١٩٤٥ گەڕاوەتەوە سلێمانی؛ ١٩٤٩ بووەتە بەڕێوەبەری کانی ئاسکان؛ ١٩٦٩ خانەنشین کراوە', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'لە سلێمانی کۆچی دوایی کردووە', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'بەرهەم: «دڵداری و پەیمانپەروەری»، شانۆگەریی حەوت پەردەیی', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'بەرهەم: «بووکی ژێر دەواری ڕەش»، چیرۆکی دراماتیکی', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'بەرهەم: «زینەت خان»، شانۆگەریی دوو پەردەیی', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'بەرهەم: «ڕۆژانی دێرین» (١٩٢٥–١٩٥٨)، یاداشت', 'source': SRC, 'confidence': 'two-sources'},
     {'fact': 'زۆربەی کارەکانی پەخشان و شانۆگەری و یاداشتن، لەگەڵ شیعری لیریک', 'source': SRC, 'confidence': 'two-sources'},
    ]
    h['links'] = [
     {'url': 'https://ckb.wikipedia.org/wiki/%DA%BE%DB%95%D9%88%D8%B1%DB%8C_(%D8%B4%D8%A7%D8%B9%DB%8C%D8%B1)',
      'claims': 'ژیاننامە، خوێندن، کار، بەرهەمەکان', 'retrieved': '2026-12-16',
      'caveat': 'ویکیپیدیای کوردی — سەرچاوەی ناوخۆیی کەمە'},
     {'url': 'https://zaniary.com/blog/624edd4ba3696',
      'claims': 'ژیاننامە و دەقەکانی', 'retrieved': '2026-12-16',
      'caveat': 'سەرچاوەی سەرەکی دیاری نەکراوە'},
    ]
    h['in_journal'] = h.get('in_journal', []) + [
     {'fact': 'شیعری «یادی وەتەن» لە ساڵ ٥ ژمارە ١دا بڵاو کراوەتەوە و بووەتە دەستپێکی چوار قۆناغی مشتومڕ', 'ref': 'ساڵ ٥ ژمارە ١'},
     {'fact': 'وەڵامی ڕەخنەی ف. بێکەسی داوەتەوە؛ بەرگری لە زمانی خۆماڵی وەک کەرەستەی ئەدەبی ئەکا', 'ref': 'ساڵ ٥ ژمارە ٤، ل٦٢'},
     {'fact': 'بەرگی ١١ تەنیا «ئ. ب. هەوری، هەوری» تۆمار ئەکا؛ هیچ ناوی ڕاستەقینە نادا', 'ref': 'پێڕستی بەرگی ١١'},
    ]
    h['cross_refs'] = [
     {'ref': 'ساڵ ٥ ژمارە ٥، ل٥١–٥٤',
      'what': 'ڕەخنەی بێکەس لەسەر «ئەرض سێ بەشە: ئاو، گڵ، کا» و وتەی «ئێمە کە منداڵ '
              'بووین لە مەکتەبا خوێندوومانە ئەرض دوو بەشە» — ئەم ڕەخنەیە هێزێکی '
              'پیشەیی وەرئەگرێ کاتێ ئەزانین هەوری خۆی بەڕێوەبەری قوتابخانەی '
              'سەرەتایی بووە.'},
     {'ref': 'ساڵ ٥ ژمارەکانی ١، ٢، ٤، ٥',
      'what': 'چوار قۆناغی مشتومڕی بێکەس–هەوری، درێژترین زنجیرەی ڕەخنەیی لەم کۆرپەسەدا.'},
    ]
    # the 1939 lyric in his works list overlaps the journal's own run
    h['open'] = h.get('open', []) + [
     'سەرچاوە دەرەکییەکان «هۆنراوەی ١٩٣٩» ناو ئەبەن — ئایا لە گەلاوێژی ساڵی ١دا '
     'بڵاو کراوەتەوە؟ بە تەواوبوونی ساڵەکانی ١–٣ ئەکرێ پشتڕاست بکرێتەوە.']

for r in D['authors']:
    r.setdefault('cross_refs', [])

json.dump(D, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import collections
st = collections.Counter(r['status'] for r in D['authors'])
print('records:', len(D['authors']), dict(st))
print('facts:', sum(len(r['facts']) for r in D['authors']),
      '| in_journal:', sum(len(r['in_journal']) for r in D['authors']),
      '| links:', sum(len(r['links']) for r in D['authors']),
      '| open:', sum(len(r['open']) for r in D['authors']),
      '| cross_refs:', sum(len(r['cross_refs']) for r in D['authors']))
