# Style metrics

``` {.python .signature}
StyleStats(source, *, words_extractor=None, stopwords=None, top_n=10, cliches=None, nausea_stopwords=None)
```

--8<-- "stats/style_stats.md:StyleStats"

The class extends the `StyleStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/style_stats/) core with the hooks of English, given in the cards of the metrics: the stopwords, the compound prepositions and clichés that the guides to plain English warn about, found with the forms of their verbs, the parenthetical expressions, the nouns derived from a verb among the nouns, and the mean length of a sentence with its [norm](#norms). The words are not lemmatized, so the forms of one word count as different words, as in Advego; to compute by lemmas, pass a [`WordsExtractor`](../extractors/words.md) with `use_lexemes=True` and `lowercase=True`.

The verbal nouns need the parts of speech and the lemmas: a `Document` gives its own annotation, also when an extractor takes its text, and a string gets those of [enMorph](https://github.com/SergeyShk/enMorph) in the context of its sentences the first time `verbal_nouns` or [`markers()`](#methods) is read - the other metrics of a string need no analysis of its sentences. Besides the errors above, reading `verbal_nouns` or `markers()` raises `SourceError` for a `Document` without the parts of speech or the lemmas.

The examples of this page take a notice written in the administrative style:

=== "Code"

    ``` python
    from ents import StyleStats

    official = (
        "Pursuant to the provisions of the regulation, and prior to the commencement of the "
        "program, the applicant shall utilize the attached form for the purpose of the "
        "notification of the agency. However, in the event that the form is not set forth in "
        "the annex, the agency is authorized to take action to ensure the completion of the "
        "review in a timely manner."
    )
    ss = StyleStats(official)
    ss.print_stats()
    ```

=== "Result"

    ```
                      Metric                  |  Value
    -----------------------------------------------------
    Classic nausea                            |   3.87
    Academic nausea (%)                       |  19.05
    Water content (%)                         |  57.14
    Spam score (%)                            |  41.27
    Naturalness by Zipf's law (%)             |  71.85
    Verbal nouns (% of nouns)                 |  41.18
    Compound prepositions (per 100 words)     |   4.76
    Parenthetical expressions (per 100 words) |   1.59
    Officialese clichés (per 100 words)       |   9.52
    Mean sentence length (words)              |  31.50
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` | - | Data source |
| `words_extractor` | `WordsExtractor` | `None` | Word extraction tool; for a `Document` it is applied to its text |
| `stopwords` | `list[str]` / `set[str]` | `None` | Words of water; `is_stopword` if not given |
| `top_n` | `int` | `10` | Number of the most frequent words of the academic nausea and the naturalness by Zipf's law (`NAUSEA_TOP_N`) |
| `cliches` | `list[str]` / `set[str]` | `None` | Clichés; `OFFICIALESE_CLICHES` if not given |
| `nausea_stopwords` | `list[str]` / `set[str]` | `None` | Stopwords left out of the most frequent words of the academic nausea; `is_stopword` if not given |

A set of words is taken in sorted order. `NAUSEA_TOP_N` is a constant of `anyts.constants`.

--8<-- "stats/style_stats.md:StyleStats-check_params"

## Attributes

--8<-- "stats/style_stats.md:StyleStats-attributes"

`mean_sentence_len` is the mean length of a sentence in words.

## Metrics

--8<-- "stats/style_stats.md:StyleStats-metrics"

| Key | Description | Range | Higher value |
| :-- | :---------- | :---- | :----------- |
| [`mean_sentence_len`](#norms) | Mean length of a sentence in words | 1 and above | Longer sentences |

The functions of the cards are imported from `ents.style_stats`. The cards give the norms of [Advego](https://advego.com/text/seo/), [Text.ru](https://text.ru/seo), pr-cy and megaindex; the norms of the services are meant for Russian texts of several hundred words, and on short texts nausea and spam are uninformative.

<div class="metric-card" markdown>

### Norms of plain English { #norms }

`mean_sentence_len` · [`SyntaxStats.p_passive`](syntax_stats.md#passive) · [Plain English Campaign](https://www.plainenglish.co.uk/free-guides/how-to-write-in-plain-english)
{ .metric-meta }

The Plain English Campaign advises an average of 15 to 20 words in a sentence and 80 to 90% of the verbs in the active. `describe` reads the two metrics by the norms, the data of `ents.constants.STYLE_NORMS`, and gives `None` for the others:

| Metric | Class | Plain English | Reading above it |
| :----- | :---- | :------------ | :--------------- |
| `mean_sentence_len` | `StyleStats` | up to 20 | `longer than plain English advises` |
| `p_passive` | `SyntaxStats` | up to 0.2 | `more than plain English advises` |

=== "Code"

    ``` python
    from ents import SyntaxStats

    syntax = SyntaxStats("The form was sent by the agency. It was lost, so we wrote again.")
    syntax.p_passive, syntax.describe("p_passive")
    ss.mean_sentence_len, ss.describe("mean_sentence_len")
    ```

=== "Result"

    ```
    (0.6666666666666666, 'more than plain English advises')
    (31.5, 'longer than plain English advises')
    ```

In the treebank [UD English GUM](https://github.com/UniversalDependencies/UD_English-GUM), by its own annotation, sentences of more than 20 words on average have 72% of the academic texts, half of the news and none of the conversations and the how-to guides; more than a fifth of the verb forms in the passive have 17% of the academic texts, 21% of the news and at most a tenth of the texts of any other genre.

</div>

<div class="metric-card" markdown>

### Classic nausea { #classic_nausea }

`classic_nausea` · [Advego](https://advego.com/text/seo/)
{ .metric-meta }

--8<-- "stats/style_stats.md:calc_classic_nausea"

The norm of Advego is at most 7, 1-5 in practice.

</div>

<div class="metric-card" markdown>

### Academic nausea { #academic_nausea }

`academic_nausea` · `nausea_words()` · [Advego](https://advego.com/text/seo/)
{ .metric-meta }

``` {.python .signature}
calc_academic_nausea(text, *, top_n=10, stopwords=None)
```

The share of the occurrences of the `top_n` most frequent significant words among all the words, in percent. With the stopwords the top ten of almost any text would be `the`, `of`, `and`, `to`, and its nausea above the norm. The norm of Advego is 5-15%.

$$
100 \cdot \frac{\sum_{w \in \textrm{top}_n} f_w}{\textrm{Number of words}}
$$

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words |
| `top_n` | `int` | `10` | Number of the most frequent words (`NAUSEA_TOP_N`) |
| `stopwords` | `list[str]` / `set[str]` | `None` | Stopwords left out of the most frequent words; `is_stopword` if not given |

Raises:

- `SourceTypeError` - words that are not a list of strings, stopwords that are not a list or a set of strings;
- `ParameterError` - a `top_n` that is not an integer of at least one.

``` {.python .signature}
find_nausea_words(text, *, top_n=10, stopwords=None)
```

The `top_n` most frequent words without the stopwords, those the academic nausea counts, with their occurrences: the most frequent first, words of equal frequency in the order of the text. A stopword is a word of `stopwords`, in any case, or, without the list, a word of `is_stopword`. The parameters and the errors are those of `calc_academic_nausea`.

``` {.python .signature}
is_stopword(word)
```

Whether a word is a stopword, in any case: a word of [`STOPWORDS`](../extractors/words.md) or one of the expressions of [`is_parenthetical`](#parentheticals) (`however`, `moreover`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.style_stats import find_nausea_words, is_stopword

    is_stopword("Those"), is_stopword("don't"), is_stopword("wood")
    find_nausea_words(["cat", "and", "cat", "and", "dog"], top_n=1)
    ```

