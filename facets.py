# -*- coding: utf-8 -*-
"""Fold a record's fine-grained form/subj tags into the controlled vocabulary,
keeping the originals in form_raw/subj_raw. Used by every issue builder so new
issues match the reclassified corpus."""
import sys, importlib.util
sys.path.insert(0, '/home/claude')
import taxonomy as T
_spec = importlib.util.spec_from_file_location('taxonomy2', '/home/claude/taxonomy2.py')
T2 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(T2)

SX = dict(T.SUBJ_X)
for _th, _terms in T2.EXTRA_PAIRS:
    SX.setdefault(_th, _th)
    for _t in _terms: SX.setdefault(_t, _th)
FX = dict(T.FORM_X)
for _t, _th in [('وێنە','وێنە'),('نیشتمانی','نیشتمانی'),('شێوازی نوێ','ڕەخنە'),
                ('سیاسەتی وەرگێڕان','وەرگێڕان'),('نەستەق','شیعر')]:
    FX[_t] = _th

def fold_record(rec):
    """In place: move form/subj to *_raw and replace with folded themes.
    Raises if a tag has no mapping, so new vocabulary is never silently dropped."""
    missing = []
    for field, X, PAT in (('form', FX, T.FORM_PAT), ('subj', SX, T.SUBJ_PAT)):
        orig = rec.get(field) or []
        if not orig: continue
        rec[field + '_raw'] = list(orig)
        out = []
        for v in orig:
            t = T.fold(v, X, PAT)
            if t is None: missing.append((field, v)); continue
            if t not in out: out.append(t)
        rec[field] = out
    if missing:
        raise SystemExit('unmapped facet tags (add them to taxonomy2.py): %r' % missing)
    return rec
