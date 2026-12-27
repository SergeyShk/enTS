import copy
import pickle
from math import isnan

import pytest

import ents.syntax_stats as syntax
from ents import SyntaxStats
from ents.constants import (
    INFINITIVE_PERIPHRASES,
    PASSIVE_PERIPHRASES,
    SPLIT_PREDICATE_NOUNS,
    SPLIT_PREDICATE_PREPOSITIONS,
    SYNTAX_STATS_DESC,
    VERBAL_NOUN_EXCLUDED,
    VERBAL_NOUN_LEMMAS,
    VERBAL_NOUN_SUFFIXES,
)
from ents.exceptions import SourceError, SourceTypeError
from ents.syntax_stats import (
    calc_noun_strings,
    calc_of_chains,
    find_split_predicates,
    is_agentless,
    is_clause_head,
    is_gerund,
    is_gerund_clause,
    is_get_passive,
    is_infinitive,
    is_infinitive_clause,
    is_infinitive_clause_head,
    is_infinitive_periphrasis,
    is_light_verb,
    is_negation,
    is_of_modifier,
    is_participle,
    is_participle_clause,
    is_passive,
    is_phrasal_verb,
    is_predicate,
    is_split_predicate_noun,
    is_subordinate_clause_head,
    is_subordinating_mark,
    is_to_infinitive,
    predicate_form,
    verb_form,
)
from ents.utils import get_document, get_tree, is_verbal_noun, parse_document

TEXT = (
    "The review of the accounts of the agency was carried out by the committee. "
    "The report, published in 2019, says that the data protection rules got changed "
    "without asking the clients, who want to find out why."
)


@pytest.fixture(scope="module")
def ss():
    return SyntaxStats(TEXT)


def words(text):
    return get_tree(parse_document(text)).words


def found(text, check):
    """Forms of the words of a text that pass a check"""
    return [word.form for word in words(text) if check(word)]


def test_stats(ss):
    stats = ss.get_stats()
    assert tuple(stats) == tuple(SYNTAX_STATS_DESC)
    assert (ss.n_sents, ss.n_words) == (2, 37)
    assert (ss.n_clauses, ss.n_subordinate_clauses, ss.n_infinitive_clauses) == (5, 2, 1)
    assert (ss.n_passive, ss.n_agentless_passive, ss.n_get_passives) == (2, 1, 1)
    assert (ss.n_participle_clauses, ss.n_gerund_clauses) == (1, 1)
    assert (ss.n_of_chains, ss.max_of_chain_len) == (1, 2)
    assert (ss.n_noun_strings, ss.max_noun_string_len) == (1, 3)
    assert (ss.n_infinitives, ss.n_to_infinitives) == (1, 1)
    assert ss.phrasal_verbs == ("carry out", "find out")
    assert ss.n_split_predicates == 1
    assert stats["get_passives_per_sent"] == stats["to_infinitives_per_sent"] == 0.5
    assert stats["phrasal_verbs_per_sent"] == 1
    assert stats["of_chains_per_sent"] == stats["noun_strings_per_sent"] == 0.5
    assert stats["gerund_clauses_per_sent"] == 0.5


def test_counts_by_the_functions():
    """The class counts the constructions by the functions of the module"""
    text = (
        f"{TEXT} Having read the book, he left. They kept reading old books and writing long "
        "letters. She got fired after asking her boss to give up smoking."
    )
    ss, tree = SyntaxStats(text), words(text)
    for name, check in {
        "n_clauses": is_clause_head,
        "n_subordinate_clauses": is_subordinate_clause_head,
        "n_infinitive_clauses": is_infinitive_clause_head,
        "n_participle_clauses": is_participle_clause,
        "n_gerund_clauses": is_gerund_clause,
        "n_passive": is_passive,
        "n_agentless_passive": is_agentless,
        "n_get_passives": is_get_passive,
        "n_infinitives": is_infinitive,
        "n_to_infinitives": is_to_infinitive,
        "n_phrasal_verbs": is_phrasal_verb,
    }.items():
        assert getattr(ss, name) == sum(map(check, tree)) > 0, name


def test_document_source(ss):
    """A Document without a parse is parsed, one with a parse is read as it is"""
    assert SyntaxStats(get_document(TEXT)).get_stats() == ss.get_stats()
    document = copy.copy(parse_document(TEXT))
    document.set_columns(deprel=["dep" if d != "root" else d for d in document.column("deprel")])
    assert set(SyntaxStats(document).c_deps) == {"dep", "root"}


