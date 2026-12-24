from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from math import nan

import anyts.corpus.compare
import numpy as np
import pandas as pd
from anyts.corpus.compare import (
    COMPARISON_COLUMNS as COMPARISON_COLUMNS,
    WINDOW_UNSTABLE_DIVERSITY as WINDOW_UNSTABLE_DIVERSITY,
    bootstrap_median_diff as bootstrap_median_diff,
    calc_cliff_delta as calc_cliff_delta,
    calc_cohen_d as calc_cohen_d,
    check_comparison_params as check_comparison_params,
    compare_features as compare_features,
    holm_correction as holm_correction,
    sentence_rhythm as sentence_rhythm,
)
from anyts.utils import check_bool, check_words, is_number, safe_divide

from ..basic_stats import BasicStats, punctuation_profile
from ..cohesion_stats import CohesionStats
from ..constants import MORPHOLOGY_VALUES
from ..diversity_stats import DiversityStats
from ..exceptions import SourceError, SourceTypeError
from ..extractors import NUMBER_PATTERN
from ..morph_stats import MorphStats
from ..readability_stats import ReadabilityStats
from ..syntax_stats import SyntaxStats
from ..utils import _annotated, iter_text_words, parse_document
from ..visualizers.sentences import sentence_lengths

Features = Callable[[str], Mapping[str, float]]
# Complements of other values, markers that follow from the shares, and FORCAST (monosyllables)
REDUNDANT_FEATURES = anyts.corpus.compare.REDUNDANT_FEATURES | frozenset(
    {
        "morph_definite_Def",
        "morph_number_Sing",
        "morph_tense_Pres",
        "morph_p_indicative",
        "morph_p_imperative",
        "morph_p_infinitive",
        "morph_p_gerund",
        "morph_p_participle",
        "readability_forcast",
    }
)
# The aspect of a predicate is read from its auxiliaries in the tree
_ASPECT_FEATURES = frozenset({"cohesion_aspect_repetition", "cohesion_temporal_cohesion"})


def split_windows(
    text: str, *, window: int | None = 1000, min_words: int | None = None
) -> list[str]:
    """
    Splitting a text into windows of words

    Description:
        Consecutive windows of exactly window words, so the features that
        depend on length are comparable between texts; the rest at the end is a
        window only with at least min_words words. The windows are stripped of
        whitespace and keep their punctuation. The split_windows of the core with
        the words of iter_text_words

    Arguments:
        text (str): Text string
        window (int): Size of a window in words; None - the whole text
        min_words (int): Smallest number of words in a window; None - a whole
            window, or one word when window is None

    Returns:
        list[str]: Windows of the text; an empty list for a text without words
            or shorter than min_words

    Raises:
        SourceTypeError: If the text is not a string
        ParameterError: If the size of a window or min_words is not an integer or is
            below one, or min_words is greater than the window

    Example:
        >>> from ents.corpus import split_windows
        >>> split_windows("The cat doesn't sleep. “Where is the dog?”", window=4)
        ["The cat doesn't sleep.", '“Where is the dog?”']
    """
    return anyts.corpus.compare.split_windows(
        text, window=window, min_words=min_words, tokenize=iter_text_words
    )


def _check_windows(window: int | None, min_words: int | None) -> None:
    """Checking the size of a window and the smallest number of words in it before the texts"""
    split_windows("", window=window, min_words=min_words)


