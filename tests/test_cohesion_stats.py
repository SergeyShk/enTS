import pickle
from math import isnan

import pytest

from ents import CohesionStats, SentsExtractor
from ents.cohesion_stats import (
    Connector,
    find_connectors,
    is_connector_blocked,
    load_connectors,
    token_info,
)
from ents.constants import (
    COHESION_STATS_DESC,
    CONNECTOR_BLOCKED_AFTER,
    CONNECTOR_BLOCKED_AFTER_POS,
    CONNECTOR_BLOCKED_BEFORE,
    CONNECTOR_CLASSES,
    CONNECTOR_CONJUNCTIONS,
    CONNECTOR_DEGREE_ADVERBS,
    CONNECTOR_KINDS,
    CONNECTOR_ONLY_AFTER,
    CONNECTOR_PARCELLATION,
    CONNECTOR_POS_EXTRA,
    CONNECTOR_SPLIT_BY_MARKS,
    CONNECTOR_SUBORDINATORS,
    CONNECTOR_THAT_WORDS,
)
from ents.exceptions import ParameterError, SourceError, SourceTypeError
from ents.utils import _annotated, get_document, get_tree, parse_document

TEXT = (
    "The cat was at the window. It was watching the birds. "
    "In fact, the birds flew away and the cat fell asleep."
)


@pytest.fixture(scope="module")
def cs():
    return CohesionStats(TEXT)


def found(text):
    """The connectors of a text"""
    return [connector.text for connector in CohesionStats(text).connector_spans]


def test_stats(cs):
    assert tuple(cs.get_stats()) == tuple(COHESION_STATS_DESC)
    assert (cs.n_sents, cs.n_words) == (3, 22)
    assert cs.lemmas[1] == ("it", "be", "watch", "the", "bird")
    # fact of in fact is no noun
    assert (cs.n_nouns, cs.n_pronouns, cs.n_content_words, cs.n_given) == (5, 1, 10, 2)
    assert cs.noun_overlap_adjacent == 0.5
    assert cs.noun_overlap_all == pytest.approx(2 / 3)
    assert cs.p_given == pytest.approx(0.2)
    assert (cs.tense_repetition, cs.aspect_repetition, cs.temporal_cohesion) == (1, 0, 0.5)


def test_connectors(cs):
    assert cs.connector_spans == (
        Connector(sent=2, start=0, end=2, text="in fact", cls="reformulative", kind="secondary"),
        Connector(sent=2, start=6, end=7, text="and", cls="additive", kind="primary"),
    )
    assert cs.c_connectors == {"and": 1, "in fact": 1}
    assert cs.connectors == pytest.approx(2000 / 22)
    assert cs.connectors_inter == cs.connectors_intra == pytest.approx(1000 / 22)
    assert cs.connectors_primary == cs.connectors_reformulative == pytest.approx(1000 / 22)


def test_document_source(cs):
    assert CohesionStats(parse_document(TEXT)).get_stats() == cs.get_stats()
    # without a tree the rules of the tree let every word count
    document = _annotated("He came when it rained, so we left. I once slept.")
    assert [c.text for c in CohesionStats(document).connector_spans] == ["when", "so"]


def test_errors():
    for source in (1, ["The", "cat"], None):
        with pytest.raises(SourceTypeError):
            CohesionStats(source)
    for source in ("", "...", get_document("The cat sleeps.")):
        with pytest.raises(SourceError):
            CohesionStats(source)
    for connectors in ({"and": ("unknown", "primary")}, {"and": ("additive", "unknown")}):
        with pytest.raises(ParameterError):
            CohesionStats(TEXT, connectors=connectors)
    for check in (is_connector_blocked, token_info):
        with pytest.raises(SourceTypeError):
            check("word")


def test_one_sentence():
    cs = CohesionStats("The cat sleeps.")
    assert isnan(cs.noun_overlap_adjacent) and isnan(cs.temporal_cohesion)
    assert cs.connectors == 0


def test_parameters():
    text = "The cat sleeps.\nThe children play\nwith the cat."
    assert CohesionStats(text).n_paragraphs == 3
    assert CohesionStats(text, blank_lines=True).n_paragraphs == 1
    assert CohesionStats(text, sents_extractor=SentsExtractor(min_len=16)).n_sents < 3
    cs = CohesionStats(TEXT, connectors={"in fact": ("causal", "primary")})
    assert cs.c_connectors == {"in fact": 1}
    assert cs.connectors_causal == cs.connectors


def test_pickle_and_parts(cs):
    assert pickle.loads(pickle.dumps(cs)).connector_spans == cs.connector_spans
    parts = CohesionStats.by_parts("The cat sleeps.\nBut the dog barks.")
    assert parts["connectors_adversative"].tolist() == [0, 250]


