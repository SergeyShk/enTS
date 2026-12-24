from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Sequence
from functools import lru_cache
from itertools import chain, pairwise
from typing import TYPE_CHECKING

import anyts.phon_stats
from anyts.constants import PHON_WINDOW_LEN
from anyts.phon_stats import (
    calc_repetition_index,
    check_params as check_params,
    consonant_clusters,
)
from anyts.utils import check_word, check_words, shannon_entropy

from .constants import SONORANT_SOUNDS, SOUNDS, VOICED_SOUNDS, VOICELESS_SOUNDS, VOWEL_SOUNDS
from .syllables import _divide, _key, syllabify
from .utils import get_document

if TYPE_CHECKING:
    from anyseg import Document

CONSONANT_SOUNDS = SONORANT_SOUNDS | VOICED_SOUNDS | VOICELESS_SOUNDS
CACHE_SIZE = 1 << 16


class PhonStats(anyts.phon_stats.PhonStats):
    """
    Class for computing the phonetic statistics of a text

    Description:
        Extends the PhonStats of the anyTS core with the sounds of English: the
        statistics are counted over the sounds of the American pronunciation
        (transcribe), not the letters. A hiatus is two vowels in a row in
        a word (calc_hiatus). A text without sounds (numbers) has every share
        and ratio undefined (nan), a text without consonants the share of the
        heavy clusters

    Example:
        >>> from ents import PhonStats
        >>> ps = PhonStats("Peter Piper picked a peck of pickled peppers")
        >>> ps.n_vowels, ps.n_consonants, ps.p_voiceless
        (12, 20, 0.40625)
        >>> ps.sounds[0], ps.syllables[0]
        (('p', 'i', 't', 'ə', 'r'), ('pe', 'ter'))

    Arguments:
        source (str|Document): Data source (a string or a Document)
        words_extractor (WordsExtractor): Word extraction tool; for a Document it is applied
            to its text
        window_len (int): Window in words for the alliteration and the assonance

    Attributes:
        words (tuple[str]): Tuple of the extracted words folded by fold_form
        window_len (int): Window in words for the alliteration and the assonance
        syllables (tuple[tuple[str, ...], ...]): Tuple of the written syllables of every word
        sounds (tuple[tuple[str, ...], ...]): Tuple of the sounds of every word
        n_vowels (int): Number of vowels
        n_consonants (int): Number of consonants
        n_sonorants (int): Number of sonorant consonants
        n_voiced (int): Number of voiced obstruents
        n_voiceless (int): Number of voiceless obstruents
        c_clusters (dict[int, int]): Distribution of the consonant clusters by length
        c_syllable_patterns (dict[str, int]): Distribution of the syllables by CV pattern
        p_vowels (float): Share of vowels among the sounds
        p_sonorants (float): Share of sonorant consonants among the sounds
        p_voiced (float): Share of voiced obstruents among the sounds
        p_voiceless (float): Share of voiceless obstruents among the sounds
        consonant_vowel_ratio (float): Ratio of consonants to vowels
        p_heavy_clusters (float): Share of the clusters of 3 consonants or more
        hiatuses_per_word (float): Hiatuses per word
        p_junction_hiatus (float): Share of the junctions of words with a vowel on both sides
            (the apple)
        p_junction_clusters (float): Share of the junctions of words with four consonants
            or more in a row (next street)
        cv_entropy (float): Entropy of the CV patterns of the words in bits
        hardness (float): Hardness - ratio of the voiceless obstruents to the
            vowels and the sonorants
        alliteration (float): Alliteration index
        assonance (float): Assonance index
        p_open_syllables (float): Share of open syllables
        mean_syllable_len (float): Mean length of a syllable in sounds

    Methods:
        describe: Reading of a statistic by its scale, None for every statistic
        get_stats: Getting the computed phonetic statistics of the text
        to_dataframe: Getting the statistics as a table of one row
        by_parts: Getting the statistics of every sentence, line or paragraph
        print_stats: Printing the computed phonetic statistics with descriptions

    Raises:
        SourceTypeError: If the source is neither a string nor a Document, or the
            extractor is not a WordsExtractor
        SourceError: If the source has no words
        ParameterError: If the window is not an integer or is below 2
    """

    vowels = VOWEL_SOUNDS
    sonorants = SONORANT_SOUNDS
    voiced = VOICED_SOUNDS
    voiceless = VOICELESS_SOUNDS

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg (ents.utils.get_document)"""
        return get_document(source)

    def transcribe(self, word: str) -> tuple[str, ...]:
        """Sounds of a word by the pronouncing dictionary (transcribe)"""
        return transcribe(word)

    def syllabify(self, word: str) -> list[str]:
        """Syllables of a word (ents.syllables.syllabify)"""
        return syllabify(word)

    def syllable_sounds(self, word: str) -> tuple[tuple[str, ...], ...]:
        """Sounds of every syllable (syllable_sounds)"""
        return syllable_sounds(word)

    def word_hiatus(self, word: str) -> int:
        """Hiatuses of a word (calc_hiatus)"""
        return _word_hiatus(word)


def transcribe(word: str) -> tuple[str, ...]:
    """
    Transcribing a word into its sounds

    Description:
        The first pronunciation of the word in the CMU Pronouncing Dictionary,
        American, in the symbols of the IPA. A vowel without stress is ə where
        a stressed one is ʌ (sofa, cut), and the vowel of bird and water is two
        sounds, ɜ r and ə r. A word missing from the dictionary is read by its
        parts, as count_syllables counts it, and the letters of an unknown part
        by the rules learned from the dictionary (ents.letter_sounds).
        The digits and the words without a vowel letter (hmpf) have no sounds

    References:
        The CMU Pronouncing Dictionary. Carnegie Mellon University.
        https://github.com/cmusphinx/cmudict

    Arguments:
        word (str): Word

    Returns:
        tuple[str]: Sounds of the word

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ents.phon_stats import transcribe
        >>> transcribe("thought"), transcribe("water"), transcribe("joyful")
        (('θ', 'ɔ', 't'), ('w', 'ɔ', 't', 'ə', 'r'), ('dʒ', 'ɔɪ', 'f', 'ə', 'l'))
    """
    return tuple(chain.from_iterable(syllable_sounds(word)))


def syllable_sounds(word: str) -> tuple[tuple[str, ...], ...]:
    """
    Getting the sounds of every syllable of a word

    Description:
        The sounds of transcribe divided as syllabify divides the word; one of
        the letters of a doubled consonant is silent, so hap-py is hæp-i

    Arguments:
        word (str): Word

    Returns:
        tuple[tuple[str, ...], ...]: Sounds of the syllables

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ents.phon_stats import syllable_sounds
        >>> syllable_sounds("happy"), syllable_sounds("director")
        ((('h', 'æ', 'p'), ('i',)), (('d', 'ə'), ('r', 'ɛ', 'k'), ('t', 'ə', 'r')))
    """
    check_word(word)
    return _syllable_sounds(_key(word))


@lru_cache(maxsize=CACHE_SIZE)
def _syllable_sounds(key: str) -> tuple[tuple[str, ...], ...]:
    """Sounds of every syllable of a lower-cased word - see syllable_sounds"""
    return _hear(_divide(key))


def _hear(divided: Iterable[tuple[str, Sequence[str]]]) -> tuple[tuple[str, ...], ...]:
    """Sounds in the IPA of the syllables of a word"""
    syllables: list[list[str]] = []
    last = ""
    for written, phones in divided:
        sounds = [sound for phone in phones for sound in _sounds(phone)]
        # The r of ER begins a syllable with a stressed vowel: di-rec-tor, but cov-er-up
        if last.startswith("ER") and phones[0][-1] in "12" and written[:1] in ("r", ""):
            sounds.insert(0, syllables[-1].pop())
        syllables.append(sounds)
        last = phones[-1]
    return tuple(map(tuple, syllables))


def _sounds(phone: str) -> tuple[str, ...]:
    """The sounds of a phone of ARPAbet, two of ER"""
    name = phone.rstrip("012")
    sound = SOUNDS["AX" if phone in ("AH0", "ER0") else name]
    return (sound, "r") if name == "ER" else (sound,)


def cv_pattern(word: str) -> str:
    """
    Getting the CV pattern of a word

    Description:
        The vowels are written V and the consonants C, over the sounds of the
        transcription (transcribe): thought is CVC, box is CVCC

    Arguments:
        word (str): Word

    Returns:
        str: CV pattern

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ents.phon_stats import cv_pattern
        >>> cv_pattern("queue"), cv_pattern("strengths")
        ('CCV', 'CCCVCCCC')
    """
    return anyts.phon_stats.cv_pattern(transcribe(word), VOWEL_SOUNDS, CONSONANT_SOUNDS)


def is_open_syllable(sounds: Sequence[str]) -> bool:
    """
    Checking whether a syllable is open

    Description:
        An open syllable ends in a vowel, as the first one of ta-ble. The
        syllable is given by its sounds: its letters alone do not tell how the
        word reads them

    Arguments:
        sounds (list[str]): Sounds of the syllable, one of syllable_sounds

    Returns:
        bool: Result of the check

    Raises:
        SourceTypeError: If the sounds are not a list of strings

    Example:
        >>> from ents.phon_stats import is_open_syllable, syllable_sounds
        >>> [is_open_syllable(sounds) for sounds in syllable_sounds("table")]
        [True, False]
    """
    check_words(sounds)
    return bool(sounds) and sounds[-1] in VOWEL_SOUNDS


def calc_consonant_clusters(text: Sequence[str]) -> dict[int, int]:
    """
    Computing the distribution of the consonant clusters by length

    Description:
        A cluster is a run of consonants inside a word, across the syllables,
        a single consonant included: country has k and n t r. The sounds count,
        not the letters: th and ng are one, x is two

    Arguments:
        text (list[str]): List of words

    Returns:
        dict[int, int]: Number of the clusters of every length

    Raises:
        SourceTypeError: If the words are not a list of strings

    Example:
        >>> from ents.phon_stats import calc_consonant_clusters
        >>> calc_consonant_clusters(["country", "thing", "extra"])
        {1: 3, 3: 1, 4: 1}
    """
    check_words(text)
    counter: Counter[int] = Counter()
    for word, count in Counter(text).items():
        for size in consonant_clusters(transcribe(word), CONSONANT_SOUNDS):
            counter[size] += count
    return dict(sorted(counter.items()))


def calc_hiatus(text: Sequence[str]) -> int:
    """
    Computing the number of hiatuses

    Description:
        A hiatus is two vowels in a row in a word: po-et, cre-ate, ra-di-o.
        A diphthong is one vowel (time), and an r parts the vowels of er-a

    Arguments:
        text (list[str]): List of words

    Returns:
        int: Number of hiatuses

    Raises:
        SourceTypeError: If the words are not a list of strings

    Example:
        >>> from ents.phon_stats import calc_hiatus
        >>> calc_hiatus(["poet", "radio", "time", "era"])
        2
    """
    check_words(text)
    return sum(_word_hiatus(word) * count for word, count in Counter(text).items())


def _word_hiatus(word: str) -> int:
    """Number of hiatuses of a word"""
    return sum(
        previous in VOWEL_SOUNDS and following in VOWEL_SOUNDS
        for previous, following in pairwise(transcribe(word))
    )


def calc_cv_entropy(text: Sequence[str]) -> float:
    """
    Computing the entropy of the CV patterns of the words

    Description:
        The Shannon entropy of the distribution of the words by CV pattern in
        bits: the higher it is, the more varied the phonetic shape of the words
        of the text. Words without sounds (numbers) are left out

    Arguments:
        text (list[str]): List of words

    Returns:
        float: Value of the entropy, nan if the text has no word with sounds

    Raises:
        SourceTypeError: If the words are not a list of strings
    """
    check_words(text)
    patterns: Counter[str] = Counter()
    for word, count in Counter(text).items():
        if pattern := cv_pattern(word):
            patterns[pattern] += count
    return shannon_entropy(patterns)


def calc_alliteration(text: Sequence[str], *, window_len: int = PHON_WINDOW_LEN) -> float:
    """
    Computing the alliteration index

    Description:
        The number of windows of window_len neighbouring words where a
        consonant occurs in two words or more, summed over the consonants, to
        the number expected if the words stood in random order
        (calc_repetition_index of anyts.phon_stats): about 1 - random
        repetitions, well above 1 - alliteration. The sounds count, not the
        letters: city and sun repeat s, city and cat do not repeat k

    Arguments:
        text (list[str]): List of words
        window_len (int): Window in words

    Returns:
        float: Value of the index, nan for a text shorter than the window or
            without a consonant shared by two words

    Raises:
        SourceTypeError: If the words are not a list of strings
        ParameterError: If the window is not an integer or is below 2
    """
    check_words(text)
    check_params(window_len)
    return calc_repetition_index(
        list(map(transcribe, text)), window_len, features=CONSONANT_SOUNDS
    )


def calc_assonance(text: Sequence[str], *, window_len: int = PHON_WINDOW_LEN) -> float:
    """
    Computing the assonance index

    Description:
        The index of calc_alliteration over the vowels, stressed or not: about
        1 - random repetitions, well above 1 - assonance

    Arguments:
        text (list[str]): List of words
        window_len (int): Window in words

    Returns:
        float: Value of the index, nan for a text shorter than the window or
            without a vowel shared by two words

    Raises:
        SourceTypeError: If the words are not a list of strings
        ParameterError: If the window is not an integer or is below 2
    """
    check_words(text)
    check_params(window_len)
    return calc_repetition_index(list(map(transcribe, text)), window_len, features=VOWEL_SOUNDS)
