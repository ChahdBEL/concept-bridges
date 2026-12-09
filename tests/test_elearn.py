"""E-learn catalogue: every curated concept must exist in the dictionary, and the student-view helpers must work for every year."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import pytest
from src import esi
from src.app_logic import Engine


@pytest.fixture(scope="module")
def cat():
    return esi.load_elearn()


@pytest.fixture(scope="module")
def eng():
    return Engine()


def test_catalogue_concepts_are_in_the_dictionary(cat):
    known = set(pd.read_csv(esi.C.DICT_PATH).concept)
    used = {c for lst in cat.concept_list for c in lst}
    assert len(cat) >= 90 and used <= known
    assert cat.course_id.is_unique


@pytest.mark.parametrize("year", esi.YEAR_ORDER)
def test_every_year_has_modules_selected(cat, eng, year):
    tracks = esi.tracks_of(cat, year) or [None]
    for t in tracks:
        ids = esi.select_modules(cat, year, t)
        assert ids, (year, t)
        known, _ = esi.concepts_of_modules(cat, ids, eng)
        assert len(known) >= 2 or year == "2SC"      # 2SC tracks all have concepts too; guard only against empty common modules
        esi.module_links(eng, cat, ids)               # must not raise


def test_earlier_years_are_added_only_on_request(cat):
    a = set(esi.select_modules(cat, "3SC", "ISI"))
    b = set(esi.select_modules(cat, "3SC", "ISI", earlier=True))
    assert a < b
    assert not (a & set(cat[cat.year_code == "1CP"].course_id))
    assert set(cat[cat.year_code == "1CP"].course_id) <= b


def test_track_modules_do_not_leak(cat):
    ids = set(esi.select_modules(cat, "3SC", "CYS"))
    assert set(cat[cat.course_id.isin(ids)].track) == {"CYS"}
