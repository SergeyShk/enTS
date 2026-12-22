from math import isnan
from typing import ClassVar

import pytest
from anyts.document import get_tree

from ents import MorphStats
from ents.constants import (
    MORPHOLOGY_FEATURES,
    MORPHOLOGY_MARKERS_BASE,
    MORPHOLOGY_MARKERS_DESC,
    MORPHOLOGY_STATS_DESC,
)
from ents.exceptions import SourceError, SourceTypeError, UnknownStatError
from ents.morph_stats import is_contracted, is_modal
from ents.utils import _annotated, get_document, parse_document

TEXT = (
    "The cat sleeps on the windowsill while the children play. "
    "I'd read the book you gave me, but I can't find it. "
    "Call me early if the letter was quickly written by her."
)


@pytest.fixture(scope="module")
def ms():
    return MorphStats(TEXT)


@pytest.fixture(scope="module")
def short():
    return MorphStats("The children play quietly")


def test_words(short):
    assert short.words == ("The", "children", "play", "quietly")
    assert short.lemmas == ("the", "child", "play", "quietly")
    assert short.tags == (
        "Definite=Def|PronType=Art",
        "Number=Plur",
        "Mood=Ind|Number=Plur|Person=3|Tense=Pres|VerbForm=Fin",
        "_",
    )
    assert short.pos == ("DET", "NOUN", "VERB", "ADV")


def test_words_of_contractions():
    ms = MorphStats("Mary's cat doesn't sleep, 50 % of cats do!")
    assert ms.words == (
        "Mary", "'s", "cat", "does", "n't", "sleep", "50", "of", "cats", "do",
    )  # fmt: skip


def test_features(short):
    assert short.number == (None, "Plur", "Plur", None)
    assert short.definite == ("Def", None, None, None)
    assert short.mood == (None, None, "Ind", None)
    assert short.verb_form == (None, None, "Fin", None)


@pytest.mark.parametrize("stat", MORPHOLOGY_FEATURES)
def test_feature_length(ms, stat):
    assert len(getattr(ms, stat)) == len(ms.words)


@pytest.mark.parametrize(
    ("text", "stat", "expected"),
    [
        ("I do not know", "polarity", "Neg"),
        ("It is my book", "poss", "Yes"),
        ("She washed herself", "reflex", "Yes"),
        ("I bought two books", "num_type", "Card"),
        ("It is a better book", "degree", "Cmp"),
        ("She sees him", "case", "Acc"),
        ("She sees him", "gender", "Fem"),
        ("Those books are old", "pron_type", "Dem"),
        ("The book was written by her", "voice", "Pass"),
        ("She slept", "tense", "Past"),
    ],
)
def test_feature_values(text, stat, expected):
    assert expected in getattr(MorphStats(text), stat)


def test_document_source(ms):
    """A Document of parse_document has the analyses of enMorph, as a string"""
    assert MorphStats(parse_document(TEXT)).tags == ms.tags


@pytest.mark.parametrize("source", [1, ["The", "cat"], None])
def test_source_type_error(source):
    with pytest.raises(SourceTypeError):
        MorphStats(source)


@pytest.mark.parametrize("source", ["", "   ", "?!...", get_document("?!..."), get_document("")])
def test_source_without_words(source):
    with pytest.raises(SourceError, match="no words"):
        MorphStats(source)


def test_source_without_annotation():
    with pytest.raises(SourceError, match="parts of speech"):
        MorphStats(get_document("The children play"))
    document = _annotated("The children play")
    document.set_columns(lemma=[None] * len(document.words))
    with pytest.raises(SourceError, match="no lemmas"):
        MorphStats(document)


def test_messages_of_a_subclass():
    class Translated(MorphStats):
        messages: ClassVar = {**MorphStats.messages, "no_lemmas": "Without lemmas"}

    document = _annotated("The children play")
    document.set_columns(lemma=[None] * len(document.words))
    with pytest.raises(SourceError, match=r"^Without lemmas$"):
        Translated(document)