def test_load_connectors():
    connectors = load_connectors()
    assert len(connectors) == 293
    assert connectors is load_connectors()
    assert {cls for cls, _ in connectors.values()} == set(CONNECTOR_CLASSES)
    assert {kind for _, kind in connectors.values()} == set(CONNECTOR_KINDS)
    with pytest.raises(TypeError):
        connectors["maybe"] = ("temporal", "primary")


def test_rules_are_of_the_dictionary():
    for rule in (
        CONNECTOR_BLOCKED_AFTER,
        CONNECTOR_BLOCKED_AFTER_POS,
        CONNECTOR_BLOCKED_BEFORE,
        CONNECTOR_CONJUNCTIONS,
        CONNECTOR_DEGREE_ADVERBS,
        CONNECTOR_ONLY_AFTER,
        CONNECTOR_PARCELLATION,
        CONNECTOR_POS_EXTRA,
        CONNECTOR_SPLIT_BY_MARKS,
        CONNECTOR_SUBORDINATORS,
    ):
        assert set(rule) <= set(load_connectors())
    assert {f"{word} that" for word in CONNECTOR_THAT_WORDS} <= set(load_connectors())


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("After the war he left. After he left, we ate.", ["after"]),
        ("After that, we slept. After that meeting we slept.", ["after that"]),
        ("Because of this, he left. Because of this rain, he left.", ["because of this", "because of"]),
        ("Despite the rain, he left.", ["despite"]),
        ("That's why he left. That’s why he left.", ["that's why", "that's why"]),
        ("After all, he left. After all these years, he left. After all his work, he left.", ["after all"]),
        ("After all of the work, he left. After all this, he left.", []),
        ("At first people laughed. At first glance, it is easy.", ["at first"]),
        ("At last summer came. At last count, there were two.", ["at last"]),
        ("In short, he left. He writes in short sentences.", ["in short"]),
        ("Given that he left, we ate. He was given that book.", ["given that"]),
        ("He left due to rising costs. The train is due to arrive.", ["due to"]),
        ("He failed due to lack of sleep.", ["due to"]),
        ("To start with, he is late. I want to start with a question.", ["to start with"]),
        ("What's more, he left. What's more important?", ["what's more"]),
        ("He came along with her. He gets along with her.", ["along with"]),
        ("Shortly after, he left. Shortly after the war he left.", ["shortly after"]),
        ("Soon after he left, she came.", ["after"]),
        ("I cried cuz he left. I cried coz he left.", ["cuz", "coz"]),
        ("I don't know if he came. If he comes, call me.", ["if"]),
        ("I asked if he came and if he ate.", ["and"]),
        ("What if it rains? He ran as if he were mad. He looks as though he slept.", []),
        ("If not, call me. If not today, call me tomorrow.", ["if not", "if"]),
        ("When did he come? When he came, we left.", ["when"]),
        ("When he came, did you leave?", ["when"]),
        ("“When did he come?” she asked. When will it end?!", []),
        ("When did he come and when did he leave?", ["and"]),
        ("I know how and when he left.", ["and"]),
        ("The day when he came was cold.", []),
        ("He was so tired. So he left. I think so.", ["so"]),
        ("It so fell out that he won. “Exactly so,” said Alice.", []),
        ("He left, and so did I. So it was! He was late, so I left.", ["and", "so"]),
        ("She speaks thus to me. Thus, we left.", ["thus"]),
        ("So did the price. He asked me to leave, so I did. So what", ["so", "so"]),
        ("Costs rose, and so did the price. “So should I,” the colonel said.", ["and"]),
        ("He left. So did he come? It was late and so she left.", ["so", "and", "so"]),
        ("So do your homework. So John did. So he did, and we left.", ["so"] * 3 + ["and"]),
        ("He was ill and so was sent home. His desire was his, and so ’tis thine.", ["and", "so"] * 2),
        ("Is it so? To do so is wrong. He who so loved her came.", []),
        ("Doing so would be wrong. I will do anything for so kind a master.", []),
        ("He came and would so arrange it.", ["and"]),
        ("They do so vote, and they go home.", ["and"]),
        ("What can we do so that all are safe? The work was done so we went home.", ["so that", "so"]),
        ("He came and did so overwhelm her. If that were so we should know it.", ["and", "if"]),
        ("He was restrained from so doing. They were as yet too breathless to speak.", []),
        ("Very well indeed! Indeed, he left. But indeed, it was late.", ["indeed", "but", "indeed"]),
        ("He reads now and then. Then he sleeps.", ["and", "then"]),
        ("The tests have yet been run. As yet, he is not here.", []),
        ("He is not so good as she is. It was, so to speak, a disaster.", []),
        ("She is so very tall. It was so well-made.", []),
        ("Call me as soon as possible. He stayed as long as possible.", []),
        ("Call me as soon as he comes.", ["as soon as"]),
        ("He left early so as to catch the train.", ["so as to"]),
        ("It rained, so to stay dry we ran. So to sum up, he left.", ["so", "so", "to sum up"]),
        ("They sell books, pens and so on.", ["and"]),
        ("He may stay so long as he works.", ["so long as"]),
        ("He came too. It is too late. He is too tired. It is too demanding.", ["too"]),
        ("So heading home now.", ["so"]),
        ("I, too, think so. They too agree.", ["too", "too"]),
        ("He left, however. However hard he tries, he fails.", ["however"]),
        ("He is still here. Still, he left. The night was so still.", ["still"]),
        ("It is cold, yet he swims. He has not come yet. He has yet to come.", ["yet"]),
        ("It is simple yet effective. He tried yet failed. Yet another case.", ["yet", "yet"]),
        ("Then he left. He had left before then. Back then he sang.", ["then"]),
        ("He once lived here. Once he came, we ate.", ["once"]),
        ("That is, he left. That is a dog. I know what that is.", ["that is"]),
        ("That is to be expected.", []),
        ("I am not sure how reliable that is, though.", ["though"]),
        ("That is to say, he left. That is why he left.", ["that is to say", "that is why"]),
        ("That said, he left. That being said, he came.", ["that said", "that being said"]),
        ("They sat next to the door. Next, they left.", ["next"]),
        ("Rather than eat, he slept. He is rather tall.", ["rather than"]),
    ],
)  # fmt: skip
def test_connectors_in_context(text, expected):
    assert found(text) == expected


