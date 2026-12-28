from math import isnan

import numpy as np
import pytest

from ents import CohesionStats, DiversityStats, MorphStats, ReadabilityStats, SyntaxStats
from ents.constants import MORPHOLOGY_MARKERS_DESC, MORPHOLOGY_VALUES, SYNTAX_STATS_DESC
from ents.corpus import (
    compare_corpora,
    corpus_features,
    sentence_rhythm,
    split_windows,
    text_features,
)
from ents.corpus.compare import (
    COMPARISON_COLUMNS,
    REDUNDANT_FEATURES,
    WINDOW_UNSTABLE_DIVERSITY,
)
from ents.exceptions import ParameterError, SourceError, SourceTypeError
from ents.utils import get_document, get_tree

text = (
    "The cat sat by the window. It watched the birds, but the birds flew away. "
    "The cat fell asleep. Tomorrow it will sit by the window again and watch the birds."
)
short = [
    "The cat sleeps. The dog eats. It rains a lot. The cat jumps. The sun rises. The boy reads.",
    "It was night. The lamp burned. The cat waited. A mouse ran by. The cat sprang. All was still.",
    "Morning came. The birds sang. The cat woke up. The sun rose. The dew shone.",
]
long = [
    "When a long and misty day was breaking on the other side of the window, the old cat rose "
    "slowly from the sunken armchair and came up to the cold glass, behind which the yard "
    "was waking.",
    "The dog, which had lived in that house for eleven years and knew every corner, every board "
    "that creaked and every smell, was lying by the door and waiting for its master to take "
    "the leash.",
    "The rain, which had begun in the night, would not end, and the grey streams ran down the "
    "panes, down the roofs and down the leaves of the old lime tree, under which there stood "
    "a forgotten bench.",
]


def test_split_windows():
    windows = [
        "The cat sat by the",
        "window. It watched the birds,",
        "but the birds flew away.",
        "The cat fell asleep. Tomorrow",
        "it will sit by the",
        "window again and watch the",
    ]
    assert split_windows(text, window=5) == windows
    assert split_windows(text, window=5, min_words=1) == [*windows, "birds."]
    assert split_windows(f" \n{text}\n ", window=None) == [text]
    assert split_windows(text, window=31) == [text]
    assert split_windows(text, window=32) == []
    assert split_windows("... !", window=5) == split_windows("", window=5) == []
    with pytest.raises(ParameterError):
        split_windows(text, window=0)
    with pytest.raises(ParameterError):
        split_windows(text, window=5, min_words=6)


@pytest.mark.parametrize(
    ("source", "window", "windows"),
    [
        # A contraction and an abbreviation are one word, a compound with a hyphen is two
        (
            "It's a well-known fact, isn't it? Mr. Smith's dog can't.",
            5,
            ["It's a well-known fact,", "isn't it? Mr. Smith's dog", "can't."],
        ),
        (
            "The cat sleeps well. “Where is the dog?”",
            4,
            ["The cat sleeps well.", "“Where is the dog?”"],
        ),
        ("‘The cat’ sleeps. ‘The dog’ eats.", 3, ["‘The cat’ sleeps.", "‘The dog’ eats."]),
        ("The dogs’ bowl. ‘Yes’ he said.", 3, ["The dogs’ bowl.", "‘Yes’ he said."]),
        ('She said "goodbye." And left', 3, ['She said "goodbye."', "And left"]),
        ("One two three—she said—and left", 5, ["One two three—she said—", "and left"]),
        ("One two three four. —Five? Six", 4, ["One two three four.", "—Five? Six"]),
    ],
)
def test_split_windows_with_the_words_of_english(source, window, windows):
    assert split_windows(source, window=window, min_words=1) == windows


def test_text_features():
    features = text_features(text, syntax=False)
    prefixes = {key.split("_", 1)[0] for key in features}
    assert prefixes == {"basic", "readability", "diversity", "morph", "sents", "punct", "cohesion"}
    assert len(features) == 159
    assert all(isinstance(value, float) for value in features.values())
    assert features["sents_mean"] == 31 / 4
    assert features["basic_letters_per_word"] == 121 / 31
    assert features["basic_syllables_per_word"] == 38 / 31
    assert features["punct_period"] == 4 / 31 * 1000
    # Features that follow from others or from the size of the window are left out
    for repeated in ("readability_reading_time", "basic_p_unique_words", "basic_words_per_sent"):
        assert repeated not in features
    for value in (None, 1, ["The cat sleeps."]):
        with pytest.raises(SourceTypeError):
            text_features(value)
    with pytest.raises(ParameterError):
        text_features(text, syntax=1)
    with pytest.raises(SourceError):
        text_features("...")