def test_errors():
    with pytest.raises(SourceTypeError):
        SyntaxStats(1)
    for source in ("", "...", get_document("...")):
        with pytest.raises(SourceError):
            SyntaxStats(source)
    document = copy.copy(parse_document(TEXT))
    document.set_columns(lemma=[None] * len(document.words))
    with pytest.raises(SourceError):
        SyntaxStats(document)


def test_text_without_constructions():
    ss = SyntaxStats("Good morning.")
    assert ss.max_of_chain_len == ss.max_noun_string_len == 0
    assert ss.phrasal_verbs == ()
    assert isnan(ss.verb_valency) and isnan(ss.mean_gerund_clause_len)


def test_verb_valency():
    """The auxiliaries of a verb are none of its arguments"""
    assert SyntaxStats("The cat has been sleeping on the mat.").verb_valency == 2


def test_pickle_and_parts(ss):
    assert repr(pickle.loads(pickle.dumps(ss)).get_stats()) == repr(ss.get_stats())
    parts = SyntaxStats.by_parts(TEXT)
    assert parts["phrasal_verbs_per_sent"].tolist() == [1, 1]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Reading old books is fun.", {"Reading": "Ger", "is": "Fin"}),
        ("She enjoys reading old books.", {"enjoys": "Fin", "reading": "Ger"}),
        ("Thanks for reading the letter.", {"reading": "Ger"}),
        ("By inviting and asking the leaders, he won.", {"inviting": "Ger", "asking": "Ger"}),
        ("I saw him reading a book.", {"saw": "Fin", "reading": "Part"}),
        ("He was seen leaving the shop.", {"seen": "Part", "leaving": "Part"}),
        ("A man reading a book sat down.", {"reading": "Part", "sat": "Fin"}),
        ("While walking home, he sang.", {"walking": "Part", "sang": "Fin"}),
        ("With prices rising quickly, people left.", {"rising": "Part", "left": "Fin"}),
        ("She will go and see the doctor.", {"go": "Inf", "see": "Fin"}),
        ("The house was built and sold.", {"built": "Part", "sold": "Fin"}),
        ("She is reading and writing letters.", {"reading": "Part", "writing": "Fin"}),
        ("He said that she is reading a book.", {"said": "Fin", "reading": "Part"}),
        ("He seems to be reading a book.", {"seems": "Fin", "reading": "Part"}),
        ("He said that the house is being built.", {"said": "Fin", "being": "Part"}),
        ("The risk of being caught is high.", {"being": "Ger", "is": "Fin"}),
        ("He wants to go and see her.", {"wants": "Fin", "go": "Inf", "see": "Inf"}),
        ("According to the report, he left.", {"According": "", "left": "Fin"}),
    ],
)
def test_verb_form(text, expected):
    forms = {word.form: verb_form(word) for word in words(text)}
    assert {form: forms[form] for form in expected} == expected


@pytest.mark.parametrize(
    ("text", "form", "expected"),
    [
        ("She will go home.", "go", "Fin"),
        ("He doesn't know her.", "know", "Fin"),
        ("She is tall.", "tall", "Fin"),
        ("He seems to have gone.", "gone", "Inf"),
        ("Having eaten his lunch, he left.", "eaten", "Part"),
        ("Thanks for being patient.", "patient", "Ger"),
    ],
)
def test_predicate_form(text, form, expected):
    (word,) = [word for word in words(text) if word.form == form]
    assert predicate_form(word) == expected


@pytest.mark.parametrize(
    ("text", "infinitives", "with_to"),
    [
        ("She will go, but he doesn't know.", [], []),
        ("He wants to go and let him sleep.", ["go", "let", "sleep"], ["go"]),
        ("We're gonna win.", ["win"], ["win"]),
        ("The wish to be loved is strong.", ["loved"], ["loved"]),
    ],
)
def test_infinitives(text, infinitives, with_to):
    assert found(text, is_infinitive) == infinitives
    assert found(text, is_to_infinitive) == with_to


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("They have to finish the work.", ["finish"]),
        ("They have a letter to write.", []),
        ("He is going to swim.", ["swim"]),
        ("He goes to swim.", []),
        ("She is able to swim.", ["swim"]),
        ("She used to swim.", ["swim"]),
        ("It is used to make cloth.", []),
        ("She is supposed to call.", ["call"]),
        ("He seems to sleep.", ["sleep"]),
        ("He wants to sleep.", []),
        ("They need him to help.", []),
        ("It turned out to be true.", ["true"]),
        ("She turned to face him.", []),
    ],
)
def test_infinitive_periphrasis(text, expected):
    assert found(text, is_infinitive_periphrasis) == expected


