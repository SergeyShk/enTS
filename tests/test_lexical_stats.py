import unicodedata
from collections import Counter
from math import isnan, log2, log10

import numpy as np
import pytest

from ents import LexicalStats
from ents.constants import LEXICAL_STATS_DESC
from ents.datasets import FreqDict
from ents.exceptions import DatasetNotFoundError, ParameterError, SourceError, SourceTypeError
from ents.lexical_stats import (
    FREQUENCY_BANDS,
    _dictionary_lemma,
    calc_surprisal,
    get_rank,
    is_abbreviation,
    load_top_lemmas,
)
from ents.utils import get_document, get_tree, parse_document

TEXT = "The cat was sitting at the window and watching the birds"
LEMMAS = ("the", "cat", "be", "sit", "at", "the", "window", "and", "watch", "the", "bird")
CONTENT = ("cat", "sit", "window", "watch", "bird")


@pytest.fixture(scope="module")
def ls(freq_dict):
    return LexicalStats(TEXT, freq_dict=freq_dict)


def test_words_and_lemmas(ls):
    assert ls.words == tuple(TEXT.split())
    assert ls.lemmas == ls.keys == LEMMAS
    assert (ls.n_words, ls.n_content_words) == (11, 5)
    assert ls.lexical_density == pytest.approx(5 / 11)
    assert ls.ranks == tuple(get_rank(lemma) for lemma in LEMMAS)
    assert ls.ranks[:2] == (1, 2223)


def test_frequency(ls, freq_dict):
    entries = [freq_dict.lookup(lemma) for lemma in LEMMAS]
    content = [freq_dict.lookup(lemma) for lemma in CONTENT]
    assert ls.entries == tuple(entries)
    assert (ls.n_found, ls.coverage) == (11, 1)
    assert ls.mean_ipm == pytest.approx(sum(e.ipm for e in entries) / 11)
    assert ls.mean_ipm_content == pytest.approx(sum(e.ipm for e in content) / 5)
    assert ls.mean_log_ipm == pytest.approx(sum(log10(e.ipm) for e in entries) / 11)
    assert ls.mean_log_ipm_content == pytest.approx(sum(log10(e.ipm) for e in content) / 5)
    assert ls.mean_range == 40
    assert ls.mean_dispersion == pytest.approx(sum(e.dispersion for e in entries) / 11)


def test_surprisal(ls, freq_dict):
    expected = sum(-log2(freq_dict.ipm(lemma) / 1_000_000) for lemma in LEMMAS) / 11
    assert ls.surprisal == pytest.approx(expected)
    assert ls.perplexity == pytest.approx(2**expected)
    assert calc_surprisal(["cat"], freq_dict) == pytest.approx(-log2(46.59 / 1_000_000))
    floor = freq_dict.min_ipm
    assert calc_surprisal(["felinologist"], freq_dict) == pytest.approx(-log2(floor / 1_000_000))
    assert isnan(calc_surprisal([], freq_dict))
    with pytest.raises(SourceTypeError):
        calc_surprisal(["cat"], {"cat": 5.0})


def test_contractions(freq_dict):
    """Both words of a contraction reach the lemmas the dictionary counts"""
    ls = LexicalStats("I can’t say it's John's, we won't. They're gonna go.", freq_dict=freq_dict)
    assert ls.lemmas == (
        *("i", "can", "not", "say", "it", "be", "john", "'s", "we", "will", "not"),
        *("they", "be", "go", "to", "go"),
    )
    assert ls.coverage == 1
    # The only word beyond the top is the name
    assert ls.p_beyond_top10000 == pytest.approx(1 / 16)


def test_short_words(freq_dict):
    """A word of three letters is in a band, one of two out of the list is in none"""
    ls = LexicalStats("The gnu ate the ivy.", freq_dict=freq_dict)
    assert (ls.p_beyond_top10000, ls.p_abbreviations) == (pytest.approx(1 / 5), 0)


