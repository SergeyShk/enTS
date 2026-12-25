import importlib

import pytest
from anyts.visualizers.highlight import Sent, Word

from ents import BasicStats, CohesionStats, LexicalStats, StyleStats, SyntaxStats
from ents.constants import (
    CONSONANT_FREQUENCIES,
    HIGHLIGHT_DEFAULT_LAYERS,
    HIGHLIGHT_LAYER_GROUPS,
    HIGHLIGHT_LAYER_STYLES,
    HIGHLIGHT_LAYERS_DESC,
    SONORANT_SOUNDS,
    SOUND_SPELLINGS,
    VOICED_SOUNDS,
    VOICELESS_SOUNDS,
)
from ents.exceptions import ParameterError, SourceError, SourceTypeError
from ents.utils import get_document, iter_text_words, parse_document
from ents.visualizers import Highlight, HighlightedText, highlight
from ents.visualizers.highlight import (
    SYNTAX_FINDERS,
    calc_alliteration_runs,
    find_alliteration,
    find_cliches,
    find_complex_words,
    find_connector_highlights,
    find_long_sents,
    find_parentheticals,
    find_phrase_highlights,
    find_rare_words,
    find_stopwords,
    get_stem_sounds,
)

TEXT = (
    "The report, written by the staff safety committee, was approved after making a review of the "
    "use of the funds. However, the members got criticized, and the chair put it off with regard "
    "to the costs. In the near future the ornithologist will not carry out the examination."
)
LONG = (
    " ".join(["The members read the papers of the board and the notes of the staff,"] * 2)
    + " too."
)


@pytest.fixture(scope="module")
def doc():
    return parse_document(TEXT)


@pytest.fixture(scope="module")
def ht():
    return highlight(TEXT, layers="all")


def spans(ht, layer):
    return [ht.text[h.start : h.end] for h in ht.highlights if h.layer == layer]


def notes(ht, layer):
    return [h.note for h in ht.highlights if h.layer == layer]


def words_of(text):
    return [Word(*word) for word in iter_text_words(text)]


def test_layers_of_the_constants():
    layers = [layer for group in HIGHLIGHT_LAYER_GROUPS.values() for layer in group]
    assert layers == list(HIGHLIGHT_LAYERS_DESC)
    assert set(HIGHLIGHT_LAYER_STYLES) == set(HIGHLIGHT_LAYERS_DESC)
    assert set(HIGHLIGHT_LAYER_GROUPS["Syntax"]) == set(SYNTAX_FINDERS)
    consonants = SONORANT_SOUNDS | VOICED_SOUNDS | VOICELESS_SOUNDS
    assert set(CONSONANT_FREQUENCIES) == set(SOUND_SPELLINGS) == consonants
    assert sum(CONSONANT_FREQUENCIES.values()) == pytest.approx(0.6193, abs=5e-5)


def test_layers(doc):
    assert highlight(TEXT).layers == HIGHLIGHT_DEFAULT_LAYERS
    assert highlight(get_document(TEXT)).layers == HIGHLIGHT_DEFAULT_LAYERS
    assert highlight(doc, layers="all").layers == tuple(HIGHLIGHT_LAYERS_DESC)
    assert highlight(doc, layers="cliches").layers == ("cliches",)
    generator = (layer for layer in ["cliches", "long_sents"])
    assert highlight(doc, layers=generator).layers == ("long_sents", "cliches")


def test_a_document_as_its_string(ht, doc):
    assert highlight(doc, layers="all").highlights == ht.highlights


