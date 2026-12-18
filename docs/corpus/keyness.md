# Keywords

``` {.python .signature}
keyness(target, reference, *, measure='log_likelihood', min_freq=1, positive=True, top_n=None, n=1, messages=None)
```

--8<-- "corpus/keyness.md:keyness"

`ents.corpus` re-exports the function of the [anyTS](https://sergeyshk.github.io/anyTS/corpus/keyness/) core. Words are extracted with [`WordsExtractor`](../extractors/words.md), the same way for both corpora.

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

--8<-- "corpus/keyness.md:check_keyness_params"

## Reference by frequencies

--8<-- "corpus/keyness.md:FrequencyReference"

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
