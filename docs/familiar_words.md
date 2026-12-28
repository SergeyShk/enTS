# Familiar words

The lists of familiar words of Edgar Dale and the rules by which Dale and Chall look a word of a text up in them. The [Dale-Chall and Spache formulas](stats/readability_stats.md#dale_chall) of `ReadabilityStats` count the words outside the lists this way.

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

The words the list has itself are familiar whatever the rules say (`geese`, `owner`, `golden`), and so are their British spellings (`colour`, `grey`). The article counts a word with a hyphen as one; here its parts are words of their own when anySeg splits it (`bottle-fed`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` or `Document` | - | Data source; one without the parts of speech or the lemmas is analyzed by [enMorph](https://github.com/SergeyShk/enMorph) |
| `words` | `set[str]` | `None` | Familiar words in lower case; the list of 3000 words by default |

Returns a list of the start, the end and the text of each word.

Raises `SourceTypeError` for a source that is neither a string nor a `Document` and for words that are not a collection of strings.

=== "Code"

    ``` python
    from ents.familiar_words import find_unfamiliar_words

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
load_dale_list(*, size=3000)
```

Loads a list in lower case: the 2943 entries of the list of 3000 words known in reading to at least 80% of the pupils of the fourth grade (1948) or 769 easy words (1931). The words are those of the articles, which are in the public domain in the United States.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `size` | `int` | `3000` | List, 3000 or 769 |

Raises:

- `ParameterError` - a size without a list.

=== "Code"

    ``` python
    from ents.familiar_words import load_dale_list

    len(load_dale_list()), len(load_dale_list(size=769)), "owner" in load_dale_list()
    ```

=== "Result"

    ```
    (2943, 769, True)
    ```

## References

- Dale, E., Chall, J. S. A formula for predicting readability: Instructions. *Educational Research Bulletin* 27(2), 1948
- Dale, E. A comparison of two word lists. *Educational Research Bulletin* 10(18), 1931