@pytest.mark.parametrize(
    ("text", "inter"),
    [
        ("It rained. However, he came.", 1),
        ("It rained. When he came, we left.", 0),
        ("It rained. If he comes, call me.", 0),
        ("It rained. In order to come, he ran.", 0),
        ("Why? Because it rained.", 1),
        ("It rained. Because of this, he left.", 1),
        ("It rained. Because of the rain, he left.", 0),
    ],
)
def test_connectors_by_place(text, inter):
    cs = CohesionStats(text)
    assert (cs.n_connectors, cs.n_inter_connectors) == (1, inter)


def test_find_connectors():
    assert find_connectors(["In", "fact", "he", "left"], sent_index=3) == [
        Connector(3, 0, 2, "in fact", "reformulative", "secondary")
    ]
    assert [c.text for c in find_connectors(["e", "g", "cats"])] == ["e.g."]
    assert find_connectors(["after", "the", "war"], pos=["ADP", "DET", "NOUN"]) == []
    assert find_connectors(["if", "he", "came"], blocked={0}) == []
    words = ["It", "was", "so", "that", "I", "know"]
    assert [c.text for c in find_connectors(words)] == ["so that"]
    assert [c.text for c in find_connectors(words, breaks={3})] == ["so"]
    assert (
        find_connectors(["well"], connectors={"well": ("additive", "primary")})[0].text == "well"
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("She reads.", [("Pres", "Simp")]),
        ("She is tall.", [("Pres", "Simp")]),
        ("She was reading.", [("Past", "Prog")]),
        ("The house was built.", [("Past", "Simp")]),
        ("The house has been built.", [("Pres", "Perf")]),
        ("She has been reading.", [("Pres", "PerfProg")]),
        ("She'll come.", [("Fut", "Simp")]),
        ("She can swim.", [(None, "Simp")]),
        ("She said that he had left.", [("Past", "Simp"), ("Past", "Perf")]),
    ],
)
def test_tense_and_aspect(text, expected):
    """A predicate has one tense and one aspect, those of its finite word"""
    infos = [token_info(word) for word in get_tree(parse_document(text)).words]
    assert [(info.tense, info.aspect) for info in infos if info.aspect] == expected


def test_kinds_of_the_words():
    words = get_tree(parse_document("There is my book. This cat sleeps there. That is it.")).words
    infos = {word.index: token_info(word) for word in words}
    kinds = {
        name: [words[index].form for index, info in infos.items() if getattr(info, name)]
        for name in ("noun", "pronoun", "demonstrative", "argument", "content")
    }
    assert kinds == {
        "noun": ["book", "cat"],
        "pronoun": ["my", "This", "That", "it"],
        "demonstrative": ["This", "there", "That"],
        "argument": ["my", "book", "cat", "That", "it"],
        "content": ["is", "book", "cat", "sleeps"],
    }
