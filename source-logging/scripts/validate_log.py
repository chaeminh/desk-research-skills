#!/usr/bin/env python3
"""Validate a research_log.json against the source-logging rules.

Usage: python3 validate_log.py research_log.json [--stage collect|final]

A question holds either 'answers' (old one-shot format) or 'facts' (fact bank:
collect broadly, user keeps/drops and digs in, user writes 'so_what').
Each question may carry 'section' (its draft section title). Sources may carry
'verification' (original | cited | excerpt), which caps the grade (cited <= B,
excerpt <= C). A fact with verification 'general' may have no sources and no figures.
--stage final additionally requires a top-level 'summary' and, for every
fact-bank question, a user 'so_what' and at least one 'keep' fact.
Exit code 0 = no errors (warnings allowed), 1 = errors found, 2 = unreadable file.
"""
import datetime
import json
import re
import sys

GRADES = {"A", "B", "C", "D"}
METHODS = {"as_reported", "calculated", "estimated"}
STATUSES = {"new", "keep", "drop"}
SOURCE_VERIFICATION = {"original", "cited", "excerpt"}
MAX_FACTS_PER_SECONDARY = 3  # grade A (filings, company IR, official stats) is exempt
GRADE_CAP = {"cited": "B", "excerpt": "C"}  # best grade allowed for that verification level
FACT_ID_RE = re.compile(r"^F\d+$")
PUBLISHED_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
URL_RE = re.compile(r"^https?://\S+$")
YEAR_RE = re.compile(r"(?:FY|CY|H[12]|Q[1-4])?\s?(?<![\d,.])(?:19|20)\d{2}(?![\d,.])")


def _blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def _valid_date(s, fmt):
    try:
        return datetime.datetime.strptime(s, fmt).date()
    except (TypeError, ValueError):
        return None


def _digits(v):
    return re.sub(r"[^\d]", "", str(v))


def _check_figures(figures, text, sids, src_by_id, used_sources, where, errors, warnings):
    """Shared figure rules for an answer or a fact."""
    if not isinstance(figures, list):
        errors.append("%s: 'figures' must be a list." % where)
        return []
    text_digits = _digits(text)
    for fi, f in enumerate(figures):
        fwhere = "%s figure %d" % (where, fi + 1)
        if not isinstance(f, dict):
            errors.append("%s is not an object." % fwhere)
            continue
        if not _blank(f.get("label")):
            fwhere = "%s (%s)" % (fwhere, f["label"])
        for key in ("label", "value", "unit", "year", "method", "source_id"):
            if _blank(f.get(key)):
                errors.append("%s: '%s' missing or empty." % (fwhere, key))
        m = f.get("method")
        if not _blank(m) and m not in METHODS:
            errors.append("%s: method must be as_reported, calculated or estimated (got %r)." % (fwhere, m))
        if m == "calculated" and _blank(f.get("calculation")):
            errors.append("%s: method is 'calculated' but 'calculation' is empty." % fwhere)
        fsid = f.get("source_id")
        if not _blank(fsid):
            if fsid not in src_by_id:
                errors.append("%s: source_id %r not found in 'sources'." % (fwhere, fsid))
            elif fsid not in sids:
                warnings.append("%s: source_id %r is not in the source_ids of its answer/fact." % (fwhere, fsid))
            used_sources.add(fsid)
        val = f.get("value")
        if not _blank(val):
            d = _digits(val)
            # leading digits only, so 33000 matches "33,000" and 1.5 matches "1.5"
            if d and d.lstrip("0")[:3] not in text_digits:
                warnings.append("%s: value %r does not appear in the text." % (fwhere, val))
    return figures


def _check_sources(sids, src_by_id, used_sources, where, errors, warnings):
    if not isinstance(sids, list) or not sids:
        errors.append("%s: 'source_ids' must list at least one source." % where)
        return []
    for sid in sids:
        if sid not in src_by_id:
            errors.append("%s: source_id %r not found in 'sources'." % (where, sid))
        used_sources.add(sid)
    grades = [src_by_id[x].get("grade") for x in sids if x in src_by_id]
    if grades and all(g == "D" for g in grades):
        warnings.append("%s: only grade-D sources; must not be used alone as evidence." % where)
    elif grades and all(g in ("C", "D") for g in grades):
        warnings.append("%s: only grade C/D sources; flag as low reliability." % where)
    return sids


