from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Sequence
from functools import partial
from typing import TYPE_CHECKING

import anyts.visualizers.highlight
from anyts.constants import ALLITERATION_MIN_WORD_LEN, ALLITERATION_THRESHOLD
from anyts.document import TreeWord, get_tree
from anyts.syntax_stats import get_children, get_phrase, get_words, is_root, phrase_len
from anyts.utils import check_words, has_words, in_order, is_number, is_punctuation, unchecked
from anyts.visualizers.highlight import (
    Highlight as Highlight,
    Sent as Sent,
    Word as Word,
    find_words,
    tokens_span,
)

from ..cohesion_stats import CohesionStats, is_connector_blocked
from ..constants import (
    COMPOUND_PREPOSITIONS,
    CONSONANT_FREQUENCIES,
    HIGHLIGHT_COMPLEX_SYL_FACTOR,
    HIGHLIGHT_DEFAULT_LAYERS,
    HIGHLIGHT_LAYER_ANNOTATIONS,
    HIGHLIGHT_LAYER_STYLES,
    HIGHLIGHT_LAYERS_DESC,
    LONG_SENT_WORD_FACTOR,
    OFFICIALESE_CLICHES,
    PARENTHETICALS,
    SOUND_SPELLINGS,
    VOWEL_SOUNDS,
)
from ..extractors import NUMBER_PATTERN
from ..lexical_stats import _dictionary_lemma, _is_out_of_bands, get_rank
from ..phon_stats import transcribe
from ..style_stats import (
    _is_parenthetical_in_context,
    _normalize,
    _set_off_places,
    expand_phrases,
    is_stopword,
)
from ..syllables import count_syllables
from ..syntax_stats import (
    PARTICLE_DEP,
    PASSIVE_AUX_DEP,
    _noun_strings,
    _phrasal_lemma,
    find_split_predicates,
    is_agentless,
    is_gerund_clause,
    is_get_passive,
    is_of_modifier,
    is_participle_clause,
    is_passive,
    is_phrasal_verb,
)
from ..utils import _annotated, get_document, is_verbal_noun, lemmatize, parse_document

if TYPE_CHECKING:
    from anyseg import Document

# Functions of a word of the tree without its check, for the words of the trees of this module
_get_children = unchecked(get_children)
_get_words = unchecked(get_words)
_is_root = unchecked(is_root)
_get_phrase = unchecked(get_phrase)
_phrase_len = unchecked(phrase_len)
_is_connector_blocked = unchecked(is_connector_blocked)
_find_split_predicates = unchecked(find_split_predicates)
_is_agentless = unchecked(is_agentless)
_is_gerund_clause = unchecked(is_gerund_clause)
_is_get_passive = unchecked(is_get_passive)
_is_of_modifier = unchecked(is_of_modifier)
_is_participle_clause = unchecked(is_participle_clause)
_is_passive = unchecked(is_passive)
_is_phrasal_verb = unchecked(is_phrasal_verb)


