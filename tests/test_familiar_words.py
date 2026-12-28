import pytest
from anyseg import read_conllu

from ents.constants import DALE_LISTS
from ents.exceptions import ParameterError, SourceTypeError
from ents.familiar_words import find_unfamiliar_words, load_dale_list
from ents.utils import get_document


def unfamiliar(text, **params):
    return [word for *_, word in find_unfamiliar_words(text, **params)]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Regular endings and the words listed themselves
        ("The boy’s armies dropped the oxen and the geese.", ["oxen"]),
        ("The oxen stood there.", ["oxen"]),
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
        # British spellings and the marks of typesetting
        ("My favourite colours are grey and coloured greys.", []),
        ("In\u00addeed the ﬁrst chil\u00addren came.", []),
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
    assert unfamiliar("The doctor sleeps.", words=load_dale_list(size=769)) == []
    with pytest.raises(SourceTypeError):
        find_unfamiliar_words("The doctor sleeps.", words=5)
    with pytest.raises(SourceTypeError):
        find_unfamiliar_words("The doctor sleeps.", words={5})


def test_lists():
    assert [len(load_dale_list(size=size)) for size in DALE_LISTS] == [2943, 769]
    assert load_dale_list() is load_dale_list(size=3000)
    for size in DALE_LISTS:
        assert all(word == word.lower().strip() for word in load_dale_list(size=size))
    assert {"baby", "drug", "miller", "whisky", "owner", "cookies"} <= load_dale_list()
    with pytest.raises(ParameterError):
        load_dale_list(size=1000)
    with pytest.raises(ParameterError):
        load_dale_list(size="3000")


def test_errors():
    with pytest.raises(SourceTypeError):
        find_unfamiliar_words(5)


def test_document_source():
    """A Document without the analyses gets them, as a string"""
    text = "The Austrian doctor treats three diseases."
    assert find_unfamiliar_words(get_document(text)) == find_unfamiliar_words(text) != []
    assert find_unfamiliar_words(get_document("...")) == []