def test_get_stats(ms, short):
    assert tuple(ms.get_stats()) == tuple(MORPHOLOGY_STATS_DESC)
    assert sum(ms.get_stats("pos")["pos"].values()) == len(ms.words)
    assert short.get_stats("number") == {"number": {None: 2, "Plur": 2}}
    assert short.get_stats("number", filter_none=True) == {"number": {"Plur": 2}}
    assert short.get_stats("number", flat=True) == {"number_Plur": 2}
    with pytest.raises(UnknownStatError, match="lemma"):
        short.get_stats("lemma")


def test_by_parts():
    frame = MorphStats.by_parts("The cat sleeps. It doesn't play.", kind="sentences")
    assert list(frame["pos_VERB"]) == [1, 1]
    assert list(frame["polarity_Neg"].fillna(0)) == [0, 1]


def test_explain_text(short):
    assert short.explain_text("pos", "mood", filter_none=True) == (
        ("The", {"pos": "DET"}),
        ("children", {"pos": "NOUN"}),
        ("play", {"pos": "VERB", "mood": "Ind"}),
        ("quietly", {"pos": "ADV"}),
    )


def test_markers(ms):
    # Finite: sleeps, play, 'd, gave, ca, Call, was; the other verb forms: read, find, written
    markers = ms.get_markers()
    assert tuple(markers) == tuple(MORPHOLOGY_MARKERS_DESC)
    assert markers["p_indicative"] == pytest.approx(4 / 7)
    assert markers["p_imperative"] == pytest.approx(1 / 7)
    assert markers["p_modal"] == pytest.approx(2 / 7)
    assert markers["p_infinitive"] == pytest.approx(2 / 10)
    assert markers["p_gerund"] == 0
    assert markers["p_participle"] == pytest.approx(1 / 10)
    assert markers["p_passive_participles"] == pytest.approx(1 / 10)
    assert markers["p_be"] == pytest.approx(1 / 10)
    assert markers["p_contracted"] == pytest.approx(2 / 10)
    # quickly of early and quickly
    assert markers["p_ly_adverbs"] == pytest.approx(1 / 2)


def test_markers_base():
    assert tuple(MORPHOLOGY_MARKERS_BASE) == tuple(MORPHOLOGY_MARKERS_DESC)


def test_markers_participles():
    """The participle of the perfect is not passive, one tagged as an adjective is no verb form"""
    markers = MorphStats("She has written a letter").get_markers()
    assert markers["p_participle"] == 0.5
    assert markers["p_passive_participles"] == 0
    assert MorphStats("The cup is broken and old").get_markers()["p_participle"] == 0


def test_markers_without_base():
    markers = MorphStats("The old white house").get_markers()
    assert all(isnan(value) for value in markers.values())


def test_is_modal():
    tree = get_tree(_annotated("I'd say she'll swim, but she won't. He had a will and a can."))
    assert [word.form for word in tree.words if is_modal(word)] == ["'d", "'ll", "wo"]
    with pytest.raises(SourceTypeError):
        is_modal("can")


def test_is_contracted():
    text = "It’s Ann's cat. She cannot sleep, so let's go. We're gonna win, aren't we? I do."
    tree = get_tree(_annotated(text))
    found = [word.form for word in tree.words if is_contracted(word)]
    assert found == ["’s", "let", "'re", "gon", "are"]


def test_print_stats(short, capsys):
    short.print_stats("pos")
    assert capsys.readouterr().out == (
        "-------------Part of speech-------------\n"
        "Determiner                    |    1     \n"
        "Noun                          |    1     \n"
        "Verb                          |    1     \n"
        "Adverb                        |    1     \n"
        "\n"
    )


def test_print_markers(short, capsys):
    short.print_markers()
    out = capsys.readouterr().out.splitlines()
    assert [part.strip() for part in out[0].split("|")] == ["Marker", "Value"]
    assert out[2].split("|")[0].strip() == "Indicative among the finite forms"
    assert [part.strip() for part in out[-1].split("|")] == [
        "Adverbs in -ly among the adverbs",
        "1.00",
    ]


def test_analyze_of_another_source(short):
    """analyze parses a string and leaves the statistics of the object as they are"""
    lemmas, pos = short.lemmas, short.pos
    assert [word.word for word in short.analyze("The dog barks.")] == ["The", "dog", "barks"]
    assert (short.lemmas, short.pos) == (lemmas, pos)
    assert short.get_markers() == MorphStats(" ".join(short.words)).get_markers()
