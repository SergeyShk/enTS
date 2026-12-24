from __future__ import annotations

import re
from collections.abc import Mapping
from math import nan
from re import Pattern
from typing import TYPE_CHECKING

import anyts.basic_stats
from anyts.basic_stats import PUNCTUATION_MARKS as PUNCTUATION_MARKS, dash_pattern as dash_pattern
from anyts.constants import COMPLEX_SYL_FACTOR, LONG_WORD_LETTER_FACTOR
from anyts.utils import check_integer, safe_divide

from .exceptions import ParameterError
from .extractors import NUMBER_PATTERN, WordsExtractor
from .familiar_words import _count_unfamiliar_words
from .syllables import count_syllables
from .utils import get_document

if TYPE_CHECKING:
    from anyseg import Document

DASH_PATTERN = dash_pattern(conjunctions=("and", "or", "to"), hanging_before_comma=True)
# A curly apostrophe before a letter or a digit (don’t, ’90s) is the straight one of don't
_WORD_APOSTROPHE = re.compile(r"’(?=[^\W_])")


class BasicStats(anyts.basic_stats.BasicStats):
    """
    Class for computing the basic statistics of a text

    Example:
        >>> from ents import BasicStats
        >>> text = "There are three kinds of lies: lies, damned lies, and statistics"
        >>> bs = BasicStats(text)
        >>> bs.get_stats()
        {'c_letters': {2: 1, 3: 2, 4: 3, 5: 3, 6: 1, 10: 1},
         'c_syllables': {1: 10, 3: 1},
         'n_sents': 1,
         'n_words': 11,
         'n_unique_words': 9,
         'n_long_words': 1,
         'n_complex_words': 1,
         'n_simple_words': 10,
         'n_monosyllable_words': 10,
         'n_polysyllable_words': 1,
         'n_chars': 64,
         'n_letters': 51,
         'n_spaces': 10,
         'n_syllables': 13,
         'n_punctuations': 3,
         'letters_entropy': 2.41308843642575...,
         'syllables_entropy': 0.43949698692151...,
         'c_punctuations': {'comma': 2,
                            'period': 0,
                            'question': 0,
                            'exclamation': 0,
                            'ellipsis': 0,
                            'colon': 1,
                            'semicolon': 0,
                            'dash': 0,
                            'hyphen': 0,
                            'angle_quotes': 0,
                            'quotes': 0,
                            'parentheses': 0,
                            'other': 0}}

    Arguments:
        source (str|Document): Data source (a string or a Document)
        sents_extractor (SentsExtractor): Sentence extraction tool; if given,
            used on the text of a Document too
        words_extractor (WordsExtractor): Word extraction tool; if given,
            used on the text of a Document too
        normalize (bool): Compute the normalized statistics
        complex_syl_factor (int): Minimum number of syllables in a complex word
        long_word_letter_factor (int): Minimum number of letters in a long word
        filter_nums (bool): Leave out the numbers of NUMBER_PATTERN among the words (1990,
            3rd, 1990s)

    Attributes:
        n_numbers (int): Numbers left out of the words
        c_letters (dict[int, int]): Distribution of words by number of letters
        c_syllables (dict[int, int]): Distribution of words by number of syllables
        n_sents (int): Number of sentences containing words
        n_words (int): Number of words
        n_unique_words (int): Number of unique words
        n_long_words (int): Number of long words
        n_complex_words (int): Number of complex words
        n_simple_words (int): Number of simple words
        n_monosyllable_words (int): Number of monosyllabic words
        n_polysyllable_words (int): Number of polysyllabic words
        n_chars (int): Number of characters
        n_letters (int): Number of letters
        n_spaces (int): Number of spaces of Unicode and tabs
        n_syllables (int): Number of syllables
        n_punctuations (int): Number of punctuation marks
        letters_entropy (float): Shannon entropy in bits of the distribution of words by
            number of letters
        syllables_entropy (float): Shannon entropy in bits of the distribution of words by
            number of syllables
        c_punctuations (dict[str, int]): Distribution of punctuation marks by type
        p_unique_words (float): Normalized number of unique words
        p_long_words (float): Normalized number of long words
        p_complex_words (float): Normalized number of complex words
        p_simple_words (float): Normalized number of simple words
        p_monosyllable_words (float): Normalized number of monosyllabic words
        p_polysyllable_words (float): Normalized number of polysyllabic words
        p_letters (float): Normalized number of letters
        p_spaces (float): Normalized number of spaces
        p_punctuations (float): Normalized number of punctuation marks

    Methods:
        count_syllables: Counting the syllables of a word by the CMU Pronouncing Dictionary
        count_punctuations: Counting the punctuation marks of a text by type
        count_words_by_syllables: Number of words with at least the given number of syllables
        count_words_by_letters: Number of words with at least the given number of letters
        get_stats: Getting the computed statistics of the text
        by_parts: Getting the statistics of every sentence, line or paragraph
        print_stats: Printing the computed statistics of the text with descriptions

    Raises:
        SourceTypeError: If the source is neither a string nor a Document, or an
            extractor is of another type
        SourceError: If the source has no words
        ParameterError: If a factor is not an integer or is below one, or normalize or
            filter_nums is not a bool
    """

    number_pattern = NUMBER_PATTERN

    def __init__(
        self,
        source: str | Document,
        *,
        sents_extractor: anyts.SentsExtractor | None = None,
        words_extractor: anyts.WordsExtractor | None = None,
        normalize: bool = False,
        complex_syl_factor: int = COMPLEX_SYL_FACTOR,
        long_word_letter_factor: int = LONG_WORD_LETTER_FACTOR,
        filter_nums: bool = False,
    ):
        super().__init__(
            source,
            sents_extractor=sents_extractor,
            words_extractor=words_extractor,
            normalize=normalize,
            complex_syl_factor=complex_syl_factor,
            long_word_letter_factor=long_word_letter_factor,
            filter_nums=filter_nums,
        )
        # For ReadabilityStats: a string is analyzed on demand, a Document is not kept
        self._unfamiliar_words = (
            source if isinstance(source, str) else _count_unfamiliar_words(source)
        )

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg (ents.utils.get_document)"""
        return get_document(source)

    def count_syllables(self, word: str) -> int:
        """
        Counting the syllables of a word by the CMU Pronouncing Dictionary

        Arguments:
            word (str): Word

        Returns:
            int: Number of syllables

        Raises:
            SourceTypeError: If the word is not a string
        """
        return count_syllables(word)

    def count_punctuations(self, text: str) -> dict[str, int]:
        """
        Counting the punctuation marks of a text by type (count_punctuations)

        Arguments:
            text (str): Text string

        Returns:
            dict[str, int]: Number of marks of each type in the order of PUNCTUATION_TYPES

        Raises:
            SourceTypeError: If the text is not a string
        """
        return count_punctuations(text)


def count_punctuations(
    text: str,
    *,
    marks: Mapping[str, str] = PUNCTUATION_MARKS,
    dash_pattern: Pattern[str] = DASH_PATTERN,
    messages: Mapping[str, str] | None = None,
) -> dict[str, int]:
    """
    Counting punctuation marks by type

    Description:
        The types of PUNCTUATION_TYPES, as in the core. A hanging hyphen before
        and, or, to or a comma is a hyphen (pre- and post-war, two-, three- and
        four-year, 5- to 10-year); an apostrophe inside or at the start of a word
        is another mark, the curly one (don’t, ’90s) as the straight one, not a
        quote

    Arguments:
        text (str): Text string
        marks (dict[str, str]): Type of every mark
        dash_pattern (Pattern): Dashes typed with hyphens
        messages (dict[str, str]): Messages of the errors by key; MESSAGES by default

    Returns:
        dict[str, int]: Number of marks of each type in the order of PUNCTUATION_TYPES

    Raises:
        SourceTypeError: If the text is not a string, the marks are not a mapping or
            the dashes are not a compiled regular expression
        ParameterError: If a mark is not a single character or its type is unknown

    Example:
        >>> from ents.basic_stats import count_punctuations
        >>> counts = count_punctuations("Pre- and post-war - “I don’t know,” he said...")
        >>> {kind: count for kind, count in counts.items() if count}
        {'comma': 1, 'ellipsis': 1, 'dash': 1, 'hyphen': 2, 'quotes': 2, 'other': 1}
    """
    if isinstance(text, str):
        text = _WORD_APOSTROPHE.sub("'", text)
    return anyts.basic_stats.count_punctuations(
        text, marks=marks, dash_pattern=dash_pattern, messages=messages
    )


def punctuation_profile(text: str, *, n_words: int | None = None) -> dict[str, float]:
    """
    Computing the punctuation profile - frequencies of marks by type per 1000 words

    Description:
        The types are those of count_punctuations

    Arguments:
        text (str): Text string
        n_words (int): Number of words; if not given, the words are extracted
            with WordsExtractor

    Returns:
        dict[str, float]: Frequencies of the types per 1000 words; nan without words

    Raises:
        SourceTypeError: If the text is not a string
        ParameterError: If the number of words is not an integer or is negative

    Example:
        >>> from ents.basic_stats import punctuation_profile
        >>> profile = punctuation_profile("Well, he said, I see. Do you?")
        >>> round(profile["comma"], 1), round(profile["question"], 1)
        (285.7, 142.9)
    """
    if n_words is not None:
        check_integer(n_words, "number of words")
        if n_words < 0:
            raise ParameterError("The number of words cannot be negative")
    counts = count_punctuations(text)
    if n_words is None:
        n_words = len(WordsExtractor().extract(text))
    return {
        kind: safe_divide(count * 1000, n_words, default=nan) for kind, count in counts.items()
    }
