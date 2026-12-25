"""Keywords against the frequency dictionary; the measures are those of the core"""

import unicodedata

import pytest

from ents import WordsExtractor
from ents.corpus import keyness
from ents.corpus.keyness import calc_log_likelihood
from ents.datasets import FreqDict
from ents.datasets.freq_dict import CORPUS_SIZE
from ents.exceptions import DatasetNotFoundError, ParameterError, SourceTypeError


def counts(target, reference, **params):
    return {keyword.word: keyword.freq_target for keyword in keyness(target, reference, **params)}


def test_word_forms(freq_dict):
    keywords = keyness(["Cats", "cat", "cats", "the", "felinologist", "window"], freq_dict)
    cat = next(keyword for keyword in keywords if keyword.word == "cat")
    reference = freq_dict.ipm("cat") * CORPUS_SIZE / 1e6
    assert cat.freq_target == 3
    assert cat.freq_reference == pytest.approx(reference)
    assert cat.g2 == pytest.approx(calc_log_likelihood(3, reference, 6, CORPUS_SIZE))
    # A word out of the dictionary gets the least frequency of the dictionary
    rare = next(keyword for keyword in keywords if keyword.word == "felinologist")
    assert rare.freq_reference == pytest.approx(freq_dict.min_ipm * CORPUS_SIZE / 1e6)


def test_frequencies(freq_dict):
    by_counts = keyness({"cats": 2, "cat": 1, "window": 1}, freq_dict)
    assert by_counts == keyness(["cats", "cats", "cat", "window"], freq_dict)


def test_words_without_context(freq_dict):
    """A word whose first lemma the dictionary hardly has takes the lemma of another analysis"""
    words = ["shorter", "sang", "utilized", "handwriting", "as", "ins", "felinologist"]
    assert set(counts(dict.fromkeys(words, 1), freq_dict)) == {
        *("short", "sing", "utilize", "handwriting", "as", "ins", "felinologist"),
    }
    # A form in -er or -ing with a row of its own and a name keep theirs
    assert set(counts({"gamer": 1, "volunteering": 1, "Jeffs": 1}, freq_dict)) == {
        *("gamer", "volunteering", "jeffs"),
    }
    # In any case, and as a proper noun of a text
    assert counts({"Shorter": 1, "shorter": 2}, freq_dict) == {"short": 3}
    assert counts("We eat at Thanksgiving.", freq_dict)["thanksgiving"] == 1


def test_participles_and_pronouns(freq_dict):
    """The lemmas of a text are those the dictionary counts"""
    assert counts("She said her cat was gone.", freq_dict)["she"] == 2
    assert counts("She said her cat was gone.", freq_dict)["go"] == 1
    assert counts(["she", "her", "Hers"], freq_dict, lemmatize=False) == {"she": 3}


def test_negative_keywords(freq_dict):
    keywords = keyness(["cat"] * 5, freq_dict, positive=False, top_n=3)
    assert [keyword.word for keyword in keywords] == ["the", "of", "be"]
    # The possessive of a list of words stays in its word
    assert "'s" not in counts(["Alice's", "cat"] * 5, freq_dict, positive=False)
    assert "'s" in counts("The cat sleeps.", freq_dict, positive=False)
    assert "'s" in counts(["Alice", "’s", "cat"] * 5, freq_dict, positive=False)
    # The least frequency is only an upper bound for a word out of the dictionary
    target = {"cat": 100_000_000, "felinologist": 1}
    assert "felinologist" not in counts(target, freq_dict, positive=False)


def test_context(freq_dict):
    """The words of a text or of a list take the lemma of their part of speech in context"""
    text = "The leaves are green. He leaves the house."
    assert counts(text, freq_dict)["leaf"] == counts(text, freq_dict)["leave"] == 1
    texts = [["The", "leaves", "are", "green"], ["He", "leaves", "the", "house"]]
    assert counts(texts, freq_dict) == counts(text, freq_dict)
    # Frequencies have no context: the key of the word alone
    assert counts({"leaves": 3}, freq_dict) == {"leave": 3}


def test_contractions(freq_dict):
    """A contraction is two words in a text and its first word in a list of words"""
    text = "Cats don’t bark."
    assert counts(text, freq_dict) == {"cat": 1, "do": 1, "not": 1, "bark": 1}
    words = ["Cats", "don’t", "bark"]
    assert counts(words, freq_dict) == {"cat": 1, "do": 1, "bark": 1}
    # Without the dictionary the words are those of WordsExtractor
    reference = ["dogs", "bark"]
    assert keyness(text, reference) == keyness(list(WordsExtractor().extract(text)), reference)


def test_proper_nouns(freq_dict):
    """The row of the name Adams goes to adam, the key of the word alone"""
    keyword = keyness("Mr. Adams met Adams.", freq_dict, top_n=1)[0]
    assert (keyword.word, keyword.freq_target) == ("adam", 2)
    assert keyword.freq_reference == pytest.approx(freq_dict.word_ipm["adam"] * CORPUS_SIZE / 1e6)


def test_lemmas(freq_dict):
    """A target of lemmas is looked up as it is, a name and an abbreviation by their own rows"""
    assert counts({"leaves": 1}, freq_dict) == {"leave": 1}
    assert counts(["Leaf", "2020"], freq_dict, lemmatize=False) == {"leaf": 1}
    lemmas = ["Mr.", "U.S.", "Adams", "O’Brien", "leave"]
    found = keyness(lemmas, freq_dict, lemmatize=False)
    assert {keyword.word: keyword.freq_reference for keyword in found} == {
        lemma: pytest.approx(freq_dict.ipm(lemma) * CORPUS_SIZE / 1e6)
        for lemma in ("mr", "u.s", "adams", "o'brien", "leave")
    }
    assert keyness("The cat.", freq_dict, lemmatize=False) == keyness(
        ["The", "cat"], freq_dict, lemmatize=False
    )


def test_words_of_the_dictionary(freq_dict):
    """The words the dictionary does not count do not count in the size of the target either"""
    words = ["Cat", "Mr.", "etc.", "2020", "well-known", "J.", "o[t]her"]
    keywords = keyness(words, freq_dict)
    assert {keyword.word for keyword in keywords} == {"cat", "mr", "etc"}
    assert sum(keyword.ipm_target for keyword in keywords) == pytest.approx(1e6)


def test_nfd(freq_dict):
    text = "The café of Zoë opened."
    assert keyness(unicodedata.normalize("NFD", text), freq_dict) == keyness(text, freq_dict)


def test_checks_before_the_dictionary(tmp_path):
    """Wrong parameters and targets fail before the frequency dictionary is read"""
    freq_dict = FreqDict(data_dir=tmp_path)
    for params in ({"measure": "tf_idf"}, {"top_n": 0}, {"min_freq": 1.5}, {"n": 2}, {"n": 0}):
        with pytest.raises(ParameterError):
            keyness(["cat"], freq_dict, **params)
    with pytest.raises(SourceTypeError):
        keyness(["the cat sleeps", "yes", "the dog barks"], freq_dict)
    with pytest.raises(DatasetNotFoundError):
        keyness(["cat"], freq_dict)