@pytest.mark.parametrize(
    ("params", "error"),
    [
        ({"source": "?! ..."}, SourceError),
        ({"source": 666}, SourceTypeError),
        ({"source": ["a", "b"]}, SourceTypeError),
        ({"layers": ["cliches", "rhymes"]}, ParameterError),
        ({"layers": 5}, ParameterError),
        ({"layers": [1]}, ParameterError),
        ({"long_sent_word_factor": 0}, ParameterError),
        ({"complex_syl_factor": 0}, ParameterError),
        ({"alliteration_threshold": 0}, ParameterError),
        ({"stopwords": "the a"}, SourceTypeError),
        ({"cliches": "in the near future"}, SourceTypeError),
    ],
)
def test_errors(params, error):
    with pytest.raises(error):
        highlight(**{"source": TEXT, **params})


def test_a_document_without_the_annotation_of_a_layer():
    doc = parse_document(TEXT)
    doc.set_columns(lemma=[None] * len(doc.words))
    with pytest.raises(ParameterError, match="lemmas"):
        highlight(doc, layers="passive")


@pytest.mark.parametrize(
    ("layers", "expected"),
    [
        (["long_sents", "complex_words", "cliches"], []),
        ("alliteration", []),
        (["cliches", "rare_words"], ["morphology"]),
        ("verbal_nouns", ["morphology"]),
        ("connectors", ["tree"]),
        (["rare_words", "passive"], ["tree"]),
        ("all", ["tree"]),
        (None, ["tree"]),
    ],
)
def test_only_the_annotations_of_the_layers(monkeypatch, layers, expected):
    module = importlib.import_module("ents.visualizers.highlight")
    calls = []
    for name, what in (("_annotated", "morphology"), ("parse_document", "tree")):
        function = getattr(module, name)
        monkeypatch.setattr(
            module, name, lambda source, f=function, w=what: calls.append(w) or f(source)
        )
    highlight(TEXT, layers=layers)
    assert calls == expected


def test_counts_of_the_statistics(ht, doc, freq_dict):
    """A layer marks what its statistic counts"""
    counts, syntax, style = ht.counts, SyntaxStats(doc), StyleStats(doc)
    markers = style.markers()
    lexical = LexicalStats(doc, freq_dict=freq_dict)
    assert counts["complex_words"] == BasicStats(TEXT).count_words_by_syllables(4)
    assert counts["rare_words"] == round(lexical.p_beyond_top10000 * lexical.n_words)
    assert counts["passive"] == syntax.n_passive
    assert counts["participle_clauses"] == syntax.n_participle_clauses
    assert counts["gerund_clauses"] == syntax.n_gerund_clauses
    assert counts["of_chains"] == syntax.n_of_chains
    assert counts["noun_strings"] == syntax.n_noun_strings
    assert counts["split_predicates"] == syntax.n_split_predicates
    assert counts["phrasal_verbs"] == syntax.n_phrasal_verbs
    assert counts["verbal_nouns"] == round(style.verbal_nouns * len(style.nouns()) / 100)
    assert counts["compound_prepositions"] == len(markers["compound_prepositions"])
    assert counts["cliches"] == len(markers["cliches"])
    assert counts["parentheticals"] == len(markers["parentheticals"])
    assert counts["connectors"] == CohesionStats(doc).n_connectors
    assert counts["stopwords"] == round(style.water * len(style.forms) / 100)


@pytest.mark.parametrize(
    ("layer", "expected"),
    [
        ("passive", {"was approved": "passive with be, no agent", "got criticized": "passive with get, no agent"}),
        ("participle_clauses", {"written by the staff safety committee": "participial clause, 6 words"}),
        ("gerund_clauses", {"after making a review of the use of the funds": "gerund clause, 10 words"}),
        ("of_chains", {"review of the use of the funds": "chain of 2 complements with of"}),
        ("noun_strings", {"staff safety committee": "string of 3 nouns"}),
        ("split_predicates", {"making a review": "split predicate: make review", "carry out the examination": "split predicate: carry out examination"}),
        ("phrasal_verbs", {"put it off": "phrasal verb: put off", "carry out": "phrasal verb: carry out"}),
        ("compound_prepositions", {"with regard to": 'compound preposition: "with regard to"'}),
        ("cliches", {"In the near future": 'cliché: "in the near future"'}),
        ("parentheticals", {"However": 'parenthetical expression: "however"'}),
        ("rare_words", {"ornithologist": "rare word: beyond the top 10000"}),
        ("complex_words", {"ornithologist": "complex word, 5 syllables", "examination": "complex word, 5 syllables"}),
    ],
)  # fmt: skip
def test_fragments(ht, layer, expected):
    assert dict(zip(spans(ht, layer), notes(ht, layer), strict=True)) == expected


