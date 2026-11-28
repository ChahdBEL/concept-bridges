"""Remove catalogue boilerplate BEFORE concept extraction (A owns this file).
Every removed sentence is counted by rule, so the report can show exactly what was removed (cleaning_log.csv)."""
import re
from collections import Counter

SENT_SPLIT = re.compile(r"(?<=[.!?;])\s+")
COURSE_CODE = re.compile(r"\b[A-Z]{2,6}\s?-?\d{3,4}[A-Z]?\b")
HOURS = re.compile(r"\(\s*\d+\s*[-,:]\s*\d+\s*[-,:]\s*\d+\s*\)")

# (rule name, regex applied to the lower-cased sentence). A sentence matching ANY rule is dropped.
SENTENCE_RULES = [
    ("prerequisite_or_corequisite", r"^\W*(co-?|pre-?)requisites?\b|\b(co-?|pre-?)requisites?\s*:"),
    ("cross_listed_equivalent", r"cross[- ]?listed|\bsame as\b|equivalent to|formerly|\bcrosslisted\b"),
    ("credit_restriction", r"(cannot|can not|may not|not be allowed to|will not).{0,40}(credit|receive|take)|(credit|receive).{0,30}(cannot|may not)"),
    ("permission_standing", r"permission of|consent of|instructor approval|department approval|approval of the|sophomore|junior|senior standing|\bstanding\b|admission to"),
    ("fees_grading", r"\b(tech )?fees?\b|pass[/ ]fail|\bgraded\b|grade will|attendance|non-credit|audit|rate applies"),
    ("offering_info", r"offered (in|every|each|during|only)|may be repeated|repeatable|taught in|language of instruction|\bsemester\b.{0,20}\boffered\b"),
    ("contact_hours", r"\d+\s*(lecture|lab|credit|contact)\s*hours?|lecture hours|lab hours"),
    ("lab_only_note", r"^\W*(lab|laboratory) (fee|required|component)"),
]
_RULES = [(n, re.compile(p)) for n, p in SENTENCE_RULES]


def clean_description(text: str, log: Counter = None) -> str:
    """Return the description without boilerplate sentences, course codes and hour patterns."""
    if not isinstance(text, str):
        return ""
    text = HOURS.sub(" ", text)
    kept = []
    for s in SENT_SPLIT.split(text.strip()):
        low = s.lower()
        hit = next((n for n, rx in _RULES if rx.search(low)), None)
        if hit:
            if log is not None:
                log[hit] += 1
            continue
        kept.append(s)
    out = " ".join(kept)
    n_codes = len(COURSE_CODE.findall(out))
    if log is not None and n_codes:
        log["course_code_tokens"] += n_codes
    return COURSE_CODE.sub(" ", out)


def clean_series(series):
    log = Counter()
    cleaned = series.map(lambda t: clean_description(t, log))
    return cleaned, log
