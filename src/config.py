"""Single source of truth for every threshold and path. Change a value here ONLY after all 3 members agree,
and write the change in docs/DECISIONS.md. Every notebook and the app import from this file."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
ART = ROOT / "artifacts"          # files read by the app (committed)
RES = ROOT / "results"            # metric tables (committed)
FIG = ROOT / "figures"            # every plot used in report and slides
DICT_PATH = ROOT / "data" / "concept_dictionary.csv"

SEED = 42

# ---------- data filtering ----------
EXCLUDE_INSTITUTIONS = [            # no course descriptions at all
    "University of Bahrain",
    "California Institute of Technology",
]
PARTIAL_PREREQ_INSTITUTIONS = [     # prerequisite graph truncated by construction (dataset README)
    "King Saud University",
    "Kuwait University",
]
MIN_DESC_WORDS = 15
MAX_DESC_WORDS = 300                # a few descriptions are thousands of words (syllabus dumps)

# ---------- transactions ----------
MIN_CONCEPTS_PER_COURSE = 2         # a course with <2 concepts cannot contribute to any association
MIN_CONCEPT_COUNT = 8               # drop concepts present in fewer courses
MAX_CONCEPT_FRACTION = 0.25         # drop concepts present in more than 25% of courses (too generic)

# ---------- mining ----------
MIN_SUPPORT = 0.004                 # fraction of courses (about 25-30 courses)
MIN_CONFIDENCE = 0.15
MIN_LIFT = 1.5
MAX_ITEMSET_LEN = 3
MIN_PAIR_COUNT = 6                  # minimum co-occurring courses for a pair to be reported
SUPPORT_GRID = [0.001, 0.002, 0.004, 0.008]
ALGORITHMS = ["apriori", "fpgrowth", "hmine"]   # mlxtend has no Eclat; H-Mine is the third algorithm

# ---------- graph ----------
GRAPH_MIN_NPMI = 0.10
GRAPH_MIN_COUNT = 8

# ---------- weak-supervision evaluation ----------
EVAL_MIN_PRE_COUNT = 3              # a concept pair is "prerequisite-linked" if it appears on >= 3 cross-subject prerequisite edges
EVAL_MIN_EDGE_LIFT = 1.5            # ... and is at least 1.5x more frequent than expected by chance (frequency-adjusted)
LOUO_MIN_PRE_COUNT = 2              # relaxed for a single held-out university (fewer edges)
LOUO_MIN_COURSES = 250              # held-out universities need enough courses and edges
LOUO_MIN_EDGES = 80
KS = [10, 20, 50, 100]
BOOTSTRAP_N = 500

# ---------- temporal stability (UAEU panel) ----------
PANEL_INSTITUTION = "United Arab Emirates University"
EARLY_EDITIONS_END = "2019-2020"    # early window: editions <= this ; late window: editions > this

# ---------- app ----------
APP_TOP_N = 15
APP_MIN_COUNT = 10                  # the app only proposes links seen in >= 10 courses (slider can lower it)
ATTRIBUTION = (
    "Contains data from: Turaev, S., John, M., Aldabet, S., Awad, M., Zaki, N., Shuaib, K. (2026). "
    "A Confound-Annotated Multi-Institution Curriculum Dataset with Parsed Prerequisite Logic. "
    "Mendeley Data (CC BY 4.0). Course descriptions belong to the source universities."
)
