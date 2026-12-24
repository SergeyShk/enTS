# Basic statistics

``` {.python .signature}
BasicStats(source, *, sents_extractor=None, words_extractor=None, normalize=False, complex_syl_factor=3, long_word_letter_factor=7, filter_nums=False)
```

--8<-- "stats/basic_stats.md:BasicStats"

The class extends the `BasicStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/basic_stats/) core with the hooks of English: the syllables of a word are counted by [`count_syllables`](../syllables.md#count_syllables), and a string is segmented by anySeg (`ents.utils.get_document`), as in the English [`SentsExtractor`](../extractors/sentences.md) and [`WordsExtractor`](../extractors/words.md). A contraction (`don't`) and a possessive (`Smith's`) are one word, and a hyphen between words is a mark, not a part of a word (`well-known` is two words). The statistics are computed when the object is created; the `print_stats` table has the descriptions of the core, `anyts.constants.BASIC_STATS_DESC`.

=== "Code"

    ``` python
    from ents import BasicStats

    text = "There are three kinds of lies: lies, damned lies, and statistics"
    bs = BasicStats(text, normalize=True)
    bs.print_stats()
    ```

=== "Result"

    ```
                       Statistic                    |  Value
    -----------------------------------------------------------
    Sentences                                       |    1
    Words                                           |    11
    Unique words                                    |    9
    Long words                                      |    1
    Complex words                                   |    1
    Simple words                                    |    10
    Monosyllabic words                              |    10
    Polysyllabic words                              |    1
    Characters                                      |    64
    Letters                                         |    51
    Spaces                                          |    10
    Syllables                                       |    13
    Punctuation marks                               |    3
    Entropy of the word lengths in letters (bits)   |   2.41
    Entropy of the word lengths in syllables (bits) |   0.44
    ```

## Parameters

--8<-- "stats/basic_stats.md:BasicStats-parameters"

In enTS a number is one of `NUMBER_PATTERN` of the extractors, the ordinals and the decades included (`1990`, `3rd`, `1990s`, `'90s`). The thresholds are those of the core and of the readability formulas: a complex word has three or more syllables, as in SMOG and Gunning fog, and a long word seven or more letters, as in LIX and RIX (`COMPLEX_SYL_FACTOR = 3` and `LONG_WORD_LETTER_FACTOR = 7` of `anyts.constants`).

## Statistics

--8<-- "stats/basic_stats.md:BasicStats-attributes"

## Methods

--8<-- "stats/basic_stats.md:BasicStats-count_words_by"

--8<-- "stats/basic_stats.md:BasicStats-get_stats"

--8<-- "stats/basic_stats.md:BasicStats-print_stats"

The normalized statistics `p_*` are not in the table.

--8<-- "stats/stats.md:Stats-to_dataframe"

=== "Code"

    ``` python
    bs.count_words_by_syllables(2), bs.count_words_by_letters(6)
    bs.get_stats()
    ```

=== "Result"

    ```
    (1, 2)
    {'c_letters': {2: 1, 3: 2, 4: 3, 5: 3, 6: 1, 10: 1},
     'c_syllables': {1: 10, 3: 1},
     'n_sents': 1,
     'n_words': 11,
     'n_unique_words': 9,
     'n_long_words': 1,
     'n_complex_words': 1,
     'n_simple_words': 10,
     'n_monosyllable_words': 10,
     'n_polysyllable_words': 1,
     'n_chars': 64,
     'n_letters': 51,
     'n_spaces': 10,
     'n_syllables': 13,
     'n_punctuations': 3,
     'letters_entropy': 2.413088436425758,
     'syllables_entropy': 0.4394969869215134,
     'c_punctuations': {'comma': 2,
                        'period': 0,
                        'question': 0,
                        'exclamation': 0,
                        'ellipsis': 0,
                        'colon': 1,
                        'semicolon': 0,
                        'dash': 0,
                        'hyphen': 0,
                        'angle_quotes': 0,
                        'quotes': 0,
                        'parentheses': 0,
                        'other': 0},
     'p_unique_words': 0.8181818181818182,
     'p_long_words': 0.09090909090909091,
     'p_complex_words': 0.09090909090909091,
     'p_simple_words': 0.9090909090909091,
     'p_monosyllable_words': 0.9090909090909091,
     'p_polysyllable_words': 0.09090909090909091,
     'p_letters': 0.796875,
     'p_spaces': 0.15625,
     'p_punctuations': 0.046875}
    ```

The methods [`by_parts`](#by_parts) and `describe` are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core; the basic statistics have no scales, so `describe` gives `None` for the statistics of `get_stats`.

## Parts of a text { #by_parts }

--8<-- "stats/stats.md:Stats-by_parts"

=== "Code"

    ``` python
    from ents import BasicStats

    text = "The cat sleeps on the mat. A dog barks loudly in the yard.\n\nA bird sings."
    BasicStats.by_parts(text)[["start", "end", "n_words", "n_syllables"]]
    BasicStats.by_parts(text, kind="paragraphs")[["start", "end", "n_sents", "n_words"]]
    ```

=== "Result"

    ```
              start  end  n_words  n_syllables
    sentence
    0             0   26        6            6
    1            27   58        7            8
    2            60   73        3            3
               start  end  n_sents  n_words
    paragraph
    0              0   58        2       13
    1             60   73        1        3
    ```

## Punctuation marks { #count_punctuations }

--8<-- "stats/basic_stats.md:count_punctuations"

enTS counts with the marks of the core, `PUNCTUATION_MARKS` of `anyts.basic_stats`: `—`, `–` and the horizontal bar `―` are dashes, `"“”‘’` quotation marks and a hyphen inside a word or before a digit a hyphen (`well-known`, `-5`). Its `DASH_PATTERN` keeps a hanging hyphen before `and`, `or`, `to` or a comma a hyphen (`pre- and post-war`, `two-, three- and four-year`, `5- to 10-year`), and a hyphen between spaces is a dash typed with hyphens. An apostrophe inside or at the start of a word is another mark, the curly one as the straight one (`don’t` as `don't`, `’90s` as `'90s`), not a quotation mark.

=== "Code"

    ``` python
    from ents.basic_stats import count_punctuations

    text = "“Don’t go,” she said - it was a two- or three-hour walk (or more)..."
    {kind: count for kind, count in count_punctuations(text).items() if count}
    ```

=== "Result"

    ```
    {'comma': 1,
     'ellipsis': 1,
     'dash': 1,
     'hyphen': 2,
     'quotes': 2,
     'parentheses': 2,
     'other': 1}
    ```

## Punctuation profile { #punctuation }

``` {.python .signature}
punctuation_profile(text, *, n_words=None)
```

The frequencies of the punctuation marks by type ([`count_punctuations`](#count_punctuations)) per 1000 words; without words they are `nan`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Text string |
| `n_words` | `int` | `None` | Number of words; without it the words are extracted by `WordsExtractor` |

Raises:

- `SourceTypeError` - a text that is not a string;
- `ParameterError` - a number of words that is not a non-negative integer.

=== "Code"

    ``` python
    from ents.basic_stats import punctuation_profile

    profile = punctuation_profile("Well, he said, I see. Do you?")
    round(profile["comma"], 1), round(profile["question"], 1)
    ```

=== "Result"

    ```
    (285.7, 142.9)
    ```
