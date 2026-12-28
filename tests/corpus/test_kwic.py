import pytest
from anyseg import read_conllu

from ents.corpus import Concordance, format_kwic, kwic, print_kwic
from ents.exceptions import ParameterError, SourceTypeError
from ents.utils import _ENGLISH, get_document, parse_document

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


def test_kwic_by_lemma():
    """A string and a Document without lemmas are analyzed in context, a parsed one keeps its own"""
    text = "The leaves fell. He leaves today, and she left."
    for source in (text, get_document(text), parse_document(text)):
        assert [line.start for line in kwic(source, "leaf", by_lemma=True)] == [4]
        assert [line.keyword for line in kwic(source, "leave", by_lemma=True)] == [
            "leaves",
            "left",
        ]
    # The rare analyses of a keyword: leaf of leaves counts, limp of lamp does not
    assert len(kwic(text, "leaves", by_lemma=True)) == 3
    assert kwic("He limped to the table.", "lamp", by_lemma=True) == []
    tolls = kwic("She told him to pay the toll. The tolls rose.", "toll", by_lemma=True)
    assert [line.keyword for line in tolls] == ["toll", "tolls"]


def test_kwic_by_lemma_leaves_the_document():
    document = get_document(text)
    kwic(document, "cat", by_lemma=True)
    assert not any(document.column("lemma"))


def test_kwic_by_lemma_annotates_a_document_once(monkeypatch):
    analyzer = _ENGLISH.analyzer
    calls = []

    class Counting:
        analyze = analyzer.analyze

        def annotate(self, document, **params):
            calls.append(document)
            return analyzer.annotate(document, **params)

    monkeypatch.setattr(type(_ENGLISH), "analyzer", Counting())
    document = get_document(text)
    for keyword in ("cat", "window", "sleep"):
        assert kwic(document, keyword, by_lemma=True)
    assert len(calls) == 1


def test_kwic_by_lemma_of_a_treebank():
    """The lemmas of a Document are those it has"""
    document = read_conllu(CONLLU.replace("\tcat\tNOUN", "\tfeline\tNOUN"))[0]
    assert [line.keyword for line in kwic(document, "feline", by_lemma=True)] == ["cats", "cat"]
    assert [line.keyword for line in kwic(document, "sleep", by_lemma=True)] == [
        "sleep",
        "sleeps",
    ]
    document.set_columns(upos=[None] * len(document.words))
    assert len(kwic(document, "feline", by_lemma=True)) == 2


def test_kwic_by_lemma_of_a_keyword_in_any_form():
    """A word of the keyword has the lemmas of its analyses and its own form"""
    text = "The leaf fell. He left the leaves."
    found = [line.keyword for line in kwic(text, "leaves", by_lemma=True)]
    assert found == ["leaf", "left", "leaves"]
    assert kwic(text, "the leaves", by_lemma=True)[0].keyword == "The leaf"


@pytest.mark.parametrize("keyword", ["of", "willing", "news", "US"])
def test_kwic_by_lemma_without_the_rare_analyses(keyword):
    """Of is hardly ever have, willing will, news new and US we"""
    text = "We have a new plan. She will hear of the news. They are willing to leave the US."
    assert [line.keyword for line in kwic(text, keyword, by_lemma=True)] == [keyword]


@pytest.mark.parametrize(
    ("keyword", "found"),
    [
        ("be", ["It's", "aren’t", "was"]),
        ("not", ["aren’t", "Don't"]),
        ("do", ["Don't", "did"]),
        ("don't", ["Don't", "did"]),
        ("can't", ["can"]),
        ("dog", ["dog's"]),
        ("dog's", ["dog's"]),
    ],
)
def test_kwic_by_lemma_of_a_contraction(keyword, found):
    """A contraction of the text is found by any of its words, one of the keyword is its first"""
    text = "It's late. They aren’t here. Don't ask. It was the dog's bone, and he did it. The CA office can."
    assert [line.keyword for line in kwic(text, keyword, by_lemma=True)] == found


def test_kwic_by_lemma_of_a_possessive_keyword():
    """A possessive of the keyword stands for all the analyses of its first word"""
    text = "Gates left by the gate. A leaf fell, and he leaves."
    for word, found in (("Gates", ["Gates", "gate"]), ("leaves", ["left", "leaf", "leaves"])):
        for keyword in (word, word + "'"):
            assert [line.keyword for line in kwic(text, keyword, by_lemma=True)] == found


def test_kwic_by_lemma_of_an_abbreviation():
    text = "Dr. Smith left the U.S. at 5 p.m. today. She came to the U.S."
    assert [line.keyword for line in kwic(text, "U.S.", by_lemma=True)] == ["U.S.", "U.S"]
    assert [line.keyword for line in kwic(text, "dr smith leave", by_lemma=True)] == [
        "Dr. Smith left"
    ]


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


@pytest.mark.parametrize("by_lemma", [False, True])
def test_kwic_of_a_wrong_source(by_lemma):
    with pytest.raises(SourceTypeError):
        kwic(["cat"], "cat", by_lemma=by_lemma)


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
