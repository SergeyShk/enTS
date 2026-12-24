# Stylometry

--8<-- "corpus/stylometry.md:stylometry"

The functions are those of the [anyTS](https://sergeyshk.github.io/anyTS/corpus/stylometry/) core, with the [profile of the function words](#function_words_profile) added as a feature of an author. The units of a text come from [`WordsExtractor`](../extractors/words.md) and [`CharNgramsExtractor`](../extractors/char_ngrams.md); the results are drawn by the [stylometric plots](../visualizers/stylometry.md).

## Burrows's Delta { #delta }

--8<-- "corpus/stylometry.md:frequency_table"

--8<-- "corpus/stylometry.md:z_scores"

--8<-- "corpus/stylometry.md:delta"

--8<-- "corpus/stylometry.md:delta_profiles"

=== "Code"

    ``` python
    from ents import WordsExtractor
    from ents.corpus import delta, delta_profiles, frequency_table

    texts = {
        "A": (
            "The cat was at the window and watched the birds. "
            "The birds flew away and the cat slept at the window."
        ),
        "B": "The dog was on the floor and slept. Then the dog ate and slept on the floor again.",
        "C": "Tomorrow the cat will go back to the window and watch the birds, but the dog will sleep.",
    }
    we = WordsExtractor(lowercase=True)
    corpus = {name: we.extract(text) for name, text in texts.items()}

    frequency_table(corpus, n_mfw=5).round(3)
    delta(corpus, n_mfw=5).round(3)
    delta(corpus, n_mfw=5, variant="cosine").round(3)

    sample = {"?": we.extract("The cat woke up at the window and again watched the birds.")}
    delta_profiles(corpus, sample, n_mfw=5).round(3)
    ```

=== "Result"

    ```
         the    and    dog  slept  birds
    A  0.286  0.095  0.000  0.048  0.095
    B  0.222  0.111  0.111  0.111  0.000
    C  0.222  0.056  0.056  0.000  0.056

           A      B      C
    A  0.000  1.483  1.161
    B  1.483  0.000  1.219
    C  1.161  1.219  0.000

           A      B      C
    A  0.000  1.676  1.273
    B  1.676  0.000  1.525
    C  1.273  1.525  0.000

           A      B      C
    ?  0.499  1.493  0.662
    ```

## Rolling Delta { #rolling_delta }

--8<-- "corpus/stylometry.md:rolling_delta"

=== "Code"

    ``` python
    from ents.corpus import rolling_delta

    rolling_delta(corpus, corpus["A"] + corpus["B"], window=6, step=3, n_mfw=10).round(3)
    ```

=== "Result"

    ```
            A      B      C
    3   0.698  1.619  0.850
    6   0.631  1.275  0.756
    9   0.724  1.096  0.633
    12  0.789  0.979  0.594
    15  0.763  0.805  0.761
    18  0.765  1.499  1.050
    21  0.922  1.350  0.850
    24  1.393  0.710  1.032
    27  1.235  0.397  1.098
    30  0.987  0.536  0.761
    33  1.210  0.402  0.984
    36  1.235  0.397  1.098
    ```

## Zeta { #zeta }

--8<-- "corpus/stylometry.md:zeta"

=== "Code"

    ``` python
    from ents.corpus import zeta

    zeta(corpus["A"], corpus["B"], segment_size=5, top_n=2)
    zeta(corpus["A"], corpus["B"], segment_size=5)[-1]
    ```

=== "Result"

    ```
    [ZetaScore(word='at', share_target=0.5, share_comparison=0.0, zeta=0.5, log_zeta=2.0), ZetaScore(word='birds', share_target=0.5, share_comparison=0.0, zeta=0.5, log_zeta=2.0)]
    ZetaScore(word='on', share_target=0.0, share_comparison=0.5, zeta=-0.5, log_zeta=-2.0)
    ```

--8<-- "corpus/stylometry.md:zeta_segments"

=== "Code"

    ``` python
    from ents.corpus import zeta_segments

    scores = zeta(corpus["A"], corpus["B"], segment_size=5)
    preferred = [score.word for score in scores if score.zeta > 0]
    avoided = [score.word for score in scores if score.zeta < 0]
    zeta_segments(corpus, preferred, avoided, segment_size=5).round(3)
    ```

=== "Result"

    ```
       corpus  preferred  avoided
    0       A      0.500    0.000
    1       A      0.375    0.000
    2       A      0.500    0.000
    3       A      0.500    0.143
    4       B      0.125    0.286
    5       B      0.125    0.429
    6       B      0.000    0.429
    7       B      0.125    0.429
    8       C      0.250    0.000
    9       C      0.250    0.000
    10      C      0.250    0.000
    11      C      0.125    0.143
    ```

## Kilgarriff's chi-square { #kilgarriff_chi2 }

--8<-- "corpus/stylometry.md:kilgarriff_chi2"

=== "Code"

    ``` python
    from ents.corpus import kilgarriff_chi2

    round(kilgarriff_chi2(corpus["A"], corpus["B"], n_mfw=5), 3)
    ```

=== "Result"

    ```
    4.113
    ```

## Mendenhall curve { #mendenhall }

--8<-- "corpus/stylometry.md:mendenhall_curve"

--8<-- "corpus/stylometry.md:mendenhall_distance"

=== "Code"

    ``` python
    from ents.corpus import mendenhall_curve, mendenhall_distance

    {length: round(share, 3) for length, share in mendenhall_curve(corpus["A"]).items()}
    round(mendenhall_distance(corpus["A"], corpus["B"]), 3)
    ```

=== "Result"

    ```
    {2: 0.095, 3: 0.524, 4: 0.095, 5: 0.143, 6: 0.095, 7: 0.048}
    0.303
    ```

## Function word profile { #function_words_profile }

``` {.python .signature}
function_words_profile(source)
```

The shares of the adpositions, the coordinating and subordinating conjunctions, the particles, the pronouns, the determiners and the interjections (`ents.constants.FUNCTION_UD_POS`: `ADP`, `CCONJ`, `SCONJ`, `PART`, `PRON`, `DET`, `INTJ`) among the words of the text. Function words do not depend on the topic, so their profile is a classic feature of authorship since Mosteller and Wallace (1964).

The parts of speech are those of the annotation of a `Document` that carries them. The words of a list and a `Document` without parts of speech get those of [enMorph](https://sergeyshk.github.io/enMorph/) in their context, so the words are to be passed in the order of the text; the punctuation of the list helps the analysis and is not counted. The words of a contraction are counted apart (`don't` - `do`, `n't`); the particles are the negation `not`, the `to` of an infinitive and the `'s` of a possessive.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `list[str]` / `Document` | - | Words of the text or Document |

Raises:

- `SourceTypeError` - words that are not a list of strings;
- `SourceError` - a source without words.

=== "Code"

    ``` python
    from ents.corpus import function_words_profile

    {pos: round(share, 3) for pos, share in function_words_profile(corpus["A"]).items()}
    ```

=== "Result"

    ```
    {'ADP': 0.095, 'CCONJ': 0.095, 'SCONJ': 0.0, 'PART': 0.0, 'PRON': 0.0, 'DET': 0.286, 'INTJ': 0.0}
    ```
