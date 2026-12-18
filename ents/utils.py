from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

from anyseg import Segmenter
from anyts.constants import MESSAGES
from anyts.document import to_document
from anyts.utils import is_punctuation

from .exceptions import SourceTypeError

if TYPE_CHECKING:
    from anyseg import Document

# The segmenter of English into tokens and sentences
_SEGMENTER = Segmenter("en")


def iter_tokens(text: str) -> Iterator[tuple[int, int, str]]:
    """
    Tokenizing a string with the segmenter anySeg

    Description:
        Tokens follow the conventions of UD for English (EWT): a contraction
        (don't, it's) and a possessive (Mary's) are a single token, whose words
        are the parts of the document of anySeg (do, n't); numbers (1,500.50,
        12/03/2020, 3:30) and abbreviations (Dr., p.m., U.S.) are single tokens,
        but the period of an abbreviation that ends a sentence is a token of its
        own (U.S + .); a hyphen between words is a token of its own (well - known)

    Arguments:
        text (str): Text string

    Returns:
        iterator[tuple[int, int, str]]: Position of the first character,
            position after the last character and text of each token

    Raises:
        SourceTypeError: If the text is not a string

    Example:
        >>> from ents.utils import iter_tokens
        >>> [token for *_, token in iter_tokens("Dr. Smith's well-known cat doesn't sleep.")]
        ['Dr.', "Smith's", 'well', '-', 'known', 'cat', "doesn't", 'sleep', '.']
    """
    _check_text(text)
    return ((span.start, span.end, span.text) for span in _SEGMENTER.tokenize(text))


def iter_text_words(text: str) -> Iterator[tuple[int, int, str]]:
    """
    Extracting words with positions from a string

    Description:
        The tokens of iter_tokens without punctuation marks and symbols,
        as in WordsExtractor

    Arguments:
        text (str): Text string

    Returns:
        iterator[tuple[int, int, str]]: Position of the first character,
            position after the last character and text of each word

    Raises:
        SourceTypeError: If the text is not a string

    Example:
        >>> from ents.utils import iter_text_words
        >>> list(iter_text_words("Hello, world!"))
        [(0, 5, 'Hello'), (7, 12, 'world')]
    """
    return (token for token in iter_tokens(text) if not is_punctuation(token[2]))


def iter_text_sents(text: str) -> Iterator[tuple[int, int, str]]:
    """
    Splitting a string into sentences of the segmenter anySeg, with positions

    Description:
        A sentence ends with a period, an exclamation or a question mark, and
        with an ellipsis before a word in upper case. A period after an initial
        or an abbreviation (Dr., e.g.) ends a sentence only if the abbreviation
        may close one (p.m., etc.) and a word in upper case follows. A blank line
        ends a sentence, and so does a line break before a list item or after a
        line without a final mark before a line in upper case (a heading), except
        in text wrapped at the width of the page and in verse. Sentences are
        stripped of the surrounding whitespace

    Arguments:
        text (str): Text string

    Returns:
        iterator[tuple[int, int, str]]: Position of the first character,
            position after the last character and text of each sentence

    Raises:
        SourceTypeError: If the text is not a string

    Example:
        >>> from ents.utils import iter_text_sents
        >>> list(iter_text_sents("Hello.  How are you?"))
        [(0, 6, 'Hello.'), (8, 20, 'How are you?')]
        >>> [sent for *_, sent in iter_text_sents("Dr. Smith came at 5 p.m. He left.")]
        ['Dr. Smith came at 5 p.m.', 'He left.']
    """
    _check_text(text)
    return ((span.start, span.end, span.text) for span in _SEGMENTER.sentenize(text))


def get_document(source: str | Document) -> Document:
    """
    Getting the document of a data source in the model of anySeg

    Description:
        A string is segmented by anySeg (the tokens of iter_tokens, the sentences
        of iter_text_sents); a Document is returned as it is

    Arguments:
        source (str|Document): Data source

    Returns:
        Document: Document of anySeg

    Raises:
        SourceTypeError: If the source is neither a string nor a Document

    Example:
        >>> from ents.utils import get_document
        >>> document = get_document("I don't know. Do you?")
        >>> [token.text for token in document.tokens]
        ['I', "don't", 'know', '.', 'Do', 'you', '?']
        >>> [word.form for word in document.tokens[1].words]
        ['do', "n't"]
    """
    if isinstance(source, str):
        return _SEGMENTER.segment(source)
    return to_document(source)


def _check_text(text: object) -> None:
    """A text that is not a string"""
    if not isinstance(text, str):
        raise SourceTypeError(MESSAGES["text_type"].format(type=type(text).__name__))
