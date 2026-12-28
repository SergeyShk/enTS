# Keywords

``` {.python .signature}
keyness(target, reference, *, measure='log_likelihood', min_freq=1, positive=True, top_n=None, n=1, lemmatize=True, messages=None)
```

--8<-- "corpus/keyness.md:keyness"

The function wraps `keyness` of the [anyTS](https://sergeyshk.github.io/anyTS/corpus/keyness/) core and also takes the [frequency dictionary](../datasets/freqdict.md) `FreqDict` as the reference; `FrequencyReference` is in `ents.corpus` next to it. Words are extracted with [`WordsExtractor`](../extractors/words.md), the same way for both corpora; [`keyness_plot`](../visualizers/corpus.md#keyness_plot) draws the keywords.

=== "Code"

    ``` python
    from ents import WordsExtractor
    from ents.corpus import keyness

    we = WordsExtractor(lowercase=True)
    target = we.extract(
        "The cat was at the window and watched the birds. The birds flew away and the cat "
        "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
    )
    reference = we.extract(
        "The dog was on the floor and slept. Then the dog ate and went back to sleep. "
        "Tomorrow the dog will go for a walk."
    )

    keyness(target, reference, top_n=1)
    [(k.word, round(k.g2, 2)) for k in keyness(target, reference, positive=False, top_n=2)]
    [(k.word, round(k.g2, 2)) for k in keyness(target, reference, n=2, top_n=3)]
    ```

=== "Result"

    ```
    [Keyword(word='at', freq_target=3, freq_reference=0.0, ipm_target=83333.33333333333, ipm_reference=0.0, g2=3.1641295543032073, p_value=0.07527255193319925, log_ratio=2.0588936890535683, score=3.1641295543032073)]
    [('dog', -5.35), ('a', -1.78)]
    [('at_the', 3.13), ('the_birds', 3.13), ('the_cat', 3.13)]
    ```

## Parameters

--8<-- "corpus/keyness.md:keyness-parameters"

`target` may also be a text, split into the words of `WordsExtractor`; `reference` is not, so a reference text is passed as its words (`WordsExtractor().extract(text)`). `reference` may also be `FreqDict`, against which `target` is word forms, or lemmas looked up as they are with `lemmatize=False`. A frequency dictionary that is not downloaded raises `DatasetNotFoundError`; it holds words, so `n` above 1 with it raises `ParameterError`.

--8<-- "corpus/keyness.md:check_keyness_params"

## Reference by frequencies

--8<-- "corpus/keyness.md:FrequencyReference"

The frequency dictionary `FreqDict` of Google Books Ngram passed as `reference` is turned into such a reference:

| Field | `FreqDict` |
| :---- | :--------- |
| `counts` | the ipm of `FreqDict.word_ipm`, the proper nouns included, or of `FreqDict.entries` for a target of lemmas (`lemmatize=False`), converted to occurrences in the corpus of the dictionary |
| `size` | `CORPUS_SIZE`, 415 billion words of the books of 1980-2019 |
| `missing` | the least frequency of the dictionary `FreqDict.min_ipm`, 0.1 ipm (about 41,000 occurrences) |
| `key` | [`lemma_key`](../datasets/freqdict.md#lemma_key): a keyword may carry the label of another lemma, *Adams* is counted under `adam`; a word the dictionary hardly has takes the lemma of another analysis (*shorter* - `short`); a lemma goes to lower case without its last period |
| `keep` | the forms made of the letters of `WORD_PATTERN`; numbers in figures, words with a hyphen and initials are left out |
| `keys` | the lemma of [`LexicalStats`](../stats/lexical_stats.md) by the part of speech of enMorph in the context of the text, or of every list of words: *raked the leaves* - `leaf`, *he leaves* - `leave`; a proper noun takes the key of the word alone, under which `word_ipm` counts the rows of the proper nouns. The frequencies of a target have no context and take `key` |

The target has to be counted the way the dictionary was: word forms in their case with the stop words kept. A contraction is two words in a text (*don't* - `do` and `not`), as in the dictionary, and only its first word in a list of words. The dictionary describes the register of the books, so the negative keywords of a text are the words of official and scholarly prose (`state`, `system`).

Against the dictionary a passage of *Alice's Adventures in Wonderland* gives its topic:

=== "Code"

    ``` python
    from ents.corpus import keyness
    from ents.datasets import FreqDict

    freq_dict = FreqDict()
    freq_dict.download()
    text = (
        "Alice was beginning to get very tired of sitting by her sister on the bank, and of having "
        "nothing to do: once or twice she had peeped into the book her sister was reading, but it had "
        "no pictures or conversations in it, “and what is the use of a book,” thought Alice “without "
        "pictures or conversations?”"
    )
    for k in keyness(text, freq_dict, top_n=5):
        print(k.word, k.freq_target, round(k.ipm_reference, 2), round(k.g2, 1), round(k.log_ratio, 2))
    ```

=== "Result"

    ```
    alice 2 18.0 26.3 10.93
    conversation 2 62.68 21.3 9.13
    sister 2 76.0 20.5 8.85
    picture 2 127.03 18.5 8.11
    peep 1 2.49 15.7 12.78
    ```

## Result

--8<-- "corpus/keyness.md:Keyword"

## Measures

--8<-- "corpus/keyness.md:keyness-measures"

The module `ents.corpus.keyness` re-exports the functions of the measures (`from ents.corpus.keyness import calc_log_likelihood`).

<div class="metric-card" markdown>

### Log-likelihood { #log_likelihood }

`log_likelihood` · `g2` · `p_value` · [Rayson and Garside (2000)](https://ucrel.lancs.ac.uk/llwizard.html)
{ .metric-meta }

--8<-- "corpus/keyness.md:calc_log_likelihood"

--8<-- "corpus/keyness.md:calc_p_value"

</div>

<div class="metric-card" markdown>

### Chi-square { #chi2 }

`chi2`
{ .metric-meta }

--8<-- "corpus/keyness.md:calc_chi2"

</div>

<div class="metric-card" markdown>

### %DIFF { #diff }

`diff` · [Gabrielatos and Marchi (2011)](http://eprints.lancs.ac.uk/51449/4/Gabrielatos_Marchi_Keyness.pdf)
{ .metric-meta }

--8<-- "corpus/keyness.md:calc_diff"

</div>

<div class="metric-card" markdown>

### Log Ratio { #log_ratio }

`log_ratio` · [Hardie (2014)](http://cass.lancs.ac.uk/log-ratio-an-informal-introduction/)
{ .metric-meta }

--8<-- "corpus/keyness.md:calc_log_ratio"

</div>

<div class="metric-card" markdown>

### BIC { #bic }

`bic` · Wilson (2013)
{ .metric-meta }

--8<-- "corpus/keyness.md:calc_bic"

</div>

<div class="metric-card" markdown>

### ELL { #ell }

`ell` · Johnston, Berry and Mielke (2006)
{ .metric-meta }

--8<-- "corpus/keyness.md:calc_ell"

</div>

<div class="metric-card" markdown>

### Odds ratio { #odds_ratio }

`odds_ratio`
{ .metric-meta }

--8<-- "corpus/keyness.md:calc_odds_ratio"

</div>
