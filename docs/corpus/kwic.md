# KWIC concordance

``` {.python .signature}
kwic(source, keyword, *, window=5, by_lemma=False, ignore_case=True)
```

--8<-- "corpus/kwic.md:kwic"

The function calls the `kwic` of the [anyTS](https://sergeyshk.github.io/anyTS/corpus/kwic/) core with the tokens and the sentences of the segmenter [anySeg](https://github.com/SergeyShk/anySeg) (`ents.utils.get_document`), as in the English [`SentsExtractor`](../extractors/sentences.md) and [`WordsExtractor`](../extractors/words.md). The text and the keyword are split the same way: `$20` finds `20`, `U.S. Army` finds the words of `the U.S. Army base`. A contraction is one word, so `do` does not find `don't`; ignoring case, the curly apostrophe is the straight one, so `don't` finds `don’t`. An abbreviation is one word with its period, and a title such as `Dr.` does not end a sentence, so `Dr Smith` finds `Dr. Smith`.

A string has no lemmas, so with `by_lemma` its words match by their forms. A `Document` that carries lemmas, such as one of `read_conllu` of anySeg from a treebank of Universal Dependencies, is searched by them: `cat sleep` finds `cats sleep` and `cat sleeps`.

=== "Code"

    ``` python
    from anyseg import read_conllu
    from ents.corpus import kwic, print_kwic

    text = (
        "The cat was at the window and watched the birds. The birds flew away and the cat "
        "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
    )
    lines = kwic(text, "window", window=3)
    lines[0]
    print_kwic(lines, width=20)

    document = read_conllu(
        "# text = The cats sleep. A cat sleeps.\n"
        "1\tThe\tthe\tDET\tDT\t_\t2\tdet\t_\t_\n"
        "2\tcats\tcat\tNOUN\tNNS\t_\t3\tnsubj\t_\t_\n"
        "3\tsleep\tsleep\tVERB\tVBP\t_\t0\troot\t_\tSpaceAfter=No\n"
        "4\t.\t.\tPUNCT\t.\t_\t3\tpunct\t_\t_\n"
        "5\tA\ta\tDET\tDT\t_\t6\tdet\t_\t_\n"
        "6\tcat\tcat\tNOUN\tNN\t_\t7\tnsubj\t_\t_\n"
        "7\tsleeps\tsleep\tVERB\tVBZ\t_\t0\troot\t_\tSpaceAfter=No\n"
        "8\t.\t.\tPUNCT\t.\t_\t7\tpunct\t_\tSpaceAfter=No\n\n"
    )[0]
    [line.keyword for line in kwic(document, "cat sleep", by_lemma=True)]
    ```

=== "Result"

    ```
    Concordance(start=19, end=25, left='was at the', keyword='window', right='and watched the')
              was at the  window  and watched the
           asleep at the  window  . Tomorrow the cat
               be at the  window  again and will
    ['cats sleep', 'cat sleeps']
    ```

## Parameters

--8<-- "corpus/kwic.md:kwic-parameters"

## Result

--8<-- "corpus/kwic.md:Concordance"

## Aligned lines { #format_kwic }

--8<-- "corpus/kwic.md:format_kwic"

--8<-- "corpus/kwic.md:print_kwic"
