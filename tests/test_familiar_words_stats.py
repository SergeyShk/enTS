from math import isnan

import pytest
from anyseg import read_conllu

from ents import FamiliarWordsStats
from ents.constants import DALE_LISTS, FAMILIAR_WORDS_STATS_DESC
from ents.exceptions import ParameterError, SourceError, SourceTypeError
from ents.familiar_words_stats import (
    calc_dale_chall,
    calc_spache,
    find_unfamiliar_words,
    load_dale_list,
)
from ents.utils import _annotated, get_document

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


def unfamiliar(text, **params):
    return [word for *_, word in find_unfamiliar_words(text, **params)]


@pytest.mark.parametrize(("text", "expected"), SAMPLES)
def test_samples_of_the_article(text, expected):
    fw = FamiliarWordsStats(text)
    assert (fw.n_words, fw.n_sents, sum(fw.c_unfamiliar_words.values())) == expected
    assert fw.dale_chall == pytest.approx(
        0.1579 * 100 * expected[2] / expected[0] + 0.0496 * expected[0] / expected[1] + 3.6365
    )


def test_stats():
    fw = FamiliarWordsStats(SAMPLES[1][0])
    assert tuple(fw.get_stats()) == tuple(FAMILIAR_WORDS_STATS_DESC)
    assert next(iter(fw.c_unfamiliar_words.items())) == ("toxoid", 4)
    assert fw.p_unfamiliar_769 > fw.p_unfamiliar_3000
    assert fw.describe("dale_chall") == "grades 7-8"
    assert fw.describe("spache") is None
    # An easy text for the primary grades
    assert FamiliarWordsStats("The boy ran home. He saw a dog.").spache < 2
    assert FamiliarWordsStats(_annotated(SAMPLES[1][0])).get_stats() == fw.get_stats()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Regular endings and the words listed themselves
        ("The boy’s armies dropped the oxen and the geese.", ["oxen"]),
        ("She was thrown out and shown the boys' burner.", ["burner"]),
        ("The bravest, prettier and redder cats made faster owners.", []),
        ("Two glasses, a dress and a compass.", ["compass"]),
        # Other suffixes and two endings
        ("He sharpened the golden, woolly clippings.", ["sharpened", "woolly", "clippings"]),
        ("They widen the road.", ["widen"]),
        ("She slept soundly and won easily.", ["easily"]),
        ("After the training he was tired.", []),
        ("He has spoken of the frozen river and the stolen car.", []),
        # Names, the adjectives made of them and the words of titles
        ("John F. Smith of Japan met an Austrian boy.", []),
        ("The Chicago Building Association is old.", ["Association"]),
        ("The Security Council of the United States met.", ["Security", "Council"]),
        (
            "The National Guard and two Senators met the President of Greek ships.",
            ["National", "Senators", "President"],
        ),
        ("Mr Brown lives in Los Angeles, not in Las Vegas.", []),
        # Abbreviations and numerals
        ("In Nov. Dr. Smith left the U.S. at 5 p.m.", []),
        ("The Y.M.C.A. and NASA have a TV and two APIs.", ["Y.M.C.A.", "NASA", "TV", "APIs"]),
        ("In 1947 Henry VIII came 3rd.", []),
        # Words with a hyphen that stay one token
        ("The cross-eyed boy sent an e-mail.", ["e-mail"]),
        ("They’d go if he’ll go.", []),
        ("I wanna go, I'm gonna go.", []),
    ],
)
def test_rules(text, expected):
    assert unfamiliar(text) == expected


def test_name_without_analyses():
    """A proper noun of a Document that enMorph does not know is a name"""
    conllu = "1\ta&m\tA&M\tPROPN\t_\t_\t0\troot\t_\t_\n2\twon\twin\tVERB\t_\t_\t1\tdep\t_\t_\n\n"
    assert find_unfamiliar_words(read_conllu(conllu)[0]) == []


def test_words_of_the_user():
    assert find_unfamiliar_words("The doctor sleeps.", words={"The", "sleep"}) == [
        (4, 10, "doctor")
    ]
    assert unfamiliar("The doctor sleeps.", words=load_dale_list(769)) == []
    with pytest.raises(SourceTypeError):
        find_unfamiliar_words("The doctor sleeps.", words=5)
    with pytest.raises(SourceTypeError):
        find_unfamiliar_words("The doctor sleeps.", words={5})


def test_lists():
    assert [len(load_dale_list(size)) for size in DALE_LISTS] == [2943, 769]
    assert load_dale_list() is load_dale_list(3000)
    for size in DALE_LISTS:
        assert all(word == word.lower().strip() for word in load_dale_list(size))
    assert {"baby", "drug", "miller", "whisky", "owner", "cookies"} <= load_dale_list()
    with pytest.raises(ParameterError):
        load_dale_list(1000)
    with pytest.raises(ParameterError):
        load_dale_list("3000")


def test_formulas():
    # The worksheet of the article: 5 % of unfamiliar words, 19 words in a sentence
    assert calc_dale_chall(5, 100, 5) == pytest.approx(0.7895 + 0.0496 * 20 + 3.6365)
    assert calc_spache(5, 100, 10) == pytest.approx(0.43 + 1.41 + 0.839)
    assert calc_spache(5, 100, 10, a=0.082, b=0.121, c=0.659) == pytest.approx(2.279)
    assert isnan(calc_dale_chall(0, 0, 0))
    with pytest.raises(ParameterError):
        calc_dale_chall(-1, 100, 5)
    with pytest.raises(ParameterError):
        calc_spache(1.5, 100, 5)


def test_errors():
    with pytest.raises(SourceTypeError):
        FamiliarWordsStats(5)
    with pytest.raises(SourceError):
        FamiliarWordsStats("...")
    for function in (FamiliarWordsStats, find_unfamiliar_words):
        with pytest.raises(SourceError, match="parts of speech"):
            function(get_document("The cat sleeps."))
    assert find_unfamiliar_words(get_document("...")) == []