def test_long_sents():
    ht = highlight(LONG, layers="long_sents")
    assert ht.highlights == (Highlight(0, len(LONG), "long_sents", "long sentence, 29 words"),)
    assert not highlight(LONG, layers="long_sents", long_sent_word_factor=30).highlights


def test_passive_with_an_agent():
    ht = highlight("The house was quickly built by the workers.", layers="passive")
    assert spans(ht, "passive") == ["was quickly built"]
    assert notes(ht, "passive") == ["passive with be"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("The house was built and sold.", ["passive with be, no agent"] * 2),
        ("The staff safety training committee chair resigned.", ["passive, no agent"]),
    ],
)
def test_auxiliary_of_the_passive(text, expected):
    assert notes(highlight(text, layers="passive"), "passive") == expected


@pytest.mark.parametrize("find", SYNTAX_FINDERS.values())
def test_finders_without_a_parse(find):
    with pytest.raises(SourceError, match="parse_document"):
        find(get_document("The road safety review was written."))


def test_of_chains():
    assert not highlight("The use of the funds.", layers="of_chains").highlights
    text = "The growth of the efficiency of the use of resources and of time is slow."
    ht = highlight(text, layers="of_chains")
    assert notes(ht, "of_chains") == ["chain of 3 complements with of"]


def test_connectors():
    text = "It's late. However, he doesn't know if she will come. If it rains, we stay."
    ht = highlight(text, layers="connectors")
    assert notes(ht, "connectors") == [
        'connector "however": adversative, primary',
        'connector "if": conditional, primary',
    ]
    assert spans(ht, "connectors") == ["However", "If"]


def test_stopwords():
    ht = highlight("The cat DOESN’T sleep.", layers="stopwords")
    assert spans(ht, "stopwords") == ["The", "DOESN’T"]
    ht = highlight("The cat sleeps, a CAT purrs.", layers="stopwords", stopwords={"cat"})
    assert spans(ht, "stopwords") == ["cat", "CAT"]


def test_cliches_of_a_list():
    ht = highlight(TEXT, layers="cliches", cliches=["put it off", "the chair"])
    assert spans(ht, "cliches") == ["the chair", "put it off"]


def test_parentheticals_of_the_words():
    """An expression that counts set off by marks is left out without the document"""
    text = "It is, indeed, late."
    words = words_of(text)
    marked = find_parentheticals(words, document=get_document(text))
    assert [(item.start, item.end) for item in marked] == [(7, 13)]
    assert find_parentheticals(words) == []


def test_rare_words_of_the_words():
    """A contraction is read by its first word, whose part of speech it has: UK's and Jo’s are of
    two letters, King’s is king"""
    text = "The King’s ornithologist and the UK's guest hadn't seen Jo’s 1990 egrets."
    words = [Word(*word) for word in iter_text_words(text)]
    tagged = [word._replace(pos="PROPN") if word.text[0].isupper() else word for word in words]
    for found in (find_rare_words(words), find_rare_words(tagged)):
        assert [text[item.start : item.end] for item in found] == ["ornithologist", "egrets"]


def test_connectors_without_the_document():
    """The words alone tell neither the marks between them nor the tree"""
    text = "He asked if it rained. If it rains, stay."
    words = words_of(text)
    sents = [Sent(0, 22, 5), Sent(23, 41, 4)]
    starts = [item.start for item in find_connector_highlights(words, sents)]
    parsed = find_connector_highlights(words, sents, document=parse_document(text))
    assert starts == [9, 23]
    assert [item.start for item in parsed] == [23]


