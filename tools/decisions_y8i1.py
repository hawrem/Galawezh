# -*- coding: utf-8 -*-
"""Per-instance decisions for context-ambiguous tokens, year 8 issue 1.

Each list is consumed left-to-right over the issue, records ordered by `num`.
Decided by reading the surrounding clause and asking what it must mean in
translation -- the translatability test -- not by rule.
"""

# بو : 241 occurrences. Default بۆ; these indices (1-based) are بوو.
BOO = {2, 18, 19, 21, 23, 24, 30, 31, 32, 33, 38, 40, 41, 42, 43, 44, 45,
       47, 48, 49, 50, 51, 53, 54, 55, 56, 58, 61, 62, 63, 64, 81, 83, 86,
       124, 133, 142, 159, 160, 170, 172, 173, 174, 175, 176, 177, 178,
       179, 184, 185, 193, 195, 197, 199, 200, 201, 202, 206, 207, 212,
       213, 221, 239}
SPECIAL = {117: 'بۆن'}        # «ڕەنگ و بۆن» - smell, not the preposition
BO = [SPECIAL.get(i, 'بوو' if i in BOO else 'بۆ') for i in range(1, 242)]

# inflected forms: 54 occurrences, in corpus order
INFLECTED = [
    'بۆمان', 'بۆیە', 'بوویت', 'بووە', 'بۆی', 'بووم', 'بۆتان', 'بوون',
    'بوونەوە', 'بووەوە', 'بووە', 'بووەوە', 'بۆیە', 'بوونەوە', 'ببووەوە',
    'بوونەوە', 'بوونەوە', 'ببوو', 'بووەوە', 'بۆیان', 'بۆی', 'بۆمان',
    'بوون', 'بوون', 'بۆنی', 'بووە', 'بوومە', 'بۆنەیەوە', 'بوون',
    'بووەکان', 'بۆی', 'بوێن', 'بوونەوە', 'بۆی', 'بۆیان', 'بووە', 'بۆیان',
    'بۆنەیەوە', 'بۆمان', 'بۆی', 'بۆم', 'بۆی', 'ببوو', 'بۆیە', 'بووەوە',
    'بۆیە', 'بووم', 'بووم', 'بووم', 'بووەوە', 'بوون', 'بۆیە', 'بۆیان',
    'بۆی',
]

INFLECTED_TYPES = {'بوی', 'بویە', 'بوم', 'بون', 'بوە', 'بویان', 'بومان',
                   'بوتان', 'بویت', 'بومە', 'بونەوە', 'بوەوە', 'بونەیەوە',
                   'بوبو', 'بوبوەوە', 'بوێن', 'بوەکان'}

# decided once, same everywhere in this issue
FIXED = {'بوچی': 'بۆچی', 'بوچ': 'بۆچ', 'بورییەی': 'بوورییەی'}

# flagged for the user: read plausibly but not beyond doubt
UNCERTAIN = {
    16: 'لە بو درێکی چەپەکدا — read as بۆ; the phrase itself is unclear '
        'in the print and may be a transcription slip',
    21: 'بوی هەلێن — read as بۆی; could be a verb form',
}
