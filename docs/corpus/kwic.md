# KWIC concordance

``` {.python .signature}
kwic(source, keyword, *, window=5, by_lemma=False, ignore_case=True)
```

--8<-- "corpus/kwic.md:kwic"

The function calls the `kwic` of the [anyTS](https://sergeyshk.github.io/anyTS/corpus/kwic/) core with the tokens and the sentences of the segmenter [anySeg](https://github.com/SergeyShk/anySeg) (`ents.utils.get_document`), as in the English [`SentsExtractor`](../extractors/sentences.md) and [`WordsExtractor`](../extractors/words.md). The text and the keyword are split the same way: `$20` finds `20`, `U.S. Army` finds the words of `the U.S. Army base`. A contraction is one word, so `do` does not find `don't`; ignoring case, the curly apostrophe is the straight one, so `don't` finds `don’t`. An abbreviation is one word with its period, and a title such as `Dr.` does not end a sentence, so `Dr Smith` finds `Dr. Smith`.

With `by_lemma` a word of the text is found by its lemma in the context of its sentence, given by [enMorph](https://github.com/SergeyShk/enMorph), or by its form; a `Document` that carries lemmas, such as one of [`parse_document`](../document.md#parse_document) or of a treebank, is searched by its own. In `He leaves the leaves` the first `leaves` is found by `leave`, the second by `leaf`. A contraction is found by the lemma of any of its words: `be` finds `it's`, `not` finds `don't`. A word of the keyword has no context and stands for the lemmas of all its analyses but the rare ones, so `leaves` finds both, and a contraction in the keyword stands for its first word.

=== "Code"

    ``` python
    from ents.corpus import kwic, print_kwic

    text = (
        "The cat was at the window and watched the birds. The birds flew away and the cat "
        "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
    )
    lines = kwic(text, "window", window=3)
    lines[0]
    print_kwic(lines, width=20)

    [line.keyword for line in kwic(text, "watch the bird", by_lemma=True)]
    ```

=== "Result"

    ```
    Concordance(start=19, end=25, left='was at the', keyword='window', right='and watched the')
              was at the  window  and watched the
           asleep at the  window  . Tomorrow the cat
               be at the  window  again and will
    ['watched the birds', 'watch the birds']
    ```

## Parameters

--8<-- "corpus/kwic.md:kwic-parameters"

## Result

--8<-- "corpus/kwic.md:Concordance"

## Aligned lines { #format_kwic }

--8<-- "corpus/kwic.md:format_kwic"

--8<-- "corpus/kwic.md:print_kwic"
