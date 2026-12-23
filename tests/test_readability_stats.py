import inspect
import pickle
from math import isnan

import anyts.basic_stats
import anyts.readability_stats
import anyts.unadapted_readability_stats
import pytest

import ents.readability_stats
from ents import BasicStats, ParameterError, ReadabilityStats, SourceError, SourceTypeError
from ents.constants import READABILITY_GRADE_STATS, READABILITY_STATS_DESC
from ents.readability_stats import calc_dale_chall, calc_spache
from ents.utils import _annotated, get_document, parse_document

TEXT = "There are three kinds of lies: lies, damned lies, and statistics"
WORD_LISTS = ("dale_chall", "spache", "p_unfamiliar_3000", "p_unfamiliar_769")
ENGLISH = ("forcast", "linsear_write", "powers_sumner_kearl", "eflaw", "strain_index", "elf")


# The first two samples of the pamphlet Your Baby counted by hand in the article of 1948
SAMPLES = [
    (
        "A happy, useful life—that’s what you want for your baby, isn’t it? And because a healthy "
        "mind and body are so necessary to happiness and long life, you must do all you can to get "
        "your baby off to a good start. There is much you can do while he is still a baby to lay "
        "the foundation for good health and good health habits.\n\n"
        "Many things affect your baby’s health. One was the state of your own health during "
        "pregnancy, and the special care your doctor gave you before the baby was born. Other "
        "things important to your child’s health are food, clothes, baths, sleep, and habit "
        "training. A baby needs a clean, happy place to live, and he must be kept from having any "
        "sickness that can be prevented.",
        (132, 7, 6),
    ),
    (
        "Diphtheria used to kill many babies. Today no child need die of diphtheria. It is one of "
        "the diseases for which we have very good treatment and almost sure prevention. But your "
        "baby will not be safe from this disease unless he has been protected by immunization.\n\n"
        "The way to protect your baby is simple. Physicians usually give injections of three doses "
        "of toxoid, three to four weeks apart, generally beginning when a baby is about six months "
        "old. Your doctor will tell you that your baby should have this protection before his "
        "first birthday.\n\n"
        "Six months after the last injection of toxoid, the physician may test your baby to see if "
        "another dose of toxoid is necessary. Before the child enters school an extra shot of "
        "toxoid is often given.",
        (131, 9, 20),
    ),
]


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
            "dale_chall": 7.053009090909091,
            "spache": 3.9536363636363636,
            "p_unfamiliar_3000": 2 / 11,
            "p_unfamiliar_769": 2 / 11,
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
    assert ReadabilityStats(_annotated(TEXT)).get_stats() == rs.get_stats()
    bs = BasicStats(TEXT, filter_nums=True)
    assert ReadabilityStats(bs).bs is bs
    assert ReadabilityStats(bs).get_stats() == rs.get_stats()


def test_document_without_parts_of_speech(rs):
    """The formulas over the lists of words are undefined, the others are not"""
    stats = ReadabilityStats(get_document(TEXT))
    assert all(isnan(getattr(stats, stat)) for stat in WORD_LISTS)
    assert stats.describe("dale_chall") is None
    expected = {stat: value for stat, value in rs.get_stats().items() if stat not in WORD_LISTS}
    assert {
        stat: value for stat, value in stats.get_stats().items() if stat in expected
    } == expected


@pytest.mark.parametrize(("text", "expected"), SAMPLES)
def test_samples_of_dale_and_chall(text, expected):
    n_words, n_sents, n_unfamiliar = expected
    stats = ReadabilityStats(text)
    assert stats.p_unfamiliar_3000 == n_unfamiliar / n_words
    assert stats.dale_chall == pytest.approx(
        0.1579 * 100 * n_unfamiliar / n_words + 0.0496 * n_words / n_sents + 3.6365
    )


def test_formulas_over_the_lists_of_words():
    stats = ReadabilityStats(SAMPLES[1][0])
    assert stats.p_unfamiliar_769 > stats.p_unfamiliar_3000
    assert stats.describe("dale_chall") == stats.describe_level("dale_chall") == "grades 7-8"
    assert stats.describe("spache") is None
    # An easy text for the primary grades
    assert ReadabilityStats("The boy ran home. He saw a dog.").spache < 2
    # The numbers are familiar words here
    assert ReadabilityStats("In 1990 she ran 25 miles.").p_unfamiliar_3000 == 0


def test_parts_have_the_parts_of_speech():
    table = ReadabilityStats.by_parts(SAMPLES[1][0], kind="paragraphs")
    assert not table[list(WORD_LISTS)].isna().any(axis=None)


def test_basic_stats_keep_no_document():
    """Ready statistics of a Document give the same formulas and do not hold it"""
    document = parse_document(SAMPLES[1][0] * 50)
    bs = BasicStats(document)
    assert len(pickle.dumps(bs)) < 2000
    assert ReadabilityStats(bs).get_stats() == ReadabilityStats(document).get_stats()


def test_dale_chall_and_spache():
    # The worksheet of the article: 5 % of unfamiliar words, 19 words in a sentence
    assert calc_dale_chall(5, 100, 5) == pytest.approx(0.7895 + 0.0496 * 20 + 3.6365)
    assert calc_spache(5, 100, 10) == pytest.approx(0.43 + 1.41 + 0.839)
    assert calc_spache(5, 100, 10, a=0.082, b=0.121, c=0.659) == pytest.approx(2.279)
    assert isnan(calc_dale_chall(0, 0, 0))
    with pytest.raises(ParameterError):
        calc_dale_chall(-1, 100, 5)
    with pytest.raises(ParameterError):
        calc_spache(1.5, 100, 5)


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
