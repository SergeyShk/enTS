from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, NamedTuple

import anyts.cohesion_stats
from anyts.cohesion_stats import (
    CohesionWord,
    Connector as Connector,
    ConnectorMatcher,
    calc_forward_overlap as calc_forward_overlap,
)
from anyts.constants import CONTENT_UD_POS
from anyts.utils import fold_form, has_feature, unchecked

from .constants import (
    COHESION_STATS_DESC,
    CONNECTOR_BLOCKED_AFTER,
    CONNECTOR_BLOCKED_AFTER_POS,
    CONNECTOR_BLOCKED_BEFORE,
    CONNECTOR_COMMENT_MARKS,
    CONNECTOR_CONJUNCTIONS,
    CONNECTOR_DEGREE_ADVERBS,
    CONNECTOR_ONLY_AFTER,
    CONNECTOR_PARCELLATION,
    CONNECTOR_POS,
    CONNECTOR_POS_EXTRA,
    CONNECTOR_QUESTION_RELATIONS,
    CONNECTOR_RELATIVES,
    CONNECTOR_SPLIT_BY_MARKS,
    CONNECTOR_SUBORDINATORS,
    CONNECTOR_THAT_WORDS,
)
from .utils import _first_conjunct, _fold, _load_once, _takes_word, get_document, parse_document

if TYPE_CHECKING:
    from anyseg import Document
    from anyts.document import TreeWord

CONNECTORS_FILE = Path(__file__).parent / "resources" / "connectors.tsv"
CLOSING_QUOTES = frozenset("\"'”’")
COORDINATORS = frozenset({"and", "or", "but", "&"})
DO_FORMS = frozenset({"do", "does", "did", "done", "doing"})
# Beginnings of the subject after an auxiliary: so did the price, but he was ill and so was sent home
NOMINALS = frozenset({"DET", "NOUN", "NUM", "PRON", "PROPN"})


class WordInfo(NamedTuple):
    """
    Features of a word used by the cohesion statistics

    Attributes:
        lemma (str): Lemma of the word
        noun (bool): Whether the word is a noun
        pronoun (bool): Whether the word is a pronoun
        demonstrative (bool): Whether the word is a demonstrative
        argument (bool): Whether the word is an argument - a noun or a pronoun
        content (bool): Whether the word is a content word
        tense (str): Tense of a finite predicate: Pres, Past or Fut
        aspect (str): Aspect of a finite predicate: Simp, Prog, Perf or PerfProg
    """

    lemma: str
    noun: bool
    pronoun: bool
    demonstrative: bool
    argument: bool
    content: bool
    tense: str | None
    aspect: str | None


class EnglishConnectorMatcher(ConnectorMatcher):
    """
    Matcher of the English connectors in the words of a sentence

    Description:
        Extends the ConnectorMatcher of the anyTS core with the rules of English. A
        preposition is no connector (after the meeting) but for those of
        CONNECTOR_POS_EXTRA; a word of another phrase is dropped by its neighbours
        (and so on, as if, so that is why: CONNECTOR_BLOCKED_AFTER,
        CONNECTOR_BLOCKED_BEFORE, CONNECTOR_BLOCKED_AFTER_POS), and an adverb of
        CONNECTOR_ONLY_AFTER inside a clause too (he is still here). A connector
        opening a sentence links it to the ones before unless it is a subordinator:
        one of CONNECTOR_SUBORDINATORS (when, because of) or a one-word one tagged
        SCONJ or ADP, but for those of CONNECTOR_PARCELLATION (Because...)

    Example:
        >>> from ents.cohesion_stats import EnglishConnectorMatcher, load_connectors
        >>> EnglishConnectorMatcher(load_connectors()).find(["In", "fact", "he", "left"])
        [Connector(sent=0, start=0, end=2, text='in fact', cls='reformulative', kind='secondary')]

    Raises:
        SourceTypeError: If the connectors are not a dictionary of a phrase and a pair of
            strings
        ParameterError: If a class or a kind of the dictionary is unknown
    """

    pos_tags = CONNECTOR_POS
    pos_extra = CONNECTOR_POS_EXTRA
    blocked_after = CONNECTOR_BLOCKED_AFTER
    blocked_before = CONNECTOR_BLOCKED_BEFORE
    blocked_after_pos = CONNECTOR_BLOCKED_AFTER_POS
    only_after = CONNECTOR_ONLY_AFTER
    split_by_marks = CONNECTOR_SPLIT_BY_MARKS
    subordinators = CONNECTOR_SUBORDINATORS
    parcellation = CONNECTOR_PARCELLATION

    def normalize(self, text: str, /) -> str:
        """Folded form of a word without the marks of typesetting (that’s why)"""
        return _fold(text)