@pytest.mark.parametrize(
    ("text", "clauses", "subordinate", "infinitive"),
    [
        (
            "He wants to leave, but he has to stay because it is late.",
            ["wants", "leave", "has", "late"],
            ["late"],
            ["leave"],
        ),
        ("I want him to go and see the doctor.", ["want", "go", "see"], [], ["go", "see"]),
        ("The man who called said that she left.", ["called", "said", "left"], 2, []),
        ("She came to help.", ["came", "help"], [], ["help"]),
        ("The wish to leave was strong.", ["strong"], [], []),
        ("She will go and see.", ["go", "see"], [], []),
        ("Reading books, he fell asleep.", ["fell"], [], []),
    ],
)
def test_clauses(text, clauses, subordinate, infinitive):
    assert found(text, is_clause_head) == clauses
    heads = found(text, is_subordinate_clause_head)
    assert (len(heads) if isinstance(subordinate, int) else heads) == subordinate
    assert found(text, is_infinitive_clause_head) == infinitive


@pytest.mark.parametrize(
    ("text", "participles", "gerunds"),
    [
        ("The house built by the workers was sold.", ["built"], []),
        ("Having eaten his lunch, he left.", ["eaten"], []),
        ("A man reading a book sat down.", ["reading"], []),
        ("He is reading a book.", [], []),
        ("Reading old books is fun.", [], ["Reading"]),
        ("Thanks for being patient.", [], ["patient"]),
        ("Thanks for reading.", [], []),
        ("They kept reading old books.", [], []),
        ("They kept reading old books and writing long letters.", [], []),
        ("According to the report, he left.", [], []),
        # An attribute before its noun is no clause
        ("He is a well-known writer of newly built and state-owned houses.", [], []),
        # The preposition of the predicate after the form makes no gerund of it
        ("Being in a hurry, he left.", ["hurry"], []),
        ("Thanks for being in a hurry.", [], ["hurry"]),
    ],
)
def test_nonfinite_clauses(text, participles, gerunds):
    assert found(text, is_participle_clause) == participles
    assert found(text, is_gerund_clause) == gerunds


@pytest.mark.parametrize(
    ("text", "passive", "agentless", "with_get"),
    [
        ("The house was built by the workers.", ["built"], [], []),
        ("The house was built and sold.", ["built", "sold"], ["built", "sold"], []),
        ("He got fired.", ["fired"], ["fired"], ["fired"]),
        ("The house built by the workers is old.", [], [], []),
        ("The workers have built the house.", [], [], []),
        ("He got a letter.", [], [], []),
    ],
)
def test_passive(text, passive, agentless, with_get):
    assert found(text, is_passive) == passive
    assert found(text, is_agentless) == agentless
    assert found(text, is_get_passive) == with_get


def test_predicates_and_participles():
    text = "She is a doctor and wants to go home."
    assert found(text, is_predicate) == ["is", "doctor", "wants", "go"]
    assert found("The broken window was closed.", is_participle) == ["closed"]
    text = "Reading books is fun. He is running. A man reading a book left without saying a word."
    assert found(text, is_gerund) == ["Reading", "saying"]


def test_infinitive_clauses():
    assert found("He wants to go. He has to go.", is_infinitive_clause) == ["go"]


def test_negations():
    text = "Nobody knows, and he doesn’t say no or not. Neither he nor she ever came."
    negations = found(text, is_negation)
    assert negations == ["Nobody", "n’t", "no", "not"]
    assert found("I saw no\u00adbody.", is_negation) == ["no\u00adbody"]
    assert SyntaxStats(text).negations_per_sent == len(negations) / 2


def test_phrasal_verbs():
    text = "She gave up, picked it up and looked after the cat."
    assert found(text, is_phrasal_verb) == ["gave", "picked"]
    assert SyntaxStats(text).phrasal_verbs == ("give up", "pick up")


