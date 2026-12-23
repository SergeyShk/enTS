import anyts.constants
import anyts.unadapted_readability_stats
import pytest

from ents import ReadabilityStats, UnadaptedReadabilityStats
from ents.constants import READABILITY_STATS_DESC, UNADAPTED_READABILITY_STATS_DESC

TEXT = "There are three kinds of lies: lies, damned lies, and statistics"


def test_get_stats():
    urs = UnadaptedReadabilityStats(TEXT)
    core = anyts.unadapted_readability_stats.UnadaptedReadabilityStats(urs.bs)
    assert list(urs.get_stats()) == [
        "wiener_sachtextformel_1",
        "wiener_sachtextformel_2",
        "wiener_sachtextformel_3",
        "wiener_sachtextformel_4",
        "dickes_steiwer",
        "gulpease",
        "fucks",
    ]
    assert urs.get_stats() == {stat: getattr(core, stat) for stat in urs.get_stats()}
    assert urs.gulpease == pytest.approx(69.9090909090909)


def test_numbers_are_words():
    assert UnadaptedReadabilityStats("In 1990 she ran 25 miles.").bs.n_words == 6


def test_every_formula_of_the_core_in_one_class():
    english = set(READABILITY_STATS_DESC) - set(anyts.constants.READABILITY_STATS_DESC)
    assert english.isdisjoint(UNADAPTED_READABILITY_STATS_DESC)
    word_lists = {"dale_chall", "spache", "p_unfamiliar_3000", "p_unfamiliar_769"}
    assert english - word_lists | set(UNADAPTED_READABILITY_STATS_DESC) == set(
        anyts.constants.UNADAPTED_READABILITY_STATS_DESC
    )
    assert set(ReadabilityStats(TEXT).get_stats()) == set(READABILITY_STATS_DESC)
