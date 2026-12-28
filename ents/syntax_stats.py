from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from math import nan
from statistics import fmean
from typing import TYPE_CHECKING, ClassVar

import anyts.syntax_stats
from anyts.constants import (
    AUXILIARY_DEPS,
    NOMINAL_FUNCTION_DEPS,
    PASSIVE_DEPS,
    VALENCY_IGNORED_DEPS,
)
from anyts.document import TreeWord
from anyts.syntax_stats import (
    base_dep as base_dep,
    calc_edit_distance as calc_edit_distance,
    calc_modifier_chains as calc_modifier_chains,
    calc_multiset_similarity as calc_multiset_similarity,
    calc_valency as calc_valency,
    count_noun_modifiers as count_noun_modifiers,
    dependency_triples as dependency_triples,
    get_children as get_children,
    get_phrase as get_phrase,
    get_words as get_words,
    has_agent as has_agent,
    is_prep_complement as is_prep_complement,
    is_root,
    phrase_len as phrase_len,
    subtree_len as subtree_len,
)
from anyts.utils import check_tree_word, has_feature, safe_divide, unchecked

from .constants import (
    GERUND_PERIPHRASIS_VERBS,
    INFINITIVE_PERIPHRASES,
    LIGHT_VERBS,
    NEGATION_WORDS,
    PARTICIPLE_MARKS,
    PASSIVE_PERIPHRASES,
    SPLIT_PREDICATE_NOUNS,
    SPLIT_PREDICATE_PREPOSITIONS,
    STYLE_NORMS,
    SUBORDINATING_MARKS,
    SYNTAX_STATS_DESC,
)
from .utils import (
    _first_conjunct,
    _fold,
    _takes_word,
    _takes_words,
    is_verbal_noun,
    parse_document,
)

if TYPE_CHECKING:
    from anyseg import Document

# Relation of the particle of a phrasal verb
PARTICLE_DEP = "compound:prt"
# Relation of the auxiliary of a passive
PASSIVE_AUX_DEP = "aux:pass"
# Relations of the noun of a split predicate
SPLIT_PREDICATE_DEPS = frozenset({"obj", "nsubj:pass", "obl"})
# Relations of the words of function, which have no verb form (according to, including)
FUNCTION_DEPS = frozenset({"case", "cc", "fixed", "mark"})
# Relations of a word in the place of a noun, where a form with -ing is a gerund
NOMINAL_DEPS = frozenset(
    {"appos", "compound", "csubj", "dislocated", "iobj", "nmod", "nsubj", "obj", "obl"}
)
# The least number of nouns in a noun string
MIN_NOUN_STRING_LEN = 3

# The functions of the core without the check of the word, for the words of the trees
_base_dep = unchecked(base_dep)
_calc_modifier_chains = unchecked(calc_modifier_chains)
_calc_valency = unchecked(calc_valency)
_get_words = unchecked(get_words)
_has_agent = unchecked(has_agent)
_is_root = unchecked(is_root)
_phrase_len = unchecked(phrase_len)
_has_feature = unchecked(has_feature)
_core_is_clause_head = unchecked(anyts.syntax_stats.is_clause_head)
_core_is_infinitive_clause_head = unchecked(anyts.syntax_stats.is_infinitive_clause_head)
_core_is_infinitive_clause = unchecked(anyts.syntax_stats.is_infinitive_clause)
_core_is_predicate = unchecked(anyts.syntax_stats.is_predicate)
_core_is_participle_clause = unchecked(anyts.syntax_stats.is_participle_clause)
_core_is_subordinating_mark = unchecked(anyts.syntax_stats.is_subordinating_mark)
_core_is_subordinate_clause_head = unchecked(anyts.syntax_stats.is_subordinate_clause_head)
_core_predicate_form = unchecked(anyts.syntax_stats.predicate_form)


