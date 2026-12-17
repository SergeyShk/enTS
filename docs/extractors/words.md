# Word extraction

``` {.python .signature}
WordsExtractor(*, tokenizer=None, filter_punct=True, filter_nums=False, use_lexemes=False, stopwords=None, lowercase=False, ngram_range=(1, 1), min_len=0, max_len=0)
```

--8<-- "extractors/words.md:WordsExtractor"

The class extends the `WordsExtractor` of the [anyTS](https://sergeyshk.github.io/anyTS/extractors/words/) core with the hooks of English:

| Hook | English |
| :--- | :------ |
| `tokenize(text)` | the tokens of the segmenter [anySeg](https://github.com/SergeyShk/anySeg), `ents.utils.iter_tokens` |
| `lemmatize(word)` | the word itself, the default of the core |
| `number_pattern` | signed numbers, decimals, fractions, dates, times, percentages, ordinals, decades and abbreviated years: `-5`, `+7`, `1,500.50`, `.08`, `3/4`, `12/03/2020`, `3:30`, `10%`, `21st`, `1990s`, `'90s`, `'71` |

!!! note "Note"
    The tokens follow the conventions of UD for English (EWT): a contraction (`don't`, `I'm`) and a possessive (`Mary's`) are one word, numbers like `1,500.50` and abbreviations like `Dr.` and `U.S.` are single tokens inside a sentence, and a hyphen between words is a token of its own (`well - known`).

=== "Code"

    ``` python
    from ents import WordsExtractor

    text = "Don't have 100 dollars, have 100 friends"

    we = WordsExtractor(lowercase=True, stopwords=["don't"], filter_nums=True, ngram_range=(1, 2))
    we.extract(text)
    ```

=== "Result"

    ```
    ('have', 'dollars', 'have', 'friends', 'have_dollars', 'dollars_have', 'have_friends')
    ```

## Parameters

--8<-- "extractors/words.md:WordsExtractor-parameters"

!!! note "Note"
    A ready stop word list is `ents.constants.STOPWORDS`, the word forms without content: the closed classes of the grammar with their contracted forms, written with either apostrophe (`don't`, `don’t`), the adverbs that point, ask, negate, affirm or focus and the interjections.

## Methods

--8<-- "extractors/words.md:WordsExtractor-extract"

--8<-- "extractors/words.md:WordsExtractor-get_most_common"

=== "Code"

    ``` python
    we.get_most_common(top_n=3)
    ```

=== "Result"

    ```
    [('have', 2), ('dollars', 1), ('friends', 1)]
    ```
