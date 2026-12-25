from __future__ import annotations

import copy
import functools
import threading
from collections.abc import Callable, Iterable, Iterator, Sequence
from functools import lru_cache
from typing import TYPE_CHECKING, Any, ParamSpec, Protocol, TypeVar, cast

import anyts.document
import enmorph
import ensyntax
from anyseg import Segmenter
from anyts.constants import MESSAGES
from anyts.document import to_document
from anyts.utils import (
    check_tree_word,
    check_word,
    find_phrases as find_phrases,
    fold_form,
    is_punctuation,
)

from .constants import VERBAL_NOUN_EXCLUDED, VERBAL_NOUN_LEMMAS, VERBAL_NOUN_SUFFIXES
from .exceptions import SourceError, SourceTypeError

if TYPE_CHECKING:
    from anyseg import Document
    from anyts.document import Tree, TreeWord

# The segmenter of English into tokens and sentences
_SEGMENTER = Segmenter("en")
# Nouns in -s that are no plurals, though enMorph gives them a singular (measle)
_NOUNS_IN_S = frozenset(
    {
        "annals", "arrears", "dais", "hastings", "holmes", "kudos", "measles", "menses",
        "molasses", "mumps", "outskirts", "pliers", "pons", "rickets", "summons", "trans", "venus",
    }
)  # fmt: skip
# Forms that are their own lemmas, though enMorph gives them first or often the lemma of another
# word: eat for the et of et al., shear for shore, mare for Maria
_OWN_LEMMA = frozenset(
    {
        "awaken", "bode", "et", "hans", "heft", "ins", "liter", "lump", "maria", "molt", "shore",
        "toll",
    }
)  # fmt: skip

# The soft hyphen, the ligatures of PDF and the curly apostrophe in the words of a typeset text
_TYPESET = str.maketrans(
    {"\u00ad": "", "ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl", "’": "'"}
)
# The error of a source that is no Document names the function that parses one
_TREE_MESSAGES = {
    "tree_document_type": (
        "A Document of anySeg is expected, not {type}: make it with parse_document"
    )
}

F = TypeVar("F", bound=Callable[..., Any])
P = ParamSpec("P")
R = TypeVar("R", covariant=True)


class _Loader(Protocol[P, R]):
    """A function of _load_once"""

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R: ...

    def cache_clear(self) -> None: ...


def _load_once(function: Callable[P, R]) -> _Loader[P, R]:
    """A loader of a resource that keeps what it has loaded; threads that meet the first use
    wait for one load instead of loading each"""
    loaded: dict[Any, R] = {}
    lock = threading.Lock()

    @functools.wraps(function)
    def load(*args: P.args, **kwargs: P.kwargs) -> R:
        key = args, tuple(sorted(kwargs.items()))
        try:
            return loaded[key]
        except KeyError:
            pass
        with lock:
            if key not in loaded:
                loaded[key] = function(*args, **kwargs)
            return loaded[key]

    load.cache_clear = loaded.clear  # type: ignore[attr-defined]
    return cast("_Loader[P, R]", load)


def _takes_word(function: F) -> F:
    """A function of a word of the tree: a value that is not a TreeWord raises SourceTypeError;
    the package calls the version without the check (unchecked of the core)"""

    @functools.wraps(function)
    def checked(word: object, *args: Any, **kwargs: Any) -> Any:
        check_tree_word(word)
        return function(word, *args, **kwargs)

    checked.__unchecked__ = function  # type: ignore[attr-defined]
    return cast(F, checked)


def _takes_words(function: F) -> F:
    """A function of words of the tree: a value that is not iterable raises SourceTypeError, and
    every word is checked as in _takes_word"""

    @functools.wraps(function)
    def checked(words: object, *args: Any, **kwargs: Any) -> Any:
        if not isinstance(words, Iterable):
            kind = type(words).__name__
            raise SourceTypeError(MESSAGES["list_param"].format(param="words", type=kind))
        items = list(words)
        for word in items:
            check_tree_word(word)
        return function(items, *args, **kwargs)

    checked.__unchecked__ = function  # type: ignore[attr-defined]
    return cast(F, checked)


