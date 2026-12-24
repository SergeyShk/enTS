from math import isnan

import pytest
from anyts.basic_stats import PUNCTUATION_TYPES

from ents import BasicStats, ParameterError, SourceError, SourceTypeError
from ents.basic_stats import count_punctuations, punctuation_profile
from ents.utils import get_document

TEXT = "There are three kinds of lies: lies, damned lies, and statistics"


@pytest.fixture(scope="module")
def bs():
    return BasicStats(TEXT)


def test_get_stats(bs):
    stats = bs.get_stats()
    assert stats["c_letters"] == {2: 1, 3: 2, 4: 3, 5: 3, 6: 1, 10: 1}
    assert stats["c_syllables"] == {1: 10, 3: 1}
    assert {stat: value for stat, value in stats.items() if stat.startswith("n_")} == {
        "n_sents": 1,
        "n_words": 11,
        "n_unique_words": 9,
        "n_long_words": 1,
        "n_complex_words": 1,
        "n_simple_words": 10,
        "n_monosyllable_words": 10,
        "n_polysyllable_words": 1,
        "n_chars": 64,
        "n_letters": 51,
        "n_spaces": 10,
        "n_syllables": 13,
        "n_punctuations": 3,
    }
    assert stats["c_punctuations"]["comma"] == 2
    assert stats["c_punctuations"]["colon"] == 1


def test_syllables_of_the_dictionary():
    bs = BasicStats("Every family needs a fire alarm.")
    assert bs.c_syllables == {1: 2, 2: 2, 3: 2}
    assert [bs.count_syllables(word) for word in ("every", "family", "fire")] == [3, 3, 2]


def test_contractions_and_hyphens():
    bs = BasicStats("I don't think the well-known cat's toy is lost.")
    assert bs.n_words == 10
    assert bs.c_punctuations["hyphen"] == 1
    assert bs.c_punctuations["other"] == 2


def test_filter_nums():
    text = "In the 1990s she came 3rd of 25 runners."
    assert BasicStats(text).n_words == 9
    bs = BasicStats(text, filter_nums=True)
    assert (bs.n_words, bs.n_numbers) == (6, 3)


def test_sentences_without_words_are_not_counted():
    assert BasicStats("Hello. ?! Goodbye.").n_sents == 2


def test_document(bs):
    assert BasicStats(get_document(TEXT)).get_stats() == bs.get_stats()


def test_by_parts():
    parts = BasicStats.by_parts("The cat sleeps. A dog barks loudly.")
    assert parts["n_words"].tolist() == [3, 4]
    assert parts["n_syllables"].tolist() == [3, 5]


def test_no_words():
    with pytest.raises(SourceError):
        BasicStats("... !")


@pytest.mark.parametrize("source", [666, ["a", "b"], {"a": "b"}])
def test_source_type(source):
    with pytest.raises(SourceTypeError):
        BasicStats(source)


def test_count_punctuations():
    counts = count_punctuations("Pre- and post-war - “I don’t know,” he said (twice)...")
    assert list(counts) == list(PUNCTUATION_TYPES)
    assert {kind: count for kind, count in counts.items() if count} == {
        "comma": 1,
        "ellipsis": 1,
        "dash": 1,
        "hyphen": 2,
        "quotes": 2,
        "parentheses": 2,
        "other": 1,
    }


@pytest.mark.parametrize(
    ("text", "hyphens"),
    [
        ("two-, three- and four-year plans", 3),
        ("5- to 10-year-olds", 3),
        ("first- or second-class", 2),
    ],
)
def test_count_punctuations_hanging_hyphens(text, hyphens):
    counts = count_punctuations(text)
    assert (counts["hyphen"], counts["dash"]) == (hyphens, 0)


@pytest.mark.parametrize("text", ["don’t", "o’clock", "Smith’s 1’000", "the ’90s", "tell ’em"])
def test_count_punctuations_apostrophe_in_a_word(text):
    assert count_punctuations(text) == count_punctuations(text.replace("’", "'"))
    assert count_punctuations(text)["quotes"] == 0


def test_count_punctuations_curly_quotes():
    counts = count_punctuations("‘Hello’, the boys’ ’90s style")
    assert (counts["quotes"], counts["other"]) == (3, 1)


def test_count_punctuations_type():
    with pytest.raises(SourceTypeError, match="int"):
        count_punctuations(5)


def test_punctuation_profile():
    text = "Well, he said, it’s a well-known fact. Is it?"
    profile = punctuation_profile(text)
    assert list(profile) == list(PUNCTUATION_TYPES)
    assert {kind: value for kind, value in profile.items() if value} == {
        "comma": 2 / 10 * 1000,
        "period": 1 / 10 * 1000,
        "question": 1 / 10 * 1000,
        "hyphen": 1 / 10 * 1000,
        "other": 1 / 10 * 1000,
    }
    assert punctuation_profile(text, n_words=1000)["comma"] == 2
    for profile in (punctuation_profile("..."), punctuation_profile(text, n_words=0)):
        assert all(isnan(value) for value in profile.values())


def test_punctuation_profile_parameters():
    with pytest.raises(SourceTypeError):
        punctuation_profile(5)
    for n_words in (-1, 1.5, "9", True):
        with pytest.raises(ParameterError):
            punctuation_profile("The cat sleeps.", n_words=n_words)
