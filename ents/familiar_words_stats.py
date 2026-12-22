from __future__ import annotations

from collections import Counter
from collections.abc import Collection, Iterator, Mapping
from functools import lru_cache
from math import nan
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar

from anyts.constants import MESSAGES
from anyts.stats import Stats
from anyts.utils import (
    check_integer,
    check_words,
    fold_form,
    has_words,
    is_punctuation,
    safe_divide,
)

from .constants import (
    DALE_CHALL_LEVELS,
    DALE_LISTS,
    FAMILIAR_ABBREVIATIONS,
    FAMILIAR_WORDS_STATS_DESC,
    TITLE_WORDS,
)
from .exceptions import ParameterError, SourceError
from .extractors import NUMBER_PATTERN
from .syllables import TITLES
from .utils import _annotated, _get_morph_analyzer, get_document

if TYPE_CHECKING:
    from anyseg import Document, Token, Word

RESOURCES = Path(__file__).parent / "resources"
# Endings a familiar word may take, with the letters they replace: army - armies, brave - bravest
REGULAR_ENDINGS = (
    ("s", ""), ("es", ""), ("ies", "y"),
    ("d", ""), ("ed", ""), ("ied", "y"),
    ("ing", ""), ("ing", "e"), ("n", ""), ("en", ""),
    ("r", ""), ("er", ""), ("ier", "y"), ("st", ""), ("est", ""), ("iest", "y"),
)  # fmt: skip