def test_parentheticals_as_in_the_style_stats():
    """The phrases are read as written: "minds. You" is no form of "mind you" """
    text = "A certain order of minds. “You see,” said the magistrate."
    assert spans(highlight(text, layers="parentheticals"), "parentheticals") == ["You see"]
    assert StyleStats(text).markers()["parentheticals"] == ("you see",)


def test_alliteration():
    line = "Full fathom five thy father lies; Of his bones are coral made."
    ht = highlight(line, layers="alliteration")
    assert spans(ht, "alliteration") == ["Full fathom five"]
    assert notes(ht, "alliteration") == ["alliteration on /f/ (f, ph)"]
    # A sound that its own letter writes has no letters in the note
    ht = highlight("Big Bob bit it.", layers="alliteration")
    assert notes(ht, "alliteration") == ["alliteration on /b/"]


def test_alliteration_within_sentences():
    text = "Bob. Bob."
    assert not highlight(text, layers="alliteration", alliteration_threshold=0.1).highlights
    assert len(find_alliteration(words_of(text), threshold=0.1)) == 1


def test_calc_alliteration_runs():
    assert calc_alliteration_runs(["full", "fathom", "five"]) == [(0, 3, "f")]
    # The sounds count and not the letters
    assert calc_alliteration_runs(["photo", "of", "the", "fathom", "phone"]) == [(0, 5, "f")]
    assert calc_alliteration_runs(["knee", "knight", "keep", "king"]) == []
    # Neither the endings nor the frequent sounds repeat
    assert calc_alliteration_runs(["boys", "keys", "birds", "trees"]) == []
    assert calc_alliteration_runs(["nine", "new", "names"]) == []


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("dogs", "d ɑ g"),
        ("running", "r ʌ n"),
        ("sang", "s æ ŋ"),
        ("written", "r ɪ t"),
        ("went", "w ɛ n t"),
        ("dog", "d ɔ g"),
    ],
)
def test_get_stem_sounds(word, expected):
    assert get_stem_sounds(word) == tuple(expected.split())


def test_to_html(ht):
    markup = ht.to_html()
    assert markup.startswith('<div class="ents-highlight"><style>')
    assert 'title="cliché: &quot;in the near future&quot;' in markup
    assert ht._repr_html_() == markup
    assert "<style>" not in ht.to_html(css=False)
    assert "ents-highlight-legend" not in ht.to_html(legend=False, css=False)


def test_repr(ht):
    assert isinstance(ht, HighlightedText)
    assert repr(ht) == f"HighlightedText(counts={ht.counts})"


def test_sents_of_a_document():
    doc = parse_document("\n\nThe cat sleeps. The dog barks.")
    ht = highlight(doc, layers="long_sents", long_sent_word_factor=3)
    assert spans(ht, "long_sents") == ["The cat sleeps.", "The dog barks."]


@pytest.mark.parametrize(
    ("call", "error"),
    [
        (lambda: find_long_sents([], 0), ParameterError),
        (lambda: find_complex_words([], 0), ParameterError),
        (lambda: find_stopwords([], stopwords="of"), SourceTypeError),
        (lambda: find_cliches([], cliches="at the end"), SourceTypeError),
        (lambda: find_phrase_highlights([], "in lieu of", "cliches", "cliché"), SourceTypeError),
        (lambda: calc_alliteration_runs("full five"), SourceTypeError),
        (lambda: calc_alliteration_runs(["full", "five"], threshold=0), ParameterError),
        (lambda: find_alliteration([], threshold=2), ParameterError),
        (lambda: get_stem_sounds(1), SourceTypeError),
        (lambda: SYNTAX_FINDERS["passive"]("It was built."), SourceTypeError),
    ],
)
def test_errors_of_the_finders(call, error):
    with pytest.raises(error):
        call()
