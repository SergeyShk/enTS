from __future__ import annotations

from collections.abc import Collection, Iterator
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

from anyts.constants import MESSAGES
from anyts.utils import check_integer, check_words, has_words, is_punctuation

from .constants import BRITISH_FAMILIAR_WORDS, DALE_LISTS, FAMILIAR_ABBREVIATIONS, TITLE_WORDS
from .exceptions import ParameterError, SourceError
from .extractors import NUMBER_PATTERN
from .syllables import TITLES
from .utils import _annotated, _fold, _get_morph_analyzer, _load_once, get_document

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


@_load_once
def _dale_list(size: int) -> frozenset[str]:
    """The words of load_dale_list"""
    return frozenset((RESOURCES / f"dale_{size}.txt").read_text(encoding="utf-8").split())


@_load_once
def _familiar_words(size: int) -> frozenset[str]:
    """The words of a list of Dale, which is American, in the British spelling too"""
    words = _dale_list(size)
    return words | {
        british for british, american in BRITISH_FAMILIAR_WORDS.items() if american in words
    }


def load_dale_list(*, size: int = 3000) -> frozenset[str]:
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
        >>> from ents.familiar_words import load_dale_list
        >>> len(load_dale_list()), len(load_dale_list(size=769))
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
        >>> from ents.familiar_words import find_unfamiliar_words
        >>> find_unfamiliar_words("The Austrian doctor treats three diseases.")
        [(33, 41, 'diseases')]
        >>> find_unfamiliar_words("The doctor sleeps.", words={"the", "sleep"})
        [(4, 10, 'doctor')]
    """
    if words is None:
        words = _familiar_words(3000)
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


def _count_unfamiliar_words(source: str | Document) -> dict[int, tuple[int, int, int]]:
    """Words outside every list of Dale, words and sentences of a text; zeros, which make the
    formulas nan, for a Document without the parts of speech or the lemmas"""
    document = _document(source)
    if not (any(document.column("upos")) and any(document.column("lemma"))):
        return dict.fromkeys(DALE_LISTS, (0, 0, 0))
    tokens = list(_iter_words(document))
    n_sents = sum(has_words(sentence.text) for sentence in document.sentences)
    return {
        size: (
            sum(not _is_familiar(token, _familiar_words(size)) for token in tokens),
            len(tokens),
            n_sents,
        )
        for size in DALE_LISTS
    }


def _document(source: str | Document) -> Document:
    """A string with the analyses of enMorph, a Document as it is"""
    return _annotated(source) if isinstance(source, str) else get_document(source)


def _check_annotation(document: Document) -> None:
    for column, message in (("upos", "no_pos"), ("lemma", "no_lemmas")):
        if not any(document.column(column)):
            raise SourceError(MESSAGES[message])


def _iter_words(document: Document) -> Iterator[Token]:
    return (token for token in document.tokens if not is_punctuation(token.text))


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
    if upos == "NOUN" and not form.endswith(("s", "ing", "ed")):
        # An irregular plural: oxen
        return False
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