def test_proper_nouns(freq_dict):
    """A proper noun is looked up by its form, then by its lemma; the bands take the form"""
    ls = LexicalStats("The United States and Los Angeles", freq_dict=freq_dict)
    assert ls.lemmas == ("the", "united", "states", "and", "los", "angeles")
    assert ls.keys == ("the", "united", "state", "and", "los", "angeles")
    assert ls.entries[2] == freq_dict.lookup("state")
    assert ls.ranks[2] is None
    assert ls.p_proper_nouns == pytest.approx(ls.proper.count(True) / 6)
    ls.analyze("The cat sleeps")
    assert ls.keys[2] == "state"


def test_text_in_nfd(freq_dict):
    """A text in NFD reaches the dictionary and the ranks in NFC (fold_form)"""
    text = "The café opened"
    ls = LexicalStats(unicodedata.normalize("NFD", text), freq_dict=freq_dict)
    assert ls.get_stats() == LexicalStats(text, freq_dict=freq_dict).get_stats()
    assert get_rank(unicodedata.normalize("NFD", "café")) == get_rank("café")


def test_participles(freq_dict):
    """A participle that enMorph takes for an adjective reaches the verb the dictionary counts"""
    ls = LexicalStats("The cats are gone. The work is done. She was pleased.", freq_dict=freq_dict)
    assert [ls.lemmas[i] for i in (3, 7, 10)] == ["go", "do", "pleased"]
    assert None not in ls.ranks
    # The verb is out of the list too
    assert _dictionary_lemma("tousled", "ADJ") == "tousled"
    assert _dictionary_lemma("inning", "NOUN") == "inning"


def test_pronouns(freq_dict):
    ls = LexicalStats("She saw her cat, and the cat was hers.", freq_dict=freq_dict)
    assert ls.lemmas.count("she") == 3


def test_abbreviations(freq_dict):
    text = "Mr. Smith met J. Lee of the U.S. Army at 5 p.m. in Washington, D.C. NASA left, etc."
    ls = LexicalStats(text, freq_dict=freq_dict)
    found = [ls.words[i] for i, word in enumerate(ls.analyze(text)) if word.abbreviation]
    assert found[:4] == ["Mr.", "J.", "U.S.", "p.m."]
    assert found[-1] == "etc"
    assert "NASA" not in found
    assert ls.p_abbreviations == pytest.approx(len(found) / ls.n_words)
    keys = dict(zip(ls.words, ls.keys, strict=True))
    assert [keys[word] for word in ("Mr.", "J.", "U.S.", "p.m.")] == ["mr", "j.", "u.s", "p.m"]
    assert not is_abbreviation(get_tree(parse_document("...")).words[0])
    # Without a period next to it, etc is no abbreviation
    tree = get_tree(parse_document("Lt. Lee left, etc . We left, etc! They left, etc"))
    assert [word.form for word in tree.words if is_abbreviation(word)] == ["Lt."]
    with pytest.raises(SourceTypeError):
        is_abbreviation("Mr.")


def test_bands_without_abbreviations_and_letters():
    """An abbreviation with periods and one or two letters out of the list are in no band and
    not in the whole, so Pedro is the only word of nine beyond the top"""
    ls = LexicalStats("Mr. J. Pedro saw the cats of the house x at 5 PM.")
    assert ls.n_words == 12
    assert ls.p_beyond_top10000 == pytest.approx(1 / 8)
    assert ls.band_coverage(unique=True)[10000] == pytest.approx(6 / 7)


def test_numbers_are_no_words(freq_dict):
    ls = LexicalStats("In 2020 the 3rd cat ate 1,500 birds", freq_dict=freq_dict)
    assert ls.words == ("In", "the", "cat", "ate", "birds")
    # The number of an item
    assert LexicalStats("1. The cat\n2. The dog", freq_dict=freq_dict).n_words == 4
    with pytest.raises(SourceError):
        LexicalStats("2020, 3rd, 5.5", freq_dict=freq_dict)