=== "Result"

    ```
    (True, True, False)
    {'cat': 2}
    ```

</div>

<div class="metric-card" markdown>

### Water content { #water }

`water` · [Text.ru](https://text.ru/seo)
{ .metric-meta }

``` {.python .signature}
calc_water(text, *, stopwords=None)
```

The share of the words without content, in percent: the words of `stopwords`, in any case, or, without the list, the stopwords of `is_stopword`. The norms of Text.ru: up to 15% natural, 15-30% excessive, above 30% high.

$$
100 \cdot \frac{\textrm{Number of water words}}{\textrm{Number of words}}
$$

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words |
| `stopwords` | `list[str]` / `set[str]` | `None` | Words of water; `is_stopword` if not given |

Raises:

- `SourceTypeError` - words that are not a list of strings, stopwords that are not a list or a set of strings.

!!! warning "The water content of English"
    The norms of Text.ru are set for Russian, which has no articles and few auxiliary verbs; an English text has more water by its grammar alone: 41% in the news of GUM and 61% in the conversations (medians). Compare the water content of texts with each other, not with the norm.

</div>

<div class="metric-card" markdown>

### Spam score { #spam }

`spam` · [Text.ru](https://text.ru/seo)
{ .metric-meta }

--8<-- "stats/style_stats.md:calc_spam"

The norms of Text.ru: up to 30% natural, 30-60% SEO-optimized, above 60% spammed.

</div>

<div class="metric-card" markdown>

### Naturalness by Zipf's law { #zipf_naturalness }

`zipf_naturalness` · pr-cy, megaindex
{ .metric-meta }

--8<-- "stats/style_stats.md:calc_zipf_naturalness"

The ideal distribution is that of [Zipf's law](https://en.wikipedia.org/wiki/Zipf%27s_law); the norm of pr-cy and megaindex is at least 50%.

</div>

<div class="metric-card" markdown>

### Verbal nouns { #verbal_nouns }

`verbal_nouns`
{ .metric-meta }

``` {.python .signature}
calc_verbal_nouns(nouns)
```

The share of the nouns derived from a verb among the lemmas of the nouns, in percent; `nan` without nouns. The guides to plain English call them hidden verbs: `the completion of the review` for `to complete the review`. A noun is derived from a verb by its suffix - `-tion`, `-sion`, `-ment`, `-ance`, `-ence` (`decision`, `payment`) - or is one of the nouns with another suffix or without one (`approval`, `use`), as in the split predicates of [`SyntaxStats`](syntax_stats.md#constructions). The frequent nouns of other origins with these endings are excluded (`station`, `moment`; `VERBAL_NOUN_EXCLUDED`). The function takes the lemmas of the tokens tagged `NOUN`, not the words: a noun and a verb may be spelt alike (`use`, `review`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `nouns` | `list[str]` | - | Lemmas of the nouns |

Raises:

- `SourceTypeError` - nouns that are not a list of strings.

``` {.python .signature}
noun_lemmas(doc)
```

The lemmas of the words of a `Document` tagged `NOUN`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `doc` | `Document` | - | Document |

Raises:

- `SourceTypeError` - a source that is not a `Document`;
- `SourceError` - a source without the parts of speech or the lemmas.

=== "Code"

    ``` python
    from ents import parse_document
    from ents.style_stats import calc_verbal_nouns, noun_lemmas

    calc_verbal_nouns(["decision", "project", "payment", "house"])
    lemmas = noun_lemmas(parse_document("The committee started the examination of the projects"))
    lemmas, calc_verbal_nouns(lemmas)
    ```

=== "Result"

    ```
    50.0
    (['committee', 'examination', 'project'], 33.33333333333333)
    ```

</div>

<div class="metric-card" markdown>

### Compound prepositions and clichés { #phrase_density }

`compound_prepositions` · `cliches`
{ .metric-meta }

``` {.python .signature}
calc_phrase_density(text, phrases)
```

The occurrences of the phrases of a list per 100 words, with the forms of the verbs of `expand_phrases`. At every position the longest phrase is taken, and the phrases found do not overlap. `StyleStats` counts this way, over the word forms (`forms`), the compound prepositions of `COMPOUND_PREPOSITIONS` (`prior to`, `in accordance with`, `for the purpose of`) and the clichés of `OFFICIALESE_CLICHES` (`in the event that`, `utilize`, `hereby`) or of the parameter `cliches`.

$$
100 \cdot \frac{\textrm{Number of phrases found}}{\textrm{Number of words}}
$$

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words |
| `phrases` | `list[str]` / `set[str]` | - | Phrases, words separated by spaces |

Raises:

- `SourceTypeError` - words that are not a list of strings, phrases that are not a list or a set of strings.

``` {.python .signature}
expand_phrases(text, phrases)
```

The phrases spelled out in the forms of a text, each with the phrase of the list it spells out. A phrase whose first word is the base form of a verb takes the forms of the text with that lemma (`take action to` - `took action to`, `be authorized to` - `is authorized to`, `utilize` - `utilizing`), any lemma of the form as a verb or an auxiliary in enMorph; a phrase of one word does so when the word is a verb more often than not (`utilize`, but not `plan`). When two phrases spell out the same words, a phrase written so wins over the forms of another, and then the first phrase of a list, or of a set in sorted order. A phrase with a hyphen is also found in the words anySeg splits it into (`win-win`, `state-of-the-art`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words |
| `phrases` | `list[str]` / `set[str]` | - | Phrases, words separated by spaces |

Raises:

- `SourceTypeError` - words that are not a list of strings, phrases that are not a list or a set of strings.

=== "Code"

    ``` python
    from ents.constants import COMPOUND_PREPOSITIONS
    from ents.style_stats import calc_phrase_density, expand_phrases

    expand_phrases(["it", "took", "action", "to", "stop"], ["take action to", "prior to"])
    words = "the form is due prior to the end of the month".split()
    calc_phrase_density(words, COMPOUND_PREPOSITIONS)
    ```

=== "Result"

    ```
    {'take action to': 'take action to',
     'prior to': 'prior to',
     'took action to': 'take action to'}
    9.090909090909092
    ```

The compound prepositions (50) and the clichés (121) are the ones the guides to plain English advise to replace:

| Source | Author | Year |
| :----- | :----- | :--- |
| [Federal Plain Language Guidelines](https://www.fai.gov/sites/fai/files/2016-12-22-Federal-Rulemaking-VAAR-FederalPLGuidelines.pdf) | Plain Language Action and Information Network, US | 2011 |
| [Use simple words and phrases](https://github.com/GSA/plainlanguage.gov/blob/main/_pages/guidelines/words/use-simple-words-phrases.md) | Plain Language Action and Information Network, US | online |
| Drafting Legal Documents, [Appendix A](https://www.archives.gov/federal-register/write/legal-docs/appendix-a) and [B](https://www.archives.gov/federal-register/write/legal-docs/appendix-b-1.html) | Office of the Federal Register, US | online |
| [The A to Z of alternative words](https://mstrust.org.uk/sites/default/files/plain_english_campaign_alternative_words.pdf) | Plain English Campaign, UK | 2001 |
| [How to write in plain English](https://www.plainenglish.co.uk/free-guides/how-to-write-in-plain-english) | Plain English Campaign, UK | online |

Left out are the common words the guides also replace (`assist`, `provide`, `however`) and the phrases with frequent neutral uses (`a number of`, `subject to`, `the use of`). The spelling with `-ise` is found too (`utilise`, `authorised to`).

</div>

<div class="metric-card" markdown>

### Parenthetical expressions { #parentheticals }

`parentheticals`
{ .metric-meta }

``` {.python .signature}
calc_parentheticals(text)
```

The parenthetical expressions of `PARENTHETICALS` (`however`, `for example`, `in other words`) per 100 words: comments and links that a writer sets off by commas. Some of them have another use inside a clause: `after all these years`, `he finally came`, `on the whole page`. `StyleStats` counts these, the expressions of `SET_OFF_PARENTHETICALS`, only between punctuation marks or the edges of a sentence (`that is, a cat`); a list of words has no marks, so the functions leave them out. A preposition with the same words does not count (`as a result of`, `in addition to`), and neither do the adverbs of doubt (`perhaps`, `probably`), which are not in the list.

$$
100 \cdot \frac{\textrm{Number of parenthetical expressions}}{\textrm{Number of words}}
$$

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words |

Raises:

- `SourceTypeError` - words that are not a list of strings.

``` {.python .signature}
find_parentheticals(text)
```

The bounds of the parenthetical expressions of `calc_parentheticals` as slices of the list of words, in order. The parameter and the errors are those of `calc_parentheticals`.

``` {.python .signature}
is_parenthetical(word)
```

Whether a word is a parenthetical expression wherever it stands (`however`, `moreover`, `unfortunately`), in any case.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.style_stats import calc_parentheticals, find_parentheticals, is_parenthetical

    words = ["for", "example", "the", "cat", "however", "sleeps"]
    find_parentheticals(words), calc_parentheticals(words)
    is_parenthetical("However"), is_parenthetical("finally")
    StyleStats("Finally, the cat came. It finally slept.").markers()["parentheticals"]
    ```

=== "Result"

    ```
    ([(0, 2), (4, 5)], 33.33333333333333)
    (True, False)
    ('finally',)
    ```

</div>

<div class="metric-card" markdown>

### Keyword density { #keyword_density }

`keyword_density(*keywords)` · [Text.ru](https://text.ru/seo)
{ .metric-meta }

--8<-- "stats/style_stats.md:calc_keyword_density"

The `keyword_density` method also counts a keyword with a hyphen in the words anySeg splits it into (`state-of-the-art`). To compare by lemmas, extract the words with lemmatization and pass lemmas.

=== "Code"

    ``` python
    from ents import StyleStats

    text = "How much wood would a woodchuck chuck if a woodchuck could chuck wood?"
    StyleStats(text).keyword_density("a woodchuck", "wood")
    ```

=== "Result"

    ```
    {'a woodchuck': 15.384615384615385, 'wood': 15.384615384615385}
    ```

</div>

The functions of the core cards check their words too: words and keywords that are not a list of strings, and a `normalize` that cannot be called, raise `SourceTypeError`.

## Methods { #methods }

--8<-- "stats/style_stats.md:StyleStats-keyword_density"

--8<-- "stats/style_stats.md:StyleStats-markers"

=== "Code"

    ``` python
    ss.markers()
    ```

=== "Result"

    ```
    {'verbal_nouns': ('provisions',
                      'regulation',
                      'commencement',
                      'notification',
                      'action',
                      'completion',
                      'review'),
     'compound_prepositions': ('pursuant to', 'prior to', 'for the purpose of'),
     'parentheticals': ('however',),
     'cliches': ('utilize',
                 'in the event that',
                 'set forth in',
                 'is authorized to',
                 'take action to',
                 'in a timely manner')}
    ```

The other methods - `get_stats`, `to_dataframe`, [`by_parts`](basic_stats.md#by_parts), `print_stats` and `describe` - are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core. The same notice in plain English:

=== "Code"

    ``` python
    plain = (
        "Before the program starts, please use the attached form to notify the agency. "
        "If the annex does not have the form, the agency may make sure that the review "
        "is done on time."
    )
    StyleStats(plain).get_stats()
    ```

=== "Result"

    ```
    {'classic_nausea': 2.6457513110645907,
     'academic_nausea': 36.36363636363637,
     'water': 54.54545454545455,
     'spam': 24.242424242424242,
     'zipf_naturalness': 76.19047619047619,
     'verbal_nouns': 12.5,
     'compound_prepositions': 0.0,
     'parentheticals': 0.0,
     'cliches': 0.0,
     'mean_sentence_len': 16.5}
    ```
