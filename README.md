# Gelawêj Index (پێڕستی گۆڤاری گەلاوێژ)

A static, searchable index to the Kurdish journal *Gelawêj* (Baghdad, 1939–1949).
1,703 entries, 395 contributors. No build step, no server, no dependencies.

## Deploy to GitHub Pages

1. Create a repo, e.g. `gelawej-index`.
2. Put `index.html`, `data.json`, `bios.json` and `articles.json` in the repo root.
   Commit and push.
3. Repo → **Settings** → **Pages** → Source: *Deploy from a branch*,
   Branch: `main`, folder: `/ (root)`. Save.
4. It appears at `https://<your-username>.github.io/gelawej-index/` within a minute or two.

To host it at `hawrem.github.io` instead, push the two files to the root of the
`hawrem.github.io` repo.

All four files must sit in the same folder — the page fetches `data.json` at runtime,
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

## Two search modes

**پێڕست · Index** searches the 1,703 index entries — title, contributor, other
names, month, year and tags at once, with topic/year/volume/issue filters.

**دەقی وتار · Article text** searches the full text of every imported article.
Results open in a reader. This is the only true article-level full text in the
site, and it currently covers one issue.

**ژیاننامە · Biographies** searches the full prose of the 339 biography pages in
vol. 11. This is real content search over real text, not OCR.

Typing a word reports how many index entries and how many biography pages
contain it, how many times in total, the breakdown by year, and the
contributors who use it most.

## Adding more issues

`articles.json` currently holds one issue: **Year 5, no. 6 (June 1944)** — 26
items, 68,000 characters, parsed from a `.docx` transcription.

To add another issue, the `.docx` needs the same shape as that one:

- a heading styled **Heading 1** for each numbered article, as `٢. TITLE`
- sub-items (poems inside دیوانی گەلاوێژ) styled **Heading 2**
- a table of contents at the top with `TITLE — AUTHOR` on each line

`parse_issue.py` reads that and emits article records. Index entries are then
linked to articles by fuzzy title match, because the index titles and the
article titles are not spelled identically.

For Year 5 no. 6, **17 of the 21 index entries linked**. The unlinked four are
reachable through the *Article text* tab. One link (سەی یاقوو مایەدەشتی) is
probably matched to the wrong article — the reader always shows the article's
own title and author, so a bad match is visible immediately. Spot-check new
issues after importing them.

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
- **Article full text exists only for issues you transcribe and import.**
  Volumes 1–10 are page scans with no text layer, so the articles cannot be
  extracted automatically. One issue is in; the rest of the site is index
  metadata plus the vol. 11 biographies.
