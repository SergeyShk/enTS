import unicodedata
from math import e, isnan, log10

import pytest
from anyts.constants import DIVERSITY_STATS_DESC

from ents import DiversityStats, WordsExtractor
from ents.diversity_stats import (
    WindowStats,
    calc_burstiness,
    calc_dugast_k,
    calc_mamtld,
    calc_mattr,
    calc_msttr,
    calc_mtld,
    calc_mttr,
    calc_orlov_z,
)
from ents.exceptions import ParameterError, SourceError, SourceTypeError
from ents.utils import get_document

TEXT = (
    "Thesauri are a special class of lexicographic resources that are characterized by"
    " the following features: the completeness of the meanings of the vocabulary of a language"
    " or of some of its segments; the thematic, or ideographic, ordering of the meanings"
    " of the words. The difference between thesauri and formal ontologies consists in"
    " the way out into the sphere of lexical meanings, in the establishment of"
    " relations not only between the meanings and the words that express them, but also"
    " between the meanings themselves (the registration of various semantic relations within"
    " the dictionary)."
)
RHYME_TEXT = (
    "Whether the weather be cold, or whether the weather be hot, we'll weather the weather,"
    " whatever the weather, whether we like it or not"
)
# 24 words, 13 lexemes, frequency spectrum {1: 8, 2: 2, 3: 1, 4: 1, 5: 1}
rhyme = (
    "whether", "the", "weather", "be", "cold", "or", "whether", "the", "weather", "be", "hot",
    "we'll", "weather", "the", "weather", "whatever", "the", "weather", "whether", "we", "like",
    "it", "or", "not",
)  # fmt: skip


@pytest.fixture(scope="module")
def ds():
    return DiversityStats(TEXT)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"mattr_window_len": 0},
        {"mtld_threshold": 0},
        {"mtld_threshold": 1},
        {"mtld_min_len": -1},
        {"hdd_sample_size": 0},
        {"log_base": 1},
    ],
)
def test_init_params_error(kwargs):
    with pytest.raises(ParameterError):
        DiversityStats(TEXT, **kwargs)


def test_init_params():
    ds = DiversityStats(TEXT, mattr_window_len=20, mtld_threshold=0.9, mtld_min_len=5, log_base=e)
    assert ds.mattr == pytest.approx(calc_mattr(ds.words, window_len=20))
    assert ds.msttr == pytest.approx(calc_msttr(ds.words, segment_len=20))
    assert ds.mtld == pytest.approx(calc_mtld(ds.words, min_len=5, threshold=0.9))
    assert ds.mttr == pytest.approx(calc_mttr(ds.words, base=e))
    assert ds.mttr != pytest.approx(calc_mttr(ds.words))
    assert ds.dugast_k == pytest.approx(calc_dugast_k(ds.words, base=e))


def test_init_value_error():
    with pytest.raises(SourceError):
        DiversityStats("+ _")


@pytest.mark.parametrize("text", [666, ["a", "b"], {"a": "b"}])
def test_init_type_error(text):
    with pytest.raises(SourceTypeError):
        DiversityStats(text)


def test_init_extractor_type_error():
    with pytest.raises(SourceTypeError, match="must be a WordsExtractor"):
        DiversityStats(TEXT, words_extractor="words")


def test_init_params_checked_first():
    with pytest.raises(ParameterError):
        DiversityStats("+ _", mattr_window_len=0)


def test_init_document_lowercase():
    document = get_document(RHYME_TEXT)
    assert DiversityStats(document).words == DiversityStats(RHYME_TEXT).words == rhyme
    assert DiversityStats(document).ttr == DiversityStats(RHYME_TEXT).ttr == pytest.approx(13 / 24)


def test_init_byte_order_mark():
    """The words of a string and of its Document are the same with a byte order mark"""
    text = "﻿" + RHYME_TEXT
    assert DiversityStats(text).words == DiversityStats(get_document(text)).words == rhyme


def test_init_contractions():
    """A contraction is one lexeme, apart from the words it contracts"""
    ds = DiversityStats("I don't know if I do. Don't ask.")
    assert ds.words == ("i", "don't", "know", "if", "i", "do", "don't", "ask")


def test_init_extractor_lowercase():
    """Words are lower-cased whatever the extractor, so the metrics stay case-insensitive"""
    text = "Thesauri are a special class. THESAURI are A class."
    default = DiversityStats(text)
    custom = DiversityStats(text, words_extractor=WordsExtractor())
    assert custom.words == default.words
    assert custom.ttr == default.ttr == pytest.approx(5 / 9)


