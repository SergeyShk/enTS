import numpy as np
import pytest

from ents import WordsExtractor
from ents.constants import FUNCTION_UD_POS
from ents.corpus import function_words_profile
from ents.exceptions import SourceError, SourceTypeError
from ents.utils import get_document, parse_document

TEXT = "The cat didn't sleep in the house, and she saw it."


def test_function_words_profile():
    """The words of a contraction are apart, punctuation is not counted"""
    profile = function_words_profile(parse_document(TEXT))
    assert list(profile) == list(FUNCTION_UD_POS)
    # The cat did n't sleep in the house and she saw it
    assert profile == {
        "ADP": 1 / 12,
        "CCONJ": 1 / 12,
        "SCONJ": 0,
        "PART": 1 / 12,
        "PRON": 2 / 12,
        "DET": 2 / 12,
        "INTJ": 0,
    }


def test_function_words_profile_untagged():
    """The words of a list and an untagged Document get the parts of speech of enMorph"""
    profile = function_words_profile(parse_document(TEXT))
    document = get_document(TEXT)
    assert function_words_profile(document) == profile
    assert not any(document.column("upos"))
    words = WordsExtractor().extract(TEXT)
    assert function_words_profile(words) == profile
    assert function_words_profile(np.array(words)) == profile
    assert function_words_profile([*words[:3], " ", ",", "", *words[3:]]) == profile


def test_function_words_profile_own_tags():
    document = get_document("The cat sleeps")
    document.set_columns(upos=["PRON", "NOUN", "VERB"])
    assert function_words_profile(document)["PRON"] == 1 / 3


def test_function_words_profile_possessive():
    """The 's of a possessive in a list is a particle, as in a text"""
    text = "Mary's cat is on the table. Tom's dog is under the chair."
    profile = function_words_profile(WordsExtractor().extract(text))
    assert profile["PART"] == 2 / 14
    assert profile == function_words_profile(parse_document(text))


@pytest.mark.parametrize("source", [[",", "-"], [], get_document("?!")])
def test_function_words_profile_without_words(source):
    with pytest.raises(SourceError, match="no words"):
        function_words_profile(source)


def test_function_words_profile_type():
    with pytest.raises(SourceTypeError):
        function_words_profile(TEXT)
