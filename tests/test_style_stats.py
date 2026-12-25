from math import isnan

import anyts.style_stats
import pytest

from ents import StyleStats, SyntaxStats, WordsExtractor
from ents.constants import (
    COMPOUND_PREPOSITIONS,
    OFFICIALESE_CLICHES,
    PARENTHETICAL_BLOCKED_AFTER,
    PARENTHETICALS,
    SET_OFF_PARENTHETICALS,
    STYLE_STATS_DESC,
)
from ents.exceptions import ParameterError, SourceError, SourceTypeError
from ents.style_stats import (
    calc_academic_nausea,
    calc_classic_nausea,
    calc_keyword_density,
    calc_parentheticals,
    calc_phrase_density,
    calc_spam,
    calc_verbal_nouns,
    calc_water,
    calc_zipf_naturalness,
    expand_phrases,
    find_nausea_words,
    find_parentheticals,
    is_parenthetical,
    is_stopword,
    noun_lemmas,
)
from ents.utils import get_document, parse_document

# 13 words, 9 word types, the frequency spectrum {1: 5, 2: 4}
RIDDLE = "How much wood would a woodchuck chuck if a woodchuck could chuck wood?"
# 40 words in two sentences
OFFICIALESE = (
    "Pursuant to the regulation, the applicant utilized the form for the purpose of the "
    "notification of the agency. However, in the event that the form was not set forth in the "
    "annex, the agency took action to complete the review."
)


@pytest.fixture(scope="module")
def ss():
    return StyleStats(OFFICIALESE)


def test_init_errors():
    with pytest.raises(SourceError):
        StyleStats("?! ...")
    with pytest.raises(ParameterError):
        StyleStats(RIDDLE, top_n=0)
    for source in (666, ["a", "b"], {"a": "b"}):
        with pytest.raises(SourceTypeError):
            StyleStats(source)
    # A string would be taken letter by letter
    with pytest.raises(SourceTypeError, match="stopwords must be a list of strings"):
        StyleStats(RIDDLE, stopwords="of the")
    with pytest.raises(SourceTypeError, match="cliches must be a list of strings"):
        StyleStats(RIDDLE, cliches="prior to")


def test_string_and_document(ss):
    for document in (get_document(RIDDLE), parse_document(RIDDLE)):
        assert StyleStats(document).words == StyleStats(RIDDLE).words
    assert StyleStats(parse_document(OFFICIALESE)).get_stats() == ss.get_stats()


def test_words_extractor():
    lemmas = WordsExtractor(use_lexemes=True, lowercase=True)
    text = "The reviews of the forms and the review of the form."
    by_lemmas = StyleStats(text, words_extractor=lemmas)
    assert by_lemmas.forms == StyleStats(text).forms
    assert by_lemmas.spam > StyleStats(text).spam
    # The extractor takes the text of the Document, the nouns come from its parse
    by_document = StyleStats(parse_document(text), words_extractor=lemmas)
    assert by_document.words == lemmas.extract(text)
    assert by_document.markers()["verbal_nouns"] == ("reviews", "review")


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("And", True),
        ("don't", True),
        ("don’t", True),
        ("af\u00adter", True),
        ("however", True),
        ("Moreover", True),
        ("finally", False),
        ("wood", False),
        ("100", False),
    ],
)
def test_is_stopword(word, expected):
    assert is_stopword(word) is expected


def test_nausea_and_water():
    words = StyleStats(RIDDLE).words
    assert calc_classic_nausea(words) == pytest.approx(2**0.5)
    # The stopwords how, much, would, a, if, could are left out of the most frequent words
    assert find_nausea_words(words) == {"wood": 2, "woodchuck": 2, "chuck": 2}
    assert find_nausea_words(words, top_n=1, stopwords=["WOOD"]) == {"a": 2}
    assert calc_academic_nausea(words) == pytest.approx(100 * 6 / 13)
    assert calc_academic_nausea(words, top_n=100, stopwords=[]) == 100.0
    assert calc_water(words) == pytest.approx(100 * 7 / 13)
    assert calc_water(words, stopwords={"A", "wood"}) == pytest.approx(100 * 4 / 13)
    assert calc_spam(words) == pytest.approx(100 * 4 / 13)
    assert calc_zipf_naturalness(["a"] * 12 + ["b"] * 6 + ["c"] * 4 + ["d"] * 3) == 100.0
    ss = StyleStats(RIDDLE, stopwords=["wood"], nausea_stopwords={"chuck"}, top_n=1)
    assert ss.water == pytest.approx(100 * 2 / 13)
    assert ss.nausea_words() == {"wood": 2}