class CohesionStats(anyts.cohesion_stats.CohesionStats):
    """
    Class for computing the cohesion statistics of a text

    Description:
        Extends the CohesionStats of the anyTS core with the English layer: a string is
        parsed by enMorph and enSyntax (parse_document), a Document is read as it is and
        must carry the parts of speech and the lemmas; the tense and the aspect are
        those of the finite predicates (token_info), and the connectors (because,
        however, for example) are found in the dictionary of load_connectors by
        EnglishConnectorMatcher and is_connector_blocked

    References:
        https://doi.org/10.1017/CBO9780511894664 (McNamara et al. 2014, Coh-Metrix)
        https://doi.org/10.3758/s13428-015-0651-7 (Crossley et al. 2016, TAACO)

    Example:
        >>> from ents import CohesionStats
        >>> text = ("The cat was at the window. It was watching the birds. "
        ...         "However, the birds flew away and the cat fell asleep.")
        >>> cs = CohesionStats(text)
        >>> cs.noun_overlap_adjacent
        0.5
        >>> cs.lemmas[1]
        ('it', 'be', 'watch', 'the', 'bird')
        >>> cs.connector_spans
        (Connector(sent=2, start=0, end=1, text='however', cls='adversative', kind='primary'),
         Connector(sent=2, start=5, end=6, text='and', cls='additive', kind='primary'))

    Arguments:
        source (str|Document): Data source (a string or a Document)
        sents_extractor (SentsExtractor): Sentence extraction tool; an extractor
            given here is used whatever the source
        connectors (dict[str, tuple[str, str]]): Dictionary of the connectors - class
            and kind by connector; without it the dictionary of resources is used
        blank_lines (bool): Start the paragraphs after the blank lines alone, for a text
            whose lines are wrapped inside its paragraphs; after every line break by
            default

    Attributes:
        sents_extractor (SentsExtractor|None): Sentence extraction tool given
        blank_lines (bool): Whether the paragraphs start after the blank lines alone
        words (tuple[tuple[str, ...], ...]): Tuple of the words of every sentence
        lemmas (tuple[tuple[str, ...], ...]): Tuple of the lemmas of every sentence
        n_sents (int): Number of sentences containing words
        n_paragraphs (int): Number of paragraphs - lines of the text (parts between blank
            lines with blank_lines) with content words; a line without them, such as the
            number of a chapter, joins the next one
        n_words (int): Number of words
        n_nouns (int): Number of nouns
        n_pronouns (int): Number of pronouns
        n_demonstratives (int): Number of demonstratives
        n_content_words (int): Number of content words
        n_given (int): Number of content words whose lemma was used before
        n_connectors (int): Number of connectors
        n_inter_connectors (int): Number of connectors that open a sentence and link it to
            the ones before, outside get_stats
        connector_spans (tuple[Connector]): Tuple of the occurrences of the connectors
        c_connectors (dict[str, int]): Distribution of the occurrences by connector
        noun_overlap_adjacent (float): Share of adjacent pairs of sentences sharing a noun
        noun_overlap_all (float): Share of all pairs of sentences sharing a noun
        argument_overlap_adjacent (float): Share of adjacent pairs sharing a noun or a pronoun
        argument_overlap_all (float): Share of all pairs sharing a noun or a pronoun
        content_overlap_adjacent (float): Share of adjacent pairs sharing a content word
        content_overlap_all (float): Share of all pairs sharing a content word
        content_overlap_prop_adjacent (float): Mean share of shared content words
            in adjacent pairs of sentences
        content_overlap_prop_all (float): Mean share of shared content words
            in all pairs of sentences
        noun_overlap_2_sent (float): Share of the nouns of a sentence repeated in one of
            the next two sentences
        argument_overlap_2_sent (float): Share of the arguments of a sentence repeated in
            one of the next two sentences
        content_overlap_2_sent (float): Share of the content words of a sentence repeated
            in one of the next two sentences
        noun_overlap_para (float): Share of the nouns of a paragraph repeated in the next one
        argument_overlap_para (float): Share of the arguments of a paragraph repeated in the
            next one
        content_overlap_para (float): Share of the content words of a paragraph repeated in
            the next one
        p_pronouns (float): Share of pronouns among the words
        pronoun_noun_ratio (float): Ratio of the number of pronouns to the number of nouns
        p_demonstratives (float): Share of demonstratives among the words
        p_given (float): Share of content words whose lemma was used before in the text
        tense_repetition (float): Share of adjacent pairs of sentences with the same
            dominant tense
        aspect_repetition (float): Share of adjacent pairs of sentences with the same
            dominant aspect
        mood_repetition (float): Share of adjacent pairs of sentences with the same
            dominant mood, outside get_stats
        temporal_cohesion (float): Mean of the repetition of the tense and of the aspect
        connectors (float): Connectors per 1000 words
        connectors_inter (float): Connectors linking a sentence to the ones before per
            1000 words: those opening a sentence, unless a subordinator
        connectors_intra (float): Connectors linking the parts of a sentence per 1000
            words
        connectors_causal (float): Causal connectors per 1000 words
        connectors_adversative (float): Adversative connectors per 1000 words
        connectors_concessive (float): Concessive connectors per 1000 words
        connectors_temporal (float): Temporal connectors per 1000 words
        connectors_additive (float): Additive connectors per 1000 words
        connectors_conditional (float): Conditional connectors per 1000 words
        connectors_reformulative (float): Reformulative connectors per 1000 words
        connectors_primary (float): Primary connectors per 1000 words
        connectors_secondary (float): Secondary connectors per 1000 words

    Methods:
        describe: Reading of a statistic by its scale, None for every statistic
        get_stats: Getting the computed cohesion statistics of the text
        to_dataframe: Getting the statistics as a table of one row
        by_parts: Getting the statistics of every line or paragraph
        print_stats: Printing the computed cohesion statistics with descriptions

    Raises:
        SourceTypeError: If the source is neither a string nor a Document, the
            extractor is of another type, or the connectors are not a dictionary of
            phrases and pairs of strings
        SourceError: If the source has no words, or a Document has no parts of speech
            or no lemmas
        ParameterError: If the dictionary of connectors has an unknown class or kind,
            or blank_lines is not a bool
    """

    connector_matcher_class = EnglishConnectorMatcher
    stats_desc = COHESION_STATS_DESC

    def __init__(
        self,
        source: str | Document,
        *,
        sents_extractor: anyts.SentsExtractor | None = None,
        connectors: Mapping[str, tuple[str, str]] | None = None,
        blank_lines: bool = False,
    ):
        super().__init__(
            source, sents_extractor=sents_extractor, connectors=connectors, blank_lines=blank_lines
        )

    @classmethod
    def load_connectors(cls) -> Mapping[str, tuple[str, str]]:
        """Dictionary of the English connectors (load_connectors)"""
        return load_connectors()

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg: a string with the parse of enMorph and enSyntax
        (parse_document), a Document as it is (get_document)"""
        if isinstance(source, str):
            return parse_document(source)
        return get_document(source)

    def word_info(self, word: TreeWord) -> CohesionWord:
        """
        Getting the features of a word of the tree

        Description:
            The word of the core with the features of token_info; no connector starts at
            a word of is_connector_blocked

        Arguments:
            word (TreeWord): Word of the tree

        Returns:
            CohesionWord: Word with its features
        """
        return (
            super()
            .word_info(word)
            ._replace(**_token_info(word)._asdict(), connector_blocked=_is_connector_blocked(word))
        )


@_load_once
def load_connectors() -> Mapping[str, tuple[str, str]]:
    """
    Loading the dictionary of the connectors

    Description:
        The file resources/connectors.tsv: 293 connectors, each with its class of
        CONNECTOR_CLASSES and its kind of CONNECTOR_KINDS

    Returns:
        Mapping[str, tuple[str, str]]: Class and kind by connector, read-only
            and shared by every caller
    """
    connectors: dict[str, tuple[str, str]] = {}
    with CONNECTORS_FILE.open(encoding="utf-8") as file:
        next(file)
        for line in file:
            connector, cls, kind = line.rstrip("\n").split("\t")
            connectors[connector] = (cls, kind)
    return MappingProxyType(connectors)


def find_connectors(
    words: Sequence[str],
    *,
    connectors: Mapping[str, tuple[str, str]] | None = None,
    sent_index: int = 0,
    pos: Sequence[str | None] | None = None,
    breaks: Collection[int] | None = None,
    blocked: Collection[int] | None = None,
) -> list[Connector]:
    """
    Finding the connectors of a sentence

    Description:
        The find of EnglishConnectorMatcher: connectors are matched by their
        word forms in lower case, the longest one at every position, without
        overlaps. The words are those of one sentence without punctuation, the
        first one its start; with the parts of speech given, the rules that
        read a tag apply too, with the positions of the marks a rule reads no
        word across a mark, and no connector starts at a blocked position
        (is_connector_blocked of the tokens of the words). With a dictionary
        of its own the function builds a matcher on every call: over many
        sentences, build a EnglishConnectorMatcher once and call its find

    Arguments:
        words (list[str]): Words of the sentence
        connectors (dict[str, tuple[str, str]]): Dictionary of the connectors -
            class and kind by connector; without it the dictionary of resources is used
        sent_index (int): Number of the sentence, written into the occurrences
        pos (list[str]): Parts of speech of the words; without them the rules
            that read a tag are skipped
        breaks (set[int]): Positions of the words a punctuation mark stands
            before (find_marks); without them the rules read through the marks
        blocked (set[int]): Positions of the words no connector starts at

    Returns:
        list[Connector]: Occurrences of the connectors in the order of the words

    Raises:
        SourceTypeError: If the words are not a list of strings, the parts of speech are
            not a list of strings and None, the positions of the marks or of the blocked
            words are not a collection, or the connectors are not a dictionary of
            phrases and pairs of strings
        ParameterError: If the dictionary has an unknown class or kind, the number of
            the sentence or a position is not an integer, a position of a mark is not
            that of a word after the first, a blocked position is not that of a word,
            or the parts of speech are not as many as the words

    Example:
        >>> from ents.cohesion_stats import find_connectors
        >>> find_connectors(["In", "fact", "he", "left"])
        [Connector(sent=0, start=0, end=2, text='in fact', cls='reformulative', kind='secondary')]
    """
    matcher = (
        CohesionStats.connector_matcher()
        if connectors is None
        else EnglishConnectorMatcher(connectors)
    )
    return matcher.find(words, sent_index=sent_index, pos=pos, breaks=breaks, blocked=blocked)


@_takes_word
def is_connector_blocked(word: TreeWord) -> bool:
    """
    Checking whether no connector starts at a word of the tree by its place in the tree

    Description:
        if opens no condition in an indirect question (I wonder if he came), and when
        no time in a question or a relative clause (When did he come?); so, too,
        however, still and the other words of CONNECTOR_DEGREE_ADVERBS link nothing
        before the adjective, the participle or the adverb they modify (so good), so
        inside a clause or for a whole one (I think so, so did I), thus after its verb
        (he spoke thus), then after a preposition (before then) and in now and then,
        indeed at the end of a phrase (very well indeed). The parts of speech alone rule
        out once, since, before and after as adverbs (once a day), yet of time (not yet,
        as yet), soon after and shortly after before a phrase or a clause
        (soon after the war), due to before an infinitive (due to arrive), so to speak,
        given that and the like before a noun (given that book),
        and that is, that said without a mark after them (that is a dog)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Whether no connector starts at the word

    Example:
        >>> from ents.cohesion_stats import is_connector_blocked
        >>> from ents.utils import get_tree, parse_document
        >>> tree = get_tree(parse_document("I don't know if he came. If he comes, call me."))
        >>> [is_connector_blocked(word) for word in tree.words if word.form.lower() == "if"]
        [True, False]
    """
    form = word.form.lower()
    relation = _relation(word)
    following = _form_after(word, 1)
    if form == "that":
        return _is_that_of_clause(word)
    if form in CONNECTOR_CONJUNCTIONS:
        return word.upos == "ADV"
    if form == "yet":
        return _is_adverb_yet(word)
    if form in CONNECTOR_THAT_WORDS and following == "that":
        return word.tree.words[word.index + 1].upos != "SCONJ"
    if form in ("soon", "shortly") and following == "after":
        return word.tree.words[word.index + 1].upos != "ADV"
    if form == "due" and following == "to":
        return [near.upos for near in word.tree.words[word.index + 1 : word.index + 3]] in (
            ["PART", "AUX"],
            ["PART", "VERB"],
        )
    if form == "so" and following == "to" and _form_after(word, 2) == "speak":
        return True
    # so as to
    if not relation or (following == "as" and _form_after(word, 2) == "to"):
        return False
    if form in CONNECTOR_DEGREE_ADVERBS and _is_degree_adverb(word):
        # so long as, so soon as
        return not (following in ("long", "soon") and _form_after(word, 2) == "as")
    if form == "so":
        return (
            relation not in ("advmod", "mark", "cc", "discourse")
            or _is_after_head(word)
            or _is_inside_clause(word)
            or _stands_for_clause(word)
        )
    if form == "indeed":
        # Very well indeed
        return (
            _follows_word(word)
            and _form_after(word, -1) not in COORDINATORS
            and _ends_phrase(word)
        )
    if form == "thus":
        # He speaks thus
        return _is_after_head(word)
    if form == "then":
        # Now and then
        return relation in ("obl", "nmod") or (
            _form_after(word, -1) == "and" and _form_after(word, -2) == "now"
        )
    return form in ("if", "when") and _is_question_word(word)


def _relation(word: TreeWord) -> str:
    """Relation of a word without its subtype, an empty string without a tree"""
    return (word.deprel or "").split(":")[0]


def _form_after(word: TreeWord, distance: int) -> str:
    """Form of the word at a distance after a word, an empty string out of the text"""
    words = word.tree.words
    index = word.index + distance
    return words[index].form.lower() if 0 <= index < len(words) else ""


def _follows_word(word: TreeWord) -> bool:
    """Whether a word, no mark or start of the sentence, stands before a word"""
    before = word.tree.words[word.index - 1] if word.index else None
    return before is not None and before.sentence == word.sentence and before.upos != "PUNCT"


def _ends_phrase(word: TreeWord) -> bool:
    """Whether a mark or the end of the sentence stands after a word"""
    words = word.tree.words
    after = words[word.index + 1] if word.index + 1 < len(words) else None
    return after is None or after.sentence != word.sentence or after.upos == "PUNCT"


def _ends_clause(word: TreeWord) -> bool:
    """Whether a word ends its clause, with the comma of a speech too: “Exactly so,” said Alice"""
    return _ends_phrase(word) and (
        _form_after(word, 1) != "," or _form_after(word, 2) in CLOSING_QUOTES
    )


def _is_inside_clause(word: TreeWord) -> bool:
    """Whether so stands inside its clause and opens none: it so fell out, to do so"""
    if not _follows_word(word) or _form_after(word, -1) in COORDINATORS:
        return False
    if _is_do_so(word) or _ends_clause(word):
        return True
    return word.head is not None and any(
        child.index < word.index and _relation(child) in ("nsubj", "aux", "cop", "mark", "case")
        for child in word.head.children
    )


def _is_do_so(word: TreeWord) -> bool:
    """Whether so is the object of do: in doing so, but what can be done so that it works"""
    verb = word.tree.words[word.index - 1]
    return verb.form.lower() in DO_FORMS and not any(
        child.index < verb.index and child.deprel in ("obj", "aux:pass") for child in verb.children
    )


def _stands_for_clause(word: TreeWord) -> bool:
    """Whether so stands for the clause before: so did I, so did the price, so it was"""
    words = word.tree.words[word.index + 1 : word.index + 3]
    if len(words) < 2:
        return False
    first, second = words
    # Before a noun the parser takes did for a verb with an object: so did the price
    if first.upos == "AUX" or first.form.lower() in ("did", "does"):
        is_pronoun = second.upos == "PRON" and _ends_phrase(second)
        return is_pronoun or (second.upos in NOMINALS and not _opens_question(word, first))
    # He asked me to leave, so I did
    return (
        first.upos == "PRON"
        and second.upos == "AUX"
        and _opens_sentence(word)
        and _ends_clause(second)
    )


def _opens_question(word: TreeWord, auxiliary: TreeWord) -> bool:
    """Whether so and an auxiliary open a clause with a predicate of its own: so did he come?"""
    head = word.head
    return (
        head is not None
        and head is not auxiliary
        and any(_relation(child) == "nsubj" for child in head.children)
    )


def _opens_sentence(word: TreeWord) -> bool:
    """Whether nothing but marks stands in the sentence before a word"""
    sentence = word.tree.sentences[word.sentence]
    return all(before.upos == "PUNCT" for before in sentence[: word.index - sentence[0].index])


def _is_after_head(word: TreeWord) -> bool:
    return word.head is not None and word.head.index < word.index


def _is_degree_adverb(word: TreeWord) -> bool:
    """Whether an adverb modifies the adjective, the participle or the adverb next to it, or, for
    so, one after other adverbs (so very tall, so well-made)"""
    head = word.head
    if word.deprel != "advmod" or head is None or head.index <= word.index:
        return False
    between = word.tree.words[word.index + 1 : head.index]
    if between and not (
        word.form.lower() == "so"
        and all(near.upos == "ADV" or near.form == "-" for near in between)
    ):
        return False
    if head.upos in ("ADJ", "ADV"):
        return True
    # So heading home now
    return has_feature(head, "VerbForm", "Part") and (
        word.form.lower() != "so" or has_feature(head, "Tense", "Past")
    )


def _is_adverb_yet(word: TreeWord) -> bool:
    """Whether yet is the adverb of time (not yet) and no conjunction: it opens no clause and
    joins no two words of one part of speech (simple yet effective)"""
    sentence = word.tree.sentences[word.sentence]
    position = word.index - sentence[0].index
    if word.upos == "CCONJ" or position == 0:
        return False
    before = sentence[position - 1]
    after = sentence[position + 1].upos if position + 1 < len(sentence) else None
    # As yet, have yet been conducted
    if before.form.lower() == "as" or before.upos == "AUX" == after:
        return True
    return not (
        before.upos == "PUNCT"
        or before.form.lower() in ("and", "but")
        or before.upos == after != "PUNCT"
    )


def _is_that_of_clause(word: TreeWord) -> bool:
    """Whether that is, that said and that being said open a clause and no comment; the comment
    follows a mark (how reliable that is, though)"""
    following = [_form_after(word, distance) for distance in (1, 2, 3)]
    if following == ["is", "to", "say"] or following[:2] == ["is", "why"]:
        return False
    if following[0] == "is" and _follows_word(word):
        return True
    if following[:2] == ["being", "said"]:
        return following[2] not in CONNECTOR_COMMENT_MARKS
    return following[0] in ("is", "said") and following[1] not in CONNECTOR_COMMENT_MARKS


def _is_question_word(word: TreeWord) -> bool:
    """Whether if or when opens a question or a relative clause and no condition or time"""
    clause = word.head
    if word.form.lower() == "when" and (
        clause is None
        # How and when, the time of when he came
        or _relation(word) not in ("advmod", "mark")
        or _is_question(clause)
        or clause.deprel in CONNECTOR_RELATIVES
    ):
        return True
    return clause is not None and _first_conjunct(clause).deprel in CONNECTOR_QUESTION_RELATIONS


def _is_question(clause: TreeWord) -> bool:
    """Whether a clause is a direct question"""
    return any("?" in child.form for child in _first_conjunct(clause).children)


@_takes_word
def token_info(word: TreeWord) -> WordInfo:
    """
    Getting the features of a word by the annotation of Universal Dependencies

    Description:
        A noun is NOUN or PROPN; a pronoun is PRON or a demonstrative determiner (this
        book); a demonstrative carries PronType=Dem; there of there is is none of them;
        an argument is NOUN, PROPN or PRON; a content word is one of CONTENT_UD_POS and
        no demonstrative. The tense and the aspect are those of a finite predicate,
        given by its first word: Fut for will and shall, Prog for be with a form in
        -ing, Perf for have with a participle, PerfProg for both, Simp for the rest

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        WordInfo: Features of the word

    Example:
        >>> from ents.cohesion_stats import token_info
        >>> from ents.utils import get_tree, parse_document
        >>> info = token_info(get_tree(parse_document("She has been reading.")).words[1])
        >>> info.lemma, info.tense, info.aspect
        ('have', 'Pres', 'PerfProg')
    """
    upos = word.upos or ""
    expletive = word.deprel == "expl" and word.lemma == "there"
    demonstrative = has_feature(word, "PronType", "Dem") and not expletive
    finite = has_feature(word, "VerbForm", "Fin")
    return WordInfo(
        lemma=fold_form(word.lemma or word.form),
        noun=upos in ("NOUN", "PROPN"),
        pronoun=(upos == "PRON" and not expletive) or (upos == "DET" and demonstrative),
        demonstrative=demonstrative,
        argument=upos in ("NOUN", "PROPN", "PRON") and not expletive,
        content=upos in CONTENT_UD_POS and not demonstrative and not expletive,
        tense=_tense(word) if finite else None,
        aspect=_aspect(word) if finite else None,
    )


def _tense(word: TreeWord) -> str | None:
    """Tense of a finite word, Fut for the auxiliary of the future"""
    if word.upos == "AUX" and word.lemma in ("will", "shall"):
        return "Fut"
    return word.feats.get("Tense")


def _aspect(word: TreeWord) -> str:
    """Aspect of the predicate of a finite word, the word itself or the head of an auxiliary"""
    head = word.head if (word.deprel or "").split(":")[0] in ("aux", "cop") else None
    predicate = head or word
    auxiliaries = {child.lemma for child in predicate.children if child.deprel == "aux"}
    aspect = "Perf" if "have" in auxiliaries else ""
    if "be" in auxiliaries:
        aspect += "Prog"
    return aspect or "Simp"


# The functions of the module without the check of the word, for the words of its trees
_is_connector_blocked = unchecked(is_connector_blocked)
_token_info = unchecked(token_info)
