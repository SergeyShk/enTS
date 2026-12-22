# Readability by familiar words

``` {.python .signature}
FamiliarWordsStats(source)
```

The formulas of Dale and Chall and of Spache, which count the words outside a list of familiar ones instead of the syllables. The lists are those of Edgar Dale: 3000 words known in reading to at least 80% of the pupils of the fourth grade (1948) and 769 easy words (1931). A word is looked up by [the rules of Dale and Chall](#find_unfamiliar_words), so the class reads the lemmas and the parts of speech: a string is analyzed by [enMorph](https://github.com/SergeyShk/enMorph), and a `Document` of [anySeg](https://github.com/SergeyShk/anySeg) is read as it is and must carry them.

The words are the tokens of the text, a contraction one word (`isn't`), with the numbers among them, unlike the words of [`ReadabilityStats`](readability_stats.md).

Raises:

- `SourceTypeError` - a source that is neither a string nor a `Document`;
- `SourceError` - a source without words, a `Document` without the parts of speech or the lemmas.

=== "Code"

    ``` python
    from ents import FamiliarWordsStats

    text = (
        "The way to protect your baby is simple. Physicians usually give injections of three "
        "doses of toxoid, three to four weeks apart, generally beginning when a baby is about "
        "six months old."
    )
    fw = FamiliarWordsStats(text)
    fw.print_stats()
    fw.c_unfamiliar_words
    ```

=== "Result"

    ```
                         Statistic                     |  Value
    --------------------------------------------------------------
    Share of words outside the Dale list of 3000 words |   0.16
    Dale-Chall score                                   |   6.90
    Share of words outside the Dale list of 769 words  |   0.28
    Spache grade                                       |   5.51
    {'doses': 1, 'injections': 1, 'physicians': 1, 'toxoid': 1, 'usually': 1}
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` or `Document` | - | Data source |

## Attributes

| Attribute | Type | Description |
| :-------- | :--- | :---------- |
| `n_words` | `int` | Number of words |
| `n_sents` | `int` | Number of sentences containing words |
| `c_unfamiliar_words` | `dict[str, int]` | Occurrences of the words outside the list of 3000 words in lower case, the most frequent first |

The statistics of `get_stats` are attributes too.

## Metrics

The medians by genre in the treebank [UD English GUM](https://github.com/UniversalDependencies/UD_English-GUM), by its own annotation:

| Genre | `p_unfamiliar_3000` | `dale_chall` | `p_unfamiliar_769` | `spache` |
| :---- | -----: | -----: | -----: | -----: |
| Conversation | 0.11 | 5.74 | 0.19 | 3.31 |
| Fiction | 0.12 | 6.20 | 0.23 | 5.06 |
| How-to guides | 0.17 | 7.06 | 0.28 | 5.19 |
| Interviews | 0.20 | 7.61 | 0.26 | 5.37 |
| News | 0.24 | 8.30 | 0.33 | 6.52 |
| Academic | 0.35 | 10.21 | 0.42 | 7.86 |

<div class="metric-card" markdown>

### Dale-Chall score { #dale_chall }

`dale_chall` · `p_unfamiliar_3000` · Dale and Chall, 1948
{ .metric-meta }

``` {.python .signature}
calc_dale_chall(n_unfamiliar_words, n_words, n_sents, *, a=0.1579, b=0.0496, c=3.6365)
```

$$DC = 0.1579 \cdot PDW + 0.0496 \cdot ASL + 3.6365$$

$PDW$ is the percentage of the words outside the list of 3000 words, `p_unfamiliar_3000` times 100, and $ASL$ the mean sentence length in words. The constant is always added, as in the article; some tools add it only above 5% of unfamiliar words. The correction table of the article turns the score into the grades of the school whose pupils can read the text with understanding, and `describe` gives them (`ents.constants.DALE_CHALL_LEVELS`):

| Score | Grades |
| :---- | :----- |
| below 5 | 4 and below |
| 5-6 | 5-6 |
| 6-7 | 7-8 |
| 7-8 | 9-10 |
| 8-9 | 11-12 |
| 9-10 | 13-15, college |
| 10 and above | 16 and above, college graduate |

The formula is made for the texts of the fourth grade and above. The New Dale-Chall formula (1995) has its own list and coefficients, which are not free; with a list of your own, [`find_unfamiliar_words`](#find_unfamiliar_words) counts the words outside it.

The article counts three samples of a pamphlet by hand; the class finds the same 6 and 20 unfamiliar words in the first two, and 16 of 17 in the third.

=== "Code"

    ``` python
    from ents.familiar_words_stats import calc_dale_chall

    fw.describe("dale_chall")
    calc_dale_chall(6, 132, 7)
    ```

=== "Result"

    ```
    'grades 7-8'
    5.289541558441559
    ```

</div>

<div class="metric-card" markdown>

### Spache grade { #spache }

`spache` · `p_unfamiliar_769` · Spache, 1953
{ .metric-meta }

``` {.python .signature}
calc_spache(n_unfamiliar_words, n_words, n_sents, *, a=0.086, b=0.141, c=0.839)
```

$$S = 0.141 \cdot ASL + 0.086 \cdot PDW + 0.839$$

$PDW$ is the percentage of the words outside the list of 769 words, `p_unfamiliar_769` times 100. The value is the grade of a text for the primary school; the formula is made for grades 1 to 3, and above the fourth Dale-Chall serves better. The revised formula (1974) has another list, which is not free.

=== "Code"

    ``` python
    from ents.familiar_words_stats import calc_spache

    calc_spache(12, 100, 10)
    ```

=== "Result"

    ```
    3.2809999999999993
    ```

</div>

## Methods

`get_stats`, `to_dataframe`, [`by_parts`](basic_stats.md#by_parts) by sentences, lines and paragraphs, `print_stats` and `describe` are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core.

## Unfamiliar words { #find_unfamiliar_words }

``` {.python .signature}
find_unfamiliar_words(source, *, words=None)
```

Finds the words outside a list of familiar words by the rules of Dale and Chall, with their positions in the text. Every occurrence counts.

| Word | Familiar | Unfamiliar |
| :--- | :------- | :--------- |
| a form of a word of the list | `armies`, `boy's`, `dropped`, `shown`, `spoken`, `bravest` | an irregular plural: `oxen` |
| a derived word | an adverb with `-ly`: `soundly` | any other suffix: `burner`, `woolly`, `treatment`; two endings: `clippings`, `easily` |
| a name | persons, places and the adjectives of them: `Smith`, `Japan`, `Austrian` | a common word in the name of an organization or in a title: `Association`, `Council`, `National`, `President` |
| an abbreviation | of a familiar word: `Nov.`, `Dr.`, `U.S.`, `p.m.` | `Y.M.C.A.`, `TV` |
| a number | `1947`, `3rd` | |
| a word with a hyphen | both parts are in the list | |

The words the list has itself are familiar whatever the rules say (`geese`, `owner`, `golden`). The article counts a word with a hyphen as one; here its parts are words of their own when anySeg splits it (`bottle-fed`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` or `Document` | - | Data source |
| `words` | `set[str]` | `None` | Familiar words in lower case; the list of 3000 words by default |

Returns a list of the start, the end and the text of each word.

Raises:

- `SourceTypeError` - a source that is neither a string nor a `Document`, words that are not a collection of strings;
- `SourceError` - a `Document` without the parts of speech or the lemmas.

=== "Code"

    ``` python
    from ents.familiar_words_stats import find_unfamiliar_words

    find_unfamiliar_words("The Austrian doctor treats three diseases.")
    find_unfamiliar_words("The doctor sleeps.", words={"the", "sleep"})
    ```

=== "Result"

    ```
    [(33, 41, 'diseases')]
    [(4, 10, 'doctor')]
    ```

## Lists { #load_dale_list }

``` {.python .signature}
load_dale_list(size=3000)
```

Loads the list of 3000 words (1948) or of 769 words (1931) in lower case. The words are those of the articles, which are in the public domain in the United States.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `size` | `int` | `3000` | List, 3000 or 769 |

Raises:

- `ParameterError` - a size without a list.

=== "Code"

    ``` python
    from ents.familiar_words_stats import load_dale_list

    len(load_dale_list()), len(load_dale_list(769)), "owner" in load_dale_list()
    ```

=== "Result"

    ```
    (2943, 769, True)
    ```

## References

- Dale, E., Chall, J. S. A formula for predicting readability. *Educational Research Bulletin* 27(1), 1948; Instructions, 27(2), 1948
- Dale, E. A comparison of two word lists. *Educational Research Bulletin* 10(18), 1931
- Spache, G. A new readability formula for primary-grade reading materials. *The Elementary School Journal* 53(7), 1953
