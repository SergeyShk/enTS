# Formulas of other languages

``` {.python .signature}
UnadaptedReadabilityStats(source, *, sents_extractor=None, words_extractor=None, filter_nums=None)
```

Readability formulas made for German and Italian, computed from the [basic statistics](basic_stats.md) of an English text with the coefficients they were published with, without a calibration for English. Their values compare English texts with each other and with other tools, give no English grade and do not enter the consensus grade. The data source is a text, a `Document` of [anySeg](https://github.com/SergeyShk/anySeg) or a ready `BasicStats` object, as for [`ReadabilityStats`](readability_stats.md).

Raises:

- `SourceTypeError` - a source that is neither a string, a `Document` nor a `BasicStats` object, basic statistics of another class, an extractor of another type;
- `SourceError` - a source without words or without sentences.

The class extends the `UnadaptedReadabilityStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/unadapted_readability_stats/) core, whose formulas made for English are metrics of `ReadabilityStats`; they stay properties of this class outside `get_stats`. The `print_stats` table takes the descriptions of `UNADAPTED_READABILITY_STATS_DESC` of `ents.constants`.

=== "Code"

    ``` python
    from ents import UnadaptedReadabilityStats

    text = "There are three kinds of lies: lies, damned lies, and statistics"
    urs = UnadaptedReadabilityStats(text)
    urs.print_stats()
    ```

=== "Result"

    ```
             Metric         |  Value
    -----------------------------------
    Wiener Sachtextformel 1 |   0.93
    Wiener Sachtextformel 2 |   2.14
    Wiener Sachtextformel 3 |   3.67
    Wiener Sachtextformel 4 |   3.72
    Dickes-Steiwer index    |  37.53
    Gulpease index          |  69.91
    Fucks index             |  13.00
    ```

## Parameters

--8<-- "stats/unadapted_readability_stats.md:UnadaptedReadabilityStats-parameters"

The class attribute `filter_nums` is `False`: the numbers are words, as in the tools the formulas are compared with.

## Metrics

Every metric is a property of the object, computed on each access from `bs`, and `get_stats` gives them all. A hard word has three syllables or more, a long word seven letters or more.

| Metric | Language and readers | Range | Higher means |
| :----- | :------------------- | :---- | :----------- |
| [`wiener_sachtextformel_1`](#wiener_sachtextformel) ... [`wiener_sachtextformel_4`](#wiener_sachtextformel) | German non-fiction, a grade from 4 to 15 | Any | Harder |
| [`dickes_steiwer`](#dickes_steiwer) | German, without syllables | Any | Easier |
| [`gulpease`](#gulpease) | Italian, by letters | 0-100 for most texts | Easier |
| [`fucks`](#fucks) | German, syllables per sentence | 0 and above | Harder |

<div class="metric-card" markdown>

### Wiener Sachtextformel { #wiener_sachtextformel }

`wiener_sachtextformel_1` · `wiener_sachtextformel_2` · `wiener_sachtextformel_3` · `wiener_sachtextformel_4`
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_wiener_sachtextformel"

</div>

<div class="metric-card" markdown>

### Dickes-Steiwer { #dickes_steiwer }

`dickes_steiwer`
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_dickes_steiwer"

</div>

<div class="metric-card" markdown>

### Gulpease { #gulpease }

`gulpease`
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_gulpease"

=== "Code"

    ``` python
    from ents.unadapted_readability_stats import calc_gulpease

    calc_gulpease(n_letters=51, n_words=11, n_sents=1)
    ```

=== "Result"

    ```
    69.9090909090909
    ```

</div>

<div class="metric-card" markdown>

### Fucks { #fucks }

`fucks`
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_fucks"

</div>

## Methods

The methods `get_stats`, `to_dataframe`, `print_stats`, `describe` and [`by_parts`](basic_stats.md#by_parts) are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core; the formulas have no scales, so `describe` gives `None`.