def test_text_features_morphology():
    features = text_features(text, syntax=False)
    values = {
        f"morph_{name}_{value}" for name, vals in MORPHOLOGY_VALUES.items() for value in vals
    }
    markers = {f"morph_{marker}" for marker in MORPHOLOGY_MARKERS_DESC}
    assert {key for key in features if key.startswith("morph_")} == (
        values | markers
    ) - REDUNDANT_FEATURES
    assert features["morph_pos_NOUN"] == 8 / 31
    assert features["morph_pos_INTJ"] == features["morph_mood_Sub"] == 0.0
    assert isnan(features["morph_num_type_Card"])
    # A feature of one value is a share of all the words, the others of the words that carry them
    features = text_features("You don't know what happened.", syntax=False)
    assert features["morph_polarity_Neg"] == pytest.approx(1 / 6)
    assert features["morph_tense_Past"] == features["morph_pron_type_Int"] == 0.5


@pytest.mark.parametrize(
    ("prefix", "cls"),
    [
        ("readability", ReadabilityStats),
        ("diversity", DiversityStats),
        ("cohesion", CohesionStats),
        ("syntax", SyntaxStats),
    ],
)
def test_text_features_are_the_statistics_of_the_classes(prefix, cls):
    features = text_features(text)
    left_out = REDUNDANT_FEATURES | WINDOW_UNSTABLE_DIVERSITY
    stats = {
        key: value
        for name, value in cls(text).get_stats().items()
        if (key := f"{prefix}_{name}") not in left_out and not name.endswith("_para")
    }
    found = {key: value for key, value in features.items() if key.startswith(f"{prefix}_")}
    assert found == pytest.approx(stats, nan_ok=True)


def test_text_features_of_the_markers_and_the_rhythm():
    source = "You can't go. She was slowly being taken there. It is late. He has gone, I'm told."
    features = text_features(source)
    for name, value in MorphStats(source).get_markers().items():
        if (key := f"morph_{name}") not in REDUNDANT_FEATURES:
            assert features[key] == value > 0, key
    rhythm = sentence_rhythm([3, 6, 3, 5])
    assert {key: features[key] for key in rhythm} == rhythm


@pytest.mark.parametrize("syntax", [True, False])
def test_text_features_annotate_once(annotated, syntax):
    text_features(text, syntax=syntax)
    assert annotated == ["morphology", "tree"][: 1 + syntax]


def test_text_features_syntax():
    """Without the syntax there are no statistics of the tree, and the cohesion reads none"""
    features = text_features(text)
    plain = text_features(text, syntax=False)
    syntax = {key for key in features if key.startswith("syntax_")}
    assert syntax == {f"syntax_{key}" for key in SYNTAX_STATS_DESC}
    aspect = {"cohesion_aspect_repetition", "cohesion_temporal_cohesion"}
    assert set(features) - set(plain) == syntax | aspect
    assert len(features) == 209
    kept = {key: value for key, value in plain.items() if not key.startswith("cohesion_")}
    assert {key: features[key] for key in kept} == pytest.approx(kept, nan_ok=True)


def test_corpus_features():
    table = corpus_features([text, "The cat sleeps."], window=8)
    assert table.index.names == ["text", "window"]
    assert list(table.index) == [(0, 0), (0, 1), (0, 2)]
    assert "syntax_tree_depth" in table.columns
    assert table.dtypes.eq(float).all()

    def lengths(chunk):
        return {"length": len(chunk)}

    shorter = corpus_features([text, "The cat sleeps."], window=8, min_words=3, features=lengths)
    assert list(shorter.index) == [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0)]
    whole = corpus_features([text, "..."], window=None, features=lengths)
    assert whole["length"].tolist() == [len(text)]
    for texts in (["...", ""], ["The cat sleeps."]):
        with pytest.raises(SourceError):
            corpus_features(texts)
    with pytest.raises(SourceTypeError):
        corpus_features(text)
    with pytest.raises(SourceTypeError):
        corpus_features([text], features="text_features")


@pytest.mark.parametrize(
    ("found", "message"),
    [
        (None, "not NoneType"),
        ([1, 2], "not list"),
        ({"a": "1.5"}, "not 'a': '1.5'"),
        ({"a": [1]}, r"not 'a': \[1\]"),
    ],
)
def test_corpus_features_of_a_function_giving_no_numbers(found, message):
    with pytest.raises(SourceTypeError, match=f"mapping of numbers by name, {message}$"):
        corpus_features([text], window=None, features=lambda chunk: found)


