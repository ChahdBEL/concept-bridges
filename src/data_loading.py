"""Load the Mendeley curriculum dataset and build the clean one-row-per-course table (A owns this file)."""
import pandas as pd
from pathlib import Path
from src import config as C

COURSE_COLS = ["institution", "dataset", "edition", "unit", "code", "canonical_code", "subject",
               "disclosure_cohort", "title", "description", "prerequisites_raw"]
EDGE_COLS = ["institution", "edition", "source_prereq", "target_course"]


def find_file(name, raw_dir=C.RAW):
    hits = sorted(Path(raw_dir).rglob(name))
    if not hits:
        raise FileNotFoundError(f"{name} not found under {raw_dir}. See scripts/00_download_instructions.md")
    return hits[0]


def load_raw(raw_dir=C.RAW):
    courses = pd.read_csv(find_file("courses.csv", raw_dir), usecols=COURSE_COLS, low_memory=False)
    edges = pd.read_csv(find_file("prereq_edges.csv", raw_dir), usecols=EDGE_COLS, low_memory=False)
    return courses, edges


def prepare_courses(courses: pd.DataFrame):
    """Returns (clean_df, audit). Steps are logged so the report can show before/after numbers."""
    audit = {"raw_rows": len(courses), "raw_institutions": courses.institution.nunique()}
    df = courses[~courses.institution.isin(C.EXCLUDE_INSTITUTIONS)].copy()
    audit["after_excluding_no_description_institutions"] = len(df)
    df["description"] = df["description"].fillna("").astype(str)
    df["n_words_raw"] = df.description.str.split().str.len()
    df = df[df.n_words_raw >= C.MIN_DESC_WORDS].copy()
    audit["after_min_words"] = len(df)
    # keep the latest edition of each course (canonical_code follows a course across renumbering)
    df = df.sort_values(["institution", "edition"]).drop_duplicates(["institution", "canonical_code"], keep="last")
    audit["after_dedup_canonical_code"] = len(df)
    # cross-listed twins: same university, same first 200 characters of the description
    key = df.institution + "||" + df.description.str.lower().str.replace(r"\W+", " ", regex=True).str[:200]
    df = df[~key.duplicated(keep="first")].copy()
    audit["after_dedup_same_description"] = len(df)
    df["description"] = df.description.str.split().str[:C.MAX_DESC_WORDS].str.join(" ")
    df["title"] = df.title.fillna("").astype(str)
    df["subject"] = df.subject.fillna("").astype(str)
    df = df.reset_index(drop=True)
    df["course_id"] = df.index
    audit["final_courses"] = len(df)
    audit["final_institutions"] = df.institution.nunique()
    return df, audit


def attach_prereq_edges(df: pd.DataFrame, edges: pd.DataFrame):
    """Edges between two courses that are both in df (same university). Returns DataFrame(src_id, tgt_id, institution)."""
    idx = {(r.institution, r.code): r.course_id for r in df.itertuples()}
    idx.update({(r.institution, r.canonical_code): r.course_id for r in df.itertuples()})
    s = [idx.get((i, c)) for i, c in zip(edges.institution, edges.source_prereq)]
    t = [idx.get((i, c)) for i, c in zip(edges.institution, edges.target_course)]
    out = pd.DataFrame({"institution": edges.institution.values, "src_id": s, "tgt_id": t}).dropna()
    out = out.astype({"src_id": int, "tgt_id": int})
    out = out[out.src_id != out.tgt_id].drop_duplicates()
    return out.reset_index(drop=True)
