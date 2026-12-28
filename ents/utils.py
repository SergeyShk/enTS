from __future__ import annotations

from collections.abc import Iterator, Sequence
from functools import lru_cache
from typing import TYPE_CHECKING

import enmorph
import ensyntax
from anyseg import Segmenter
from anyts.constants import MESSAGES
from anyts.language import Language
from anyts.utils import check_word, find_phrases as find_phrases, fold_form, is_document

from .constants import VERBAL_NOUN_EXCLUDED, VERBAL_NOUN_LEMMAS, VERBAL_NOUN_SUFFIXES

if TYPE_CHECKING:
    from anyseg import Document
    from anyts.document import Tree, TreeWord

# The input of English: the errors of a tree name the function that parses a document
_ENGLISH = Language(
    Segmenter("en"),
    enmorph.Analyzer,
    ensyntax.Parser,
    messages={
        "tree_document_type": (
            "A Document of anySeg is expected, not {type}: make it with parse_document"
        ),
        "no_parse": f"{MESSAGES['no_parse']}, for example from parse_document",
    },
)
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
    return _ENGLISH.iter_tokens(text)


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
    return _ENGLISH.iter_text_words(text)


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
    return _ENGLISH.iter_text_sents(text)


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
    return _ENGLISH.get_document(source)


def _has_morphology(source: object) -> bool:
    """Whether a source is a Document with the parts of speech and the lemmas"""
    return is_document(source) and any(source.column("upos")) and any(source.column("lemma"))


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
    return _ENGLISH.parse_document(source)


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
    return _ENGLISH.get_tree(document)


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
    analyses = _ENGLISH.analyzer.analyze(form)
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
        and sum(item.prob for item in _ENGLISH.analyzer.analyze(word) if item.pos == "NOUN")
        >= 0.05
    )


@lru_cache(maxsize=131072)
def _verb_lemmas(form: str) -> tuple[str, ...]:
    """The lemmas of a form as a verb or an auxiliary, the most probable first"""
    analyses = _ENGLISH.analyzer.analyze(form)
    return tuple(dict.fromkeys(item.lemma for item in analyses if item.pos in ("VERB", "AUX")))


def _first_word(word: str) -> tuple[str, str | None]:
    """The form of the first word of a contraction or a possessive, before not with the lemma
    enMorph gives it in the token (can of CAN'T, not CA); any other word is returned as it is"""
    document = _ENGLISH.segmenter.segment(word)
    if len(document.tokens) != 1 or len(document.words) == 1:
        return word, None
    first, second = _ENGLISH.analyzer.annotate(document, context=False).words[:2]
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


def _fold(word: str) -> str:
    """The form of fold_form without the marks of typesetting (com\u00admittee, ﬁrst, don’t)"""
    return fold_form(word).translate(_TYPESET)
