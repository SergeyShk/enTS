# Corpus comparison

``` {.python .signature}
compare_corpora(a, b, *, window=1000, features=None, labels=('A', 'B'), n_bootstrap=1000, seed=0, min_words=None)
```

Compares two corpora of English texts by every feature of a text at once: which statistics tell the corpora apart, and by how much. For single words [`keyness`](keyness.md) does the same, for the distances between texts - [`delta`](stylometry.md#delta).

The texts are cut in a row into windows of exactly `window` words by [`split_windows`](#split_windows), so the windows of all texts have one length; an incomplete remainder at the end of a text and a text shorter than a window are dropped unless `min_words` allows shorter windows. With `window=None` or a small `min_words` the texts differ in length, and the features that grow or fall with it - the lexical diversity, the share of given words, the longest chains - tell the lengths apart as well as the corpora. The features of every window are computed by [`text_features`](#text_features) or a function of one's own, and the tables of the two corpora are compared by [`compare_features`](#compare_features) of the [anyTS](https://sergeyshk.github.io/anyTS/corpus/compare/) core.

The advanced and the elementary versions of the same newspaper articles, from the [texts by level](../datasets/onestopenglish.md):

=== "Code"

    ``` python
    from ents.corpus import compare_corpora
    from ents.datasets import OneStopEnglish

    ose = OneStopEnglish()
    ose.download()
    advanced = list(ose.get_texts(level="advanced"))
    elementary = list(ose.get_texts(level="elementary"))

    result = compare_corpora(advanced, elementary, window=300, labels=("adv", "elem"))
    columns = [
        "median_adv",
        "median_elem",
        "ci_low",
        "ci_high",
        "cohen_d",
        "cliff_delta",
        "auc",
        "p_holm",
    ]
    result[columns].head(5).round(3)

    features = [
        "sents_mean",
        "morph_verb_form_Part",
        "morph_p_modal",
        "syntax_p_passive",
        "syntax_phrasal_verbs_per_sent",
        "diversity_mtld",
        "cohesion_content_overlap_2_sent",
        "cohesion_connectors",
    ]
    result.loc[features, columns].round(3)

    result.loc["sents_mean", ["n_adv", "n_elem", "n_texts_adv", "n_texts_elem"]].to_dict()
    ```

=== "Result"

    ```
                                        median_adv  median_elem  ci_low  ci_high  cohen_d  cliff_delta    auc  p_holm
    cohesion_p_given                         0.229        0.333  -0.121   -0.087   -1.834       -0.802  0.099     0.0
    diversity_baayen_p                       0.463        0.383   0.067    0.093    1.699        0.774  0.887     0.0
    readability_spache                       6.358        5.148   1.050    1.379    1.557        0.757  0.879     0.0
    syntax_participle_clauses_per_sent       0.222        0.056   0.133    0.194    1.267        0.749  0.874     0.0
    diversity_ttr                            0.608        0.550   0.050    0.067    1.588        0.744  0.872     0.0
                                     median_adv  median_elem  ci_low  ci_high  cohen_d  cliff_delta    auc  p_holm
    sents_mean                           21.429       16.667   3.333    5.639    1.322        0.686  0.843   0.000
    morph_verb_form_Part                  0.250        0.138   0.092    0.123    1.396        0.691  0.846   0.000
    morph_p_modal                         0.107        0.110  -0.022    0.014   -0.048       -0.013  0.494   1.000
    syntax_p_passive                      0.075        0.032   0.027    0.051    0.679        0.410  0.705   0.000
    syntax_phrasal_verbs_per_sent         0.082        0.000   0.035    0.087    0.759        0.448  0.724   0.000
    diversity_mtld                      115.591       90.554  20.656   30.538    1.095        0.587  0.793   0.000
    cohesion_content_overlap_2_sent       0.113        0.161  -0.058   -0.035   -0.939       -0.485  0.258   0.000
    cohesion_connectors                  46.205       49.261  -5.086   -0.154   -0.218       -0.120  0.440   0.761
    {'n_adv': 428, 'n_elem': 240, 'n_texts_adv': 186, 'n_texts_elem': 184}
    ```

Of the 209 features 117 tell the levels apart after Holm's correction, 57 of them with a large effect. The advanced sentences are longer, 21 words against 17, and have more participles, a quarter of the verb forms against 14%, more passives and phrasal verbs; the vocabulary is richer. The elementary texts repeat themselves more: a third of their content words have occurred before in the text (`cohesion_p_given`), against 23%. The modal verbs and the density of the connectors do not tell the levels apart. The intermediate texts, compared in the same way, are closer to the advanced ones: 68 features differ, none with a large effect, against 90 and 32 for the elementary ones.

Some features differ by chance: of 200 random divisions of the advanced texts in two, 44 give at least one, since the windows of one text are not [independent](#statistics); with one window per text it is 4.

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `a` | `list[str]` | - | Texts of the first corpus |
| `b` | `list[str]` | - | Texts of the second corpus |
| `window` | `int` | `1000` | Size of a window in words; `None` - the whole texts |
| `features` | `Callable` | `None` | Function of the features of a text; `None` - `text_features` |
| `min_words` | `int` | `None` | Smallest number of words in a window, at most `window`; `None` - a whole window, or one word when `window` is `None` |

`labels`, `n_bootstrap` and `seed` go on to [`compare_features`](#compare_features).

Raises:

- `SourceTypeError` - texts that are not a list of strings, `features` that cannot be called or give no mapping of numbers by name;
- `SourceError` - a corpus without a window of `min_words` words or more;
- `ParameterError` - a `window` or `min_words` that is not an integer of at least one, `min_words` above `window`, labels, a number of samples or a seed that `check_comparison_params` rejects.

## Features { #text_features }

``` {.python .signature}
text_features(text, *, syntax=True)
```

Returns 209 features of a text prefixed by their source, 159 with `syntax=False`; an undefined feature is `nan`.

| Prefix | Features | Source |
| :----- | :------- | :----- |
| `basic_` | shares of long, complex, simple, mono- and polysyllabic words, of letters, spaces and punctuation marks; letters and syllables per word | [`BasicStats`](../stats/basic_stats.md) |
| `readability_` | the readability formulas, the shares of unfamiliar words and the consensus grade | [`ReadabilityStats`](../stats/readability_stats.md) |
| `diversity_` | the measures of lexical diversity | [`DiversityStats`](../stats/diversity_stats.md) |
| `morph_` | shares of the values of every morphological feature (`morph_pos_NOUN`, `morph_tense_Past`) and the markers of English (`morph_p_modal`, `morph_p_contracted`) | [`MorphStats`](../stats/morph_stats.md) |
| `sents_` | mean length of a sentence in words, standard deviation, coefficient of variation, autocorrelation of neighbouring lengths | [`sentence_rhythm`](#sentence_rhythm) |
| `punct_` | frequencies of the punctuation marks by type per 1000 words | [`punctuation_profile`](../stats/basic_stats.md#punctuation) |
| `cohesion_` | the statistics of cohesion but the overlaps between paragraphs, which the windows cut | [`CohesionStats`](../stats/cohesion_stats.md) |
| `syntax_` | the syntactic statistics, unless `syntax=False` | [`SyntaxStats`](../stats/syntax_stats.md) |

Two sets of `ents.corpus.compare` name the features left out: `REDUNDANT_FEATURES` - those that follow from others, as `morph_tense_Pres` from `morph_tense_Past`, or from the size of the window, and `WINDOW_UNSTABLE_DIVERSITY` - the measures of diversity unstable on a short text.

The parts of speech and the features of a single value - polarity, poss, reflex, voice - are shares of all the words (`morph_polarity_Neg` is the share of the negations), the other features shares of the words that carry them (`morph_tense_Past` is the past among the tenses). A value that does not occur in a window gives 0, a feature absent from the window altogether (no numerals - no type of a numeral) gives `nan`.

`functools.partial(text_features, syntax=False)` passed in `features` compares about twice as fast. Without the parse the features `cohesion_` read no tree, so their values differ from those with it, and `cohesion_aspect_repetition` and `cohesion_temporal_cohesion` are left out.

The shares of spaces, letters and punctuation marks count the characters as they are: indents and double spaces reflect the typesetting of a file and not the text. In a corpus from different sources collapse them beforehand, for instance with `re.sub(r"[^\S\n]+", " ", text)`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Text string |
| `syntax` | `bool` | `True` | Compute the syntactic features; `False` - without the parse of enSyntax, faster |

Raises:

- `SourceTypeError` - a text that is not a string;
- `ParameterError` - a `syntax` that is not a `bool`;
- `SourceError` - a text without words.

``` {.python .signature}
corpus_features(texts, *, window=1000, features=text_features, min_words=None)
```

Returns the table of the features of the windows indexed by (number of the text, number of the window), for classifiers of one's own as well. Texts without words but numbers and windows shorter than `min_words` are skipped. `compare_corpora` is `corpus_features` for each corpus followed by `compare_features`, so the features of several corpora can be computed once and compared in pairs.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `texts` | `list[str]` | - | Texts of the corpus |
| `window` | `int` | `1000` | Size of a window in words; `None` - the whole texts |
| `features` | `Callable` | `text_features` | Function of the features of a text |
| `min_words` | `int` | `None` | Smallest number of words in a window, at most `window`; `None` - a whole window, or one word when `window` is `None` |

It raises the same errors as `compare_corpora`.

=== "Code"

    ``` python
    from ents.corpus import corpus_features

    table = corpus_features(["The cat sleeps. The dog eats.", "It rains."], window=3, min_words=1)
    table[["basic_letters_per_word", "morph_pos_NOUN", "sents_mean"]].round(2)
    ```

=== "Result"

    ```
                 basic_letters_per_word  morph_pos_NOUN  sents_mean
    text window
    0    0                         4.00            0.33         3.0
         1                         3.33            0.33         3.0
    1    0                         3.50            0.00         2.0
    ```

## Comparison of feature tables { #compare_features }

--8<-- "corpus/compare.md:compare_features"

--8<-- "corpus/compare.md:compare_features-parameters"

--8<-- "corpus/compare.md:check_comparison_params"

## Statistics { #statistics }

--8<-- "corpus/compare.md:compare_features-statistics"

## Functions of the statistics

The statistics of a row are available one by one from `ents.corpus`:

--8<-- "corpus/compare.md:calc_cohen_d"

--8<-- "corpus/compare.md:calc_cliff_delta"

--8<-- "corpus/compare.md:bootstrap_median_diff"

--8<-- "corpus/compare.md:holm_correction"

=== "Code"

    ``` python
    from ents.corpus import calc_cliff_delta, calc_cohen_d, holm_correction

    round(calc_cohen_d([2, 4, 6, 8], [1, 3, 5, 7]), 3)
    calc_cliff_delta([2, 4, 6, 8], [1, 3, 5, 7])
    holm_correction([0.01, 0.04, 0.03]).round(3).tolist()
    ```

=== "Result"

    ```
    0.387
    0.25
    [0.03, 0.06, 0.06]
    ```

## Windows of a text { #split_windows }

``` {.python .signature}
split_windows(text, *, window=1000, min_words=None)
```

Cuts a text into consecutive windows of exactly `window` words of [`WordsExtractor`](../extractors/words.md), so the features that depend on length are comparable between texts. The rest is a window only with at least `min_words` words (by default a whole window, so it is dropped). The windows are stripped of whitespace and keep their punctuation: the opening marks go with the first word of a window, the closing ones with the last word. `window=None` gives the whole text.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Text string |
| `window` | `int` | `1000` | Size of a window in words; `None` - the whole text |
| `min_words` | `int` | `None` | Smallest number of words in a window; `None` - a whole window, or one word when `window` is `None` |

A text without words or shorter than `min_words` gives an empty list.

Raises:

- `SourceTypeError` - a text that is not a string;
- `ParameterError` - a `window` or `min_words` that is not an integer of at least one, `min_words` above the window.

=== "Code"

    ``` python
    from ents.corpus import split_windows

    split_windows("One two three four five", window=2, min_words=1)
    split_windows("The cat sleeps well. “Where is the dog?”", window=4)
    ```

=== "Result"

    ```
    ['One two', 'three four', 'five']
    ['The cat sleeps well.', '“Where is the dog?”']
    ```

## Rhythm of the sentences { #sentence_rhythm }

``` {.python .signature}
sentence_rhythm(lengths, *, messages=None)
```

--8<-- "corpus/compare.md:sentence_rhythm"

=== "Code"

    ``` python
    from ents.corpus import sentence_rhythm

    {key: round(value, 3) for key, value in sentence_rhythm([4, 8, 2, 7]).items()}
    ```

=== "Result"

    ```
    {'sents_mean': 5.25, 'sents_std': 2.754, 'sents_cv': 0.525, 'sents_autocorr': -0.794}
    ```
