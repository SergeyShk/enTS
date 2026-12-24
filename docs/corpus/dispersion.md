# Word dispersion

--8<-- "corpus/dispersion.md:dispersion"

`ents.corpus` re-exports the function of the [anyTS](https://sergeyshk.github.io/anyTS/corpus/dispersion/) core. Words are extracted with [`WordsExtractor`](../extractors/words.md); [`dispersion_plot`](../visualizers/corpus.md#dispersion_plot) draws where they occur in a text.

=== "Code"

    ``` python
    from ents import SentsExtractor, WordsExtractor
    from ents.corpus import dispersion

    text = (
        "The cat was at the window and watched the birds. The birds flew away and the cat "
        "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
    )
    we = WordsExtractor(lowercase=True)
    words = we.extract(text)
    sizes = [len(we.extract(sent)) for sent in SentsExtractor().extract(text)]
    sizes
    dispersion(words, parts=sizes, word="cat")

    # Three equal parts: birds is missing from the middle one
    [(d.word, round(d.dp, 2)) for d in dispersion(words, parts=3, min_freq=3)]
    ```

=== "Result"

    ```
    [10, 12, 14]
    [Dispersion(word='cat', freq=3, dp=0.05555555555555558, dp_norm=0.07692307692307696, juilland_d=0.9024270419727981, carroll_d2=0.9913735082790727, rosengren_s=0.9953350391318198, kl_divergence=0.013547328165781913)]
    [('the', 0.11), ('cat', 0.0), ('at', 0.0), ('window', 0.0), ('and', 0.0), ('birds', 0.33)]
    ```

The paragraphs of a text come from [`split_paragraphs`](../extractors/sentences.md#split_paragraphs), imported from `ents.extractors`; a scene break of asterisks has no words and is dropped:

=== "Code"

    ``` python
    from ents.extractors import split_paragraphs

    text = (
        "Chapter I\n\nThe cat was at the window and watched the birds.\n\n* * *\n\n"
        "The birds flew away and the cat fell asleep at the window.\n\n"
        "Tomorrow the cat will be at the window again."
    )
    sizes = [n for n in (len(we.extract(part)) for part in split_paragraphs(text)) if n]
    sizes
    [(d.word, round(d.dp, 2)) for d in dispersion(we.extract(text), parts=sizes, min_freq=3)]
    ```

=== "Result"

    ```
    [2, 10, 12, 9]
    [('the', 0.08), ('cat', 0.09), ('at', 0.09), ('window', 0.09)]
    ```

## Parameters

--8<-- "corpus/dispersion.md:dispersion-parameters"

## Result

--8<-- "corpus/dispersion.md:Dispersion"

## Measures

--8<-- "corpus/dispersion.md:dispersion-measures"

The module `ents.corpus.dispersion` re-exports the functions of the measures (`from ents.corpus.dispersion import calc_dp`).

<div class="metric-card" markdown>

### Deviation of proportions DP { #dp }

`dp` · [Gries (2008)](https://www.stgries.info/research/2008_STG_Dispersion_IJCL.pdf)
{ .metric-meta }

--8<-- "corpus/dispersion.md:calc_dp"

</div>

<div class="metric-card" markdown>

### Normalized DP { #dp_norm }

`dp_norm` · Lijffijt and Gries (2012)
{ .metric-meta }

--8<-- "corpus/dispersion.md:calc_dp_norm"

</div>

<div class="metric-card" markdown>

### Juilland's D { #juilland_d }

`juilland_d` · Juilland and Chang-Rodríguez (1964)
{ .metric-meta }

--8<-- "corpus/dispersion.md:calc_juilland_d"

</div>

<div class="metric-card" markdown>

### Carroll's D2 { #carroll_d2 }

`carroll_d2` · Carroll (1970)
{ .metric-meta }

--8<-- "corpus/dispersion.md:calc_carroll_d2"

</div>

<div class="metric-card" markdown>

### Rosengren's S { #rosengren_s }

`rosengren_s` · Rosengren (1971)
{ .metric-meta }

--8<-- "corpus/dispersion.md:calc_rosengren_s"

</div>

<div class="metric-card" markdown>

### Kullback-Leibler divergence { #kl_divergence }

`kl_divergence` · [Gries (2020)](https://www.stgries.info/research/2020_STG_Dispersion_PHCL.pdf)
{ .metric-meta }

--8<-- "corpus/dispersion.md:calc_kl_divergence"

</div>