def test_init_document_with_extractor():
    """A given extractor is applied to the text of a Document instead of its tokens"""
    document = get_document(RHYME_TEXT)
    extractor = WordsExtractor(stopwords=["the", "whether"])
    assert (
        DiversityStats(document, words_extractor=extractor).words
        == DiversityStats(RHYME_TEXT, words_extractor=extractor).words
    )
    assert "the" not in DiversityStats(document, words_extractor=extractor).words


def test_custom_words_extractor():
    extractor = WordsExtractor(lowercase=True, stopwords=["the", "whether"])
    ds = DiversityStats(RHYME_TEXT, words_extractor=extractor)
    assert ds.words == tuple(word for word in rhyme if word not in ("the", "whether"))
    assert ds.ttr == pytest.approx(11 / 17)


def test_words(ds):
    assert len(ds.words) == 92
    assert len(set(ds.words)) == 52
    assert ds.frequency_spectrum == {1: 39, 2: 9, 3: 1, 5: 1, 11: 1, 16: 1}


def test_values(ds):
    assert ds.ttr == pytest.approx(52 / 92)
    assert ds.sttr == pytest.approx(log10(log10(52)) / log10(log10(92)))
    assert ds.mattr == pytest.approx(0.6209302325581397)
    assert ds.msttr == pytest.approx(0.62)
    assert ds.mtld == pytest.approx(23.450032688895114)
    assert ds.mamtld == pytest.approx(19.87769784172662)
    assert ds.mtldw == pytest.approx(23.141304347826086)
    assert ds.heaps_beta == pytest.approx(0.8095780925791531)


def test_single_word_nan():
    ds = DiversityStats("word")
    for stat in ("simpson_index", "inverse_simpson_index", "gini_simpson_index", "hapax_index"):
        assert isnan(getattr(ds, stat))


def test_windowed_rhyme():
    ds = DiversityStats(RHYME_TEXT)
    stats = ds.windowed("ttr", window_len=5)
    assert stats == WindowStats(
        pytest.approx(0.95),
        pytest.approx(0.1),
        pytest.approx(0.7908776847358145),
        pytest.approx(1.1091223152641854),
        4,
    )
    assert ds.windowed("ttr", window_len=5, step=2).n_windows == 10


def test_text_in_nfd():
    """A text in NFD gives the lexemes of the text in NFC (fold_form)"""
    text = "The café was naïve, and the café was full."
    nfd = unicodedata.normalize("NFD", text)
    for extractor in (None, WordsExtractor()):
        nfd_stats = DiversityStats(nfd, words_extractor=extractor)
        nfc_stats = DiversityStats(text, words_extractor=extractor)
        assert nfd_stats.words == nfc_stats.words
        assert nfd_stats.get_stats() == pytest.approx(nfc_stats.get_stats(), nan_ok=True)


def test_get_stats(ds):
    stats = ds.get_stats()
    assert list(stats) == list(DIVERSITY_STATS_DESC)
    for key in DIVERSITY_STATS_DESC:
        assert stats[key] == pytest.approx(getattr(ds, key), nan_ok=True)


def test_print_stats(capsys, ds):
    ds.print_stats()
    captured = capsys.readouterr()
    assert captured.out.count("|") == len(DIVERSITY_STATS_DESC) + 1
    assert "Yule's characteristic K" in captured.out


def test_orlov_z_and_burstiness(ds):
    """Orlov's Z and the burstiness of the core over the lower-cased words"""
    words = list(ds.words)
    assert ds.orlov_z == pytest.approx(2538.140335467819)
    assert ds.orlov_z == calc_orlov_z(words)
    # the, of and meanings occur five times or more
    assert ds.burstiness == pytest.approx(-0.2984483983805055)
    assert ds.burstiness == calc_burstiness(words)
    assert isnan(DiversityStats("The cat sleeps on the mat.").burstiness)
    assert DiversityStats("yes no yes no yes no yes no yes no").burstiness == -1.0


def test_mamtld_step(ds):
    """The moving average of MTLD over every step-th window: step 1 is the metric of the class"""
    words = list(ds.words)
    assert calc_mamtld(words, step=1) == ds.mamtld
    assert calc_mamtld(words, step=5) != ds.mamtld


def test_document_source():
    text = "The cat sleeps in the house. The dog sleeps in the street."
    assert DiversityStats(get_document(text)).get_stats() == pytest.approx(
        DiversityStats(text).get_stats(), nan_ok=True
    )
