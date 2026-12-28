# Lexical sophistication statistics

``` {.python .signature}
LexicalStats(source, *, freq_dict=None)
```

--8<-- "stats/lexical_stats.md:LexicalStats"

In enTS a source without the parts of speech is annotated and raises no error, and the metrics by the dictionary without the dictionary downloaded raise `DatasetNotFoundError`.

Unlike the [lexical diversity metrics](diversity_stats.md), which compare the words of a text with each other, here the words are compared with the frequencies of the language ([TAALES](https://doi.org/10.3758/s13428-017-0924-4)).

The class extends the `LexicalStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/lexical_stats/) core with the English layer: the dictionary is the Google Books Ngram [`FreqDict`](../datasets/freqdict.md) (`freq_dict_class`), and the ranks of the lemmas and the size of the list (`rank`, `top_size`) come from the embedded list of its 10,000 most frequent lemmas ([`get_rank`](#bands)). Whether a word is a proper noun, and whether it is a content word, comes from the annotation: a source without the parts of speech gets the analyses of [enMorph](https://github.com/SergeyShk/enMorph) in the context of its sentences. A contraction is two words (`did` and `n't`), as in the dictionary, so there may be more words than in [`BasicStats`](basic_stats.md). Numbers in figures (`2020`, `5.5`, `3rd`) are not words. The lemmas come from [`lemma_key`](../datasets/freqdict.md#lemma_key) with the part of speech of the word, not from the annotation; a proper noun keeps its lower-case form, and a participle tagged as an adjective takes the lemma of the verb when its form is not among the 10,000 most frequent lemmas (`gone` - `go`). The `print_stats` table has the descriptions of `LEXICAL_STATS_DESC` of `ents.constants`, with the range in years out of 40.

=== "Code"

    ``` python
    from ents import LexicalStats
    from ents.datasets import FreqDict

    FreqDict().download()
    ls = LexicalStats("The cat was sitting at the window and watching the birds")
    ls.print_stats()
    ```

=== "Result"

    ```
                        Statistic                    |  Value
    ------------------------------------------------------------
    Share of words found in the frequency dictionary |   1.00
    Mean frequency (ipm)                             | 22720.93
    Mean frequency of content words (ipm)            |  117.43
    Mean log frequency (lg ipm)                      |   3.37
    Mean log frequency of content words              |   2.02
    Mean range (years out of 40)                     |  40.00
    Mean dispersion (D)                              |  98.36
    Mean surprisal (bits)                            |   8.75
    Unigram perplexity                               |  429.24
    Share of words in the top 1000                   |   0.82
    Share of words in the top 2000                   |   0.91
    Share of words in the top 5000                   |   1.00
    Share of words in the top 10000                  |   1.00
    Share of words beyond the top 10000              |   0.00
    Lexical density                                  |   0.45
    Share of proper nouns                            |   0.00
    Share of abbreviations                           |   0.00
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` | - | Data source |
| `freq_dict` | `FreqDict` | `None` | Frequency dictionary; `FreqDict()` from the default directory by default |

## Attributes

--8<-- "stats/lexical_stats.md:LexicalStats-attributes"

In enTS the dictionary is a `FreqDict`, and its entries are the named tuples [`Entry`](../datasets/freqdict.md). The keys of the words in the dictionary (`keys`, `dictionary_keys`) are their lemmas, and a proper noun is looked up by its form when the dictionary has it (`Angeles` as `angeles`) and by its lemma otherwise (`States` of *United States* as `state`). A word is looked up without the last period of an abbreviation (`Mr.` as `mr`, `U.S.` as `u.s`); an initial (`J.`) keeps it and is out of the dictionary.

=== "Code"

    ``` python
    ls = LexicalStats("They didn't leave the United States for Los Angeles")
    ls.lemmas
    ls.keys
    ```

=== "Result"

    ```
    ('they', 'do', 'not', 'leave', 'the', 'united', 'states', 'for', 'los', 'angeles')
    ('they', 'do', 'not', 'leave', 'the', 'united', 'state', 'for', 'los', 'angeles')
    ```

## Metrics

--8<-- "stats/lexical_stats.md:LexicalStats-metrics"

The metrics rely on two resources; always read the means by the dictionary next to `coverage`.

| Resource | Metrics | Availability |
| :------- | :------ | :----------- |
| [`FreqDict`](../datasets/freqdict.md) - 90,359 lemmas of Google Books Ngram (1980-2019) with ipm, range and dispersion | `coverage`, `mean_ipm*`, `mean_log_ipm*`, `mean_range`, `mean_dispersion`, `surprisal`, `perplexity` | downloaded once with `FreqDict().download()` or `ents download` |
| The embedded list of the 10,000 most frequent lemmas of the same dictionary (`ents/resources/google_books_top10000.txt`, CC BY 3.0) | `p_top1000`, `p_top2000`, `p_top5000`, `p_top10000`, `p_beyond_top10000`, `band_coverage` | always |

<div class="metric-card" markdown>

### Dictionary frequency { #frequency }

`coverage` · `mean_ipm` · `mean_ipm_content` · `mean_log_ipm` · `mean_log_ipm_content` · `mean_range` · `mean_dispersion` · [Google Books Ngram](https://storage.googleapis.com/books/ngrams/books/datasetsv3.html)
{ .metric-meta }

The metrics are computed from the `FreqDict` entries for the keys of the words (`keys`, `entries`): the means are taken over the words found in the dictionary, over all of them or only over the content words. The range is the number of years out of 40 (1980-2019) in which the lemma occurs in the books, and the dispersion is Juilland's D over the years, from 0 to 100. The mean frequency in ipm is sensitive to function words (`the` - 61,000 ipm, `of` - 36,000), so for comparing texts the log frequency or the mean over the content words is more convenient.

Rare words lower the coverage and the log frequency and raise the surprisal and the share beyond the top 10000:

=== "Code"

    ``` python
    from ents import LexicalStats

    ls = LexicalStats("The felinologist examined the tabby with equanimity")
    ls.coverage, ls.mean_log_ipm, ls.surprisal, ls.p_beyond_top10000
    ```

=== "Result"

    ```
    (0.8571428571428571, 2.5024684014510195, 13.280683934866932, 0.4285714285714286)
    ```

</div>

<div class="metric-card" markdown>

### Surprisal and perplexity { #surprisal }

`surprisal` · `perplexity`
{ .metric-meta }

--8<-- "stats/lexical_stats.md:calc_surprisal"

In enTS the dictionary is a `FreqDict` with the lowest frequency of 0.1 ipm: a dictionary of another class raises `SourceTypeError`.

=== "Code"

    ``` python
    from ents.datasets import FreqDict
    from ents.lexical_stats import calc_surprisal

    calc_surprisal(["cat", "sit", "felinologist"], FreqDict())
    ```

=== "Result"

    ```
    16.675133754776713
    ```

</div>

<div class="metric-card" markdown>

### Frequency bands { #bands }

`p_top1000` · `p_top2000` · `p_top5000` · `p_top10000` · `p_beyond_top10000` · `band_coverage(bands, unique)`
{ .metric-meta }

--8<-- "stats/lexical_stats.md:LexicalStats-bands"

This builds a frequency band profile in the manner of the Lexical Frequency Profile. The bands take the lower-case form of a proper noun: a proper noun whose form is a common lemma gets its rank (`University`, `Brown`), while the names and their inflected parts (`London`, `States`) fall beyond the top 10000, so a text full of names has a greater share there. The abbreviations with periods and the words of one or two letters outside the list (`Mr.`, `U.S.`, `x`, `km`) are in no band and out of the whole.

``` {.python .signature}
get_rank(lemma)
```

The rank of a lemma by the embedded list, `None` for a lemma outside the list; the lemma may be in any case. A lemma that is not a string, such as a word of a `Document` in place of its `lemma`, raises `SourceTypeError`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `lemma` | `str` | - | Lemma - the key of `lemma_key` |

``` {.python .signature}
load_top_lemmas()
```

The whole list from the file `ents/resources/google_books_top10000.txt`, derived from Google Books Ngram under CC BY 3.0: the rank of every lemma, starting from 1. The list holds the 10,000 most frequent lemmas of the [frequency dictionary](../datasets/freqdict.md) by decreasing frequency, the parts of speech of a lemma summed; it leaves out the proper nouns, the lemmas of one and two letters that are not words (`km`), the Roman numerals and the lemmas enMorph does not know, while the abbreviations of the references (`vol`) stay. The dictionary is read-only.

=== "Code"

    ``` python
    from ents.lexical_stats import get_rank, load_top_lemmas

    get_rank("the"), get_rank("cat"), get_rank("felinologist")
    len(load_top_lemmas())
    ```

=== "Result"

    ```
    (1, 2223, None)
    10000
    ```

</div>

<div class="metric-card" markdown>

### Lexical density { #lexical_density }

`lexical_density`
{ .metric-meta }

The share of the content words among all the words; a content word is one of `CONTENT_UD_POS` (nouns, proper nouns, adjectives, verbs, adverbs) and no demonstrative, as in [`CohesionStats`](cohesion_stats.md), so the auxiliaries (`is`, `has`) are not content words.

$$
\frac{\textrm{Number of content words}}{\textrm{Number of words}}
$$

</div>

<div class="metric-card" markdown>

### Proper nouns and abbreviations { #proper_abbreviations }

`p_proper_nouns` · `p_abbreviations`
{ .metric-meta }

The shares of the proper nouns and of the abbreviations among the words. A proper noun is a word that enMorph or the annotation of a `Document` tags `PROPN`; the titles before a name are proper nouns too (`Mr.`, `Dr.`). An abbreviation is a word that ends with a period (`Mr.`, `vol.`, the initial `J.`) or letters with periods between them (`U.S.`, `p.m.`). At the end of a sentence the period of an abbreviation is also the final one, and the segmenter splits it off the word (`maps, etc.`), so a word that enMorph marks as an abbreviation (`Abbr=Yes`) right before that period counts too (`ents.lexical_stats.is_abbreviation`). Acronyms (`NASA`, `TV`) are not counted.

=== "Code"

    ``` python
    from ents import LexicalStats

    ls = LexicalStats("Mr. García and Dr. Lee flew to the U.S. with NASA")
    ls.p_proper_nouns, ls.p_abbreviations
    ```

=== "Result"

    ```
    (0.5454545454545454, 0.2727272727272727)
    ```

</div>

## Methods

--8<-- "stats/lexical_stats.md:LexicalStats-band_coverage"

=== "Code"

    ``` python
    from ents import LexicalStats

    ls = LexicalStats("The cat was sitting at the window and watching the birds")
    ls.band_coverage(unique=True)
    ls.band_coverage(bands=(100, 500))
    ```

=== "Result"

    ```
    {1000: 0.7777777777777778, 2000: 0.8888888888888888, 5000: 1.0, 10000: 1.0}
    {100: 0.5454545454545454, 500: 0.5454545454545454}
    ```

The other methods - `get_stats`, `to_dataframe`, [`by_parts`](basic_stats.md#by_parts), `print_stats` and `describe` - are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core; the lexical sophistication statistics have no scales, so `describe` gives `None` for the statistics of `get_stats`.

=== "Code"

    ``` python
    ls.get_stats()
    ```

=== "Result"

    ```
    {'coverage': 1.0,
     'mean_ipm': 22720.934545454544,
     'mean_ipm_content': 117.428,
     'mean_log_ipm': 3.3673019701215505,
     'mean_log_ipm_content': 2.0177439655308085,
     'mean_range': 40.0,
     'mean_dispersion': 98.36363636363636,
     'surprisal': 8.74563355080783,
     'perplexity': 429.2378687831843,
     'p_top1000': 0.8181818181818182,
     'p_top2000': 0.9090909090909091,
     'p_top5000': 1.0,
     'p_top10000': 1.0,
     'p_beyond_top10000': 0.0,
     'lexical_density': 0.45454545454545453,
     'p_proper_nouns': 0.0,
     'p_abbreviations': 0.0}
    ```
