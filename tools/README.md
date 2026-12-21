# Orthography tools

Rewrites the Gelawêj print orthography of the 1940s into modern Sorani.

- `modernize.py` — the pipeline. Script fixes, a stem+suffix lexicon,
  word-initial ر→ڕ, punctuation spacing. `modernise_safe()` refuses text
  that is already modern; running it on such text does damage
  (دایک → داێک, مەلیک → مەلێک).
- `decisions_y8i1.py` — 295 context-ambiguous tokens of year 8 issue 1,
  resolved by reading each clause. 177 بۆ, 63 بوو, 1 بۆن.
- `apply_modern.py` — applies the hand decisions to that issue.
- `run_year.py` — runs a whole year; بو is decided by a classifier trained
  on the file above (~88% accurate, 5-fold CV).
- `pending_y7.json` — every machine decision in year 7 with its confidence.
  2,081 of 3,757 are flagged for human review.

`text_orig` in corpus.json is the transcription as printed and is never
modified. `text` carries the modern reading edition.

The external check used during development is the Sorani lexicon from
KLPT (https://github.com/sinaahmadi/klpt), not redistributed here.