class HighlightedText(anyts.visualizers.highlight.HighlightedText):
    """
    Class for highlighting a text by layers, in the manner of the style checkers

    Description:
        Every layer marks the fragments a statistic of the library counts:
            long_sents - sentences of long_sent_word_factor words or more (BasicStats)
            complex_words - words of complex_syl_factor syllables or more (BasicStats)
            rare_words - words with a lemma beyond the embedded top 10000 (LexicalStats)
            passive - passive verb forms with their auxiliary be or get (SyntaxStats)
            participle_clauses - participial clauses (SyntaxStats)
            gerund_clauses - gerund clauses (SyntaxStats)
            of_chains - chains of complements with of and their head (SyntaxStats)
            noun_strings - noun strings (SyntaxStats)
            split_predicates - split predicates from the verb to the noun (SyntaxStats)
            phrasal_verbs - phrasal verbs from the verb to the particle (SyntaxStats)
            verbal_nouns - nouns derived from a verb (StyleStats)
            compound_prepositions - compound prepositions (StyleStats)
            cliches - clichés of OFFICIALESE_CLICHES or of the list passed (StyleStats)
            stopwords - stopwords of STOPWORDS or of the list passed, the water (StyleStats)
            parentheticals - parenthetical expressions (StyleStats)
            connectors - discourse markers, with the class and the kind in the note
                (CohesionStats)
            alliteration - repetitions of a consonant sound in neighbouring words,
                unlikely by the frequencies of the English sounds (PhonStats)
        HIGHLIGHT_LAYER_GROUPS groups the layers. A string is analyzed by
        enMorph, and for the syntactic layers and the connectors a string and a
        Document without a dependency parse are parsed (parse_document); for
        rare_words and verbal_nouns a Document must carry the parts of speech.
        By default the layers of HIGHLIGHT_DEFAULT_LAYERS are on. A word is
        complex from 4 syllables here; complex_syl_factor=3 shows the words of
        n_complex_words. The result shows in Jupyter as HTML with a legend
        (to_html); fragments of different layers may overlap

    Example:
        >>> from ents.visualizers import highlight
        >>> text = (
        ...     "The committee made a decision on the revision of the rules in the near future. "
        ...     "However, the cat sleeps."
        ... )
        >>> ht = highlight(text, layers=["cliches", "split_predicates"])
        >>> ht.counts
        {'split_predicates': 1, 'cliches': 1}
        >>> ht.highlights[0]
        Highlight(start=14, end=29, layer='split_predicates', note='split predicate: make decision')
        >>> highlight("In fact, it works.", layers="parentheticals").to_html(legend=False, css=False)
        '<div class="ents-highlight"><div class="ents-highlight-text"><span class="ents-hl ents-hl-parentheticals" title="parenthetical expression: &quot;in fact&quot;">In fact</span>, it works.</div></div>'

    Arguments:
        source (str|Document): Data source (a string or a Document)
        layers (list[str]|str): Layers of the highlighting; the layers of
            HIGHLIGHT_DEFAULT_LAYERS if not set; "all" - every layer
        long_sent_word_factor (int): Minimum number of words of a long sentence
        complex_syl_factor (int): Minimum number of syllables of a complex word
        stopwords (list[str]|set[str]): Stopwords; STOPWORDS and the one-word parenthetical
            expressions if not set
        cliches (list[str]|set[str]): List or set of clichés; OFFICIALESE_CLICHES if not set
        alliteration_threshold (float): Probability of a repetition of a consonant
            under an independent spread of the sounds, below which the repetition
            is alliteration

    Attributes:
        text (str): Text of the source
        layers (tuple[str]): Layers turned on, in the order of drawing
        highlights (tuple[Highlight]): Highlighted fragments in the order of the text
        counts (dict[str, int]): Number of fragments of every layer

    Methods:
        to_html: Getting the HTML markup of the highlighted text
        css: Getting the styles of the layers

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words
        SourceTypeError: If the stopwords or the clichés are not a list or a set of strings
        ParameterError: If a layer is unknown or not allowed by a Document that lacks
            its annotation (HIGHLIGHT_LAYER_ANNOTATIONS), or a threshold of a layer is
            out of its range
    """

    layers_desc = HIGHLIGHT_LAYERS_DESC
    default_layers = HIGHLIGHT_DEFAULT_LAYERS
    layer_annotations = HIGHLIGHT_LAYER_ANNOTATIONS
    layer_styles = HIGHLIGHT_LAYER_STYLES
    css_prefix = "ents"

    def __init__(
        self,
        source: str | Document,
        *,
        layers: Iterable[str] | str | None = None,
        long_sent_word_factor: int = LONG_SENT_WORD_FACTOR,
        complex_syl_factor: int = HIGHLIGHT_COMPLEX_SYL_FACTOR,
        stopwords: Collection[str] | None = None,
        cliches: Collection[str] | None = None,
        alliteration_threshold: float = ALLITERATION_THRESHOLD,
    ):
        anyts.visualizers.highlight.check_params(
            long_sent_word_factor,
            complex_syl_factor,
            alliteration_threshold,
            messages=self.messages,
        )
        if stopwords is not None:
            check_words(stopwords, "stopwords", ordered=False)
            stopwords = in_order(stopwords)
        if cliches is not None:
            check_words(cliches, "clichés", ordered=False)
            cliches = in_order(cliches)
        self._long_sent_word_factor = long_sent_word_factor
        self._complex_syl_factor = complex_syl_factor
        self._stopwords = stopwords
        self._cliches = cliches
        self._alliteration_threshold = alliteration_threshold
        # A generator or a set of layers is read twice: here and in the core
        chosen = (
            tuple(layers)
            if isinstance(layers, Iterable) and not isinstance(layers, str | Sequence)
            else layers
        )
        self._tree = _needs_tree(self.default_layers if chosen is None else chosen)
        super().__init__(source, layers=chosen)

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg, a string with the analyses of enMorph in the context of its
        sentences; for the layers that read the tree its parse (ents.utils.parse_document)"""
        if self._tree:
            return parse_document(source)
        return _annotated(source) if isinstance(source, str) else get_document(source)

    def find(
        self, layer: str, words: Sequence[Word], sents: Sequence[Sent], doc: Document
    ) -> list[Highlight]:
        """
        Finding the fragments of a layer

        Arguments:
            layer (str): Layer of the highlighting
            words (list[Word]): Words of the text with their positions
            sents (list[Sent]): Sentences of the text with their positions
            doc (Document): Document of the source (parse)

        Returns:
            list[Highlight]: Fragments of the layer
        """
        if layer in SYNTAX_FINDERS:
            return SYNTAX_FINDERS[layer](doc)
        finders: dict[str, Callable[[], list[Highlight]]] = {
            "long_sents": lambda: find_long_sents(sents, self._long_sent_word_factor),
            "complex_words": lambda: find_complex_words(words, self._complex_syl_factor),
            "rare_words": lambda: find_rare_words(doc),
            "stopwords": lambda: find_stopwords(words, stopwords=self._stopwords),
            "verbal_nouns": lambda: find_verbal_nouns(words),
            "compound_prepositions": lambda: find_compound_prepositions(words),
            "cliches": lambda: find_cliches(words, cliches=self._cliches),
            "parentheticals": lambda: find_parentheticals(words, document=doc),
            "connectors": lambda: find_connector_highlights(words, sents, document=doc),
            "alliteration": lambda: find_alliteration(
                words, threshold=self._alliteration_threshold, sents=sents
            ),
        }
        return finders[layer]()


def _needs_tree(layers: object) -> bool:
    """Whether the layers read the dependency tree: the syntactic layers and the connectors; the
    core checks wrong layers"""
    if isinstance(layers, str):
        return layers == "all" or layers in TREE_LAYERS
    return isinstance(layers, Sequence) and any(
        isinstance(layer, str) and layer in TREE_LAYERS for layer in layers
    )


def highlight(
    source: str | Document,
    *,
    layers: Iterable[str] | str | None = None,
    long_sent_word_factor: int = LONG_SENT_WORD_FACTOR,
    complex_syl_factor: int = HIGHLIGHT_COMPLEX_SYL_FACTOR,
    stopwords: Collection[str] | None = None,
    cliches: Collection[str] | None = None,
    alliteration_threshold: float = ALLITERATION_THRESHOLD,
) -> HighlightedText:
    """
    Highlighting a text by layers, in the manner of the style checkers

    Description:
        The layers and the annotations of a Document they need are described in
        HighlightedText

    Arguments:
        source (str|Document): Data source (a string or a Document)
        layers (list[str]|str): Layers of the highlighting; the layers of
            HIGHLIGHT_DEFAULT_LAYERS if not set; "all" - every layer
        long_sent_word_factor (int): Minimum number of words of a long sentence
        complex_syl_factor (int): Minimum number of syllables of a complex word
        stopwords (list[str]|set[str]): Stopwords; STOPWORDS and the one-word parenthetical
            expressions if not set
        cliches (list[str]|set[str]): List or set of clichés; OFFICIALESE_CLICHES if not set
        alliteration_threshold (float): Probability of a repetition of a consonant
            under an independent spread of the sounds, below which the repetition
            is alliteration

    Returns:
        HighlightedText: Highlighted text with an HTML view for Jupyter

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words
        SourceTypeError: If the stopwords or the clichés are not a list or a set of strings
        ParameterError: If a layer is unknown or not allowed by a Document that lacks
            its annotation (HIGHLIGHT_LAYER_ANNOTATIONS), or a threshold of a layer is
            out of its range
    """
    return HighlightedText(
        source,
        layers=layers,
        long_sent_word_factor=long_sent_word_factor,
        complex_syl_factor=complex_syl_factor,
        stopwords=stopwords,
        cliches=cliches,
        alliteration_threshold=alliteration_threshold,
    )


def plural(n: int, noun: str) -> str:
    """
    Writing a number with its noun in the singular or the plural

    Arguments:
        n (int): Number
        noun (str): Noun in the singular, whose plural adds s

    Returns:
        str: Number with the noun
    """
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def find_long_sents(sents: Iterable[Sent], long_sent_word_factor: int) -> list[Highlight]:
    """
    Finding the long sentences

    Description:
        The find_long_sents of the core with the note of the number of words

    Arguments:
        sents (list[Sent]): Sentences with their positions and numbers of words
        long_sent_word_factor (int): Minimum number of words of a long sentence

    Returns:
        list[Highlight]: Fragments of the layer long_sents

    Raises:
        ParameterError: If the number of words is not an integer of at least one
    """
    return anyts.visualizers.highlight.find_long_sents(
        sents, long_sent_word_factor, note=lambda n: f"long sentence, {plural(n, 'word')}"
    )


def find_complex_words(words: Iterable[Word], complex_syl_factor: int) -> list[Highlight]:
    """
    Finding the complex words

    Description:
        The find_complex_words of the core with the syllables of count_syllables

    Arguments:
        words (list[Word]): Words with their positions
        complex_syl_factor (int): Minimum number of syllables of a complex word

    Returns:
        list[Highlight]: Fragments of the layer complex_words

    Raises:
        ParameterError: If the number of syllables is not an integer of at least one
    """
    return anyts.visualizers.highlight.find_complex_words(
        words,
        complex_syl_factor,
        count_syllables,
        note=lambda n: f"complex word, {plural(n, 'syllable')}",
    )


def find_stopwords(
    words: Iterable[Word], *, stopwords: Collection[str] | None = None
) -> list[Highlight]:
    """
    Finding the stopwords

    Description:
        The words are matched in any case

    Arguments:
        words (list[Word]): Words with their positions
        stopwords (list[str]|set[str]): List or set of stopwords; is_stopword if not set

    Returns:
        list[Highlight]: Fragments of the layer stopwords

    Raises:
        SourceTypeError: If the stopwords are not a list or a set of strings
    """
    if stopwords is None:
        return find_words(words, lambda word: is_stopword(word.text), "stopwords", note="stopword")
    check_words(stopwords, "stopwords", ordered=False)
    chosen = {_normalize(word) for word in stopwords}
    return find_words(
        words, lambda word: _normalize(word.text) in chosen, "stopwords", note="stopword"
    )


def find_rare_words(doc: Document) -> list[Highlight]:
    """
    Finding the rare words

    Description:
        The words whose lemma is beyond the 10,000 most frequent ones (get_rank), as
        p_beyond_top10000 of LexicalStats counts them: no numbers, abbreviations with
        periods or single letters

    Arguments:
        doc (Document): Document with the parts of speech

    Returns:
        list[Highlight]: Fragments of the layer rare_words
    """
    return [
        Highlight(word.start, word.end, "rare_words", "rare word: beyond the top 10000")
        for word in get_tree(doc).words
        if has_words(word.form)
        and not is_number(word.form.removesuffix("."), pattern=NUMBER_PATTERN)
        and get_rank(_dictionary_lemma(word.form, word.upos or "")) is None
        and not _is_out_of_bands(word.form, None)
    ]


def find_verbal_nouns(words: Iterable[Word]) -> list[Highlight]:
    """
    Finding the verbal nouns

    Description:
        The words tagged NOUN with a lemma derived from a verb (is_verbal_noun)

    Arguments:
        words (list[Word]): Words with their parts of speech and lemmas

    Returns:
        list[Highlight]: Fragments of the layer verbal_nouns
    """
    return find_words(
        words,
        lambda word: word.pos == "NOUN" and word.lemma is not None and is_verbal_noun(word.lemma),
        "verbal_nouns",
        note="verbal noun",
    )


def find_phrase_highlights(
    words: Sequence[Word],
    phrases: Collection[str],
    layer: str,
    label: str,
    *,
    is_match: Callable[[Sequence[str], str, int, int], bool] | None = None,
) -> list[Highlight]:
    """
    Finding the phrases of a list

    Description:
        The phrases are matched with the forms of their verbs (expand_phrases); a
        fragment covers the words from the first to the last, and the note gives the
        phrase of the list. The find_phrase_highlights of the core

    Arguments:
        words (list[Word]): Words with their positions
        phrases (list[str]|set[str]): Phrases, words separated by spaces
        layer (str): Layer of the highlighting
        label (str): Label of the fragment in the note
        is_match (callable): Whether an occurrence counts in its context (the words of
            the text, the phrase of the list, the bounds of the occurrence); every one
            if not given

    Returns:
        list[Highlight]: Fragments of the layer

    Raises:
        SourceTypeError: If the phrases are not a list or a set of strings
    """
    return anyts.visualizers.highlight.find_phrase_highlights(
        words,
        expand_phrases([word.text for word in words], phrases),
        layer,
        note=lambda phrase: f'{label}: "{phrase}"',
        normalize=_normalize,
        is_match=is_match,
    )


def find_compound_prepositions(words: Sequence[Word]) -> list[Highlight]:
    """
    Finding the compound prepositions of COMPOUND_PREPOSITIONS

    Arguments:
        words (list[Word]): Words with their positions

    Returns:
        list[Highlight]: Fragments of the layer compound_prepositions
    """
    return find_phrase_highlights(
        words, COMPOUND_PREPOSITIONS, "compound_prepositions", "compound preposition"
    )


def find_cliches(
    words: Sequence[Word], *, cliches: Collection[str] | None = None
) -> list[Highlight]:
    """
    Finding the clichés

    Arguments:
        words (list[Word]): Words with their positions
        cliches (list[str]|set[str]): List or set of clichés; OFFICIALESE_CLICHES if not set

    Returns:
        list[Highlight]: Fragments of the layer cliches

    Raises:
        SourceTypeError: If the clichés are not a list or a set of strings
    """
    phrases = OFFICIALESE_CLICHES if cliches is None else cliches
    return find_phrase_highlights(words, phrases, "cliches", "cliché")


def find_parentheticals(
    words: Sequence[Word], *, document: Document | None = None
) -> list[Highlight]:
    """
    Finding the parenthetical expressions of PARENTHETICALS

    Description:
        With the document of the words an expression of SET_OFF_PARENTHETICALS counts
        where marks set it off, as in StyleStats; without it none of them counts

    Arguments:
        words (list[Word]): Words with their positions
        document (Document): Document of the words

    Returns:
        list[Highlight]: Fragments of the layer parentheticals
    """
    return find_phrase_highlights(
        words,
        PARENTHETICALS,
        "parentheticals",
        "parenthetical expression",
        is_match=partial(
            _is_parenthetical_in_context,
            set_off=None if document is None else _set_off_places(document),
        ),
    )


def find_connector_highlights(
    words: Sequence[Word], sents: Sequence[Sent], *, document: Document
) -> list[Highlight]:
    """
    Finding the connectors

    Description:
        The connectors that CohesionStats finds inside every sentence; the note gives
        the class and the kind of the connector. The find_connector_highlights of the
        core

    Arguments:
        words (list[Word]): Words with their positions
        sents (list[Sent]): Sentences with their positions
        document (Document): Document of the words, with a dependency parse for the
            rules by its tree (is_connector_blocked)

    Returns:
        list[Highlight]: Fragments of the layer connectors
    """
    # The words of a contraction have one place, and a connector starts at the first
    firsts: dict[int, TreeWord] = {}
    for word in get_tree(document).words:
        firsts.setdefault(word.start, word)
    return anyts.visualizers.highlight.find_connector_highlights(
        words,
        sents,
        CohesionStats.connector_matcher(),
        note=lambda found: f'connector "{found.text}": {found.cls}, {found.kind}',
        text=document.text,
        blocked=lambda word: _is_connector_blocked(firsts[word.start]),
    )


def get_stem_sounds(word: str) -> tuple[str, ...]:
    """
    Getting the sounds of the stem of a word form

    Description:
        The common start of the transcriptions of the word form and of its lemma
        (transcribe, lemmatize), whatever their vowels: dogs - d ɑ g, sang - s æ ŋ. When
        it is shorter than two sounds, as for the suppletive forms (went - go), the stem
        is the whole word form

    Arguments:
        word (str): Word form in lower case

    Returns:
        tuple[str]: Sounds of the stem

    Raises:
        SourceTypeError: If the word is not a string
    """
    sounds, lemma_sounds = transcribe(word), transcribe(lemmatize(word))
    length = 0
    for sound, lemma_sound in zip(sounds, lemma_sounds, strict=False):
        if sound != lemma_sound and not VOWEL_SOUNDS.issuperset({sound, lemma_sound}):
            break
        length += 1
    return sounds[:length] if length >= 2 else sounds


def calc_alliteration_runs(
    text: Sequence[str], *, threshold: float = ALLITERATION_THRESHOLD
) -> list[tuple[int, int, str]]:
    """
    Finding the repetitions of a consonant sound in neighbouring words

    Description:
        A repetition is a run of two neighbouring words or more with the same
        consonant sound in the stem of each (get_stem_sounds); the words shorter
        than three letters, the stopwords and the words without vowels neither
        break nor continue a run. The probability of a run under an independent
        spread of the sounds is the product over its words of 1 - (1 - f)^n,
        where f is the frequency of the consonant in CONSONANT_FREQUENCIES and n
        the number of the sounds of the stem; a run is alliteration when the
        probability is below the threshold. The calc_alliteration_runs of the core

    Arguments:
        text (list[str]): List of words
        threshold (float): Probability threshold

    Returns:
        list[tuple[int, int, str]]: Positions of the first word and after the last
            word of every run and its consonant, in the order of the text

    Raises:
        SourceTypeError: If the words are not a list of strings
        ParameterError: If the threshold does not lie in (0, 1]
    """
    return anyts.visualizers.highlight.calc_alliteration_runs(
        text,
        CONSONANT_FREQUENCIES,
        threshold=threshold,
        stem=get_stem_sounds,
        is_transparent=_is_transparent,
    )


def _is_transparent(word: str) -> bool:
    """A word that neither breaks nor continues a run: short, a stopword or without vowels"""
    return (
        len(word) < ALLITERATION_MIN_WORD_LEN
        or is_stopword(word)
        or VOWEL_SOUNDS.isdisjoint(transcribe(word))
    )


def find_alliteration(
    words: Sequence[Word],
    *,
    threshold: float = ALLITERATION_THRESHOLD,
    sents: Sequence[Sent] | None = None,
) -> list[Highlight]:
    """
    Finding the alliterations

    Description:
        The repetitions are looked for inside the sentences, in the whole text
        without them; the note gives the sound and the letters that write it.
        The find_alliteration of the core

    Arguments:
        words (list[Word]): Words with their positions
        threshold (float): Probability threshold, see calc_alliteration_runs
        sents (list[Sent]): Sentences with their positions

    Returns:
        list[Highlight]: Fragments of the layer alliteration

    Raises:
        ParameterError: If the threshold does not lie in (0, 1]
    """
    return anyts.visualizers.highlight.find_alliteration(
        words,
        sents,
        CONSONANT_FREQUENCIES,
        threshold=threshold,
        stem=get_stem_sounds,
        is_transparent=_is_transparent,
        note=_alliteration_note,
    )


def _alliteration_note(sound: str) -> str:
    """Note of an alliteration: the sound and the letters that write it"""
    spellings = SOUND_SPELLINGS[sound]
    return f"alliteration on /{sound}/" + (f" ({spellings})" if spellings != sound else "")


def find_passive(doc: Document) -> list[Highlight]:
    """
    Finding the passive verb forms

    Description:
        A form of is_passive is highlighted with its auxiliary (was built, got
        fired); the note tells the passive with get from the one with be, and a
        passive without an agent

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer passive
    """
    highlights = []
    for token in _get_words(get_tree(doc).words):
        if not _is_passive(token):
            continue
        auxiliaries = [child for child in token.children if child.deprel == PASSIVE_AUX_DEP]
        note = "passive with get" if _is_get_passive(token) else "passive with be"
        if _is_agentless(token):
            note += ", no agent"
        highlights.append(Highlight(*tokens_span([token, *auxiliaries]), "passive", note))
    return highlights


def _find_clauses(
    doc: Document, is_clause: Callable[[TreeWord], bool], layer: str, label: str
) -> list[Highlight]:
    """The clauses of a layer, from the first word of the phrase to the last one"""
    return [
        Highlight(
            *tokens_span(_get_phrase(token)),
            layer,
            f"{label}, {plural(_phrase_len(token), 'word')}",
        )
        for token in _get_words(get_tree(doc).words)
        if is_clause(token)
    ]


def find_participle_clauses(doc: Document) -> list[Highlight]:
    """
    Finding the participial clauses

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer participle_clauses
    """
    return _find_clauses(doc, _is_participle_clause, "participle_clauses", "participial clause")


def find_gerund_clauses(doc: Document) -> list[Highlight]:
    """
    Finding the gerund clauses

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer gerund_clauses
    """
    return _find_clauses(doc, _is_gerund_clause, "gerund_clauses", "gerund clause")


def find_split_predicate_highlights(doc: Document) -> list[Highlight]:
    """
    Finding the split predicates

    Description:
        The pairs of a light verb and a noun of find_split_predicates; a fragment
        covers the words from the first to the last of the pair (made a decision)

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer split_predicates
    """
    return anyts.visualizers.highlight.find_split_predicate_highlights(
        _find_split_predicates(get_tree(doc).words),
        note=lambda verb, noun: (
            f"split predicate: {_phrasal_lemma(verb)} {noun.lemma or noun.form.lower()}"
        ),
    )


def find_phrasal_verbs(doc: Document) -> list[Highlight]:
    """
    Finding the phrasal verbs

    Description:
        A fragment covers the words from the verb to its particle (picked it up)

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer phrasal_verbs
    """
    highlights = []
    for token in _get_words(get_tree(doc).words):
        if _is_phrasal_verb(token):
            particles = [child for child in token.children if child.deprel == PARTICLE_DEP]
            note = f"phrasal verb: {_phrasal_lemma(token)}"
            highlights.append(Highlight(*tokens_span([token, *particles]), "phrasal_verbs", note))
    return highlights


def find_noun_strings(doc: Document) -> list[Highlight]:
    """
    Finding the noun strings

    Description:
        The strings of calc_noun_strings: mine worker safety procedures

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer noun_strings
    """
    return [
        Highlight(*tokens_span(nouns), "noun_strings", f"string of {plural(len(nouns), 'noun')}")
        for nouns in _noun_strings(_get_words(get_tree(doc).words))
    ]


def _of_chain(token: TreeWord) -> tuple[list[TreeWord], int]:
    """The words of a chain from its first complement and its length"""
    tokens = [token]
    depth = 1
    for child in _get_children(token):
        if _is_of_modifier(child):
            child_tokens, child_depth = _of_chain(child)
            tokens += child_tokens
            depth = max(depth, child_depth + 1)
    return tokens, depth


def find_of_chains(doc: Document) -> list[Highlight]:
    """
    Finding the chains of of

    Description:
        The chains of calc_of_chains; a fragment covers the head and every complement
        of the chain: the growth of the efficiency of the use of resources

    Arguments:
        doc (Document): Document with a dependency parse

    Returns:
        list[Highlight]: Fragments of the layer of_chains
    """
    highlights = []
    for token in _get_words(get_tree(doc).words):
        if not _is_of_modifier(token):
            continue
        head = token.head or token
        if not _is_root(token) and not is_punctuation(head.form) and _is_of_modifier(head):
            continue
        chain, depth = _of_chain(token)
        if depth >= 2:
            note = f"chain of {plural(depth, 'complement')} with of"
            highlights.append(Highlight(*tokens_span([head, *chain]), "of_chains", note))
    return highlights


# Finders of the layers read from the dependency tree of a document
SYNTAX_FINDERS: dict[str, Callable[[Document], list[Highlight]]] = {
    "passive": find_passive,
    "participle_clauses": find_participle_clauses,
    "gerund_clauses": find_gerund_clauses,
    "of_chains": find_of_chains,
    "noun_strings": find_noun_strings,
    "split_predicates": find_split_predicate_highlights,
    "phrasal_verbs": find_phrasal_verbs,
}
# Layers that read the dependency tree: the syntactic ones and the connectors (is_connector_blocked)
TREE_LAYERS = frozenset({*SYNTAX_FINDERS, "connectors"})
