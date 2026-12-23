from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from functools import lru_cache, partial
from math import nan
from typing import TYPE_CHECKING, Any, ClassVar

import anyts.style_stats
from anyts.constants import MESSAGES, NAUSEA_TOP_N
from anyts.document import document_words, get_tree
from anyts.style_stats import (
    calc_classic_nausea as calc_classic_nausea,
    calc_keyword_density as calc_keyword_density,
    calc_spam as calc_spam,
    calc_zipf_naturalness as calc_zipf_naturalness,
    check_params as check_params,
)
from anyts.utils import (
    check_word,
    check_words,
    fold_form,
    has_words,
    in_order,
    is_document,
    is_punctuation,
    safe_divide,
)

from .constants import (
    COMPOUND_PREPOSITIONS,
    OFFICIALESE_CLICHES,
    PARENTHETICAL_BLOCKED_AFTER,
    PARENTHETICALS,
    SET_OFF_PARENTHETICALS,
    STOPWORDS,
    STYLE_NORMS,
    STYLE_STATS_DESC,
)
from .exceptions import SourceError, SourceTypeError
from .utils import _annotated, _get_morph_analyzer, _verb_lemmas, get_document, is_verbal_noun

if TYPE_CHECKING:
    from anyseg import Document

# One-word parenthetical expressions wherever they stand, which the water counts as stopwords
PARENTHETICAL_WORDS = (
    frozenset(phrase for phrase in PARENTHETICALS if " " not in phrase) - SET_OFF_PARENTHETICALS
)
# The word forms of is_stopword
STOPWORD_FORMS = STOPWORDS | PARENTHETICAL_WORDS
# Marks that set an expression off
SET_OFF_MARKS = frozenset(",;:()[]—–-.!?…")


