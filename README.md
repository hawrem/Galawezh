# Gelawêj Corpus — کۆرپوسی گۆڤاری گەلاوێژ

A working corpus of the Kurdish journal *Gelawêj* (Baghdad, 1939–1949), built
issue by issue from transcriptions, with every article read in full and tagged
by hand. Compiled by Harem Abdalla Majeed.

**Currently in the corpus:** Year 5, no. 6 (June 1944) — 26 items, 68,000
characters, 7 contributor biographies.

## Deploy

Put `index.html` and `corpus.json` in the repo root. That is the whole site.

The earlier files — `data.json`, `bios.json`, `articles.json` — are no longer
used and can be deleted. This is a different site: it indexes **your own
corpus**, not the Zheen Centre's index of the whole run.

## The four tabs

- **بەرگ و ژمارە · Browse** (home) — volume → issue → articles, collapsible.
  Only volumes show at first; open one for its issues, open an issue for its
  contents. Sub-items (the poems inside دیوانی گەلاوێژ) nest under their group.
- **پێڕست · Index** — every article as a record with its tags.
- **دەقی وتار · Article text** — full-text search with passages shown in context.
- **ژیاننامە · Biographies** — the life of each contributor, pulled from vol. 11,
  plus an explicit list of contributors who have no biography there.

Searching anything filters all four tabs at once and reports how many articles
and biographies match, and how many times the word occurs in the article text.

## The tag scheme

Assigned by reading each article, not taken from the 1944 or 2016 editors.

- **form** (genre): وتار، لێکۆڵینەوە، چیرۆک، پەخشان، شیعر، غەزەل، گۆرانی،
  ڕەخنە، ژیاننامە، فۆلکلۆر، پەند، ئاگاداری، هەمەڕەنگ
- **subj** (subject): ئەدەبی کوردی، ئەدەبی بێگانە، نیشتمانپەروەری، مێژوو،
  کۆمەڵناسی، عەشیرەت و ئەتنۆگرافیا، ژنان، ئایین و فەلسەفە، زمان، زانست،
  جوگرافیا، فۆلکلۆر، بازرگانی، لاوان، گەلاوێژ خۆی
- **dial** (language variety): سۆرانی، کەڵهوڕی، هەورامی، کورمانجی
- **tr** (translation): نا / ڕەنگە / دڵنیا نیم / بەڵێ / بەڵێ — بێ ناوهێنان

`note` carries anything that needed saying about an individual article.

## Adding the next issue

1. Transcribe the issue as a `.docx` in the same shape: Heading 1 per numbered
   article, Heading 2 for sub-items, contents table with `TITLE — AUTHOR`.
2. `parse_issue.py` turns it into article records.
3. Read each article and extend `tags_y5i6.py` with its tags.
4. `extract_bios.py` finds the new authors' biographies in vol. 11 and attaches
   them. It only accepts a match anchored on the person's own heading line in
   the biography section — a wrong biography is worse than none.
5. Rebuild `corpus.json`.

## What to be careful about

- **Article text is a normalised reading edition.** Modern Kurdish orthography
  (ڵ ڕ ێ ۆ) throughout; the 1944 printing used none of it. Fine for reading and
  searching, not for quotation. Quote from the scan.
- **Biographies are the Zheen Centre's work**, quoted from vol. 11 with the page
  number given each time. They are not part of what is original here.
- **7 of 20 contributors have a biography.** Several genuinely have none in
  vol. 11; the Biographies tab lists who is missing rather than hiding it.
- Printed page ranges come from vol. 11's index and are present for 15 of the
  26 items. Comparing an article's length against its page range is a cheap
  check for dropped text when importing a new issue.
