import inspect
import pickle
import re
from math import inf, isnan, nan
from pathlib import Path

import anyts.basic_stats
import anyts.readability_stats
import anyts.unadapted_readability_stats
import pytest
from anyseg import Document

import ents.readability_stats
from ents import (
    BasicStats,
    DiversityStats,
    ParameterError,
    ReadabilityStats,
    SourceError,
    SourceTypeError,
    UnknownStatError,
)
from ents.constants import (
    LEVEL_NORM_BANDS,
    LEVEL_NORMS,
    LEVEL_NORMS_DESC,
    READABILITY_GRADE_STATS,
    READABILITY_STATS_DESC,
)
from ents.readability_stats import (
    calc_dale_chall,
    calc_spache,
    describe_level_norm,
    level_features,
    level_norms,
)
from ents.utils import _ENGLISH, get_document, parse_document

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
    assert ReadabilityStats(_ENGLISH.annotate_document(TEXT)).get_stats() == rs.get_stats()
    bs = BasicStats(TEXT, filter_nums=True)
    assert ReadabilityStats(bs).bs is bs
    assert ReadabilityStats(bs).get_stats() == rs.get_stats()


@pytest.mark.parametrize("get_source", [str, get_document])
def test_analyzed_when_read(rs, annotated, get_source):
    """The formulas over the lists of words need the analyses, the others do not"""
    for stats in (
        ReadabilityStats(get_source(TEXT)),
        ReadabilityStats(BasicStats(get_source(TEXT))),
    ):
        assert stats.flesch_reading_ease == rs.flesch_reading_ease and annotated == []
        assert stats.get_stats() == rs.get_stats() and annotated == ["morphology"]
        annotated.clear()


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


@pytest.mark.core_sync
def test_reexports():
    core = anyts.readability_stats
    functions = [
        name
        for name, value in vars(core).items()
        if inspect.isfunction(value) and value.__module__ == core.__name__ and name[0] != "_"
    ]
    assert "calc_mu_index" in functions
    # The norms are those of the tables of enTS
    for name in set(functions) - {"level_norms", "describe_level_norm"}:
        assert getattr(ents.readability_stats, name) is getattr(core, name), name
    assert ents.readability_stats.calc_forcast is anyts.unadapted_readability_stats.calc_forcast


def test_level_features():
    """The features are those of the words and the sentences of the formulas, without the numbers"""
    text = SAMPLES[0][0]
    bs = BasicStats(text)
    features = level_features(text)
    assert list(features) == list(LEVEL_NORMS_DESC)
    assert features == pytest.approx(
        {
            "words_per_sent": bs.n_words / bs.n_sents,
            "letters_per_word": bs.n_letters / bs.n_words,
            "p_smog_complex_words": bs.count_words_by_syllables(3) / bs.n_words,
            "mtld": DiversityStats(text).mtld,
            "consensus_grade": ReadabilityStats(text).consensus_grade,
        }
    )
    numbers = level_features(
        "The cat sat on the mat in 1998. The dog slept in the garden in 1999."
    )
    assert numbers == level_features("The cat sat on the mat in. The dog slept in the garden in.")


def test_level_features_of_document():
    """A Document is read by its text, as the texts of the norms, not by its own sentences"""
    text = "Mr. Smith sleeps at home. The dog barks."
    tokens = get_document(text).tokens
    document = Document.from_tokens(
        text,
        [token.start for token in tokens],
        [token.end for token in tokens],
        sentence_starts=[0, 1, 6],
    )
    assert BasicStats(document).n_sents != BasicStats(text).n_sents
    assert level_features(document) == level_features(text)


@pytest.mark.parametrize(("source", "error"), [("...", SourceError), (5, SourceTypeError)])
def test_level_features_errors(source, error):
    with pytest.raises(error):
        level_features(source)


@pytest.mark.parametrize(
    ("grade", "fiction", "informational"),
    [
        (-2, 1, 1),
        (1, 1, 1),
        (5.4, 1, 1),
        (5.5, None, 6),
        (8, None, 6),
        (8.5, 9, 9),
        (12.4, 9, 9),
        (12.5, None, None),
        (25, None, None),
    ],
)
def test_level_norms(grade, fiction, informational):
    """The norms are those of the stage of grade_to_age"""
    assert level_norms(grade) == LEVEL_NORMS["fiction"].get(fiction)
    norms = level_norms(grade, genre="informational")
    assert norms == LEVEL_NORMS["informational"].get(informational)


def test_level_norms_data():
    for norms in (norms for genre in LEVEL_NORMS.values() for norms in genre.values()):
        assert list(norms) == list(LEVEL_NORMS_DESC)
        assert all(low < high for low, high in norms.values())
    norms = level_norms(2)
    norms["words_per_sent"] = (1, 2)
    assert level_norms(2)["words_per_sent"] == (8.5, 15.0)


@pytest.mark.parametrize("grade", [nan, inf, "3", True])
def test_level_norms_grade_errors(grade):
    with pytest.raises(ParameterError, match="The grade must be a"):
        level_norms(grade)


@pytest.mark.parametrize("genre", ["textbook", None, ["fiction"]])
def test_level_norms_genre_errors(genre):
    message = r"^Unknown genre: .+fiction, informational"
    with pytest.raises(ParameterError, match=message):
        level_norms(2, genre=genre)
    with pytest.raises(ParameterError, match=message):
        describe_level_norm("words_per_sent", 12, 2, genre=genre)


def test_describe_level_norm():
    below, within, above = LEVEL_NORM_BANDS
    assert describe_level_norm("words_per_sent", 8.4, 2) == below
    assert describe_level_norm("words_per_sent", 8.5, 2) == within
    assert describe_level_norm("words_per_sent", 15, 2) == within
    assert describe_level_norm("words_per_sent", 15.1, 2) == above
    assert describe_level_norm("words_per_sent", 15.1, 9) == within
    assert describe_level_norm("words_per_sent", 15.1, 9, genre="informational") == below
    assert describe_level_norm("mtld", inf, 2) == above
    assert describe_level_norm("mtld", nan, 2) is None
    assert describe_level_norm("words_per_sent", 15, 7) is None
    with pytest.raises(UnknownStatError, match=r"^Unknown statistic: n_words"):
        describe_level_norm("n_words", 12, 7)
    for value in ("12", True, None):
        with pytest.raises(ParameterError, match=r"^The value must be a finite number, not"):
            describe_level_norm("words_per_sent", value, 7)


def test_level_norms_page():
    """The table of the page holds the norms of LEVEL_NORMS"""
    page = Path(__file__).parent.parent / "docs" / "stats" / "readability_stats.md"
    rows = re.findall(
        r"^\| `(fiction|informational)` \| (\d+)-\d+ \| \d+ \| (.+) \|$",
        page.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    table = {(genre, int(low)): ranges.split(" | ") for genre, low, ranges in rows}
    assert table == {
        (genre, low): [f"{q1}-{q3}" for q1, q3 in norms.values()]
        for genre, stages in LEVEL_NORMS.items()
        for low, norms in stages.items()
    }
