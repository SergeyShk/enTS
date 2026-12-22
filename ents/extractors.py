import re
from collections.abc import Iterable
from typing import ClassVar

import anyts
from anyts.extractors import split_paragraphs as split_paragraphs

from .utils import iter_text_sents, iter_tokens, lemmatize

NUMBER_PATTERN = re.compile(
    r"[+\-−]?(?:\d+|\.\d+)(?:[.,:/-]\d+)*(?:%|st|nd|rd|th|['’]?s)?|['’]\d+(?:['’]?s)?"
)


class SentsExtractor(anyts.SentsExtractor):
    """
    Class for extracting sentences from a text

    Example:
        >>> import re
        >>> from ents import SentsExtractor
        >>> text = "Don't have 100 dollars, have 100 friends"
        >>> se = SentsExtractor(tokenizer=re.compile(r', '))
        >>> se.extract(text)
        ("Don't have 100 dollars", 'have 100 friends')

    Description:
        The default tokenizer is the segmenter anySeg (ents.utils.iter_text_sents)

    Arguments:
        tokenizer (pattern|callable): Tokenizer or regular expression
        min_len (int): Minimum length of an extracted sentence
        max_len (int): Maximum length of an extracted sentence

    Methods:
        extract: Extracting sentences from a text

    Raises:
        ParameterError: If a length bound is not an integer, is negative or the minimum
            is greater than the maximum
    """

    def sentenize(self, text: str) -> Iterable[str]:
        """Splitting a text into sentences of anySeg (ents.utils.iter_text_sents)"""
        return (sent for *_, sent in iter_text_sents(text))


class WordsExtractor(anyts.WordsExtractor):
    """
    Class for extracting words from a text

    Example:
        >>> from ents import WordsExtractor
        >>> text = "Don't have 100 dollars, have 100 friends"
        >>> we = WordsExtractor(use_lexemes=True, stopwords=["do"],
        ...                     filter_nums=True, ngram_range=(1, 2))
        >>> we.extract(text)
        ('have', 'dollar', 'have', 'friend', 'have_dollar', 'dollar_have', 'have_friend')

    Description:
        The default tokenizer is the segmenter anySeg (ents.utils.iter_tokens):
        a contraction (don't) is one word. The lemmas come from
        ents.utils.lemmatize. The filters are applied in order: punctuation,
        numbers, lemmatization, lower case, stop words, word length.
        Numbers include signed numbers, decimals, fractions, dates, times,
        percentages, ordinals, decades and abbreviated years: +7, 1,500.50, .08,
        12/03/2020, 3:30, 10%, 21st, 1990s, '90s, '71

    Arguments:
        tokenizer (pattern|callable): Tokenizer or regular expression
        filter_punct (bool): Filter punctuation marks
        filter_nums (bool): Filter numbers
        use_lexemes (bool): Use word lemmas
        stopwords (collection[str]): Stop words, compared case-insensitively
        lowercase (bool): Convert words to lower case
        ngram_range (tuple[int, int]): Lower and upper bound of the N-gram size
        min_len (int): Minimum length of an extracted word
        max_len (int): Maximum length of an extracted word

    Methods:
        extract: Extracting words from a text
        get_most_common: Getting a counter of the top words

    Raises:
        ParameterError: If the N-gram range is not a pair of integers, its lower bound
            is less than one or greater than the upper
        ParameterError: If a length bound is not an integer, is negative or the minimum
            is greater than the maximum, or a switch is not a bool
        SourceTypeError: If the stop words are not a list of strings
    """

    number_pattern: ClassVar[re.Pattern[str]] = NUMBER_PATTERN

    def tokenize(self, text: str) -> Iterable[str]:
        """Splitting a text into tokens of anySeg (ents.utils.iter_tokens)"""
        return (token for *_, token in iter_tokens(text))

    def lemmatize(self, word: str) -> str:
        """Lemma of a word by ents.utils.lemmatize"""
        return lemmatize(word)


class CharNgramsExtractor(anyts.CharNgramsExtractor):
    """
    Class for extracting character N-grams from a text

    Example:
        >>> from ents import CharNgramsExtractor
        >>> text = "The cat slept  on the sill, and the dog - on the floor."
        >>> ce = CharNgramsExtractor(n=3, lowercase=True)
        >>> ce.extract(text)[:6]
        ('the', 'he ', 'e c', ' ca', 'cat', 'at ')
        >>> ce.get_most_common(top_n=2)
        [('the', 4), ('he ', 4)]
        >>> CharNgramsExtractor(n=4, lowercase=True, within_words=True).extract(text)
        ('slep', 'lept', 'sill', 'floo', 'loor')

    Description:
        A sliding window over the text with whitespace runs collapsed into one
        space and punctuation kept (Stamatatos 2009); with within_words, over
        each word of the tokenizer, ents.utils.iter_tokens by default, punctuation
        dropped, so words shorter than N yield no N-grams

    Arguments:
        n (int): N-gram length in characters
        lowercase (bool): Convert the text to lower case
        within_words (bool): Take N-grams only inside words
        tokenizer (pattern|callable): Word tokenizer for within_words
            or a regular expression

    Methods:
        extract: Extracting N-grams from a text
        get_most_common: Getting a counter of the top N-grams

    Raises:
        ParameterError: If the N-gram length is not an integer or is less than one, or
            lowercase or within_words is not a bool
    """

    def tokenize(self, text: str) -> Iterable[str]:
        """Splitting a text into tokens of anySeg (ents.utils.iter_tokens)"""
        return (token for *_, token in iter_tokens(text))