def _first_conjunct(word: TreeWord) -> TreeWord:
    """The first of the coordinated words, the word itself without coordination"""
    seen = set()
    while word.deprel == "conj" and word.head is not None and word.index not in seen:
        seen.add(word.index)
        word = word.head
    return word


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


def parse_document(source: str | Document) -> Document:
    """
    Getting the document of anySeg with its morphology and syntax

    Description:
        The document of get_document with the lemmas, the parts of speech and the
        features of enMorph in the context of its sentences and the dependency tree
        of enSyntax. A Document with a dependency parse is returned as it is, one
        without it is parsed as a copy, whose lemmas, parts of speech and features
        are those of enMorph too; the copy of the last such document is kept, so
        that one document is parsed once

    Arguments:
        source (str|Document): Data source

    Returns:
        Document: Parsed document of anySeg

    Raises:
        SourceTypeError: If the source is neither a string nor a Document

    Example:
        >>> from ents import parse_document
        >>> document = parse_document("She didn't sleep.")
        >>> [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
        [('She', 'she', 'PRON', 4, 'nsubj'), ('did', 'do', 'AUX', 4, 'aux'), ("n't", 'not', 'PART', 4, 'advmod'), ('sleep', 'sleep', 'VERB', 0, 'root'), ('.', '.', 'PUNCT', 4, 'punct')]
    """
    document = get_document(source)
    if isinstance(source, str):
        return _parsed(document)
    if any(head is not None for head in document.column("head")):
        return document
    return _parsed_copy(document)


@lru_cache(maxsize=1)
def _parsed_copy(document: Document) -> Document:
    """The parsed copy of a document, that of the last one kept"""
    return _parsed(copy.copy(document))


def _parsed(document: Document) -> Document:
    """The document with the analyses of enMorph and the tree of enSyntax"""
    document = _get_morph_analyzer().annotate(document)
    _get_syntax_parser().annotate(document)
    return document


def get_tree(document: Document) -> Tree:
    """
    Getting the dependency tree of a document

    Description:
        The tree of the words of a document with a dependency parse; an empty document
        has an empty tree

    Arguments:
        document (Document): Document with a dependency parse (parse_document)

    Returns:
        Tree: Tree of the document

    Raises:
        SourceTypeError: If the document is not a Document
        SourceError: If the document has no dependency parse

    Example:
        >>> from ents.utils import get_tree, parse_document
        >>> [(word.form, word.deprel) for word in get_tree(parse_document("The cat sleeps.")).words]
        [('The', 'det'), ('cat', 'nsubj'), ('sleeps', 'root'), ('.', 'punct')]
    """
    tree = anyts.document.get_tree(document, messages=_TREE_MESSAGES)
    if tree.words and not any(document.column("deprel")):
        raise SourceError(f"{MESSAGES['no_parse']}, for example from parse_document")
    return tree


def _annotated(source: str | Document) -> Document:
    """The document of a source (get_document) with the lemmas, the parts of speech and the
    features of enMorph in the context of its sentences: a Document with lemmas as it is, a copy
    of one without them"""
    document = get_document(source)
    if isinstance(source, str):
        return _get_morph_analyzer().annotate(document)
    if any(document.column("lemma")):
        return document
    return _annotated_copy(document)


@lru_cache(maxsize=1)
def _annotated_copy(document: Document) -> Document:
    """The copy of a document with the analyses of enMorph, that of the last one kept"""
    return _get_morph_analyzer().annotate(copy.copy(document))


def lemmatize(word: str, *, pos: str = "") -> str:
    """
    Lemmatizing a word form with enMorph given its part of speech of Universal Dependencies

    Description:
        The lemma of the first analysis with the part of speech (leaves: NOUN -
        leaf, VERB - leave), and without the part of speech or such an analysis
        the lemma of the first analysis; a noun in -s that enMorph reads as a plural
        and as a lemma alike takes the singular (roads - road). A contraction and a
        possessive have the lemma of their first word (don't - do, Mary's - Mary),
        and a word without analyses is its own lemma

    Arguments:
        word (str): Word form
        pos (str): Part of speech of UD

    Returns:
        str: Lemma

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ents.utils import lemmatize
        >>> lemmatize("leaves"), lemmatize("leaves", pos="NOUN"), lemmatize("don't")
        ('leave', 'leaf', 'do')
    """
    check_word(word)
    return _lemma(word, pos)