class SyntaxStats(anyts.syntax_stats.SyntaxStats):
    """
    Class for computing the syntactic statistics of a text

    Description:
        Extends the SyntaxStats of the anyTS core with the constructions of
        English: the passive with be and with get, the infinitives with to, the
        phrasal verbs, the gerund clauses, the chains of of, the noun strings
        and the split predicates. An infinitive after a modal or an auxiliary
        verb is a part of a finite predicate (will go, doesn't know). A string and
        a Document without a dependency parse are parsed by enMorph and enSyntax
        (parse_document), a Document with a parse is read as it is

    References:
        https://universaldependencies.org/u/dep/
        https://doi.org/10.1075/ijcl.15.4.02lu (Lu 2010, L2SCA)

    Example:
        >>> from ents import SyntaxStats
        >>> text = ("The house that was built by the workers in 1900 has been sold. "
        ...         "She said she would not come and gave up trying to find it.")
        >>> ss = SyntaxStats(text)
        >>> ss.n_sents, ss.n_words
        (2, 26)
        >>> round(ss.mean_dependency_distance, 2)
        2.12
        >>> ss.n_passive, ss.phrasal_verbs
        (2, ('give up',))

    Arguments:
        source (str|Document): Data source (a string or a Document)

    Attributes:
        sents (tuple[tuple[TreeWord]]): Words of every sentence with words
        n_sents (int): Number of sentences containing words
        n_words (int): Number of words
        n_leaves (int): Number of leaves - words with no dependent word
        n_subtrees (int): Number of subtrees - words with dependent words
        n_coordination_chains (int): Number of coordination chains
        n_clauses (int): Number of clauses
        n_subordinate_clauses (int): Number of subordinate clauses
        n_complex_sents (int): Number of sentences with a subordinate clause
        n_infinitive_clauses (int): Number of infinitive clauses
        n_t_units, n_complex_t_units (int): Numbers of the T-units and of those with a
            subordinate clause
        n_verb_phrases, n_coordinate_phrases, n_complex_nominals (int): Numbers of the verb
            phrases, of the coordinate phrases and of the complex nominals
        n_nouns (int): Number of nouns
        n_prep_chains (int): Number of prepositional chains
        n_of_chains (int): Number of chains of of
        n_noun_strings (int): Number of noun strings
        n_participle_clauses (int): Number of participial clauses
        n_gerund_clauses (int): Number of gerund clauses
        n_verbs (int): Number of verb forms
        n_passive (int): Number of passive verb forms
        n_agentless_passive (int): Number of passive forms with no agent
        n_get_passives (int): Number of passives with get
        n_infinitives (int): Number of infinitives out of the finite predicates
        n_to_infinitives (int): Number of infinitives with to
        n_phrasal_verbs (int): Number of phrasal verbs
        n_negations (int): Number of words of negation
        n_split_predicates (int): Number of split predicates
        n_nominal_subjects, n_preverbal_subjects (int): Numbers of the nominal subjects
            and of those before their head
        n_nominal_objects, n_preverbal_objects (int): Numbers of the nominal direct
            objects and of those before their head
        phrasal_verbs (tuple[str]): Tuple of the phrasal verbs (lemma and particle)
        split_predicates (tuple[str]): Tuple of the split predicates (verb and noun)
        c_children (dict[int, int]): Distribution of words by number of dependent words
        c_deps (dict[str, int]): Distribution of words by syntactic relation
        mean_dependency_distance (float): Mean dependency distance
        std_dependency_distance (float): Standard deviation of the dependency distance
        max_dependency_distance (float): Mean of the longest dependencies of the
            sentences, over the sentences that have dependencies
        p_adjacent_dependencies (float): Share of adjacent dependencies - of length 1
        tree_depth (float): Depth of the dependency tree
        leaves_per_sent (float): Leaves per sentence
        subtrees_per_sent (float): Subtrees per sentence
        nodes_per_leaf (float): Mean over the sentences of the words per leaf
        words_before_root (float): Mean number of words before the root of a sentence
        verb_valency (float): Mean number of dependents of a verb of a finite predicate,
            its auxiliaries left out
        coordination_chains_per_sent (float): Coordination chains per sentence
        mean_coordination_chain_len (float): Mean length of a coordination chain
        clauses_per_sent (float): Clauses per sentence
        mean_clause_len (float): Mean length of a clause in words
        subordinate_clauses_per_sent (float): Subordinate clauses per sentence
        p_complex_sents (float): Share of sentences with at least one subordinate clause
        infinitive_clauses_per_sent (float): Infinitive clauses per sentence
        t_units_per_sent (float): T-units per sentence
        mean_t_unit_len (float): Mean length of a T-unit in words
        clauses_per_t_unit (float): Clauses per T-unit
        p_complex_t_units (float): Share of the T-units with a subordinate clause
        verb_phrases_per_t_unit (float): Verb phrases per T-unit
        coordinate_phrases_per_clause (float): Coordinate phrases per clause
        complex_nominals_per_clause (float): Complex nominals per clause
        modifiers_per_noun (float): Mean number of modifiers of a noun
        prep_chains_per_sent (float): Prepositional chains per sentence
        max_prep_chain_len (int): Length of the longest prepositional chain, 0 without
            chains
        of_chains_per_sent (float): Chains of of per sentence
        max_of_chain_len (int): Maximum length of a chain of of, 0 without chains
        noun_strings_per_sent (float): Noun strings per sentence
        max_noun_string_len (int): Number of nouns in the longest noun string, 0
            without them
        participle_clauses_per_sent (float): Participial clauses per sentence
        mean_participle_clause_len (float): Mean length of a participial clause in words
        gerund_clauses_per_sent (float): Gerund clauses per sentence
        mean_gerund_clause_len (float): Mean length of a gerund clause in words
        p_passive (float): Share of passive forms among the verb forms
        p_agentless_passive (float): Share of forms with no agent among the passive ones
        get_passives_per_sent (float): Passives with get per sentence
        infinitives_per_sent (float): Infinitives per sentence
        to_infinitives_per_sent (float): Infinitives with to per sentence
        phrasal_verbs_per_sent (float): Phrasal verbs per sentence
        negations_per_sent (float): Words of negation per sentence
        split_predicates_per_sent (float): Split predicates per sentence
        p_preverbal_subjects (float): Share of the nominal subjects before their head
        p_preverbal_objects (float): Share of the nominal direct objects before their head
        pos_edit_distance (float): Mean edit distance of the parts of speech of adjacent
            sentences over the longer one
        syntax_similarity (float): Mean similarity of the dependency triples of adjacent
            sentences
        noun_verb_ratio (float): Ratio of the number of nouns to the number of verb forms

    Methods:
        describe: Reading of p_passive by STYLE_NORMS, None for the other statistics
        get_stats: Getting the computed syntactic statistics of the text
        to_dataframe: Getting the statistics as a table of one row
        by_parts: Getting the statistics of every sentence, line or paragraph
        print_stats: Printing the computed syntactic statistics with descriptions

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words, or a Document with a dependency parse
            has no parts of speech or no lemmas
    """

    requires_lemmas = True
    negation_words = NEGATION_WORDS
    subordinating_marks = SUBORDINATING_MARKS
    stats_desc = SYNTAX_STATS_DESC
    level_scales: ClassVar[Mapping[str, tuple[tuple[float, str], ...]]] = {
        "p_passive": STYLE_NORMS["p_passive"]
    }

    def __init__(self, source: str | Document):
        super().__init__(source)
        words = [word for sent in self.sents for word in sent]
        # The core counts every form with VerbForm=Inf and the verbs with VerbForm=Fin alone
        self.n_infinitives = sum(1 for word in words if _is_infinitive(word))
        self.infinitives_per_sent = self.n_infinitives / self.n_sents
        finite = [word for word in words if word.upos == "VERB" and _predicate_form(word) == "Fin"]
        self.verb_valency = safe_divide(sum(map(_valency, finite)), len(finite), default=nan)
        self.n_to_infinitives = sum(1 for word in words if _is_to_infinitive(word))
        self.to_infinitives_per_sent = self.n_to_infinitives / self.n_sents
        self.phrasal_verbs = tuple(
            _phrasal_lemma(word) for word in words if _is_phrasal_verb(word)
        )
        self.n_phrasal_verbs = len(self.phrasal_verbs)
        self.phrasal_verbs_per_sent = self.n_phrasal_verbs / self.n_sents
        self.n_get_passives = sum(1 for word in words if _is_get_passive(word))
        self.get_passives_per_sent = self.n_get_passives / self.n_sents
        gerund_clauses = [_phrase_len(word) for word in words if _is_gerund_clause(word)]
        self.n_gerund_clauses = len(gerund_clauses)
        self.gerund_clauses_per_sent = self.n_gerund_clauses / self.n_sents
        self.mean_gerund_clause_len = fmean(gerund_clauses) if gerund_clauses else nan
        of_chains = [length for sent in self.sents for length in _calc_of_chains(sent)]
        self.n_of_chains = len(of_chains)
        self.of_chains_per_sent = self.n_of_chains / self.n_sents
        self.max_of_chain_len = max(of_chains, default=0)
        noun_strings = [length for sent in self.sents for length in _calc_noun_strings(sent)]
        self.n_noun_strings = len(noun_strings)
        self.noun_strings_per_sent = self.n_noun_strings / self.n_sents
        self.max_noun_string_len = max(noun_strings, default=0)

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg with the parse of enMorph and enSyntax (parse_document)"""
        return parse_document(source)

    def is_infinitive_periphrasis(self, word: TreeWord) -> bool:
        """Infinitive of one predicate with its head (is_infinitive_periphrasis)"""
        return _is_infinitive_periphrasis(word)

    def verb_form(self, word: TreeWord) -> str:
        """Verb form of a word, that of the first conjunct whose auxiliary it shares (verb_form)"""
        return _verb_form(word)

    def is_participle_clause(self, word: TreeWord) -> bool:
        """Head of a participial clause, one with an auxiliary included (is_participle_clause)"""
        return _is_participle_clause(word)

    def is_passive(self, word: TreeWord) -> bool:
        """Passive with be or with get (is_passive)"""
        return _is_passive(word)

    def find_split_predicates(self, words: Sequence[TreeWord]) -> list[tuple[TreeWord, TreeWord]]:
        """Split predicates of a verb and a noun derived from a verb (find_split_predicates)"""
        return _find_split_predicates(words)


def _has_auxiliary(word: TreeWord) -> bool:
    """Whether a word has an auxiliary or a copula of its own"""
    return any(_base_dep(child) in AUXILIARY_DEPS for child in word.children)


def _form_class(word: TreeWord) -> str:
    """The feature VerbForm of a word, Ger for every form with -ing"""
    if _has_feature(word, "VerbForm", "Part") and _has_feature(word, "Tense", "Pres"):
        return "Ger"
    return word.feats.get("VerbForm", "")


def _auxiliary_owner(word: TreeWord) -> TreeWord:
    """The conjunct whose auxiliaries a verb form shares: will go and see, was built and sold;
    the word itself when it has its own, a mark or a subject, or no conjunct above it has them"""
    owner, seen = word, set()
    while (
        owner.head is not None
        and owner.index not in seen
        and _base_dep(owner) == "conj"
        and _form_class(owner.head) == _form_class(word)
        and not any(
            _base_dep(child) in AUXILIARY_DEPS | {"mark", "nsubj", "csubj"}
            for child in owner.children
        )
    ):
        seen.add(owner.index)
        owner = owner.head
        if _has_auxiliary(owner):
            return owner
    return word


def _is_progressive(word: TreeWord) -> bool:
    """Whether an auxiliary of the same predicate stands before a form with -ing: is reading, is
    being read, but not having read"""
    owner = word.head if _base_dep(word) in AUXILIARY_DEPS and word.head is not None else word
    return any(child.deprel == "aux" and child.index < word.index for child in owner.children)


def _is_gerund(word: TreeWord) -> bool:
    """Whether a form with -ing, or the predicate an auxiliary with -ing belongs to, stands in
    the place of a noun: Universal Dependencies annotates the form by its relation alone"""
    form = word
    if _base_dep(word) in AUXILIARY_DEPS and word.head is not None:
        word = word.head
    seen = set()
    while True:
        relation = _base_dep(word)
        subject = any(_base_dep(child) == "nsubj" for child in word.children)
        # The preposition of the predicate stands after the form: being in a hurry
        markers = [
            child
            for child in word.children
            if _base_dep(child) in ("case", "mark") and child.index < form.index
        ]
        if markers:
            # With the prices rising is a participle with a subject of its own
            return not any(
                _core_is_subordinating_mark(marker, subordinating_marks=PARTICIPLE_MARKS)
                or (subject and marker.form.lower() == "with")
                for marker in markers
            )
        if relation != "conj" or word.head is None or word.index in seen:
            break
        seen.add(word.index)
        word = word.head
    if relation in ("ccomp", "xcomp") and word.head is not None:
        # Saw him leaving, was seen leaving
        return not subject and not any(
            child.deprel in ("obj", "nsubj:pass") for child in word.head.children
        )
    return relation in NOMINAL_DEPS


@_takes_word
def verb_form(word: TreeWord) -> str:
    """
    Getting the verb form of a word

    Description:
        The feature VerbForm with three rules of English. A form with -ing is a
        gerund (Ger) in the place of a noun: a subject, a complement of a verb with
        no object, after a preposition (reading books is fun, enjoys reading books,
        thanks for reading it), and a participle (Part) elsewhere (a man reading a
        book, saw him reading it) and after an auxiliary (is reading, is being read). An infinitive
        or a participle that shares the auxiliary of the conjunct before it (will go
        and see, was built and sold) has the form of that predicate, Fin. A
        preposition or a conjunction that comes from a verb (according to,
        including) has none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        str: Fin, Inf, Ger or Part, an empty string for a word with no verb form

    Example:
        >>> from ents.syntax_stats import verb_form
        >>> from ents.utils import get_tree, parse_document
        >>> tree = get_tree(parse_document("He will sit and read books about people living there."))
        >>> [(word.form, verb_form(word)) for word in tree.words if verb_form(word)]
        [('will', 'Fin'), ('sit', 'Inf'), ('read', 'Fin'), ('living', 'Part')]
    """
    form = _form_class(word)
    if not form or _base_dep(word) in FUNCTION_DEPS:
        return ""
    if form != "Fin" and (owner := _auxiliary_owner(word)) is not word:
        return _core_predicate_form(owner, verb_form=_verb_form)
    if form == "Ger":
        return "Ger" if not _is_progressive(word) and _is_gerund(word) else "Part"
    return form


_verb_form = unchecked(verb_form)


@_takes_word
def predicate_form(word: TreeWord) -> str:
    """
    Getting the verb form of a predicate

    Description:
        The form its auxiliaries and copulas give, and without them the form of the
        word (verb_form): will go, has gone, is tall and doesn't know are Fin, to
        have gone is Inf, being tall is Ger. The predicate_form of the core with
        the hook verb_form

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        str: Fin, Inf, Ger or Part, an empty string for a word with no verb form
    """
    return _core_predicate_form(word, verb_form=_verb_form)


_predicate_form = unchecked(predicate_form)


@_takes_word
def is_infinitive(word: TreeWord) -> bool:
    """
    Checking whether a word is an infinitive out of a finite predicate

    Description:
        A predicate in the form of an infinitive (predicate_form): wants to go,
        let him go, to have gone, but not the infinitive after a modal verb or do
        (will go, doesn't know)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _base_dep(word) not in AUXILIARY_DEPS and _predicate_form(word) == "Inf"


@_takes_word
def is_to_infinitive(word: TreeWord) -> bool:
    """
    Checking whether a word is an infinitive with to

    Description:
        An infinitive (is_infinitive) with the particle to of its own, contracted
        (gonna, wanna) or not: wants to go, but not let him go

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _is_infinitive(word) and _has_to(word)


def _has_to(word: TreeWord) -> bool:
    """Whether a word has the particle to of an infinitive"""
    return any(child.deprel == "mark" and child.lemma == "to" for child in word.children)


@_takes_word
def is_infinitive_periphrasis(word: TreeWord) -> bool:
    """
    Checking whether an infinitive makes one predicate with its head

    Description:
        An infinitive with to under xcomp of a word of INFINITIVE_PERIPHRASES
        that has no object of its own (has to go, is going to go, used to go, is
        able to go, seems to go, began to go); go only in going to, mean, oblige
        and suppose only in the passive (is supposed to go), use only out of it

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    head = word.head
    if (
        head is None
        or word.deprel != "xcomp"
        or _phrasal_lemma(head) not in INFINITIVE_PERIPHRASES
        or not _is_to_infinitive(word)
        or any(_base_dep(child) == "obj" for child in head.children)
    ):
        return False
    if head.lemma == "go":
        return _has_feature(head, "VerbForm", "Part") and _has_feature(head, "Tense", "Pres")
    if head.lemma == "use":
        return not _is_passive(head)
    return head.lemma not in PASSIVE_PERIPHRASES or _has_feature(head, "Voice", "Pass")


@_takes_word
def is_clause_head(word: TreeWord) -> bool:
    """
    Checking whether a word heads a clause

    Description:
        The is_clause_head of the core with the English rules of
        is_infinitive_periphrasis and predicate_form: the head of the sentence, a
        predicate under ccomp, advcl, acl, csubj or parataxis, a coordinated
        predicate and an infinitive that completes another verb (wants to go). A
        participial and a gerund clause are counted apart, and an infinitive
        that makes one predicate with its head (has to go) or modifies a noun
        (the wish to go) is none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_clause_head(
        word, is_infinitive_periphrasis=_is_infinitive_periphrasis, verb_form=_verb_form
    )


@_takes_word
def is_subordinating_mark(word: TreeWord) -> bool:
    """
    Checking whether a mark is a subordinating conjunction

    Description:
        A mark of SUBORDINATING_MARKS (because, although, that), but not the to of an
        infinitive

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_subordinating_mark(word, subordinating_marks=SUBORDINATING_MARKS)


@_takes_word
def is_subordinate_clause_head(word: TreeWord) -> bool:
    """
    Checking whether a word heads a subordinate clause

    Description:
        The is_subordinate_clause_head of the core over is_clause_head and
        SUBORDINATING_MARKS: a clause under ccomp, advcl, acl or csubj, or one
        with a subordinating conjunction, whose predicate is no infinitive

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_subordinate_clause_head(
        word,
        is_clause_head=_is_clause_head,
        verb_form=_verb_form,
        subordinating_marks=SUBORDINATING_MARKS,
    )


@_takes_word
def is_predicate(word: TreeWord) -> bool:
    """
    Checking whether a word can be the predicate of its clause

    Description:
        The is_predicate of the core over verb_form: a verb, an auxiliary, or a word
        with a subject or a copula of its own

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_predicate(word, verb_form=_verb_form)


@_takes_word
def is_infinitive_clause(word: TreeWord) -> bool:
    """
    Checking whether an infinitive complement heads a clause of its own

    Description:
        The is_infinitive_clause of the core over is_infinitive_periphrasis,
        is_clause_head and verb_form: wants to go, but not has to go

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_infinitive_clause(
        word,
        is_infinitive_periphrasis=_is_infinitive_periphrasis,
        is_clause_head=_is_clause_head,
        verb_form=_verb_form,
    )


@_takes_word
def is_infinitive_clause_head(word: TreeWord) -> bool:
    """
    Checking whether a word heads an infinitive clause

    Description:
        The is_infinitive_clause_head of the core over is_clause_head and
        SUBORDINATING_MARKS: an infinitive that heads a clause of its own (wants to
        go, asked him to go, came to help, it is hard to say)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _core_is_infinitive_clause_head(
        word,
        is_clause_head=_is_clause_head,
        verb_form=_verb_form,
        subordinating_marks=SUBORDINATING_MARKS,
    )


@_takes_word
def is_participle(word: TreeWord) -> bool:
    """
    Checking whether a word is a participle

    Description:
        A word with the feature VerbForm=Part (was closed); one that the
        annotation takes for an adjective (a broken window) has no such feature

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _has_feature(word, "VerbForm", "Part")


@_takes_word
def is_gerund(word: TreeWord) -> bool:
    """
    Checking whether a word is a gerund

    Description:
        A form with -ing in the place of a noun (verb_form): reading books is
        fun, thanks for reading it, but not is reading or a man reading a book

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _verb_form(word) == "Ger"


@_takes_word
def is_participle_clause(word: TreeWord) -> bool:
    """
    Checking whether a word heads a participial clause

    Description:
        A predicate in the form of a participle (predicate_form) with a dependent
        of its own that is not the head of the sentence: the house built by the
        workers, a man reading a book, having read the book, but not was built, is
        reading or an attribute before its noun (a well-known writer)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if _first_conjunct(word).deprel == "amod":
        return False
    if _core_is_participle_clause(word, verb_form=_verb_form):
        return True
    return (
        not _is_root(word)
        and _base_dep(word) not in AUXILIARY_DEPS
        and _has_auxiliary(word)
        and _predicate_form(word) == "Part"
    )


@_takes_word
def is_gerund_clause(word: TreeWord) -> bool:
    """
    Checking whether a word heads a gerund clause

    Description:
        A predicate in the form of a gerund (predicate_form) with a dependent of
        its own besides the preposition: reading books is fun, thanks for being
        patient, but not thanks for reading; a gerund after a verb of
        GERUND_PERIPHRASIS_VERBS (keep reading books) and its conjuncts are none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if _is_root(word) or _base_dep(word) in AUXILIARY_DEPS or _predicate_form(word) != "Ger":
        return False
    first = _first_conjunct(word)
    verb = first.head
    if first.deprel == "xcomp" and verb is not None and verb.lemma in GERUND_PERIPHRASIS_VERBS:
        return False
    return any(
        _base_dep(child) not in VALENCY_IGNORED_DEPS | NOMINAL_FUNCTION_DEPS | {"mark"}
        for child in word.children
    )


def _valency(word: TreeWord) -> int:
    """Valency of a predicate without its auxiliaries and copulas"""
    return _calc_valency(word) - sum(
        1 for child in word.children if _base_dep(child) in AUXILIARY_DEPS
    )


@_takes_word
def is_passive(word: TreeWord) -> bool:
    """
    Checking whether a word is a passive verb form

    Description:
        A verb with the auxiliary be or get of the passive or with a passive
        subject (was built, got fired), or one that shares the auxiliary of the
        passive form it is coordinated to (was built and sold). A participle that
        modifies a noun (the house built by the workers) is a participial clause
        instead

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if word.upos != "VERB":
        return False
    return any(child.deprel in PASSIVE_DEPS for child in word.children) or (
        _has_feature(word, "Voice", "Pass") and bool(_passive_auxiliaries(word))
    )


def _passive_auxiliaries(word: TreeWord) -> list[TreeWord]:
    """Auxiliaries of the passive of a verb, those it shares with the conjunct before it included"""
    return [child for child in _auxiliary_owner(word).children if child.deprel == PASSIVE_AUX_DEP]


@_takes_word
def is_get_passive(word: TreeWord) -> bool:
    """
    Checking whether a word is a passive verb form with get

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _is_passive(word) and any(aux.lemma == "get" for aux in _passive_auxiliaries(word))


@_takes_word
def is_agentless(word: TreeWord) -> bool:
    """
    Checking whether a word is a passive form with no agent

    Description:
        A passive form (is_passive) with no agent (obl:agent): was built, but not
        was built by the workers

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _is_passive(word) and not _has_agent(word)


@_takes_word
def is_phrasal_verb(word: TreeWord) -> bool:
    """
    Checking whether a word is a phrasal verb

    Description:
        A verb with a particle (compound:prt): gave up, picked it up; a verb with
        a preposition (looked after the cat) is none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return word.upos == "VERB" and any(child.deprel == PARTICLE_DEP for child in word.children)


def _phrasal_lemma(word: TreeWord) -> str:
    """Lemma of a verb with its particles: give up"""
    particles = [child.form.lower() for child in word.children if child.deprel == PARTICLE_DEP]
    return " ".join([word.lemma or word.form.lower(), *particles])


@_takes_word
def is_of_modifier(word: TreeWord) -> bool:
    """
    Checking whether a word is a complement introduced by of

    Description:
        A word with the relation nmod whose preposition is of: the use of water,
        but not the way to school

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return _base_dep(word) == "nmod" and any(
        child.deprel == "case" and child.form.lower() == "of" for child in word.children
    )


@_takes_words
def calc_of_chains(words: Iterable[TreeWord]) -> list[int]:
    """
    Computing the lengths of the chains of of

    Description:
        A chain is two or more nested complements with of: the growth of the
        efficiency of the use of resources (length 3); the length is the number of
        complements in the longest branch

    Arguments:
        words (list[TreeWord]): Words of the tree

    Returns:
        list[int]: Lengths of the chains in the order of the words
    """
    return _calc_modifier_chains(words, _is_of_modifier)


@_takes_words
def calc_noun_strings(words: Iterable[TreeWord]) -> list[int]:
    """
    Computing the lengths of the noun strings

    Description:
        A noun string is a common noun with two or more nouns before it that
        modify it or each other (compound): mine worker safety procedures (length
        4); the adjectives between them are not counted

    Arguments:
        words (list[TreeWord]): Words of the tree

    Returns:
        list[int]: Numbers of the nouns of every string in the order of the words

    Example:
        >>> from ents.syntax_stats import calc_noun_strings
        >>> from ents.utils import get_tree, parse_document
        >>> document = parse_document("They changed the mine worker safety procedures.")
        >>> calc_noun_strings(get_tree(document).words)
        [4]
    """
    return [len(nouns) for nouns in _noun_strings(words)]


def _noun_strings(words: Iterable[TreeWord]) -> list[list[TreeWord]]:
    """The nouns of every noun string"""
    compounds = (
        _compound_nouns(word)
        for word in words
        if word.upos == "NOUN" and word.deprel != "compound"
    )
    return [nouns for nouns in compounds if len(nouns) >= MIN_NOUN_STRING_LEN]


def _compound_nouns(word: TreeWord) -> list[TreeWord]:
    """The word and the nouns of its compound"""
    nouns, stack = [], [word]
    while stack:
        noun = stack.pop()
        nouns.append(noun)
        stack.extend(
            child
            for child in noun.children
            if child.deprel == "compound"
            and child.upos in ("NOUN", "PROPN")
            and child.index < noun.index
        )
    return nouns


@_takes_word
def is_negation(word: TreeWord) -> bool:
    """
    Checking whether a word is a word of negation

    Description:
        A word with Polarity=Neg (not, n't) or one of NEGATION_WORDS (no, never,
        nobody); a conjunction (neither... nor) is none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    if word.upos in ("CCONJ", "SCONJ"):
        return False
    return _has_feature(word, "Polarity", "Neg") or _fold(word.form) in NEGATION_WORDS


@_takes_word
def is_light_verb(word: TreeWord) -> bool:
    """
    Checking whether a word is a light verb

    Description:
        A verb with a lemma of LIGHT_VERBS (make, take, give, conduct...), with
        the particle for a phrasal verb: carry out, but not take off

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check
    """
    return word.upos == "VERB" and _phrasal_lemma(word) in LIGHT_VERBS


@_takes_word
def is_split_predicate_noun(word: TreeWord, *, verb: TreeWord | None = None) -> bool:
    """
    Checking whether a noun carries the meaning of the predicate of a verb

    Description:
        An object or a passive subject: a noun of SPLIT_PREDICATE_NOUNS with a verb
        of its expression (take place), or a noun derived from a verb
        (is_verbal_noun) with a light verb (is_light_verb: make a decision). A noun
        of SPLIT_PREDICATE_PREPOSITIONS also counts after its preposition (take
        into account)

    Arguments:
        word (TreeWord): Word of the tree
        verb (TreeWord): Verb the noun depends on; the head of the noun if not given

    Returns:
        bool: Result of the check
    """
    if verb is not None:
        check_tree_word(verb)
    verb = word.head if verb is None else verb
    if verb is None or word.upos != "NOUN" or word.deprel not in SPLIT_PREDICATE_DEPS:
        return False
    if _is_fixed_expression(word, verb):
        return True
    return word.deprel != "obl" and _is_light_verb(verb) and is_verbal_noun(word.lemma or "")


def _is_fixed_expression(noun: TreeWord, verb: TreeWord) -> bool:
    """Whether a noun and its verb make an expression of SPLIT_PREDICATE_NOUNS"""
    lemma = noun.lemma or ""
    if _phrasal_lemma(verb) not in SPLIT_PREDICATE_NOUNS.get(lemma, ()):
        return False
    return noun.deprel != "obl" or any(
        child.deprel == "case" and child.form.lower() == SPLIT_PREDICATE_PREPOSITIONS.get(lemma)
        for child in noun.children
    )


@_takes_words
def find_split_predicates(words: Iterable[TreeWord]) -> list[tuple[TreeWord, TreeWord]]:
    """
    Finding the split predicates

    Description:
        A verb with a noun that carries the meaning of the predicate, the hidden
        verbs of the plain language guides (is_split_predicate_noun): make a
        decision, an inspection was carried out, take place, take into account.
        A verb has one noun at most

    Arguments:
        words (list[TreeWord]): Words of the tree

    Returns:
        list[tuple[TreeWord, TreeWord]]: Pairs of verb and noun in the order of the words

    Example:
        >>> from ents.syntax_stats import find_split_predicates
        >>> from ents.utils import get_tree, parse_document
        >>> document = parse_document("We made a decision to take the costs into account.")
        >>> pairs = find_split_predicates(get_tree(document).words)
        >>> [(verb.form, noun.form) for verb, noun in pairs]
        [('made', 'decision'), ('take', 'account')]
    """
    pairs = []
    for word in _get_words(words):
        if word.upos != "VERB":
            continue
        nouns = [child for child in word.children if _is_split_predicate_noun(child, verb=word)]
        if nouns:
            # A noun of a fixed expression goes first: take the request into account
            fixed = [noun for noun in nouns if _is_fixed_expression(noun, word)]
            pairs.append((word, (fixed or nouns)[0]))
    return pairs


# The functions of the module without the check of the word, for the words of its trees
_is_infinitive = unchecked(is_infinitive)
_is_to_infinitive = unchecked(is_to_infinitive)
_is_infinitive_periphrasis = unchecked(is_infinitive_periphrasis)
_is_clause_head = unchecked(is_clause_head)
_is_participle_clause = unchecked(is_participle_clause)
_is_gerund_clause = unchecked(is_gerund_clause)
_is_passive = unchecked(is_passive)
_is_get_passive = unchecked(is_get_passive)
_is_phrasal_verb = unchecked(is_phrasal_verb)
_is_of_modifier = unchecked(is_of_modifier)
_calc_of_chains = unchecked(calc_of_chains)
_calc_noun_strings = unchecked(calc_noun_strings)
_is_light_verb = unchecked(is_light_verb)
_is_split_predicate_noun = unchecked(is_split_predicate_noun)
_find_split_predicates = unchecked(find_split_predicates)
