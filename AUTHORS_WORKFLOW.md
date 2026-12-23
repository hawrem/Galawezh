# authors.json — the author source dossier

Facts with sources attached. **No prose.** Biographies get composed once, after the
whole run is transcribed, because contributor weight cannot be judged from part of it:
someone silent in years 1–5 may be a major voice in years 6–10.

## Fields

| field | what goes in it |
|---|---|
| `key` | canonical author key, matching `corpus.json` |
| `variants` | every other name form seen, from the merges table and volume 11 |
| `real_name` / `dates` | only when a source supports them |
| `status` | `identified` / `partial` / `t11-derived` / `web-sourced` / `from-journal` / `unidentified` |
| `articles_so_far` | count as of the issues transcribed — **not** final, not a tier |
| `facts` | `{fact, source, confidence}` — one atomic claim each |
| `in_journal` | `{fact, ref}` — biographical facts stated **in Gelawêj itself** |
| `links` | `{url, claims, retrieved, caveat}` |
| `cross_refs` | `{ref, what}` — where an outside fact changes how a passage reads |
| `open` | unresolved questions, in words |
| `t11` | whether volume 11 has a bio, its length and page — the text stays in `corpus.json` |

`confidence`: `two-sources` · `single` · `t11-only` · `inferred`.

## The one step added to the per-issue routine

After reading an issue and before building it, pull any biographical statement out of
the article notes into `in_journal`:

- the journal naming a contributor's real name, village, tribe, trade or dates
- obituaries and death notices
- editorial parentheses introducing a poet
- a contributor stating their own identity inside a poem or article
- who forwarded the manuscript

**This is the only part that cannot be regenerated.** Volume 11 is on disk and web
searches can be rerun; recovering these passages later means re-reading all 101 issues.

## What does not go in

- Volume 11's biographical prose. Its *existence* is recorded in `t11`; the text stays
  where it is, for comparison and for the argument about the index, never for reuse.
- Tiers, target lengths, or anything that presumes the run is complete.
- Composed sentences. If it reads like a biography, it is in the wrong file.

## Author numbers are frozen (from 2026-12-22)

Numbers 1-463 are permanent identifiers, not a ranking, and were
frozen so that a marked-up list stays valid. Earlier numberings
(557, 572, 555, 545) are dead; anything marked against them must be
re-resolved by name.

Rules for any later pass:
- Never renumber. Do not re-sort by article count.
- A new author takes `numbering.next`, which is then incremented.
- On a merge the survivor keeps its number; the absorbed number goes
  into `retired` as {old_number: surviving_key}. Numbers are never reused.
- Source-text authors (`role: source_author`) and the three
  institutional bylines are not numbered.