def validate(log, stage="any"):
    """Return (errors, warnings) as lists of strings. stage: any | collect | final."""
    errors, warnings = [], []
    today = datetime.date.today()

    if not isinstance(log, dict):
        return ["Top level must be a JSON object."], []

    if _blank(log.get("topic")):
        errors.append("Top-level 'topic' is missing or empty.")
    qs = log.get("questions") if isinstance(log.get("questions"), list) else []
    old_format = any(isinstance(q, dict) and q.get("answers") for q in qs)
    if _blank(log.get("summary")) and (stage == "final" or old_format):
        errors.append("Top-level 'summary' is missing or empty (the user's overall so what).")
    if log.get("language") not in ("ko", "en"):
        errors.append("'language' must be \"ko\" or \"en\".")

    # ---- sources
    sources = log.get("sources")
    src_by_id = {}
    if not isinstance(sources, list) or not sources:
        errors.append("'sources' must be a non-empty list.")
        sources = []
    for i, s in enumerate(sources):
        where = "sources[%d]" % i
        if not isinstance(s, dict):
            errors.append("%s is not an object." % where)
            continue
        sid = s.get("id")
        if _blank(sid):
            errors.append("%s: 'id' missing." % where)
        else:
            where = "source %s" % sid
            if sid in src_by_id:
                errors.append("%s: duplicate id." % where)
            src_by_id[sid] = s
        for key in ("name", "title", "url", "published", "accessed", "location", "grade"):
            if _blank(s.get(key)):
                errors.append("%s: '%s' missing or empty." % (where, key))
        url = s.get("url")
        if not _blank(url) and not URL_RE.match(str(url)):
            errors.append("%s: url must start with http:// or https:// (got %r)." % (where, url))
        pub = s.get("published")
        if not _blank(pub):
            if pub == "unknown":
                if _blank(s.get("note")):
                    errors.append("%s: published is 'unknown' but 'note' does not say why." % where)
            elif not PUBLISHED_RE.match(str(pub)):
                errors.append("%s: published must be YYYY, YYYY-MM, YYYY-MM-DD or 'unknown' (got %r)." % (where, pub))
        acc = s.get("accessed")
        if not _blank(acc):
            d = _valid_date(acc, "%Y-%m-%d")
            if d is None:
                errors.append("%s: accessed must be YYYY-MM-DD (got %r)." % (where, acc))
            elif d > today:
                errors.append("%s: accessed date %s is in the future." % (where, acc))
        loc = str(s.get("location") or "").strip()
        if loc and len(loc) < 4:
            warnings.append("%s: location %r looks too vague; give page / table / figure / section." % (where, loc))
        g = s.get("grade")
        if not _blank(g) and g not in GRADES:
            errors.append("%s: grade must be one of A, B, C, D (got %r)." % (where, g))
        ver = s.get("verification", "original")
        if ver not in SOURCE_VERIFICATION:
            errors.append("%s: verification must be original, cited or excerpt (got %r)." % (where, ver))
        elif ver in GRADE_CAP and g in GRADES and g < GRADE_CAP[ver]:
            errors.append("%s: grade %s is too high for verification '%s' (best allowed: %s)." % (where, g, ver, GRADE_CAP[ver]))

    # ---- questions
    questions = log.get("questions")
    if not isinstance(questions, list) or not questions:
        errors.append("'questions' must be a non-empty list.")
        questions = []
    used_sources = set()
    seen_fact_ids = {}
    for qi, q in enumerate(questions):
        qwhere = "questions[%d]" % qi
        if not isinstance(q, dict):
            errors.append("%s is not an object." % qwhere)
            continue
        if not _blank(q.get("id")):
            qwhere = q["id"]
        if _blank(q.get("question")):
            errors.append("%s: 'question' missing." % qwhere)
        answers = q.get("answers")
        facts = q.get("facts")
        if answers and facts:
            errors.append("%s: use either 'answers' or 'facts', not both." % qwhere)
        if facts:
            _check_facts(q, qwhere, facts, src_by_id, used_sources, seen_fact_ids, stage, errors, warnings)
            continue
        if not isinstance(answers, list) or not answers:
            errors.append("%s: needs a non-empty 'facts' (fact bank) or 'answers' list." % qwhere)
            continue
        for ai, a in enumerate(answers):
            awhere = "%s answer %d" % (qwhere, ai + 1)
            if not isinstance(a, dict):
                errors.append("%s is not an object." % awhere)
                continue
            for key in ("answer", "rationale"):
                if _blank(a.get(key)):
                    errors.append("%s: '%s' missing or empty." % (awhere, key))
            sids = _check_sources(a.get("source_ids"), src_by_id, used_sources, awhere, errors, warnings)
            text = "%s %s" % (a.get("answer", ""), a.get("rationale", ""))
            figures = _check_figures(a.get("figures", []), text, sids, src_by_id, used_sources, awhere, errors, warnings)
            # years (2025, 2025년, FY2025) are context, not figures to log
            answer_no_years = YEAR_RE.sub("", str(a.get("answer", "")))
            if not figures and re.search(r"\d", answer_no_years):
                warnings.append("%s: answer contains numbers but 'figures' is empty; log each number." % awhere)

    for fid, (fwhere, parent) in seen_fact_ids.items():
        if parent and parent not in seen_fact_ids:
            errors.append("%s: parent %r is not a fact id in this log." % (fwhere, parent))

    # ---- source diversity: one news article should not carry many facts
    fact_count = {}
    for q in questions:
        if isinstance(q, dict) and isinstance(q.get("facts"), list):
            for fct in q["facts"]:
                if isinstance(fct, dict) and fct.get("verification") != "general":
                    for sid in set(fct.get("source_ids") or []):
                        fact_count[sid] = fact_count.get(sid, 0) + 1
    for sid, n in sorted(fact_count.items()):
        src = src_by_id.get(sid, {})
        if n > MAX_FACTS_PER_SECONDARY and src.get("grade") != "A":
            warnings.append("source %s (%s) is cited by %d facts; check the draft does not lean on it; add other outlets if they say the same (guide: about %d per non-official source, not a hard limit)."
                            % (sid, src.get("name", "?"), n, MAX_FACTS_PER_SECONDARY))

    for sid in src_by_id:
        if sid not in used_sources:
            warnings.append("source %s is never cited by any answer or figure." % sid)

    return errors, warnings