class StyleStats(anyts.style_stats.StyleStats):
    """
    Class for computing the style metrics of a text

    Description:
        Extends the StyleStats of the anyTS core with the hooks of English: the
        stopwords and the one-word parenthetical expressions (is_stopword), the
        phrases with the forms of their verbs (expand_phrases), the lists
        COMPOUND_PREPOSITIONS, PARENTHETICALS and OFFICIALESE_CLICHES, the verbal
        nouns among the nouns, and the mean length of a sentence with its norm of
        plain English. The nouns of a string are analyzed by enMorph only when they
        are first read

    Example:
        >>> from ents import StyleStats
        >>> text = "How much wood would a woodchuck chuck if a woodchuck could chuck wood?"
        >>> ss = StyleStats(text)
        >>> round(ss.classic_nausea, 2), round(ss.spam, 2), round(ss.water, 2)
        (1.41, 30.77, 53.85)
        >>> ss.keyword_density("woodchuck", "a woodchuck")
        {'woodchuck': 15.384615384615385, 'a woodchuck': 15.384615384615385}

    The markers of the officialese style, 1 of 16 words each:
        >>> ss = StyleStats("However, prior to the hearing the board shall commence "
        ...                 "the review of the claims of the parties.")
        >>> ss.markers()["parentheticals"], ss.markers()["compound_prepositions"]
        (('however',), ('prior to',))
        >>> ss.markers()["cliches"], ss.describe("mean_sentence_len")
        (('commence',), 'plain English')

    Arguments:
        source (str|Document): Data source (a string or a Document)
        words_extractor (WordsExtractor): Word extraction tool; for a Document it is
            applied to its text
        stopwords (list[str]|set[str]): Stopwords for the water content; is_stopword if
            not set
        top_n (int): Number of the most frequent words for the academic nausea
            and the naturalness by Zipf's law
        cliches (list[str]|set[str]): List or set of clichés; OFFICIALESE_CLICHES if not set
        nausea_stopwords (list[str]|set[str]): Stopwords left out of the most frequent words
            of the academic nausea; is_stopword if not set

    Attributes:
        words (tuple[str]): Tuple of the extracted words
        forms (tuple[str]): Tuple of the unfiltered word forms folded by fold_form
        classic_nausea (float): Classic nausea
        academic_nausea (float): Academic nausea in percent
        water (float): Water content in percent
        spam (float): Spam score in percent
        zipf_naturalness (float): Naturalness by Zipf's law in percent
        verbal_nouns (float): Share of the verbal nouns among the nouns in percent
        compound_prepositions (float): Compound prepositions per 100 words
        parentheticals (float): Parenthetical expressions per 100 words
        cliches (float): Clichés per 100 words
        mean_sentence_len (float): Mean length of a sentence in words

    Methods:
        keyword_density: Density of keywords and phrases
        nausea_words: Most frequent significant words of the academic nausea
        markers: Markers of the officialese style found in the text
        describe: Reading of the mean length of a sentence by STYLE_NORMS, None for the
            other metrics
        get_stats: Getting the computed style metrics of the text
        to_dataframe: Getting the metrics as a table of one row
        by_parts: Getting the metrics of every sentence, line or paragraph
        print_stats: Printing the computed style metrics with descriptions

    Raises:
        SourceTypeError: If the source is neither a string nor a Document, the stopwords,
            the nausea stopwords or the clichés are not a list or a set of strings, or
            the extractor is of another type
        SourceError: If the source has no words; when the verbal nouns are read, if a
            Document lacks the parts of speech or the lemmas
        ParameterError: If the number of the most frequent words is not an integer or is
            below one
    """

    compound_prepositions_list = COMPOUND_PREPOSITIONS
    parentheticals_list = PARENTHETICALS
    cliches_list = OFFICIALESE_CLICHES
    stats_desc = STYLE_STATS_DESC
    level_scales: ClassVar[Mapping[str, tuple[tuple[float, str], ...]]] = {
        "mean_sentence_len": STYLE_NORMS["mean_sentence_len"]
    }

    def __init__(
        self,
        source: str | Document,
        *,
        words_extractor: anyts.WordsExtractor | None = None,
        stopwords: Collection[str] | None = None,
        top_n: int = NAUSEA_TOP_N,
        cliches: Collection[str] | None = None,
        nausea_stopwords: Collection[str] | None = None,
    ):
        super().__init__(
            source,
            words_extractor=words_extractor,
            stopwords=stopwords,
            top_n=top_n,
            cliches=cliches,
            nausea_stopwords=nausea_stopwords,
        )
        self._text: str | None = None
        self._nouns: list[tuple[str, str]] | None = None
        self._annotation_error = ""
        if isinstance(source, str):
            self._text = source
        else:
            try:
                self._nouns = _doc_nouns(source, self.messages)
            except SourceError as error:
                self._annotation_error = str(error)

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg (ents.utils.get_document)"""
        return get_document(source)

    def normalize(self, word: str) -> str:
        """The form of fold_form with the straight apostrophe (what’s more - what's more)"""
        return _normalize(word)

    def doc_words(self, document: Document) -> tuple[str, ...]:
        """The words of the core; the marks and the edges of the sentences between them serve
        the expressions of SET_OFF_PARENTHETICALS"""
        self._set_off = _set_off_places(document)
        self._n_sents = sum(has_words(sentence.text) for sentence in document.sentences)
        return super().doc_words(document)

    def _parenthetical_spans(self) -> list[tuple[int, int]]:
        """The bounds of find_parentheticals with the marks around the expressions; the hook
        is_phrase_match does not know the list of a phrase, which may be a cliché too"""
        return anyts.style_stats.find_parentheticals(
            self.forms,
            phrases=self.parentheticals_list,
            normalize=self.normalize,
            is_match=partial(_is_parenthetical_in_context, set_off=self._set_off),
        )

    def keyword_density(self, *keywords: str) -> dict[str, float]:
        """The density of the core, a keyword with a hyphen also as anySeg splits it
        (state-of-the-art)"""
        density = super().keyword_density(*keywords)
        for keyword in density:
            if (tokens := _split_hyphens(keyword)) != keyword:
                density[keyword] += super().keyword_density(tokens)[tokens]
        return density

    @classmethod
    def parts_document(cls, source: str | Document, /, **params: Any) -> Document:
        """The document of parse, a string with the analyses of enMorph in the context of its
        sentences, so that the nouns of a part are those of the whole text"""
        if isinstance(source, str):
            return _annotated(source)
        return super().parts_document(source, **params)

    def is_stopword(self, word: str) -> bool:
        """Stopword of STOPWORD_FORMS (is_stopword)"""
        return is_stopword(word)

    def is_parenthetical(self, word: str) -> bool:
        """Parenthetical expression of one word wherever it stands (is_parenthetical)"""
        return is_parenthetical(word)

    def expand_phrases(self, text: Sequence[str], phrases: Collection[str]) -> dict[str, str]:
        """Phrases with the forms of their verbs (expand_phrases)"""
        return expand_phrases(text, phrases)

    def nouns(self) -> list[tuple[str, str]]:
        """
        Getting the nouns of the text with their lemmas

        Description:
            The words tagged NOUN of a Document, or of a string analyzed by enMorph
            in the context of its sentences when they are first read

        Returns:
            list[tuple[str, str]]: Nouns folded by fold_form with their lemmas

        Raises:
            SourceError: If a Document lacks the parts of speech or the lemmas
        """
        if self._nouns is None:
            if self._text is None:
                raise SourceError(self._annotation_error)
            self._nouns = _doc_nouns(_annotated(self._text), self.messages)
        return self._nouns

    def is_verbal_noun(self, lemma: str) -> bool:
        """Noun derived from a verb (ents.utils.is_verbal_noun)"""
        return is_verbal_noun(lemma)

    @property
    def mean_sentence_len(self) -> float:
        return len(self.forms) / self._n_sents


def _normalize(word: str) -> str:
    """The form of fold_form with the straight apostrophe"""
    return fold_form(word).replace("’", "'")


@lru_cache(maxsize=1024)
def _split_hyphens(phrase: str) -> str:
    """A phrase with a hyphen in the words anySeg makes of it (win-win - win win, but e-mail)"""
    return " ".join(document_words(get_document(phrase))) if "-" in phrase else phrase


def _set_off_places(document: Document) -> tuple[bool, ...]:
    """Whether a mark of SET_OFF_MARKS or an edge of a sentence stands before every word of a
    document and after the last one"""
    places = []
    is_set_off, sentence = True, None
    for token in document.tokens:
        if token.sentence.index != sentence:
            is_set_off, sentence = True, token.sentence.index
        if has_words(token.text):
            places.append(is_set_off)
            is_set_off = False
        elif not SET_OFF_MARKS.isdisjoint(token.text) and not _is_glued_hyphen(
            document.text, token.start, token.end
        ):
            is_set_off = True
    return (*places, True)


def _is_glued_hyphen(text: str, start: int, end: int) -> bool:
    """Whether a token of a text is a hyphen inside a compound (second-party)"""
    return text[start:end] == "-" and not (
        text[start - 1 : start].isspace() or text[end : end + 1].isspace()
    )


def _is_parenthetical_in_context(
    text: Sequence[str],
    phrase: str,
    start: int,
    end: int,
    set_off: Sequence[bool] | None = None,
) -> bool:
    """Whether an occurrence of an expression of PARENTHETICALS is parenthetical: a mark or no word
    of PARENTHETICAL_BLOCKED_AFTER follows it, and one of SET_OFF_PARENTHETICALS is set off on
    both sides; without the places of _set_off_places the latter never is"""
    if phrase in SET_OFF_PARENTHETICALS:
        return set_off is not None and set_off[start] and set_off[end]
    if set_off is not None and set_off[end]:
        return True
    blocked = PARENTHETICAL_BLOCKED_AFTER.get(phrase, frozenset())
    return end == len(text) or _normalize(text[end]) not in blocked


def noun_lemmas(doc: Document) -> list[str]:
    """
    Getting the lemmas of the nouns of a Document

    Arguments:
        doc (Document): Document

    Returns:
        list[str]: Lemmas of the words tagged NOUN

    Raises:
        SourceTypeError: If the source is not a Document
        SourceError: If the source lacks the parts of speech or the lemmas
    """
    if not is_document(doc):
        raise SourceTypeError(f"A Document is expected, not {type(doc).__name__}")
    return [lemma for _, lemma in _doc_nouns(doc)]


def _doc_nouns(doc: Document, messages: Mapping[str, str] = MESSAGES) -> list[tuple[str, str]]:
    """The words of a Document tagged NOUN, folded by fold_form, with their lemmas"""
    document = get_document(doc)
    words = [word for word in get_tree(document).words if not is_punctuation(word.form)]
    if not any(word.upos for word in words) and (words or not any(document.column("upos"))):
        raise SourceError(messages["no_pos"])
    if not any(document.column("lemma")):
        raise SourceError(messages["no_lemmas"])
    return [(fold_form(word.form), word.lemma or "") for word in words if word.upos == "NOUN"]


def is_stopword(word: str) -> bool:
    """
    Checking whether a word is a stopword

    Description:
        The word forms of STOPWORDS and the expressions of is_parenthetical, in any
        case

    Arguments:
        word (str): Word

    Returns:
        bool: Result of the check

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ents.style_stats import is_stopword
        >>> is_stopword("Those"), is_stopword("however"), is_stopword("wood")
        (True, True, False)
    """
    check_word(word)
    return fold_form(word) in STOPWORD_FORMS


def is_parenthetical(word: str) -> bool:
    """
    Checking whether a word is a parenthetical expression wherever it stands

    Description:
        The one-word expressions of PARENTHETICALS (however, moreover,
        unfortunately) but those of SET_OFF_PARENTHETICALS (finally, indeed), in any
        case

    Arguments:
        word (str): Word

    Returns:
        bool: Result of the check

    Raises:
        SourceTypeError: If the word is not a string
    """
    check_word(word)
    return fold_form(word) in PARENTHETICAL_WORDS


def calc_verbal_nouns(nouns: Sequence[str]) -> float:
    """
    Computing the share of the verbal nouns

    Description:
        The share of the nouns derived from a verb (is_verbal_noun: decision,
        payment, use) in percent; nan without nouns

    Arguments:
        nouns (list[str]): Lemmas of the nouns

    Returns:
        float: Share in percent

    Raises:
        SourceTypeError: If the nouns are not a list of strings

    Example:
        >>> from ents.style_stats import calc_verbal_nouns
        >>> calc_verbal_nouns(["decision", "project", "payment", "house"])
        50.0
    """
    check_words(nouns, "nouns")
    verbal = sum(1 for lemma in nouns if is_verbal_noun(lemma))
    return safe_divide(verbal, len(nouns), default=nan) * 100


def _is_verb(word: str, alone: bool) -> bool:
    """Whether a word is the base form of a verb: more often than not when it stands alone, at all
    when other words follow"""
    probs = [
        item.prob
        for item in _get_morph_analyzer().analyze(word)
        if item.lemma == word and item.pos in ("VERB", "AUX")
    ]
    return sum(probs) > 0.5 if alone else bool(probs)


def expand_phrases(text: Sequence[str], phrases: Collection[str]) -> dict[str, str]:
    """
    Spelling out the phrases in the forms a text has

    Description:
        A phrase whose first word is the base form of a verb (enter into a
        contract with, utilize) takes the forms of the text with that lemma
        (entered into a contract with, utilizing), any lemma of the form as a
        verb or an auxiliary in enMorph; a phrase of one word does so when the word
        is a verb more often than not (utilize, but not plan). When phrases spell out the same
        words, a phrase written so wins over the forms of another, then the first
        phrase of a list or of a set in sorted order. A phrase with a hyphen is also
        spelled out in the words of anySeg (win-win - win win)

    Arguments:
        text (list[str]): List of words
        phrases (list[str]|set[str]): Phrases, words separated by spaces

    Returns:
        dict[str, str]: Phrases with the forms of their verbs, each with the phrase of
            the list it spells out

    Raises:
        SourceTypeError: If the words are not a list of strings or the phrases are not
            a list or a set of strings

    Example:
        >>> from ents.style_stats import expand_phrases
        >>> expand_phrases(["it", "took", "action", "to", "stop"], ["take action to", "prior to"])
        {'take action to': 'take action to', 'prior to': 'prior to', 'took action to': 'take action to'}
    """
    check_words(text)
    check_words(phrases, "phrases", ordered=False)
    split = [
        (phrase, words)
        for phrase in in_order(phrases)
        for spelling in dict.fromkeys((phrase, _split_hyphens(phrase)))
        if (words := _normalize(spelling).split())
    ]
    expanded: dict[str, str] = {}
    for phrase, words in split:
        expanded.setdefault(" ".join(words), phrase)
    heads = {words[0] for _, words in split}
    forms: dict[str, list[str]] = {}
    for form in dict.fromkeys(map(_normalize, text)):
        for lemma in _verb_lemmas(form):
            if lemma in heads:
                forms.setdefault(lemma, []).append(form)
    for phrase, words in split:
        # The first part of a noun with a hyphen is no verb of the text (buy-in - bought in)
        if words[0] != _normalize(phrase).split()[0]:
            continue
        if words[0] in forms and _is_verb(words[0], alone=len(words) == 1):
            for form in forms[words[0]]:
                expanded.setdefault(" ".join([form, *words[1:]]), phrase)
    return expanded


def calc_academic_nausea(
    text: Sequence[str],
    *,
    top_n: int = NAUSEA_TOP_N,
    stopwords: Collection[str] | None = None,
) -> float:
    """
    Computing the academic nausea

    Description:
        The summed frequency of the top_n most frequent significant words
        (find_nausea_words) per 100 words of the text (Advego); the exact
        formula of Advego is not published. The norm of Advego is 5-15%, for
        texts of several hundred words. The calc_academic_nausea of the core
        with is_stopword

    References:
        https://advego.com/text/seo/

    Arguments:
        text (list[str]): List of words
        top_n (int): Number of the most frequent words
        stopwords (list[str]|set[str]): Stopwords left out of the most frequent words;
            is_stopword if not set

    Returns:
        float: Value of the nausea in percent

    Raises:
        SourceTypeError: If the words are not a list of strings or the stopwords are not
            a list or a set of strings
        ParameterError: If top_n is not an integer or is below one
    """
    return anyts.style_stats.calc_academic_nausea(
        text, top_n=top_n, stopwords=stopwords, is_stopword=is_stopword, normalize=_normalize
    )


def find_nausea_words(
    text: Sequence[str],
    *,
    top_n: int = NAUSEA_TOP_N,
    stopwords: Collection[str] | None = None,
) -> dict[str, int]:
    """
    Finding the most frequent significant words of the academic nausea

    Description:
        The top_n most frequent words without the stopwords - those of the
        list passed, in any case, or of is_stopword - with their occurrences,
        the most frequent first and words of equal frequency in the order of
        the text. The find_nausea_words of the core with is_stopword

    Arguments:
        text (list[str]): List of words
        top_n (int): Number of the most frequent words
        stopwords (list[str]|set[str]): Stopwords; is_stopword if not set

    Returns:
        dict[str, int]: Occurrences of every word

    Raises:
        SourceTypeError: If the words are not a list of strings or the stopwords are not
            a list or a set of strings
        ParameterError: If top_n is not an integer or is below one

    Example:
        >>> from ents.style_stats import find_nausea_words
        >>> find_nausea_words(["cat", "and", "cat", "and", "dog"], top_n=1)
        {'cat': 2}
    """
    return anyts.style_stats.find_nausea_words(
        text, top_n=top_n, stopwords=stopwords, is_stopword=is_stopword, normalize=_normalize
    )


def calc_water(text: Sequence[str], *, stopwords: Collection[str] | None = None) -> float:
    """
    Computing the water content

    Description:
        The share of the words that carry no content in percent (Text.ru): the
        stopwords of is_stopword or of the list passed, in any case. The norms
        of Text.ru are set for Russian, which has no articles and few
        auxiliary verbs, so an English text has more water by its grammar
        alone. The calc_water of the core with is_stopword

    References:
        https://text.ru/seo

    Arguments:
        text (list[str]): List of words
        stopwords (list[str]|set[str]): List or set of stopwords; is_stopword if not set

    Returns:
        float: Value of the water content in percent

    Raises:
        SourceTypeError: If the words are not a list of strings or the stopwords are not
            a list or a set of strings
    """
    return anyts.style_stats.calc_water(
        text, stopwords=stopwords, is_water_word=is_stopword, normalize=_normalize
    )


def calc_phrase_density(text: Sequence[str], phrases: Collection[str]) -> float:
    """
    Computing the density of the phrases of a list

    Description:
        The number of occurrences of the phrases per 100 words, with the forms
        of the verbs of expand_phrases; used for the compound prepositions
        (COMPOUND_PREPOSITIONS) and the clichés (OFFICIALESE_CLICHES). The
        calc_phrase_density of the core with expand_phrases

    Arguments:
        text (list[str]): List of words
        phrases (list[str]|set[str]): Phrases, words separated by spaces

    Returns:
        float: Occurrences per 100 words

    Raises:
        SourceTypeError: If the words are not a list of strings or the phrases are not
            a list or a set of strings
    """
    return anyts.style_stats.calc_phrase_density(
        text, phrases, expand=expand_phrases, normalize=_normalize
    )


def calc_parentheticals(text: Sequence[str]) -> float:
    """
    Computing the density of the parenthetical expressions

    Description:
        The expressions of find_parentheticals per 100 words. The
        calc_parentheticals of the core with the English expressions

    Arguments:
        text (list[str]): List of words

    Returns:
        float: Parenthetical expressions per 100 words

    Raises:
        SourceTypeError: If the words are not a list of strings
    """
    return anyts.style_stats.calc_parentheticals(
        text,
        phrases=PARENTHETICALS,
        normalize=_normalize,
        is_match=_is_parenthetical_in_context,
    )


def find_parentheticals(text: Sequence[str]) -> list[tuple[int, int]]:
    """
    Finding the parenthetical expressions

    Description:
        The expressions of PARENTHETICALS that are parenthetical wherever they
        stand (however, for example), but not as a part of a preposition (as a
        result of). A list of words has no punctuation, so the expressions of
        SET_OFF_PARENTHETICALS (finally, that is), which StyleStats counts between
        marks, are not found

    Arguments:
        text (list[str]): List of words

    Returns:
        list[tuple[int, int]]: Bounds of the expressions found as slices of text, in order

    Raises:
        SourceTypeError: If the words are not a list of strings

    Example:
        >>> from ents.style_stats import find_parentheticals
        >>> find_parentheticals(["for", "example", "the", "cat", "however", "sleeps"])
        [(0, 2), (4, 5)]
    """
    return anyts.style_stats.find_parentheticals(
        text,
        phrases=PARENTHETICALS,
        normalize=_normalize,
        is_match=_is_parenthetical_in_context,
    )
