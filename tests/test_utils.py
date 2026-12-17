import pytest

from ents.exceptions import SourceTypeError
from ents.utils import iter_text_sents, iter_text_words, iter_tokens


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