def test_sources(ls, freq_dict):
    assert LexicalStats(parse_document(TEXT), freq_dict=freq_dict).get_stats() == ls.get_stats()
    document = get_document("The cat sleeps")
    document.set_columns(upos=["DET", "PROPN", "VERB"])
    assert LexicalStats(document).p_proper_nouns == 1 / 3
    for source in (666, ["a", "b"], {"a": "b"}):
        with pytest.raises(SourceTypeError):
            LexicalStats(source, freq_dict=freq_dict)
    for source in ("", "   ", "?!", "+ _"):
        with pytest.raises(SourceError):
            LexicalStats(source, freq_dict=freq_dict)
    with pytest.raises(SourceTypeError):
        LexicalStats(TEXT, freq_dict="x")


def test_without_the_dictionary(tmp_path):
    ls = LexicalStats(TEXT, freq_dict=FreqDict(data_dir=tmp_path))
    assert ls.p_top1000 == pytest.approx(9 / 11)
    assert ls.lexical_density == pytest.approx(5 / 11)
    with pytest.raises(DatasetNotFoundError):
        _ = ls.coverage
    with pytest.raises(DatasetNotFoundError):
        ls.get_stats()


def test_no_word_in_the_bands(freq_dict):
    ls = LexicalStats("Mr. J. U.S.", freq_dict=freq_dict)
    assert np.isnan([ls.p_top1000, ls.p_beyond_top10000]).all()


def test_default_dictionary(monkeypatch, freq_dict):
    monkeypatch.setattr(LexicalStats, "freq_dict_class", staticmethod(lambda: freq_dict))
    assert LexicalStats(TEXT).freq_dict is freq_dict


def test_bands(ls):
    ranks = [get_rank(lemma) for lemma in LEMMAS]
    for band in FREQUENCY_BANDS:
        expected = sum(1 for rank in ranks if rank and rank <= band) / 11
        assert getattr(ls, f"p_top{band}") == pytest.approx(expected)
    assert ls.p_beyond_top10000 == pytest.approx(1 - ls.p_top10000)
    assert ls.band_coverage(bands=iter((1, 2223))) == {1: 3 / 11, 2223: 1}
    assert ls.band_coverage(unique=True)[1000] == pytest.approx(7 / 9)
    for bands in ((0,), (10_001,), 100, None, (100.5,)):
        with pytest.raises(ParameterError):
            ls.band_coverage(bands=bands)


def test_top_lemmas():
    ranks = load_top_lemmas()
    assert len(ranks) == 10_000
    assert list(ranks)[:5] == ["the", "of", "be", "and", "to"]
    assert get_rank("The") == 1
    for lemma in ("london", "km", "xix", "b", "mr", "ofthe"):
        assert get_rank(lemma) is None, lemma
    for lemma in ("a", "i", "'s", "ox", "mix", "tv", "university", "national", "march"):
        assert get_rank(lemma) is not None, lemma
    with pytest.raises(SourceTypeError):
        get_rank(5)


def test_top_lemmas_follow_the_dictionary(freq_dict):
    """The list is built with the archive: its lemmas go by the frequency without the names"""
    ipm = Counter()
    for record in freq_dict:
        if record["pos"] != "PROPN":
            ipm[record["lemma"]] += record["ipm"]
    frequencies = [round(ipm[lemma], 2) for lemma in load_top_lemmas()]
    assert frequencies == sorted(frequencies, reverse=True)


def test_get_stats(ls, capsys):
    assert list(ls.get_stats()) == list(LEXICAL_STATS_DESC)
    ls.print_stats()
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == len(LEXICAL_STATS_DESC) + 2
    assert lines[2].startswith("Share of words found in the frequency dictionary")


def test_by_parts(freq_dict):
    table = LexicalStats.by_parts("The cat sleeps. The dog barks.", freq_dict=freq_dict)
    assert list(table["coverage"]) == [1, 1]