class FamiliarWordsStats(Stats):
    """
    Class for computing the readability of a text by lists of familiar words

    Description:
        The original Dale-Chall formula (1948) over the Dale list of 3000 words and
        the original Spache formula (1953) over the Dale list of 769 words, with the
        words counted by the rules of Dale and Chall (find_unfamiliar_words). The
        words are the tokens of the text, the numbers among them

    References:
        Dale, E., Chall, J. S. A formula for predicting readability. Educational
            Research Bulletin 27(1), 1948; Instructions, 27(2), 1948
        Spache, G. A new readability formula for primary-grade reading materials. The
            Elementary School Journal 53(7), 1953
        Dale, E. A comparison of two word lists. Educational Research Bulletin
            10(18), 1931

    Example:
        >>> from ents import FamiliarWordsStats
        >>> fw = FamiliarWordsStats("Today no child need die of diphtheria. The germs are killed.")
        >>> fw.get_stats()
        {'p_unfamiliar_3000': 0.18181818181818182,
         'dale_chall': 6.780209090909091,
         'p_unfamiliar_769': 0.18181818181818182,
         'spache': 3.17813636363636...}
        >>> fw.describe("dale_chall")
        'grades 7-8'
        >>> fw.c_unfamiliar_words
        {'diphtheria': 1, 'germs': 1}

    Arguments:
        source (str|Document): Data source (a string or a Document)

    Attributes:
        n_words (int): Number of words
        n_sents (int): Number of sentences containing words
        c_unfamiliar_words (dict[str, int]): Occurrences of the words outside the list of
            3000 words in lower case, the most frequent first
        p_unfamiliar_3000 (float): Share of the words outside the list of 3000 words
        dale_chall (float): Raw score of the Dale-Chall formula
        p_unfamiliar_769 (float): Share of the words outside the list of 769 words
        spache (float): Grade of the Spache formula

    Methods:
        describe: Reading of a statistic by its scale, None for one without a scale
        get_stats: Getting the computed statistics of the text
        to_dataframe: Getting the statistics as a table of one row
        by_parts: Getting the statistics of every sentence, line or paragraph
        print_stats: Printing the computed statistics with descriptions

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words, or a Document has no parts of speech
            or no lemmas
    """

    stats_desc: ClassVar[Mapping[str, str]] = FAMILIAR_WORDS_STATS_DESC
    level_scales: ClassVar[Mapping[str, tuple[tuple[float, str], ...]]] = {
        "dale_chall": DALE_CHALL_LEVELS
    }

    def __init__(self, source: str | Document):
        document = self.document_of(source)
        tokens = list(_iter_words(document))
        if not tokens:
            raise SourceError(self.messages["no_words"])
        _check_annotation(document, self.messages)
        unfamiliar = {
            size: [token for token in tokens if not _is_familiar(token, load_dale_list(size))]
            for size in DALE_LISTS
        }
        self.n_words = len(tokens)
        self.n_sents = sum(has_words(sentence.text) for sentence in document.sentences)
        words = Counter(_fold(token.text) for token in unfamiliar[3000])
        self.c_unfamiliar_words = dict(sorted(words.items(), key=lambda item: (-item[1], item[0])))
        n_3000, n_769 = len(unfamiliar[3000]), len(unfamiliar[769])
        self.p_unfamiliar_3000 = n_3000 / self.n_words
        self.dale_chall = calc_dale_chall(n_3000, self.n_words, self.n_sents)
        self.p_unfamiliar_769 = n_769 / self.n_words
        self.spache = calc_spache(n_769, self.n_words, self.n_sents)

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg: a string with the analyses of enMorph, a Document as it is
        (get_document)"""
        return _document(source)


@lru_cache(maxsize=len(DALE_LISTS))
def _dale_list(size: int) -> frozenset[str]:
    """The words of load_dale_list"""
    return frozenset((RESOURCES / f"dale_{size}.txt").read_text(encoding="utf-8").split())


def load_dale_list(size: int = 3000) -> frozenset[str]:
    """
    Loading a list of familiar words of Edgar Dale

    Description:
        The list of 3000 words (1948), known in reading to at least 80 % of the
        pupils of the fourth grade, or the list of 769 easy words (1931), in lower
        case

    Arguments:
        size (int): List, 3000 or 769

    Returns:
        frozenset[str]: Words of the list, shared by every caller

    Raises:
        ParameterError: If there is no list of the size

    Example:
        >>> from ents.familiar_words_stats import load_dale_list
        >>> len(load_dale_list()), len(load_dale_list(769))
        (2943, 769)
    """
    check_integer(size, "size")
    if size not in DALE_LISTS:
        raise ParameterError(f"There is no list of {size} words, the lists are {DALE_LISTS}")
    return _dale_list(size)


def find_unfamiliar_words(
    source: str | Document, *, words: Collection[str] | None = None
) -> list[tuple[int, int, str]]:
    """
    Finding the words of a text outside a list of familiar words

    Description:
        The rules of Dale and Chall. A word of the list is familiar with one regular
        ending: -s and 's, -ed, -n, -ing, -er and -est of the comparison, -ly of an
        adverb (soundly); so are the names of persons and places, the adjectives made
        of them (Austrian), the numerals (1947) and the abbreviations of a familiar
        word (Nov.). Any other suffix (burner, woolly, treatment), a second ending
        (clippings), an irregular plural (oxen) and an abbreviation (Y.M.C.A.) make a
        word unfamiliar unless the list has it, and so does a word of the name of an
        organization or a title (Association). A word with a hyphen is familiar with
        all its parts in the list, a contraction by its first word. Every occurrence
        counts

    Arguments:
        source (str|Document): Data source; a Document must carry the parts of speech and
            the lemmas
        words (set[str]): Familiar words in lower case; the list of 3000 words by default

    Returns:
        list[tuple[int, int, str]]: Position of the first character, position after the
            last character and text of each word

    Raises:
        SourceTypeError: If the source is neither a string nor a Document, or the words are
            not a collection of strings
        SourceError: If a Document has no parts of speech or no lemmas

    Example:
        >>> from ents.familiar_words_stats import find_unfamiliar_words
        >>> find_unfamiliar_words("The Austrian doctor treats three diseases.")
        [(33, 41, 'diseases')]
        >>> find_unfamiliar_words("The doctor sleeps.", words={"the", "sleep"})
        [(4, 10, 'doctor')]
    """
    if words is None:
        words = load_dale_list()
    else:
        check_words(words, "familiar words", ordered=False)
        words = frozenset(map(_fold, words))
    document = _document(source)
    tokens = list(_iter_words(document))
    if tokens:
        _check_annotation(document)
    return [
        (token.start, token.end, token.text) for token in tokens if not _is_familiar(token, words)
    ]


def calc_dale_chall(
    n_unfamiliar_words: int,
    n_words: int,
    n_sents: int,
    *,
    a: float = 0.1579,
    b: float = 0.0496,
    c: float = 3.6365,
) -> float:
    """
    Computing the raw score of the Dale-Chall formula

    Description:
        a * PDW + b * ASL + c with the percentage of the words outside the Dale list
        of 3000 words and the mean sentence length in words. The bands of the score
        (DALE_CHALL_LEVELS) are the grades of the school whose pupils can read the
        text with understanding

    References:
        Dale, E., Chall, J. S. A formula for predicting readability. Educational
            Research Bulletin 27(1), 1948

    Arguments:
        n_unfamiliar_words (int): Number of words outside the list
        n_words (int): Number of words
        n_sents (int): Number of sentences
        a (float): Coefficient a, at the percentage of the unfamiliar words
        b (float): Coefficient b, at the mean sentence length
        c (float): Coefficient c, the constant

    Returns:
        float: Value of the score, nan without words or sentences

    Raises:
        ParameterError: If a count is not an integer or is negative

    Example:
        >>> from ents.familiar_words_stats import calc_dale_chall
        >>> round(calc_dale_chall(5, 100, 5), 2)
        5.42
    """
    counts = {"n_unfamiliar_words": n_unfamiliar_words, "n_words": n_words, "n_sents": n_sents}
    for name, count in counts.items():
        check_integer(count, name)
        if count < 0:
            raise ParameterError(MESSAGES["negative_param"].format(param=name))
    return (
        safe_divide(100 * a * n_unfamiliar_words, n_words, default=nan)
        + safe_divide(b * n_words, n_sents, default=nan)
        + c
    )


def calc_spache(
    n_unfamiliar_words: int,
    n_words: int,
    n_sents: int,
    *,
    a: float = 0.086,
    b: float = 0.141,
    c: float = 0.839,
) -> float:
    """
    Computing the grade of the Spache formula

    Description:
        a * PDW + b * ASL + c with the percentage of the words outside the Dale list
        of 769 words and the mean sentence length in words: the grade of a text for
        the primary grades, 1 to 3

    References:
        Spache, G. A new readability formula for primary-grade reading materials. The
            Elementary School Journal 53(7), 1953

    Arguments:
        n_unfamiliar_words (int): Number of words outside the list
        n_words (int): Number of words
        n_sents (int): Number of sentences
        a (float): Coefficient a, at the percentage of the unfamiliar words
        b (float): Coefficient b, at the mean sentence length
        c (float): Coefficient c, the constant

    Returns:
        float: Value of the grade, nan without words or sentences

    Raises:
        ParameterError: If a count is not an integer or is negative

    Example:
        >>> from ents.familiar_words_stats import calc_spache
        >>> round(calc_spache(5, 100, 10), 2)
        2.68
    """
    return calc_dale_chall(n_unfamiliar_words, n_words, n_sents, a=a, b=b, c=c)


def _document(source: str | Document) -> Document:
    """A string with the analyses of enMorph, a Document as it is"""
    return _annotated(source) if isinstance(source, str) else get_document(source)


def _check_annotation(document: Document, messages: Mapping[str, str] = MESSAGES) -> None:
    for column, message in (("upos", "no_pos"), ("lemma", "no_lemmas")):
        if not any(document.column(column)):
            raise SourceError(messages[message])


def _iter_words(document: Document) -> Iterator[Token]:
    return (token for token in document.tokens if not is_punctuation(token.text))


def _fold(form: str) -> str:
    """Folded form with the straight apostrophe for the curly one"""
    return fold_form(form).replace("’", "'")


def _is_familiar(token: Token, words: Collection[str]) -> bool:
    """Whether a word of a text is familiar - see find_unfamiliar_words"""
    form, first = _fold(token.text), token.words[0]
    return (
        all(part in words for part in form.split("-"))
        or NUMBER_PATTERN.fullmatch(form) is not None
        or "NumForm=Roman" in (first.feats or "")
        or _is_familiar_word(first, words)
    )


def _is_familiar_word(word: Word, words: Collection[str]) -> bool:
    form, lemma, upos = _fold(word.form), word.lemma or word.form, word.upos
    if form in words or form.replace(".", "") in FAMILIAR_ABBREVIATIONS:
        return True
    if "Abbr=Yes" in (word.feats or "") and _fold(lemma) in words:
        # Nov. of November, wan of wanna
        return True
    if "." in form or (
        len(lemma) > 1 and lemma.isupper() and word.form.removesuffix("s").isupper()
    ):
        # An initial (John F. Smith), Dr. of doctor
        is_initial = upos == "PROPN" and form[1:] == "."
        return is_initial or _fold(lemma) in words or TITLES.get(form) in words
    if lemma[0].isupper() and (
        (upos == "PROPN" and _is_name(word.form))
        or (upos == "ADJ" and _is_name(word.form.capitalize()))
    ):
        return True
    lemma = _fold(lemma)
    if upos == "ADV" and form.endswith("ly"):
        return form[:-2] in words
    # A participle made of the past tense: spoken, frozen, but not to widen
    is_participle = upos == "ADJ" or (upos == "VERB" and lemma != form)
    if is_participle and form.endswith("en") and form[:-1] in words:
        return True
    if lemma != form:
        return lemma in words and lemma in _bases(form)
    # A form with a lemma of its own: training, tired, stairs
    return (
        form.endswith(("ing", "ed", "s"))
        and not form.endswith("ss")
        and any(base in words for base in _bases(form))
    )


@lru_cache(maxsize=1 << 16)
def _is_name(form: str) -> bool:
    """Whether a word is a name or an adjective made of one and no common word of a title
    (Building Association, National Guard)"""
    if {_fold(form), _fold(form).removesuffix("s")} & TITLE_WORDS:
        return False
    analyses = _get_morph_analyzer().analyze(form)
    return not analyses or analyses[0].pos == "PROPN" or not analyses[0].lemma.islower()


def _bases(form: str) -> set[str]:
    """Words a form may be made of with one of the regular endings"""
    bases = {
        form.removesuffix(ending) + letters
        for ending, letters in REGULAR_ENDINGS
        if form.endswith(ending)
    }
    # A doubled consonant: dropped, reddest
    return bases | {base[:-1] for base in bases if len(base) > 2 and base[-1] == base[-2]}
