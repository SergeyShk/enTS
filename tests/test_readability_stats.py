import inspect

import anyts.basic_stats
import anyts.readability_stats
import anyts.unadapted_readability_stats
import pytest

import ents.readability_stats
from ents import BasicStats, ParameterError, ReadabilityStats, SourceError, SourceTypeError
from ents.constants import READABILITY_GRADE_STATS, READABILITY_STATS_DESC
from ents.utils import get_document

TEXT = "There are three kinds of lies: lies, damned lies, and statistics"
ENGLISH = ("forcast", "linsear_write", "powers_sumner_kearl", "eflaw", "strain_index", "elf")


@pytest.fixture(scope="module")
def rs():
    return ReadabilityStats(TEXT)


def test_get_stats(rs):
    assert rs.get_stats() == pytest.approx(
        {
            "flesch_reading_ease": 95.68818181818183,
            "flesch_kincaid_grade": 2.6454545454545446,
            "coleman_liau_index": 8.77090909090909,
            "automated_readability_index": 5.90727272727273,
            "smog_index": 8.841846274778883,
            "gunning_fog_index": 8.036363636363637,
            "forcast": 6.363636363636363,
            "linsear_write": 5.5,
            "powers_sumner_kearl": 4.030172727272728,
            "eflaw": 14.0,
            "strain_index": 3.9,
            "elf": 2.0,
            "wheeler_smith": 10.0,
            "lix": 20.090909090909093,
            "rix": 1.0,
            "consensus_grade": 6.0,
            "reading_time": 0.046218487394957986,
        }
    )
    assert list(rs.get_stats()) == list(READABILITY_STATS_DESC)


def test_formulas_of_the_core(rs):
    core = anyts.unadapted_readability_stats.UnadaptedReadabilityStats(rs.bs)
    for stat in (*ENGLISH, "wheeler_smith"):
        assert getattr(rs, stat) == getattr(core, stat)
    assert "mu_index" not in rs.get_stats()


def test_consensus_grade(rs):
    assert "linsear_write" in READABILITY_GRADE_STATS
    grades = [getattr(rs, stat) for stat in READABILITY_GRADE_STATS]
    assert rs.consensus_grade == ents.readability_stats.calc_consensus_grade(
        grades, flesch_reading_ease=rs.flesch_reading_ease
    )


def test_describe(rs):
    assert rs.describe_level() == "5th grade"
    assert rs.describe_grade() == "middle school, grades 6-8 (11-14 years)"
    assert rs.describe_grade("linsear_write") == "middle school, grades 6-8 (11-14 years)"
    assert rs.describe("lix") == "very easy texts, children's books"
    assert rs.describe("rix") == "4th grade"
    assert [rs.describe(stat) for stat in ENGLISH if stat != "linsear_write"] == [None] * 5


def test_describe_level_without_a_scale(rs):
    with pytest.raises(ParameterError):
        rs.describe_level("eflaw")


def test_numbers_are_left_out():
    rs = ReadabilityStats("In 1990 she ran 25 miles.")
    assert (rs.bs.n_words, rs.bs.n_numbers) == (4, 2)
    assert rs.reading_time == pytest.approx(6 / 238)


def test_sources(rs):
    assert ReadabilityStats(get_document(TEXT)).get_stats() == rs.get_stats()
    bs = BasicStats(TEXT, filter_nums=True)
    assert ReadabilityStats(bs).bs is bs


def test_basic_stats_of_another_class():
    class Other(anyts.basic_stats.BasicStats):
        def count_syllables(self, word):
            return 1

    with pytest.raises(SourceTypeError):
        ReadabilityStats(Other(TEXT))


def test_presets(rs):
    assert rs.preset == "original"
    with pytest.raises(ParameterError):
        ReadabilityStats(TEXT, preset="general")


def test_no_words():
    with pytest.raises(SourceError):
        ReadabilityStats("...")


def test_reexports():
    core = anyts.readability_stats
    functions = [
        name
        for name, value in vars(core).items()
        if inspect.isfunction(value) and value.__module__ == core.__name__ and name[0] != "_"
    ]
    assert "calc_mu_index" in functions
    for name in functions:
        assert getattr(ents.readability_stats, name) is getattr(core, name), name
    assert ents.readability_stats.calc_forcast is anyts.unadapted_readability_stats.calc_forcast
