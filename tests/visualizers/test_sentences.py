import numpy as np
import pandas as pd
import pytest

from ents import SentsExtractor, WordsExtractor
from ents.exceptions import ParameterError, SourceError, SourceTypeError
from ents.utils import get_document
from ents.visualizers import sentence_lengths, sentence_lengths_plot

text = (
    "The cat was at the window. It watched the birds, but the birds flew away. "
    "Asleep? Tomorrow it will be at the window again."
)


def test_sentence_lengths():
    assert sentence_lengths(text) == [6, 9, 1, 8]
    assert sentence_lengths(get_document(text)) == [6, 9, 1, 8]
    # A question in quotes before the words of the narrator stays in their sentence
    assert sentence_lengths('"Are you coming?" she asked. "Yes."') == [5, 1]
    assert sentence_lengths([3, 5, 2]) == [3, 5, 2]
    assert sentence_lengths(np.array([3, 5, 2])) == [3, 5, 2]
    assert sentence_lengths(pd.Series([3, 5, 2])) == [3, 5, 2]
    assert sentence_lengths(iter([3, 5])) == [3, 5]
    assert sentence_lengths("") == []
    assert sentence_lengths("?! ... !") == []
    with pytest.raises(SourceTypeError):
        sentence_lengths(["cat", "sleeps"])
    with pytest.raises(SourceTypeError):
        sentence_lengths(42)


def test_sentence_lengths_by_the_extractors():
    words = WordsExtractor(stopwords=["the", "at", "it"])
    assert sentence_lengths(text, words_extractor=words) == [3, 6, 1, 5]
    one_sentence = SentsExtractor(tokenizer=lambda text: [text])
    assert sentence_lengths(text, sents_extractor=one_sentence) == [24]
    with pytest.raises(SourceTypeError):
        sentence_lengths(text, words_extractor="x")


def test_sentence_lengths_plot():
    pytest.importorskip("matplotlib")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ax = sentence_lengths_plot(text, window=2)
    series, average = ax.get_lines()
    assert list(series.get_ydata()) == [6, 9, 1, 8]
    assert list(average.get_ydata()) == [7.5, 5.0, 4.5]
    assert ax.get_title() == "Sentence lengths"
    _, given = plt.subplots()
    assert sentence_lengths_plot([3, 5, 2], ax=given, inset=False) is given
    with pytest.raises(SourceError):
        sentence_lengths_plot("")
    with pytest.raises(ParameterError):
        sentence_lengths_plot(text, window=0)
    plt.close("all")
