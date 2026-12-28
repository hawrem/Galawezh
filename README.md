# Gelawêj Corpus — کۆرپوسی گۆڤاری گەلاوێژ

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25643282.svg)](https://doi.org/10.5281/zenodo.25643282)

A corpus of the Kurdish journal *Gelawêj* (Baghdad, 1939–1949), built issue by
issue from transcriptions, with every article read in full and tagged by hand.
Compiled by Harem Abdalla Majeed.

**Coverage: the complete run.** All 10 volumes, all 99 issues, 1939 to 1949.

| | |
|---|---|
| Volumes | 10 |
| Issues | 99 — every one represented |
| Articles | 2,766 — every one with its full text |
| Characters of article text | 7,332,965 |
| Carrying a printed page range | 2,755 (99%) |
| Carrying a named author | 1,571, across 415 contributors |
| Marked as translations | 860 (plus 17 marked uncertain) |
| Contributor biographies | 729 written; 32 contributors still without one |
| Concordance rows | 1,116 |

### Processing stage

`issues[].status` records how far each issue has come through this project's own
workflow. All 99 carry full article text and tags.

- **done** — 85 issues
- **complete** — 14 issues: vol. 1 entire, 3 of vol. 2, 1 of vol. 5

`volumes[].issues_done` counts issues at **done** or **complete**, so every
volume now reads as finished.

## Deploy

Put `index.html` and `corpus.json` in the repo root. That is the whole site.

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
- **dial** (language variety): سۆرانی، کەڵهوڕی، هەورامی، کورمانجی and finer
  labels. Filled in for 795 articles; left empty where the variety is plain
  Sorani prose or was not judged.
- **tr** (translation): نا / ڕەنگە / دڵنیا نیم / بەڵێ / بەڵێ — بێ ناوهێنان

`note` carries anything that needed saying about an individual article.

## Adding an issue

The scripts live in `tools/`.

1. Transcribe the issue as a `.docx` in the same shape: Heading 1 per numbered
   article, Heading 2 for sub-items, contents table with `TITLE — AUTHOR`.
2. `tools/parse_issue.py` turns it into article records.
3. Read each article and tag it.
4. `tools/extract_bios.py` finds the new authors' biographies in vol. 11 and
   attaches them. It only accepts a match anchored on the person's own heading
   line in the biography section — a wrong biography is worse than none.
5. Rebuild `corpus.json`.

## What to be careful about

- **Article text is a normalised reading edition.** Modern Kurdish orthography
  (ڵ ڕ ێ ۆ) throughout; the original printing used none of it. Fine for reading
  and searching, not for quotation. Quote from the scan.
- **Biographies are the Zheen Centre's work**, quoted from vol. 11 with the page
  number given each time. They are not part of what is original here.
- **32 contributors have no biography.** Several genuinely have none in vol. 11;
  the Biographies tab lists who is missing rather than hiding it.
- **The dialect tag is partial** — 795 of 2,766 articles. Absence of a tag does
  not mean the article is Sorani.
- Printed page ranges come from vol. 11's index. Comparing an article's length
  against its page range is a cheap check for dropped text when importing.
- Vol. 11's own preface claims the run was 118 numbers in 105 booklets, while
  its index yields 99 booklets and 116 numbers. The preface figures are Faiq
  Hoshyar's recollection and are treated here as an estimate. This corpus
  follows the index: 99.

## How to cite

Majeed, H. A. (2026). *Gelawêj Corpus (1939–1949): a hand-tagged corpus of the
Kurdish journal Gelawêj* (Version 1.0.0) [Data set]. Zenodo.
https://doi.org/10.5281/zenodo.25643282

- **10.5281/zenodo.25643282** — all versions. Use this one. It always resolves
  to the newest release and gathers citations across every version.
- **10.5281/zenodo.25643283** — version 1.0.0 only. Use it when you need the
  exact state of the data you worked from.

`CITATION.cff` carries the same, so GitHub's "Cite this repository" button and
most reference managers can read it directly.

## Licence

CC BY 4.0. See `LICENSE`.

## Corpus tools

The Corpus Tools tab (`concordance.js`) runs entirely in the reader's browser on `corpus.json`: a concordance
for any word or phrase, distribution, collocates, comparison over time, word list, n-grams and keywords, each
limited to any part of the corpus and downloadable as CSV. Search follows `orthography_map.json`: letter-encoding
variants are equal, spelling variants are not, unless the reader asks. There is no lemma or part-of-speech
search, because the corpus has no such annotation. The hand-checked concordance of translation terms remains
in `concordance.csv`.
