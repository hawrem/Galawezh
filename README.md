# Gelawêj Index (پێڕستی گۆڤاری گەلاوێژ)

## Where the data comes from

The contents index of *Gelawêj* vol. 11 (Zheen Centre reprint, 2016), decoded
from that volume's own digital text layer rather than by OCR. Topic labels are
the 2016 editors' own subject categories, not invented. Every entry records the
index page it was taken from, so any row can be checked against the PDF.

## Fields in `data.json`

| key | meaning |
|-----|---------|
| `t`  | title (ناونیشان) |
| `a`  | contributor, from the editors' author index |
| `o`  | other names in the entry — source author, translator |
| `y`  | year(s) |
| `v`  | volume / ساڵ |
| `n`  | issue / ژمارە |
| `m`  | month as printed |
| `p`  | page range |
| `tr` | 1 if the entry is marked وەرگێڕان (translation) |
| `tg` | topic tags |
| `r`  | every issue reference in the entry |
| `sp` | page of vol. 11 the entry came from |

## Known gaps — read before citing

- **About half the entries carry a topic label.** The editors' subject index does
  not cover every item, and some titles are spelled differently between the two
  indexes, so the match fails. Untagged does not mean untopical.
- **Poetry is badly under-labelled** for that reason: only 3 entries carry شیعر,
  though the journal published far more verse. Use the search box for verse, not
  the شیعر filter.
- **No politics or jokes category exists** — those were not among the editors'
  categories. Political writing is spread across وتار، سەروتار، مێژوو; humour
  appears under هەمەڕەنگ.
- This indexes *what was published*. It is not the text of the articles.