@pytest.mark.parametrize(
    ("text", "chains"),
    [
        ("The growth of the efficiency of the use of resources is clear.", [3]),
        ("The use of water is free.", []),
        ("The way to the school of the town is long.", []),
    ],
)
def test_of_chains(text, chains):
    assert calc_of_chains(words(text)) == chains


def test_of_modifier():
    assert found("The use of water on the way to school is free.", is_of_modifier) == ["water"]


@pytest.mark.parametrize(
    ("text", "strings"),
    [
        ("They changed the mine worker safety procedures.", [4]),
        ("They changed the safety procedures.", []),
        ("They changed the new safety and the old rules.", []),
    ],
)
def test_noun_strings(text, strings):
    assert calc_noun_strings(words(text)) == strings


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("We made a decision.", [("made", "decision")]),
        ("An inspection was carried out.", [("carried", "inspection")]),
        ("The plane took off.", []),
        ("The meeting took place in May.", [("took", "place")]),
        ("They take the costs into account.", [("take", "account")]),
        ("We will take your request into account.", [("take", "account")]),
        ("They came to a decision.", [("came", "decision")]),
        ("He took her to a nice place.", []),
        ("We had lunch before the meeting.", []),
        ("We made a cake at the station.", []),
        ("They made it after the decision.", []),
        ("They discussed the decision.", []),
    ],
)
def test_split_predicates(text, expected):
    pairs = find_split_predicates(words(text))
    assert [(verb.form, noun.form) for verb, noun in pairs] == expected


def test_light_verb_and_its_noun():
    tree = {word.form: word for word in words("She made a choice of a cake.")}
    assert is_light_verb(tree["made"])
    assert not is_light_verb(tree["choice"])
    assert is_split_predicate_noun(tree["choice"], verb=tree["made"])
    assert not is_split_predicate_noun(tree["cake"], verb=tree["made"])
    # The head of the noun by default
    assert is_split_predicate_noun(tree["choice"])
    assert not is_split_predicate_noun(tree["made"])
    with pytest.raises(SourceTypeError):
        is_split_predicate_noun(tree["choice"], verb="made")


def test_subordinating_marks():
    marks = [word for word in words("I stay to see because it rains.") if word.deprel == "mark"]
    assert [(word.form, is_subordinating_mark(word)) for word in marks] == [
        ("to", False),
        ("because", True),
    ]


def test_is_verbal_noun():
    assert is_verbal_noun("Decision") and is_verbal_noun("use") and is_verbal_noun("payment")
    assert not is_verbal_noun("station") and not is_verbal_noun("table")
    with pytest.raises(SourceTypeError):
        is_verbal_noun(1)


def test_word_lists():
    """The lists hold no words another rule covers"""
    assert PASSIVE_PERIPHRASES <= INFINITIVE_PERIPHRASES
    assert all(noun.endswith(VERBAL_NOUN_SUFFIXES) for noun in VERBAL_NOUN_EXCLUDED)
    assert not any(noun.endswith(VERBAL_NOUN_SUFFIXES) for noun in VERBAL_NOUN_LEMMAS)
    assert all(verbs for verbs in SPLIT_PREDICATE_NOUNS.values())
    assert SPLIT_PREDICATE_PREPOSITIONS.keys() <= SPLIT_PREDICATE_NOUNS.keys()


def test_word_checks():
    names = [name for name in dir(syntax) if name.startswith("is_") and name != "is_verbal_noun"]
    checks = [getattr(syntax, name) for name in names]
    for check in [*checks, verb_form, predicate_form]:
        with pytest.raises(SourceTypeError):
            check("word")
    for function in (calc_of_chains, calc_noun_strings, find_split_predicates):
        for wrong in (["word"], parse_document("The use of water."), None):
            with pytest.raises(SourceTypeError):
                function(wrong)


def test_conjuncts_in_a_loop():
    """A broken parse can link conjuncts in a loop"""
    document = copy.copy(parse_document("Reading writing."))
    document.set_columns(
        upos=["VERB", "VERB", "PUNCT"],
        feats=["VerbForm=Ger", "VerbForm=Ger", None],
        head=[2, 1, 1],
        deprel=["conj", "conj", "punct"],
    )
    tree = get_tree(document)
    assert [verb_form(word) for word in tree.words] == ["Part", "Part", ""]
