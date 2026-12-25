import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from anyseg import read_conllu

from ents import BasicStats, parse_document
from ents.exceptions import SourceError, SourceTypeError
from ents.utils import (
    _NOUNS_IN_S,
    _load_once,
    get_document,
    get_tree,
    iter_text_sents,
    iter_text_words,
    iter_tokens,
    lemmatize,
)


def test_load_once_in_threads():
    loads = []
    barrier = threading.Barrier(8)

    @_load_once
    def load(name):
        loads.append(name)
        time.sleep(0.01)
        return [name]

    def first_use(name):
        barrier.wait()
        return load(name)

    with ThreadPoolExecutor(8) as pool:
        first, *others = pool.map(first_use, ["a"] * 8)
    assert all(other is first for other in others)
    assert load("b") == ["b"]
    assert load(name="b") == load("b")
    assert loads == ["a", "b", "b"]
    load.cache_clear()
    assert load("a") is not first


def test_iter_tokens():
    text = "Mr. Smith's cat doesn't sleep."
    tokens = list(iter_tokens(text))
    assert [token for *_, token in tokens] == ["Mr.", "Smith's", "cat", "doesn't", "sleep", "."]
    assert all(text[start:end] == token for start, end, token in tokens)


def test_abbreviation_ending_a_sentence():
    tokens = [token for *_, token in iter_tokens("She moved to the U.S. The U.S. grew.")]
    assert tokens == ["She", "moved", "to", "the", "U.S", ".", "The", "U.S.", "grew", "."]


def test_iter_text_words():
    assert list(iter_text_words("Well-known, isn't it?")) == [
        (0, 4, "Well"),
        (5, 10, "known"),
        (12, 17, "isn't"),
        (18, 20, "it"),
    ]


def test_iter_text_sents():
    text = "  Hello there.\nHow are you?  "
    sents = list(iter_text_sents(text))
    assert sents == [(2, 14, "Hello there."), (15, 27, "How are you?")]


@pytest.mark.parametrize("function", [iter_tokens, iter_text_words, iter_text_sents])
def test_text_type(function):
    with pytest.raises(SourceTypeError, match="list"):
        function(["Hello"])


def test_get_document():
    document = get_document("I don't know. Do you?")
    assert [token.text for token in document.tokens] == [
        "I",
        "don't",
        "know",
        ".",
        "Do",
        "you",
        "?",
    ]
    assert [word.form for word in document.tokens[1].words] == ["do", "n't"]
    assert [sentence.text for sentence in document.sentences] == ["I don't know.", "Do you?"]
    assert get_document(document) is document


def test_get_document_type():
    with pytest.raises(SourceTypeError, match="int"):
        get_document(5)


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("children", "child"),
        ("Geese", "goose"),
        ("WENT", "go"),
        ("better", "good"),
        ("me", "I"),
        ("London", "London"),
        ("Sept.", "September"),
        ("1990s", "1990s"),
        ("3rd", "3rd"),
        ("qzxw", "qzxw"),
        ("", ""),
    ],
)
def test_lemmatize(word, expected):
    assert lemmatize(word) == expected


def test_lemmatize_nouns_in_s():
    for word in _NOUNS_IN_S:
        assert lemmatize(word, pos="NOUN") == word


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("don't", "do"),
        ("Don’t", "do"),
        ("won't", "will"),
        ("CAN'T", "can"),
        ("AIN'T", "be"),
        ("can't", "can"),
        ("cannot", "can"),
        ("isn't", "be"),
        ("I'm", "I"),
        ("gonna", "go"),
        ("Mary's", "Mary"),
        ("Rose's", "rose"),
        ("cats'", "cat"),
    ],
)
def test_lemmatize_contractions(word, expected):
    """A contraction and a possessive have the lemma of their first word"""
    assert lemmatize(word) == expected


@pytest.mark.parametrize(
    ("word", "pos", "expected"),
    [
        ("leaves", "VERB", "leave"),
        ("leaves", "NOUN", "leaf"),
        ("leaves", "ADV", "leave"),
        ("leaves'", "NOUN", "leaf"),
    ],
)
def test_lemmatize_pos(word, pos, expected):
    """The lemma of the first analysis with the part of speech, of the first one without it"""
    assert lemmatize(word, pos=pos) == expected