def test_keyword_density():
    ss = StyleStats(RIDDLE)
    assert ss.keyword_density("a woodchuck", "Chuck", "tree") == {
        "a woodchuck": pytest.approx(200 / 13),
        "Chuck": pytest.approx(200 / 13),
        "tree": 0.0,
    }
    assert calc_keyword_density(ss.words, ["wood"]) == ss.keyword_density("wood")


def test_verbal_nouns(ss):
    assert calc_verbal_nouns(["decision", "project", "payment", "house"]) == 50.0
    # The nouns of no verb
    assert calc_verbal_nouns(["compassion", "regiment", "vengeance", "unemployment"]) == 0
    assert isnan(calc_verbal_nouns([]))
    assert calc_verbal_nouns(noun_lemmas(parse_document(OFFICIALESE))) == ss.verbal_nouns
    # to review is a verb, the review a noun
    text = "They review the plan. The review is long."
    assert StyleStats(text).markers()["verbal_nouns"] == ("plan", "review")
    assert isnan(StyleStats("They came.").verbal_nouns)
    with pytest.raises(SourceTypeError):
        noun_lemmas(OFFICIALESE)


def test_verbal_nouns_without_the_annotation():
    ss = StyleStats(get_document(OFFICIALESE))
    assert ss.water == StyleStats(OFFICIALESE).water
    with pytest.raises(SourceError, match="parts of speech"):
        _ = ss.verbal_nouns
    document = parse_document(OFFICIALESE)
    document.set_columns(lemma=[None] * len(document.words))
    ss = StyleStats(document)
    with pytest.raises(SourceError, match="no lemmas"):
        ss.markers()


def test_markers(ss):
    assert ss.markers() == {
        "verbal_nouns": ("regulation", "notification", "action", "review"),
        "compound_prepositions": ("pursuant to", "for the purpose of"),
        "parentheticals": ("however",),
        "cliches": ("utilized", "in the event that", "set forth in", "took action to"),
    }
    for name in ("compound_prepositions", "parentheticals", "cliches"):
        assert getattr(ss, name) == pytest.approx(100 * len(ss.markers()[name]) / len(ss.forms))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Those with another use count set off on both sides
        ("Finally, the cat came. It finally slept, and finally the dog left.", ["finally"]),
        ("That is a cat. The pet, that is, the cat, sleeps.", ["that is"]),
        ("After all these years he is, after all, a friend.", ["after all"]),
        ("“You know – I mean – it works,” he said.", ["you know", "i mean"]),
        ("It works (in short, well).", ["in short"]),
        # The others wherever they stand but in a preposition
        ("The cat however slept, and therefore the dog left.", ["however", "therefore"]),
        ("As a result of the rain we left. As a result we were late.", ["as a result"]),
        ("In addition to this, in addition we won.", ["in addition"]),
        ("The sheet is on balance fine; on balance sheet items are not.", ["on balance"]),
        ("However hard they tried, they failed. However, many tried.", ["however"]),
        ("Its effect on the whole team was, on the whole, good.", ["on the whole"]),
        (
            "Additionally, he acted accordingly. That said, he was late.",
            ["additionally", "that said"],
        ),
        # A mark between an expression and the word that blocks it
        ("In addition, to save money, we moved.", ["in addition"]),
        ("We lost as a result. Of the ten, two left.", ["as a result"]),
        # The curly apostrophe
        ("What’s more, it works.", ["what’s more"]),
        ("Perhaps it probably works.", []),
        ("First, wash it. The first cat, hopefully, sleeps.", ["first", "hopefully"]),
        # A hyphen inside a word sets nothing off
        ("Second-party help is rare. First-class seats sell.", []),
    ],
)
def test_parentheticals(text, expected):
    ss = StyleStats(text)
    assert list(ss.markers()["parentheticals"]) == expected
    assert ss.parentheticals == pytest.approx(100 * len(expected) / len(ss.forms))


def test_parentheticals_among_the_cliches():
    """The clichés of the user do not change the parenthetical expressions"""
    phrases = ["at the end of the day", "finally"]
    markers = StyleStats(
        "We met at the end of the day and finally left.", cliches=phrases
    ).markers()
    assert markers["cliches"] == tuple(phrases)
    assert markers["parentheticals"] == ()


def test_words_with_a_hyphen():
    """A cliché and a keyword are found whether anySeg splits their words or not"""
    phrases = ["state-of-the-art", "win-win", "e-mail"]
    ss = StyleStats("A state-of-the-art design, a win-win: e-mail us.", cliches=phrases)
    assert ss.markers()["cliches"] == ("state of the art", "win win", "e-mail")
    assert ss.keyword_density(*phrases) == dict.fromkeys(phrases, 100 / len(ss.words))
    ss = StyleStats("She bought in bulk after the buy-in.", cliches=["buy-in"])
    assert ss.markers()["cliches"] == ("buy in",)