def test_corpus_features_skip_the_texts_without_words():
    """A text of numbers has words for the windows, but not for the statistics"""
    table = corpus_features(["Great place!", "!!!", "10/10", "It was good."], window=None)
    assert list(table.index) == [(0, 0), (3, 0)]
    with pytest.raises(SourceError, match="no words"):
        corpus_features(["10/10", "5"], window=None)


def test_corpus_features_keep_the_errors_of_the_function():
    """A window the function refuses is not left out"""
    with pytest.raises(SourceError, match="no dependency parse"):
        corpus_features(
            [text],
            window=None,
            features=lambda chunk: {"words": len(get_tree(get_document(chunk)).words)},
        )


def test_corpus_features_with_a_missing_value():
    table = corpus_features([text], window=None, features=lambda chunk: {"a": None, "b": 1})
    assert table["a"].isna().all() and table["b"].tolist() == [1.0]


def test_windows_of_english():
    """The windows do not split a contraction, and a text of numbers alone gives none"""
    windows = []

    def features(window):
        windows.append(window)
        return {"chars": len(window)}

    texts = ["The cat doesn't sleep.", "10/10"]
    other = ["The dog can't run."]
    compare_corpora(texts, other, window=4, min_words=1, features=features, n_bootstrap=10)
    assert windows == ["The cat doesn't sleep.", "The dog can't run."]
    windows.clear()
    corpus_features(texts, window=4, min_words=1, features=features)
    assert windows == ["The cat doesn't sleep."]


def test_compare_corpora():
    result = compare_corpora(short, long, window=None, labels=("short", "long"), n_bootstrap=200)
    columns = [
        column.replace("_a", "_short").replace("_b", "_long") for column in COMPARISON_COLUMNS
    ]
    assert list(result.columns) == columns
    row = result.loc["sents_mean"]
    assert row["mean_short"] < row["mean_long"]
    assert (row["cliff_delta"], row["auc"]) == (-1.0, 0.0)
    assert row["ci_low"] <= row["median_diff"] <= row["ci_high"]
    assert row["n_short"] == row["n_texts_short"] == row["n_long"] == row["n_texts_long"] == 3
    assert result["cliff_delta"].abs().dropna().is_monotonic_decreasing
    undefined = result[result["cliff_delta"].isna()]
    assert list(undefined.index) == list(result.index[-len(undefined) :])
    # One sentence per long text: no standard deviation of the lengths
    assert result.loc["sents_std", "n_long"] == 0


def test_compare_corpora_rare_values():
    a = ["Oh! The cat sleeps at home. Oh! The cat sleeps in the bed."] * 3
    b = ["The cat sleeps at home. The cat sleeps in the bed."] * 3
    row = compare_corpora(a, b, window=None, n_bootstrap=10).loc["morph_pos_INTJ"]
    assert row["mean_A"] == pytest.approx(2 / 13)
    assert (row["mean_B"], row["cliff_delta"]) == (0.0, 1.0)
    assert (row["n_A"], row["n_B"]) == (3, 3)


def test_compare_corpora_options():
    def lengths(chunk):
        return {"length": float(len(chunk)), "constant": 1.0}

    options = {"features": lengths, "n_bootstrap": 50}
    result = compare_corpora(short, long, window=None, seed=1, **options)
    assert list(result.index) == ["length", "constant"]
    assert result.loc["length", "cliff_delta"] == -1.0
    assert result.loc["constant", "cliff_delta"] == 0.0
    assert result.equals(compare_corpora(short, long, window=None, seed=1, **options))
    generator = np.random.default_rng(1)
    assert result.equals(compare_corpora(short, long, window=None, seed=generator, **options))
    windowed = compare_corpora(short, long, window=5, **options)
    assert windowed.loc["length", "n_A"] > windowed.loc["length", "n_texts_A"] == 3
    with pytest.raises(SourceError):
        compare_corpora(["..."], long, features=lengths)


@pytest.mark.parametrize(
    "options",
    [
        {"window": 0},
        {"window": 5, "min_words": 0},
        {"window": 5, "min_words": 6},
        {"n_bootstrap": 0},
        {"labels": ("A", "A")},
        {"seed": "1"},
    ],
)
def test_the_parameters_are_checked_before_the_features(options):
    def spy(chunk):
        raise AssertionError("features computed")

    with pytest.raises(ParameterError):
        compare_corpora(short, long, features=spy, **options)
    if options.keys() <= {"window", "min_words"}:
        with pytest.raises(ParameterError):
            corpus_features(short, features=spy, **options)