def text_features(text: str, *, syntax: bool = True) -> dict[str, float]:
    """
    Computing the features of a text for the comparison of corpora

    Description:
        Features prefixed by their source: basic_ - the shares of the words by
        length and syllables, of letters, spaces and punctuation marks, the
        letters and syllables per word (BasicStats); readability_ - the formulas
        (ReadabilityStats); diversity_ - the measures but those unstable on a
        window (WINDOW_UNSTABLE_DIVERSITY; DiversityStats); morph_ - the shares of
        MORPHOLOGY_VALUES and the markers (MorphStats); sents_ - the rhythm of the
        sentences (sentence_rhythm); punct_ - punctuation_profile; cohesion_ -
        CohesionStats but the overlaps between paragraphs, which the windows cut;
        syntax_ - SyntaxStats. The parts of speech and the features of one value
        are shares of all the words, the other features shares of the words that
        carry them. The features that follow from others are left out
        (REDUNDANT_FEATURES). Without the syntax the cohesion reads no tree: its
        values differ, and those of the aspect are left out

    Arguments:
        text (str): Text string
        syntax (bool): Compute the syntactic features; False - without the parse of
            enSyntax, faster

    Returns:
        dict[str, float]: Features; the undefined values are nan

    Raises:
        SourceTypeError: If the text is not a string
        ParameterError: If syntax is not a bool
        SourceError: If the text has no words

    Example:
        >>> from ents.corpus import text_features
        >>> features = text_features("The cat sleeps. The dog eats and plays in the garden.")
        >>> features["sents_mean"], round(features["morph_pos_DET"], 3)
        (5.5, 0.273)
    """
    if not isinstance(text, str):
        raise SourceTypeError(f"A text string is expected, not {type(text).__name__}")
    check_bool(syntax, "syntax")
    document = parse_document(text) if syntax else _annotated(text)
    basic = BasicStats(document, normalize=True)
    shares = {
        key: getattr(basic, key)
        for key in (
            "p_long_words",
            "p_complex_words",
            "p_simple_words",
            "p_monosyllable_words",
            "p_polysyllable_words",
            "p_letters",
            "p_spaces",
            "p_punctuations",
        )
    }
    per_word = {
        "letters_per_word": basic.n_letters / basic.n_words,
        "syllables_per_word": basic.n_syllables / basic.n_words,
    }
    morph = MorphStats(document)
    groups: dict[str, Mapping[str, float]] = {
        "basic": shares | per_word,
        "readability": ReadabilityStats(document).get_stats(),
        "diversity": DiversityStats(document).get_stats(),
        "morph": _morph_shares(morph) | morph.get_markers(),
        "punct": punctuation_profile(text, n_words=basic.n_words),
        "cohesion": {
            key: value
            for key, value in CohesionStats(document).get_stats().items()
            if not key.endswith("_para")
        },
    }
    if syntax:
        groups["syntax"] = SyntaxStats(document).get_stats()
    features = {
        f"{prefix}_{key}": float(value)
        for prefix, stats in groups.items()
        for key, value in stats.items()
    } | sentence_rhythm(sentence_lengths(document))
    left_out = REDUNDANT_FEATURES | WINDOW_UNSTABLE_DIVERSITY
    if not syntax:
        left_out |= _ASPECT_FEATURES
    return {key: value for key, value in features.items() if key not in left_out}


def _morph_shares(morph: MorphStats) -> dict[str, float]:
    """The shares of the values of every morphological feature"""
    shares = {}
    for category, values in MORPHOLOGY_VALUES.items():
        counts = morph.get_stats(category, filter_none=True)[category]
        of_words = category == "pos" or len(values) == 1
        n_words = len(morph.words) if of_words else sum(counts.values())
        for value in values:
            shares[f"{category}_{value}"] = safe_divide(counts.get(value, 0), n_words, default=nan)
    return shares


def corpus_features(
    texts: Sequence[str],
    *,
    window: int | None = 1000,
    features: Features = text_features,
    min_words: int | None = None,
) -> pd.DataFrame:
    """
    Computing the features of the windows of a corpus

    Description:
        Every text is split into windows (split_windows), and the features are
        computed for every window; rows are the windows indexed by (number of
        the text, number of the window), columns the features. Texts without
        words but numbers or shorter than min_words are skipped

    Arguments:
        texts (list[str]): Texts of the corpus
        window (int): Size of a window in words; None - the whole texts
        features (callable): Function of the features of a text; text_features by default
        min_words (int): Smallest number of words in a window; None - a whole
            window, or one word when window is None

    Returns:
        DataFrame: Features of the windows

    Raises:
        SourceTypeError: If the texts are not a list of strings, or the features are not a
            function or give no mapping of numbers by name
        SourceError: If the corpus has no window of enough words
        ParameterError: If the size of a window or min_words is not an integer or is
            below one, or min_words is greater than the window

    Example:
        >>> from ents.corpus import corpus_features
        >>> texts = ["The cat sleeps. The dog eats.", "It rains."]
        >>> corpus_features(texts, window=3, features=lambda text: {"chars": len(text)}, min_words=1)
                     chars
        text window
        0    0        15.0
             1        13.0
        1    0         9.0
    """
    check_words(texts, "texts")
    if not callable(features):
        raise SourceTypeError(f"The features must be a function, not {type(features).__name__}")
    _check_windows(window, min_words)
    rows = {}
    for text_index, text in enumerate(texts):
        for window_index, chunk in enumerate(
            split_windows(text, window=window, min_words=min_words)
        ):
            # Numbers are words for the windows, but not for the readability
            if all(is_number(word, pattern=NUMBER_PATTERN) for *_, word in iter_text_words(chunk)):
                continue
            rows[text_index, window_index] = _feature_row(features(chunk))
    if not rows:
        raise SourceError("The data source has no window of enough words")
    table = pd.DataFrame.from_dict(rows, orient="index").astype(float)
    table.index = pd.MultiIndex.from_tuples(table.index, names=["text", "window"])
    return table


