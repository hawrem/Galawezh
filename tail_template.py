# Tail template. Set these five, never sed the comparisons:
VOL='8'; ISSUE='12'; YEAR='1947'; MONTH='کانوونی یەکەمی'; PAGES=72
# NOTE: a bare sed on "== '11'" once rewrote the vol test and appended
# duplicate issue rows for y8 9-10, 11, 12. Edit the constants instead.

ANON = ('گەلاوێژ', '(بێ واژوو)', '(ناوی وەرگێڕ نادیار)',
        '(ناوی نووسەر نادیار)')


def main():
    added = 0
    nid = max(x.get('id', 0) for x in C['articles']
              if isinstance(x.get('id'), int)) + 1
    for i, a in enumerate(A):
        au = a['author']
        anon = au in ANON
        r = dict(id=nid, vol=VOL, issue=ISSUE, year=YEAR, month=MONTH,
                 num=str(i + 1), pages=a['pages'], title=a['title'],
                 author='' if anon else au,
                 author_key='گەلاوێژ' if anon else au,
                 pen=a.get('pen', ''), tr=a.get('tr', 'نا'),
                 form=a.get('form', []), subj=a.get('subj', []),
                 attributed=a.get('attributed', ''), note=a.get('note', ''),
                 text=norm(a['raw']), text_orig=a['raw'])
        if a.get('t11'):
            r['t11'] = a['t11']
        C['articles'].append(r)
        nid += 1
        added += 1
    S = C.setdefault('issues', [])
    row = next((s for s in S if str(s.get('vol')) == VOL
                and str(s.get('issue')) == ISSUE), None)
    if row is None:
        row = dict(vol=VOL, issue=ISSUE, year=YEAR, month=MONTH)
        S.append(row)
    row.update(status='done', pages_total=PAGES, articles=added, note=NOTE)

    def st(t):
        return re.sub(r'\s+', '', t)
    pgc = sum(len(st(t)) for t in P.values()) + sum(len(st(t)) for t in F)
    rcc = sum(len(st(a['raw'])) for a in A)
    print('page chars %d | record chars %d | diff %d' % (pgc, rcc, pgc - rcc))
    if pgc != rcc:
        raise SystemExit('COVERAGE MISMATCH — not written')
    import facets
    for _r in C['articles'][-added:]: facets.fold_record(_r)
    prev = [x for x in C['articles'][:-added]]
    need = set.intersection(*[set(x) for x in prev]) - {"text_modern"}
    for r in C['articles'][-added:]:
        miss = need - set(r)
        if miss:
            raise SystemExit('schema gap: %s' % miss)
    json.dump(C, open('site2/corpus.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('added %d | translations %d | total %d'
          % (added, sum(1 for a in A if a.get('tr') == 'بەڵێ'),
             len(C['articles'])))


NOTE = (
 '٧٢ لاپەڕە. **ژمارەی کۆتاییی ساڵی ٨.** '
 '**(١) ل١٤–١٩: «نووسینی کوردی»ی ڕەشید نەجیب** — وتارێکی بنەڕەتیی '
 'ڕەخنەی ئەدەبی: مێژووی نەسری کوردی لە ١٩٢٠ و (پێشکەوتن)ـەوە بە '
 'یارمەتیی مێجەر سۆن، یەکەم خەڵات بۆ شێخ نووری و جەمیل سائیب، و '
 'گلەیی لەوەی تەنیا دوو چیرۆکنووس هەن: ئیبراهیم ئەحمەد و شاکر '
 'فەتاح. بەرگری لە چیرۆک دژی زاڵبوونی شیعر. '
 '**(٢) ل١–٢: تۆلستۆی لە «فەن چییە؟»** — فەن دەبێت کۆسپەکانی «چینە '
 'ساماندارەکان» بڕووخێنێت و ببێت بە هی هەمووان. لە تەنیشتیدا '
 'پوشکین، و **سیسیل دەی لویسی شاعیری ئینگلیز** لە سەر ئازادی. '
 '**(٣) ل٢٢–٢٤: بۆچی هەڵمەتی نەخوێندەواری شکستی هێنا** — تەنیا ٦٪ '
 'خوێندەوارن؛ دەرەبەگایەتی بە ڕاشکاوی تاوانبار دەکرێت، لەگەڵ '
 'بەراوردی بوودجەی مەعاریف (٢م) و جەنگ (٤م+). '
 '**(٤) ل٢٩–٣٢: «چۆن لە سینەمادا دادەنیشیت؟»** — ڕێنماییی ڕەوشتی '
 'سینەما، بەڵگەیەکی کۆمەڵناسیی نایاب بۆ هاتنی سینەما. '
 '**(٥) ل٧٢: حسابی کۆتایی ساڵ** — کەم و کوڕیی ٤٠٫٩٧٥ـی ئەم مانگە، '
 'بەڵام زیادەی ساڵ ٣٤١٫٥٦٩ دینار. '
 '**(٦) ل٦٠–٧١: «شەیتان»ی مۆپاسان** (Le Diable) بە دەستکاری، لە '
 'لایەن ئەحمەد شاڵییەوە — وەرگێڕان بە ئاشکرا بە ئادابتاسیۆن '
 'ناودەبرێت. '
 '**(٧) ل٣٨–٤٠: «دەردەدڵێک»ی ئەحمەد شاکەل** — شیعرێکی ڕیوایەتی لە '
 'سەر دزینی خەرمانی جووتیارێک لە گەرمیانی ١٩٤٧، بە داواکارییەکەوە: '
 '«شکاتی ئێمەش لای گەلاوێژە». '
 '**(٨) ل٥٢–٥٤: ستوونی نامەکان** پرسی ناوە شاراوەکان ڕوون دەکاتەوە '
 '(«هەوری» = «ئەخۆل») و ناڕەزایییەکی هەڵەبجە لە ڕاپۆرتی سەجادی '
 'بڵاو دەکاتەوە. '
 '**(٩) ل٣٤–٣٥: مەولەوی بە هەورامی** — نموونەیەکی دەگمەنی زاری '
 'گۆرانی لە گەلاوێژدا. '
 '**(١٠) ل٤١–٤٧: دوازدە بڕگەی زانستی** لە Science Digest و Your '
 'Life، لە وانە تاقیکردنەوەی گواستنەوەی وردەهێلکەی مین چۆ چانگ لە '
 'Nature.'
)

main()