@lru_cache(maxsize=131072)
def _lemma(word: str, pos: str) -> str:
    """The lemma of lemmatize"""
    form, lemma = _first_word(word)
    analyses = _get_morph_analyzer().analyze(form)
    found = [analysis for analysis in analyses if analysis.pos == pos]
    if found:
        return _first_lemma(found)
    return lemma or (_first_lemma(analyses) if analyses else word)


def _first_lemma(analyses: Sequence[enmorph.Analysis]) -> str:
    """The lemma of the first analysis, but the singular of a noun in -s that enMorph reads with
    equal probabilities as its own lemma and as a plural (roads - road)"""
    first = analyses[0]
    if first.pos == "NOUN" and first.word in _NOUNS_IN_S:
        return first.word
    form = first.lemma
    if (
        first.pos == "NOUN"
        and form == first.word
        and form.endswith("s")
        and not form.endswith("ics")
    ):
        for other in analyses[1:]:
            if (
                other.prob == first.prob
                and other.pos == "NOUN"
                and other.feats.get("Number") == "Plur"
                and _is_noun(other.lemma)
            ):
                return other.lemma
    return form


def _is_noun(word: str) -> bool:
    """Whether a word is a noun by enMorph, no abbreviation or rare reading (re of res)"""
    return (
        len(word) > 2
        and word.islower()
        and sum(item.prob for item in _get_morph_analyzer().analyze(word) if item.pos == "NOUN")
        >= 0.05
    )


@lru_cache(maxsize=131072)
def _verb_lemmas(form: str) -> tuple[str, ...]:
    """The lemmas of a form as a verb or an auxiliary, the most probable first"""
    analyses = _get_morph_analyzer().analyze(form)
    return tuple(dict.fromkeys(item.lemma for item in analyses if item.pos in ("VERB", "AUX")))


def _first_word(word: str) -> tuple[str, str | None]:
    """The form of the first word of a contraction or a possessive, before not with the lemma
    enMorph gives it in the token (can of CAN'T, not CA); any other word is returned as it is"""
    document = _SEGMENTER.segment(word)
    if len(document.tokens) != 1 or len(document.words) == 1:
        return word, None
    first, second = _get_morph_analyzer().annotate(document, context=False).words[:2]
    return first.form, first.lemma if second.lemma == "not" else None


def is_verbal_noun(lemma: str) -> bool:
    """
    Checking whether a lemma is a noun derived from a verb

    Description:
        A noun with a suffix of VERBAL_NOUN_SUFFIXES (-tion, -ment, -ance...) but
        for the frequent nouns of VERBAL_NOUN_EXCLUDED that name no action
        (station, moment), or a lemma of VERBAL_NOUN_LEMMAS (analysis, use)

    Arguments:
        lemma (str): Lemma of a noun

    Returns:
        bool: Result of the check

    Raises:
        SourceTypeError: If the lemma is not a string

    Example:
        >>> from ents.utils import is_verbal_noun
        >>> is_verbal_noun("decision"), is_verbal_noun("use"), is_verbal_noun("station")
        (True, True, False)
    """
    check_word(lemma, "lemma")
    lemma = fold_form(lemma)
    return lemma in VERBAL_NOUN_LEMMAS or (
        lemma.endswith(VERBAL_NOUN_SUFFIXES) and lemma not in VERBAL_NOUN_EXCLUDED
    )


@_load_once
def _get_morph_analyzer() -> enmorph.Analyzer:
    """
    Getting the morphological analyzer enMorph

    Returns:
        Analyzer: Morphological analyzer
    """
    return enmorph.Analyzer()


@_load_once
def _get_syntax_parser() -> ensyntax.Parser:
    """
    Getting the dependency parser enSyntax

    Returns:
        Parser: Dependency parser
    """
    return ensyntax.Parser()


def _fold(word: str) -> str:
    """The form of fold_form without the marks of typesetting (com\u00admittee, ﬁrst, don’t)"""
    return fold_form(word).translate(_TYPESET)


def _check_text(text: object) -> None:
    """A text that is not a string"""
    if not isinstance(text, str):
        raise SourceTypeError(MESSAGES["text_type"].format(type=type(text).__name__))