def _feature_row(found: object) -> dict[str, float]:
    """The features of a window as numbers by name"""
    message = "The features must give a mapping of numbers by name, not {}"
    if not isinstance(found, Mapping):
        raise SourceTypeError(message.format(type(found).__name__))
    row = {}
    for name, value in found.items():
        if value is None:
            row[name] = nan
            continue
        try:
            if isinstance(value, str):
                raise TypeError
            row[name] = float(value)
        except (TypeError, ValueError):
            raise SourceTypeError(message.format(f"{name!r}: {value!r}")) from None
    return row


def compare_corpora(
    a: Sequence[str],
    b: Sequence[str],
    *,
    window: int | None = 1000,
    features: Features | None = None,
    labels: tuple[str, str] = ("A", "B"),
    n_bootstrap: int = 1000,
    seed: int | np.random.Generator | None = 0,
    min_words: int | None = None,
) -> pd.DataFrame:
    """
    Comparing two corpora by every feature of a text

    Description:
        The texts are split into windows (split_windows), the features are
        computed for every window, and for every feature the two sets of
        values are compared: the means and the medians, the difference of the
        medians with its 95% bootstrap interval, Cohen's d, Cliff's delta,
        the AUC (the share of the pairs of windows where the value in A is
        greater than in B, ties counted as half; Cliff's delta = 2·AUC − 1),
        the two-sided Mann-Whitney U test and Holm's correction for the number
        of features. Undefined and infinite values are dropped; with fewer
        than two values on a side the statistics are nan. The rows are sorted
        by descending absolute Cliff's delta, the features with p_holm below
        0.05 first and those without statistics last
        The test and the effect sizes take the windows as independent, while
        the windows of one text are not: with few texts the p-values are too
        small. The bootstrap resamples whole texts, so its interval accounts
        for the spread between texts; n_texts_<name> gives the number of texts

    References:
        https://doi.org/10.1037/0033-2909.114.3.494
        https://en.wikipedia.org/wiki/Mann–Whitney_U_test

    Arguments:
        a (list[str]): Texts of the first corpus
        b (list[str]): Texts of the second corpus
        window (int): Size of a window in words; None - the whole texts
        features (callable): Function of the features of a text; None - text_features
        labels (tuple[str, str]): Names of the corpora for the columns (mean_<a>, ...)
        n_bootstrap (int): Number of bootstrap samples
        seed (int|Generator): Seed of the random number generator or the generator
            itself; None - a random one
        min_words (int): Smallest number of words in a window; None - a whole
            window, or one word when window is None

    Returns:
        DataFrame: Features × statistics of the comparison (COMPARISON_COLUMNS
            with the names of the corpora in the columns)

    Raises:
        SourceTypeError: If the texts are not a list of strings, or the features are not a
            function or give no mapping of numbers by name
        SourceError: If one of the corpora has no window of enough words
        ParameterError: If the names of the corpora are not two strings that give
            distinct columns, the number of samples, the size of a window or min_words
            is not an integer or is below one, min_words is greater than the window, or
            the seed is set incorrectly

    Example:
        >>> from ents.corpus import compare_corpora
        >>> short = ["The cat sleeps.", "It rains a lot.", "The dog eats."]
        >>> long = ["The cat sleeps on the big bed.", "The dog eats meat in the kitchen."]
        >>> result = compare_corpora(short, long, window=None, features=lambda text: {"chars": len(text)})
        >>> result.loc["chars", ["mean_A", "mean_B", "cliff_delta"]].tolist()
        [14.333333333333334, 31.5, -1.0]
    """
    check_comparison_params(labels=labels, n_bootstrap=n_bootstrap, seed=seed)
    check_words(a, "texts")
    check_words(b, "texts")
    _check_windows(window, min_words)
    feature_function = text_features if features is None else features
    table_a = corpus_features(a, window=window, features=feature_function, min_words=min_words)
    table_b = corpus_features(b, window=window, features=feature_function, min_words=min_words)
    return compare_features(table_a, table_b, labels=labels, n_bootstrap=n_bootstrap, seed=seed)