def _check_facts(q, qwhere, facts, src_by_id, used_sources, seen_fact_ids, stage, errors, warnings):
    if not isinstance(facts, list):
        errors.append("%s: 'facts' must be a list." % qwhere)
        return
    keeps = 0
    for fi, f in enumerate(facts):
        fwhere = "%s facts[%d]" % (qwhere, fi)
        if not isinstance(f, dict):
            errors.append("%s is not an object." % fwhere)
            continue
        fid = f.get("id")
        if _blank(fid) or not FACT_ID_RE.match(str(fid)):
            errors.append("%s: 'id' must look like F01 (got %r)." % (fwhere, fid))
        else:
            fwhere = "%s %s" % (qwhere, fid)
            if fid in seen_fact_ids:
                errors.append("%s: duplicate fact id (ids are unique across all questions)." % fwhere)
            seen_fact_ids[fid] = (fwhere, f.get("parent"))
        if _blank(f.get("text")):
            errors.append("%s: 'text' missing or empty." % fwhere)
        st = f.get("status", "new")
        if st not in STATUSES:
            errors.append("%s: status must be new, keep or drop (got %r)." % (fwhere, st))
        keeps += st == "keep"
        if f.get("parent") and f.get("parent") == fid:
            errors.append("%s: a fact cannot be its own parent." % fwhere)
        fver = f.get("verification")
        if fver not in (None, "general"):
            errors.append("%s: fact verification can only be 'general' (got %r); source verification goes on the source." % (fwhere, fver))
        if fver == "general":
            if f.get("figures"):
                errors.append("%s: general-knowledge fact must not carry figures; find a source for the numbers." % fwhere)
            if f.get("source_ids"):
                sids = _check_sources(f.get("source_ids"), src_by_id, used_sources, fwhere, errors, warnings)
            else:
                warnings.append("%s: general knowledge without a source; label it '(일반 지식, 확인 필요)' in the draft." % fwhere)
                sids = []
            if not f.get("figures") and re.search(r"\d", YEAR_RE.sub("", str(f.get("text", "")))):
                warnings.append("%s: general-knowledge text contains numbers; treat them as unverified ranges." % fwhere)
            continue
        sids = _check_sources(f.get("source_ids"), src_by_id, used_sources, fwhere, errors, warnings)
        text = "%s %s" % (f.get("text", ""), f.get("detail", ""))
        figures = _check_figures(f.get("figures", []), text, sids, src_by_id, used_sources, fwhere, errors, warnings)
        if not figures and re.search(r"\d", YEAR_RE.sub("", str(f.get("text", "")))):
            warnings.append("%s: text contains numbers but 'figures' is empty; log each number." % fwhere)
    if stage == "final":
        if _blank(q.get("so_what")):
            errors.append("%s: 'so_what' (written by the user) is missing; final build needs it." % qwhere)
        if not keeps:
            errors.append("%s: no fact has status 'keep'; final build needs at least one." % qwhere)


def main(argv):
    args = argv[1:]
    stage = "any"
    if "--stage" in args:
        i = args.index("--stage")
        stage = args[i + 1] if i + 1 < len(args) else ""
        del args[i:i + 2]
    if len(args) != 1 or stage not in ("any", "collect", "final"):
        print(__doc__.strip())
        return 2
    path = args[0]
    try:
        with open(path, encoding="utf-8") as fh:
            log = json.load(fh)
    except (OSError, ValueError) as exc:
        print("ERROR: cannot read %s: %s" % (path, exc))
        return 2
    errors, warnings = validate(log, stage)
    for e in errors:
        print("ERROR:", e)
    for w in warnings:
        print("WARNING:", w)
    if errors:
        print("\n%d error(s), %d warning(s). Fix the errors before building the Excel file." % (len(errors), len(warnings)))
        return 1
    print("OK: no errors, %d warning(s)." % len(warnings))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