@pytest.mark.parametrize(
    ("word", "lemma"),
    [
        ("roads", "road"),
        ("readers", "reader"),
        ("wages", "wage"),
        ("physics", "physics"),
        ("measles", "measles"),
        ("odds", "odds"),
        ("series", "series"),
        ("class", "class"),
    ],
)
def test_lemmatize_plurals(word, lemma):
    """A noun in -s that enMorph reads as a plural and as a lemma alike takes the singular"""
    assert lemmatize(word, pos="NOUN") == lemmatize(word) == lemma


def test_lemmatize_part_of_speech_by_name():
    with pytest.raises(TypeError):
        lemmatize("leaves", "NOUN")


@pytest.mark.parametrize("word", [["cat"], 5, None])
def test_lemmatize_not_a_word(word):
    with pytest.raises(SourceTypeError, match=r"^The word must be a string, not "):
        lemmatize(word)


def test_parse_document():
    """A string gets the analyses of enMorph and the tree of enSyntax, those of the words of a
    contraction apart"""
    document = parse_document("The leaves didn't fall.")
    assert [
        (word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words
    ] == [
        ("The", "the", "DET", 2, "det"),
        ("leaves", "leaf", "NOUN", 5, "nsubj"),
        ("did", "do", "AUX", 5, "aux"),
        ("n't", "not", "PART", 5, "advmod"),
        ("fall", "fall", "VERB", 0, "root"),
        (".", ".", "PUNCT", 5, "punct"),
    ]
    assert document.words[1].feats == "Number=Plur"
    assert [token.text for token in document.tokens] == ["The", "leaves", "didn't", "fall", "."]


def test_parse_document_in_context():
    """A form has the lemma of its sentence"""
    document = parse_document("She lay down. They lay bricks.")
    assert [word.lemma for word in document.words if word.form == "lay"] == ["lie", "lay"]


def test_parse_document_of_a_document():
    """A Document with a parse is returned as it is, one without it is parsed as a copy, the
    copy of the last one once"""
    text = "  The cat didn't sleep.\n\nThe dog barked."
    parsed = parse_document(text)
    assert parse_document(parsed) is parsed
    plain = get_document(text)
    copy = parse_document(plain)
    assert copy is not plain and parse_document(plain) is copy
    for name in ("lemma", "upos", "head", "deprel"):
        assert not any(plain.column(name))
        assert copy.column(name) == parsed.column(name)
    assert copy.text == text
    assert copy.tokens.starts == plain.tokens.starts


def test_parse_document_keeps_a_foreign_parse():
    """The parse of a treebank is not replaced"""
    document = read_conllu("1\tCats\tCAT\tX\t_\t_\t0\troot\t_\t_\n\n")[0]
    assert parse_document(document) is document
    assert document.words[0].lemma == "CAT"


def test_parse_document_replaces_the_morphology():
    """The tree needs the parts of speech of enMorph; the Document keeps its own"""
    document = read_conllu("1\tCats\tCAT\tX\t_\t_\t_\t_\t_\t_\n\n")[0]
    word = parse_document(document).words[0]
    assert (word.lemma, word.upos, word.deprel) == ("cat", "NOUN", "root")
    assert document.words[0].lemma == "CAT"


@pytest.mark.parametrize("text", ["", "  \n"])
def test_parse_document_without_words(text):
    assert len(parse_document(text).words) == 0


@pytest.mark.parametrize(
    "text",
    [
        "Dr. Smith's cat doesn't sleep at 5 p.m. He left the U.S.\n\nChapter I\nIt rained.",
        "“I’m gonna go,” she said... “Aren’t you?” It cost $1,500.50 in the '90s.",
    ],
)
def test_parse_document_segments_like_a_string(text):
    """The tokens and the sentences of a parsed Document are those of the string"""
    document = parse_document(text)
    assert [token.text for token in document.tokens] == [token for *_, token in iter_tokens(text)]
    assert [sentence.text for sentence in document.sentences] == [
        sent for *_, sent in iter_text_sents(text)
    ]
    assert BasicStats(document).get_stats() == BasicStats(text).get_stats()


def test_get_tree():
    tree = get_tree(parse_document("The cat sleeps."))
    assert [word.deprel for word in tree.words] == ["det", "nsubj", "root", "punct"]
    assert get_tree(get_document("")).words == ()
    with pytest.raises(SourceError, match="parse_document"):
        get_tree(get_document("The cat sleeps."))
    with pytest.raises(SourceTypeError, match="parse_document"):
        get_tree("The cat sleeps.")


def test_parse_document_type():
    with pytest.raises(SourceTypeError, match="list"):
        parse_document(["The", "cat"])
