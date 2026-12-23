# Morphological statistics

``` {.python .signature}
MorphStats(source)
```

--8<-- "stats/morph_stats.md:MorphStats"

The class extends the `MorphStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/morph_stats/) core with the English layer and the [markers of English](#markers). A text gets the analyses of [enMorph](https://sergeyshk.github.io/enMorph/) in the context of its sentences, the same as [`parse_document`](../document.md#parse_document) gives, and a `Document` must carry the parts of speech and the lemmas: one without the lemmas raises `SourceError`. The words of a contraction and of a possessive are counted apart (`don't` - `do`, `n't`; `Mary's` - `Mary`, `'s`), so their number is above that of [`BasicStats`](basic_stats.md).

=== "Code"

    ``` python
    from ents import MorphStats

    text = "If the weather is fine, we'll walk to the old bridge that was built by the Romans"
    ms = MorphStats(text)
    ms.print_stats("pos", "verb_form")
    ```

=== "Result"

    ```
    -------------Part of speech-------------
    Determiner                    |    3
    Auxiliary verb                |    3
    Noun                          |    2
    Adjective                     |    2
    Pronoun                       |    2
    Verb                          |    2
    Adposition                    |    2
    Subordinating conjunction     |    1
    Proper noun                   |    1

    ---------------Verb form----------------
    Unknown                       |    13
    Finite                        |    3
    Infinitive                    |    1
    Participle                    |    1
    ```

## Parameters

--8<-- "stats/morph_stats.md:MorphStats-parameters"

## Attributes

--8<-- "stats/morph_stats.md:MorphStats-attributes"

In enTS the statistics are `case`, ..., `voice` of the [table below](#statistics); `animacy`, `aspect` and `polite` of the core are not among them. enTS also has the attribute `lemmas` (`tuple[str]`) - the lemmas of the words, of enMorph for a text and of its annotation for a `Document`.

=== "Code"

    ``` python
    ms.lemmas[:8]
    ms.tags[3]
    ```

=== "Result"

    ```
    ('if', 'the', 'weather', 'be', 'fine', 'we', 'will', 'walk')
    'Mood=Ind|Number=Sing|Person=3|Tense=Pres|VerbForm=Fin'
    ```

## Statistics { #statistics }

The statistics are the part of speech and the fifteen features of `MORPHOLOGY_FEATURES`; the value `Unknown` in the printed tables means that the analysis gave the word no value of the feature. The other features of the annotation (`Abbr`, `NumForm`, `Typo` and others) are not counted but stay in `tags`.

| Statistic | Feature | Values |
| :-------- | :------ | :----- |
| `pos` | Part of speech | `NOUN`, `PROPN`, `ADJ`, `ADV`, `VERB`, `AUX`, `PRON`, `DET`, `NUM`, `ADP`, `CCONJ`, `SCONJ`, `PART`, `INTJ`, `SYM`, `X` |
| `case` | Case | `Nom`, `Acc`, `Gen` |
| `definite` | Definiteness | `Def`, `Ind` |
| `degree` | Degree | `Pos`, `Cmp`, `Sup` |
| `gender` | Gender | `Masc`, `Fem`, `Neut` |
| `mood` | Mood | `Ind`, `Imp`, `Sub` |
| `num_type` | Numeral type | `Card`, `Ord`, `Frac`, `Mult` |
| `number` | Number | `Sing`, `Plur`, `Ptan` |
| `person` | Person | `1`, `2`, `3` |
| `polarity` | Polarity | `Neg`, `Pos` |
| `poss` | Possessive | `Yes` |
| `pron_type` | Pronoun type | `Art`, `Prs`, `Dem`, `Ind`, `Int`, `Rel`, `Neg`, `Tot`, `Rcp`, `Emp` |
| `reflex` | Reflexive | `Yes` |
| `tense` | Tense | `Pres`, `Past` |
| `verb_form` | Verb form | `Fin`, `Inf`, `Part`, `Ger` |
| `voice` | Voice | `Pass` |

A modal verb is a finite form without a mood and a tense (`can`, `would`), and only the participle of the passive has a voice (`was built`).

<div class="metric-card" markdown>

### Markers of English { #markers }

`get_markers()` · `print_markers()`
{ .metric-meta }

The shares of the forms that mark the register of an English text, each of its own base, so the markers of texts of different lengths can be compared directly; a marker whose base is empty - a text without verbs or without adverbs - is `nan`.

| Marker | Share | Base |
| :----- | :---- | :--- |
| `p_indicative`, `p_imperative`, `p_modal` | of the indicative, of the imperative and of the modal verbs | finite forms (`finite_forms`) |
| `p_infinitive`, `p_gerund`, `p_participle` | of infinitives, gerunds and participles | verb forms (`verb_forms`) |
| `p_passive_participles` | of the participles of the passive | verb forms (`verb_forms`) |
| `p_be` | of the forms of `be`, a copula or an auxiliary | verb forms (`verb_forms`) |
| `p_contracted` | of the verb forms written in a contraction | verb forms (`verb_forms`) |
| `p_ly_adverbs` | of the adverbs in `-ly` | adverbs (`adverbs`) |

The key of the base of every marker is in `MORPHOLOGY_MARKERS_BASE` of `ents.constants`. The first three markers sum to one but for the rare subjunctive; the verb forms are those of verbs and auxiliaries, without the participles that the annotation tags as adjectives (`a broken cup`). The forms in `-ing` are gerunds or participles by the annotation of Universal Dependencies; the [gerund clauses](syntax_stats.md#participle_clauses) read them by their place in the sentence.

- The modal verbs are `can`, `could`, `may`, `might`, `must`, `ought`, `shall`, `should`, `will` and `would` with their contracted forms (`'ll`, `won't`; `ents.morph_stats.is_modal`).
- A verb form is contracted when its token holds another word (`it's`, `don't`, `let's`, `gonna`; `ents.morph_stats.is_contracted`); `cannot` is not a contraction, and neither is a possessive (`Mary's`).
- The adverbs in `-ly` leave out those with the form of their adjective (`only`, `early`, `daily`; `FLAT_LY_ADVERBS`).

The medians by genre in the treebank [UD English GUM](https://github.com/UniversalDependencies/UD_English-GUM), by its own annotation, in percent:

| Genre | `p_imperative` | `p_modal` | `p_passive_participles` | `p_be` | `p_contracted` | `p_ly_adverbs` |
| :---- | -----: | -----: | -----: | -----: | -----: | -----: |
| Conversation | 3.1 | 12.4 | 1.6 | 26.2 | 20.5 | 8.7 |
| Fiction | 1.1 | 6.9 | 3.9 | 17.2 | 5.0 | 9.8 |
| Interviews | 1.3 | 12.3 | 7.2 | 21.6 | 7.6 | 18.3 |
| How-to guides | 34.5 | 16.9 | 6.5 | 14.3 | 6.2 | 20.8 |
| News | 0.0 | 7.3 | 13.6 | 19.6 | 0.8 | 27.2 |
| Academic | 0.0 | 11.2 | 19.8 | 18.3 | 0.0 | 31.0 |

=== "Code"

    ``` python
    ms.get_markers()
    ```

=== "Result"

    ```
    {'p_indicative': 0.6666666666666666,
     'p_imperative': 0.0,
     'p_modal': 0.3333333333333333,
     'p_infinitive': 0.2,
     'p_gerund': 0.0,
     'p_participle': 0.2,
     'p_passive_participles': 0.2,
     'p_be': 0.4,
     'p_contracted': 0.2,
     'p_ly_adverbs': nan}
    ```

</div>

## Methods

--8<-- "stats/morph_stats.md:MorphStats-get_stats"

--8<-- "stats/morph_stats.md:MorphStats-explain_text"

--8<-- "stats/morph_stats.md:MorphStats-print_stats"

`to_dataframe`, [`by_parts`](basic_stats.md#by_parts) and `describe` are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core; the morphological statistics have no scales, so `describe` gives `None`.

=== "Code"

    ``` python
    ms.get_stats("pos", "tense", filter_none=True)
    ms.explain_text("pos", "verb_form", "voice", filter_none=True)[-6:]
    ```

=== "Result"

    ```
    {'pos': {'SCONJ': 1,
             'DET': 3,
             'NOUN': 2,
             'AUX': 3,
             'ADJ': 2,
             'PRON': 2,
             'VERB': 2,
             'ADP': 2,
             'PROPN': 1},
     'tense': {'Pres': 1, 'Past': 2}}
    (('that', {'pos': 'PRON'}),
     ('was', {'pos': 'AUX', 'verb_form': 'Fin'}),
     ('built', {'pos': 'VERB', 'verb_form': 'Part', 'voice': 'Pass'}),
     ('by', {'pos': 'ADP'}),
     ('the', {'pos': 'DET'}),
     ('Romans', {'pos': 'PROPN'}))
    ```

--8<-- "stats/morph_stats.md:MorphStats-markers"

=== "Code"

    ``` python
    ms.print_markers()
    ```

=== "Result"

    ```
                     Marker                  |  Value
    ----------------------------------------------------
    Indicative among the finite forms        |   0.67
    Imperative among the finite forms        |   0.00
    Modal verbs among the finite forms       |   0.33
    Infinitive among the verb forms          |   0.20
    Gerund among the verb forms              |   0.00
    Participle among the verb forms          |   0.20
    Passive participles among the verb forms |   0.20
    Forms of be among the verb forms         |   0.40
    Contracted forms among the verb forms    |   0.20
    Adverbs in -ly among the adverbs         |   nan
    ```

--8<-- "stats/morph_stats.md:MorphWord"

In enTS `MorphWord` is imported from `ents.morph_stats` too.