def test_stopwords_with_an_apostrophe():
    words = ["I", "don’t", "know"]
    assert calc_water(words, stopwords=["don't"]) == pytest.approx(100 / 3)
    assert find_nausea_words(words, stopwords=["don't"]) == {"I": 1, "know": 1}
    assert calc_academic_nausea(words, stopwords=["don't"]) == pytest.approx(200 / 3)


def test_parentheticals_of_words():
    words = ["for", "example", "the", "cat", "however", "finally", "sleeps", "as", "a", "result"]
    assert find_parentheticals(words) == [(0, 2), (4, 5), (7, 10)]
    assert find_parentheticals([*words, "of"]) == [(0, 2), (4, 5)]
    assert calc_parentheticals(words) == pytest.approx(30)
    assert is_parenthetical("However") and is_parenthetical("how\u00adever")
    assert not is_parenthetical("finally")
    assert StyleStats(RIDDLE).is_parenthetical("However")
    with pytest.raises(SourceTypeError):
        is_parenthetical(5)


def test_hook_of_the_core():
    """StyleStats overrides a private method, which a new version of the core may rename"""
    assert "_parenthetical_spans" in vars(anyts.style_stats.StyleStats)


def test_thus():
    assert StyleStats("When I thus awoke, she spoke thus to me.").parentheticals == 0
    assert StyleStats("It was late; thus, we left.").markers()["parentheticals"] == ("thus",)


def test_expand_phrases():
    words = "She enters into and entered into it, utilising the plan".replace(",", "").split()
    assert expand_phrases(words, ["enter into", "utilise", "prior to", ""]) == {
        "enter into": "enter into",
        "utilise": "utilise",
        "prior to": "prior to",
        "enters into": "enter into",
        "entered into": "enter into",
        "utilising": "utilise",
    }
    # A word alone takes the forms of a verb when it is mostly one: plan is a noun
    assert expand_phrases(["planned"], ["plan"]) == {"plan": "plan"}
    # A phrase written so wins over the forms of another
    phrases = ["take action", "took action"]
    assert expand_phrases(["took"], phrases)["took action"] == "took action"
    assert calc_phrase_density(["it", "is", "authorized", "to"], OFFICIALESE_CLICHES) == 25.0


def test_cliches_of_the_user():
    text = "At the end of the day we won. They streamlined the state of the art."
    ss = StyleStats(text, cliches={"at the end of the day", "streamline"})
    assert ss.markers()["cliches"] == ("at the end of the day", "streamlined")


@pytest.mark.parametrize("phrases", [COMPOUND_PREPOSITIONS, OFFICIALESE_CLICHES, PARENTHETICALS])
def test_lists(phrases):
    assert list(phrases) == sorted(set(phrases))
    assert all(phrase == phrase.lower() for phrase in phrases)
    # Every phrase is found as anySeg splits it
    for phrase in phrases:
        assert calc_phrase_density(StyleStats(phrase).forms, [phrase]) > 0, phrase


def test_lists_of_the_context():
    assert set(PARENTHETICALS) >= SET_OFF_PARENTHETICALS
    assert set(PARENTHETICALS) - SET_OFF_PARENTHETICALS >= set(PARENTHETICAL_BLOCKED_AFTER)


def test_norms():
    sentence = "one two three four five six seven eight nine ten"
    ss = StyleStats(f"{sentence} {sentence}. ...")
    assert (ss.mean_sentence_len, ss.describe("mean_sentence_len")) == (20.0, "plain English")
    ss = StyleStats(f"{sentence} {sentence} more.")
    assert ss.describe("mean_sentence_len") == "longer than plain English advises"
    assert ss.describe("water") is None
    assert SyntaxStats("The cat sleeps.").describe("p_passive") == "plain English"
    passive = SyntaxStats("The house was built. The car was sold.")
    assert passive.describe("p_passive") == "more than plain English advises"
    assert passive.describe("tree_depth") is None


def test_table(ss, capsys):
    assert list(ss.get_stats()) == list(STYLE_STATS_DESC)
    ss.print_stats()
    output = capsys.readouterr().out
    assert all(desc in output for desc in STYLE_STATS_DESC.values())
    # The nouns of the parts are those of the whole text
    parts = StyleStats.by_parts(OFFICIALESE)
    assert list(parts["mean_sentence_len"]) == [18.0, 22.0]
