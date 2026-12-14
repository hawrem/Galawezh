# Gelawêj Index (پێڕستی گۆڤاری گەلاوێژ)

A static, searchable index to the Kurdish journal *Gelawêj* (Baghdad, 1939–1949).
1,703 entries, 395 contributors. No build step, no server, no dependencies.

## Deploy to GitHub Pages

1. Create a repo, e.g. `gelawej-index`.
2. Put `index.html` and `data.json` in the repo root. Commit and push.
3. Repo → **Settings** → **Pages** → Source: *Deploy from a branch*,
   Branch: `main`, folder: `/ (root)`. Save.
4. It appears at `https://<your-username>.github.io/gelawej-index/` within a minute or two.

To host it at `hawrem.github.io` instead, push the two files to the root of the
`hawrem.github.io` repo.

Both files must sit in the same folder — the page fetches `data.json` at runtime,
so opening `index.html` straight off your hard drive will show an empty list in
some browsers. Test locally with:

    python -m http.server 8000

then open `http://localhost:8000`.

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
