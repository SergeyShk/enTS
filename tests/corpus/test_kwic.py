import pytest
from anyseg import read_conllu

from ents.corpus import Concordance, format_kwic, kwic, print_kwic
from ents.exceptions import ParameterError, SourceTypeError
from ents.utils import get_document

text = (
    "The cat was at the window. They called the cat Tom, and the cats wanted the window. "
    "Because the cat slept."
)
CONLLU = """# text = The cats sleep. A cat sleeps.
1	The	the	DET	DT	_	2	det	_	_
2	cats	cat	NOUN	NNS	_	3	nsubj	_	_
3	sleep	sleep	VERB	VBP	_	0	root	_	SpaceAfter=No
4	.	.	PUNCT	.	_	3	punct	_	_
5	A	a	DET	DT	_	6	det	_	_
6	cat	cat	NOUN	NN	_	7	nsubj	_	_
7	sleeps	sleep	VERB	VBZ	_	0	root	_	SpaceAfter=No
8	.	.	PUNCT	.	_	7	punct	_	SpaceAfter=No

"""


def test_kwic():
    assert kwic(text, "cat", window=2) == [
        Concordance(4, 7, "The", "cat", "was at"),
        Concordance(43, 46, "called the", "cat", "Tom, and"),
        Concordance(96, 99, "Because the", "cat", "slept"),
    ]


def test_kwic_without_context():
    assert [(line.left, line.right) for line in kwic(text, "cat", window=0)] == [("", "")] * 3


def test_kwic_by_case():
    assert [line.keyword for line in kwic("Cat and cat", "cat")] == ["Cat", "cat"]
    assert [line.keyword for line in kwic("Cat and cat", "cat", ignore_case=False)] == ["cat"]


@pytest.mark.parametrize(
    ("text", "keyword", "found"),
    [
        ("It was Dr. Smith.", "dr. smith", ["Dr. Smith"]),
        ("He moved to the U.S. in May.", "U.S.", ["U.S."]),
        # The end of a sentence splits off the period of an abbreviation
        ("He moved to the U.S.", "u.s.", ["U.S"]),
        ("Mr. Brown came. Then came Mr.", "Mr.", ["Mr.", "Mr"]),
        ("It opens at 10 A.M. and closes", "10 a.m.", ["10 A.M."]),
        ("Dr. Smith came at 5 p.m. today.", "p.m. today", ["p.m. today"]),
    ],
)
def test_kwic_abbreviations(text, keyword, found):
    for source in (text, get_document(text)):
        assert [line.keyword for line in kwic(source, keyword)] == found


def test_kwic_contractions():
    """A contraction is one word: its parts do not find it"""
    assert kwic("I don't know.", "do") == []
    assert [line.keyword for line in kwic("I don't know. Do it.", "don't")] == ["don't"]


def test_kwic_curly_apostrophe():
    """Ignoring case, the curly apostrophe is the straight one"""
    assert [line.keyword for line in kwic("I don’t know.", "don't")] == ["don’t"]
    assert [line.keyword for line in kwic("It’s Mary’s cat.", "mary's")] == ["Mary’s"]
    assert [line.keyword for line in kwic("I don't know.", "don’t")] == ["don't"]
    assert kwic("I don’t know.", "don't", ignore_case=False) == []


def test_kwic_by_lemma_of_a_document():
    """A word of a Document is found by the lemma of its token, a string by the word form"""
    document = read_conllu(CONLLU)[0]
    assert [line.keyword for line in kwic(document, "cat", by_lemma=True)] == ["cats", "cat"]
    assert [line.keyword for line in kwic(document, "sleep", by_lemma=True)] == [
        "sleep",
        "sleeps",
    ]
    assert [line.keyword for line in kwic(document, "cat")] == ["cat"]
    assert [line.keyword for line in kwic(document.text, "cat", by_lemma=True)] == ["cat"]
    assert kwic(text, "cat", by_lemma=True) == kwic(text, "cat")


def test_kwic_of_a_phrase():
    expected = [Concordance(65, 82, "cats", "wanted the window", ". Because")]
    assert kwic(text, "wanted the window", window=1) == expected


def test_kwic_phrase_stays_within_a_sentence():
    text = "I saw the cat. Sleeps a lot. The cat sleeps."
    assert [line.start for line in kwic(text, "cat sleeps")] == [33]
    assert [line.keyword for line in kwic(text, "cat. Sleeps")] == ["cat. Sleeps", "cat sleeps"]
    assert kwic("Wait! Stop it!", "wait stop") == []


@pytest.mark.parametrize(
    ("text", "keyword", "found"),
    [
        ("He said no... then he left.", "no then", "no... then"),
        ("Dr. Smith came at 5 p.m. to see Dr. Brown.", "dr smith", "Dr. Smith"),
    ],
)
def test_kwic_phrase_within_an_english_sentence(text, keyword, found):
    """A string and a Document end a sentence by the English rules"""
    for source in (text, get_document(text)):
        assert [line.keyword for line in kwic(source, keyword)] == [found]


def test_kwic_of_an_absent_word():
    assert kwic(text, "dog") == []


def test_kwic_does_not_overlap():
    assert kwic("cat cat cat", "cat cat") == [Concordance(0, 7, "", "cat cat", "cat")]


def test_kwic_collapses_whitespace():
    assert kwic("The cat:\n\n  “sleeps” quietly", "sleeps", window=1) == [
        Concordance(13, 19, "cat: “", "sleeps", "” quietly")
    ]
    assert kwic("cat\n\tsleeps on the bed", "cat sleeps", window=1) == [
        Concordance(0, 11, "", "cat sleeps", "on")
    ]


def test_kwic_of_a_document():
    assert kwic(get_document(text), "cat", window=2) == kwic(text, "cat", window=2)


@pytest.mark.parametrize(
    ("text", "keyword", "expected"),
    [
        ("He paid $20 for it.", "$20", "20"),
        ("Where is it?", "Where?", "Where"),
        ("She came to the U.S. Army base.", "U.S. Army", "U.S. Army"),
    ],
)
def test_kwic_splits_the_keyword_like_the_text(text, keyword, expected):
    assert [line.keyword for line in kwic(text, keyword)] == [expected]
    assert [line.keyword for line in kwic(get_document(text), keyword)] == [expected]


def test_kwic_of_a_wrong_source():
    with pytest.raises(SourceTypeError):
        kwic(["cat"], "cat")


@pytest.mark.parametrize(("keyword", "window"), [("  ", 5), ("?!", 5), ("cat", -1)])
def test_kwic_errors(keyword, window):
    with pytest.raises(ParameterError):
        kwic(text, keyword, window=window)


def test_format_kwic():
    lines = kwic(text, "cat", window=2)
    assert format_kwic(lines, width=10).split("\n") == [
        "       The  cat  was at",
        "called the  cat  Tom, and",
        "ecause the  cat  slept",
    ]
    assert format_kwic([]) == ""


def test_print_kwic(capsys):
    lines = kwic(text, "cat", window=2)
    print_kwic(lines, width=10)
    assert capsys.readouterr().out == format_kwic(lines, width=10) + "\n"


def test_kwic_byte_order_mark():
    text = "﻿Cat and cat."
    assert len(kwic(text, "cat")) == len(kwic(get_document(text), "cat")) == 2
