# Cohesion statistics

``` {.python .signature}
CohesionStats(source, *, sents_extractor=None, connectors=None, blank_lines=False)
```

The cohesion statistics of a text in the manner of [Coh-Metrix](https://doi.org/10.1017/CBO9780511894664) and [TAACO](https://doi.org/10.3758/s13428-015-0651-7): the overlap of the sentences, the givenness, the temporal cohesion and the connectors of a dictionary. The sentences are compared by lemmas. The source is a string or a `Document` of [anySeg](https://github.com/SergeyShk/anySeg): it is parsed by [`parse_document`](../document.md#parse_document), but a `Document` with the parts of speech and the lemmas is read as it is; the dependency tree, when there is one, tells the [connectors](#is_connector_blocked) from the same words in other places. The words of a contraction and of a possessive are counted apart (`don't` - `do`, `n't`), and those of a connector of several words (`in fact`, `because of this`) count as the connector alone, not as nouns, pronouns or content words.

Raises:

- `SourceTypeError` - a source that is neither a string nor a `Document`, an extractor of another type, connectors that are not a dictionary of phrases and pairs of strings;
- `SourceError` - a source without words, a `Document` with a dependency parse but without the parts of speech or the lemmas;
- `ParameterError` - an unknown class or kind of a connector, a `blank_lines` that is not a `bool`.

The class extends the `CohesionStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/cohesion_stats/) core with the features of the English words ([`token_info`](#token_info)) and the English [connectors](#connectors). The words are:

| Notion | Universal Dependencies |
| :----- | :--------------------- |
| Nouns | `NOUN`, `PROPN` |
| Pronouns | `PRON`, the possessive ones included (`my`), and the demonstrative determiners (`this book`) |
| Demonstratives | `PronType=Dem`: `this`, `that`, `these`, `those`, `here`, `there`, `now`, `then` |
| Arguments | `NOUN`, `PROPN`, `PRON` |
| Content words | `NOUN`, `PROPN`, `ADJ`, `VERB`, `ADV` without the demonstratives |

`there` of `there is` is none of them.

=== "Code"

    ``` python
    from ents import CohesionStats

    text = (
        "The committee approved the report. However, the report does not solve the problem. "
        "In other words, the committee has put off the decision because the costs are high. "
        "As a result, the problem remains."
    )
    cs = CohesionStats(text)
    cs.print_stats()
    ```

=== "Result"

    ```
                                 Statistic                             |  Value
    ------------------------------------------------------------------------------
    Noun overlap in adjacent sentences                                 |   0.33
    Noun overlap in all pairs of sentences                             |   0.50
    Argument overlap in adjacent sentences                             |   0.33
    Argument overlap in all pairs of sentences                         |   0.50
    Content word overlap in adjacent sentences                         |   0.33
    Content word overlap in all pairs of sentences                     |   0.50
    Share of shared content words in adjacent sentences                |   0.10
    Share of shared content words in all pairs of sentences            |   0.14
    Share of the nouns of a sentence repeated in the next two          |   0.75
    Share of the arguments of a sentence repeated in the next two      |   0.75
    Share of the content words of a sentence repeated in the next two  |   0.43
    Share of the nouns of a paragraph repeated in the next one         |   nan
    Share of the arguments of a paragraph repeated in the next one     |   nan
    Share of the content words of a paragraph repeated in the next one |   nan
    Share of pronouns                                                  |   0.00
    Ratio of pronouns to nouns                                         |   0.00
    Share of demonstratives                                            |   0.00
    Share of content words seen before                                 |   0.21
    Repetition of the tense in adjacent sentences                      |   0.67
    Repetition of the aspect in adjacent sentences                     |   0.33
    Temporal cohesion                                                  |   0.50
    Connectors per 1000 words                                          |  117.65
    Connectors linking a sentence to the ones before per 1000 words    |  88.24
    Connectors linking the parts of a sentence per 1000 words          |  29.41
    Causal connectors per 1000 words                                   |  58.82
    Adversative connectors per 1000 words                              |  29.41
    Concessive connectors per 1000 words                               |   0.00
    Temporal connectors per 1000 words                                 |   0.00
    Additive connectors per 1000 words                                 |   0.00
    Conditional connectors per 1000 words                              |   0.00
    Reformulative connectors per 1000 words                            |  29.41
    Primary connectors per 1000 words                                  |  58.82
    Secondary connectors per 1000 words                                |  58.82
    ```

## Parameters

--8<-- "stats/cohesion_stats.md:CohesionStats-parameters"

## Attributes

--8<-- "stats/cohesion_stats.md:CohesionStats-attributes"

=== "Code"

    ``` python
    cs.lemmas[1]
    cs.n_nouns, cs.n_pronouns, cs.n_content_words, cs.n_given
    cs.connector_spans
    cs.c_connectors
    ```

=== "Result"

    ```
    ('however', 'the', 'report', 'do', 'not', 'solve', 'the', 'problem')
    (8, 0, 14, 3)
    (Connector(sent=1, start=0, end=1, text='however', cls='adversative', kind='primary'),
     Connector(sent=2, start=0, end=3, text='in other words', cls='reformulative', kind='secondary'),
     Connector(sent=2, start=10, end=11, text='because', cls='causal', kind='primary'),
     Connector(sent=3, start=0, end=3, text='as a result', cls='causal', kind='secondary'))
    {'as a result': 1, 'because': 1, 'however': 1, 'in other words': 1}
    ```

## Metrics

--8<-- "stats/cohesion_stats.md:CohesionStats-metrics"

The functions of the overlaps, the givenness and the repetitions are on the [page of the core](https://sergeyshk.github.io/anyTS/stats/cohesion_stats/) and in `anyts.cohesion_stats`; `calc_forward_overlap` is in `ents.cohesion_stats` too.

The medians by genre in the treebank [UD English GUM](https://github.com/UniversalDependencies/UD_English-GUM), by its own annotation; the median text of a genre has from 550 words (news) to 920 (conversation):

| Genre | `content_overlap_adjacent` | `p_given` | `p_pronouns` | `temporal_cohesion` | `connectors` | `connectors_inter` | `connectors_causal` |
| :---- | -----: | -----: | -----: | -----: | -----: | -----: | -----: |
| Conversation | 0.14 | 0.54 | 0.20 | 0.80 | 53.69 | 17.76 | 8.70 |
| Fiction | 0.25 | 0.30 | 0.14 | 0.82 | 56.47 | 6.19 | 1.77 |
| Interviews | 0.38 | 0.42 | 0.11 | 0.79 | 51.08 | 4.37 | 5.16 |
| How-to guides | 0.51 | 0.47 | 0.10 | 0.88 | 57.49 | 3.19 | 3.51 |
| News | 0.60 | 0.39 | 0.04 | 0.75 | 38.65 | 0.54 | 2.09 |
| Academic | 0.64 | 0.43 | 0.04 | 0.82 | 53.44 | 7.20 | 3.53 |

<div class="metric-card" markdown>

### Binary overlap { #overlap }

`noun_overlap_adjacent` · `noun_overlap_all` · `argument_overlap_adjacent` · `argument_overlap_all` · `content_overlap_adjacent` · `content_overlap_all` · [Coh-Metrix](https://doi.org/10.1017/CBO9780511894664)
{ .metric-meta }

The binary overlap of Coh-Metrix (CRFNO1, CRFAO1, CRFSO1 over the adjacent pairs, CRFNOa, CRFAOa, CRFSOa over all of them): the share of the pairs of sentences that share the lemma of at least one noun, argument or content word; `nan` for a text shorter than two sentences.

$$
\frac{\textrm{Number of pairs sharing a lemma}}{\textrm{Number of pairs}}
$$

</div>

<div class="metric-card" markdown>

### Proportional overlap { #proportional_overlap }

`content_overlap_prop_adjacent` · `content_overlap_prop_all` · [Coh-Metrix](https://doi.org/10.1017/CBO9780511894664)
{ .metric-meta }

The proportional overlap of Coh-Metrix (CRFCWO1, CRFCWOa): the Dice coefficient of the sets of the lemmas of the content words $A$ and $B$ of two sentences, averaged over the adjacent pairs or over all of them, 0 for two sentences without content words; `nan` for a text shorter than two sentences.

$$
\frac{1}{\textrm{Number of pairs}} \sum_{(A, B)} \frac{2 \times |A \cap B|}{|A| + |B|}
$$

</div>

<div class="metric-card" markdown>

### Overlap with the next sentences and paragraphs { #forward_overlap }

`noun_overlap_2_sent` · `argument_overlap_2_sent` · `content_overlap_2_sent` · `noun_overlap_para` · `argument_overlap_para` · `content_overlap_para` · [TAACO](https://doi.org/10.3758/s13428-015-0651-7)
{ .metric-meta }

--8<-- "stats/cohesion_stats.md:CohesionStats-forward_overlap"

--8<-- "stats/cohesion_stats.md:calc_forward_overlap"

=== "Code"

    ``` python
    from ents.cohesion_stats import calc_forward_overlap

    calc_forward_overlap([{"cat", "window"}, {"bird"}, {"cat"}], span=2)
    paragraphs = CohesionStats(
        "The cat was at the window. It was watching the birds.\n"
        "The birds flew away and the cat fell asleep. Tomorrow the cat will be back."
    )
    paragraphs.n_paragraphs, paragraphs.noun_overlap_para, paragraphs.content_overlap_para
    ```

=== "Result"

    ```
    0.5
    (2, 0.6666666666666666, 0.5)
    ```

</div>

<div class="metric-card" markdown>

### Pronouns and demonstratives { #pronouns }

`p_pronouns` · `pronoun_noun_ratio` · `p_demonstratives`
{ .metric-meta }

The shares of the pronouns and of the demonstratives among the words and the ratio of the pronouns to the nouns, by the table of the words above.

</div>

<div class="metric-card" markdown>

### Givenness { #given }

`p_given`
{ .metric-meta }

The share of the content words whose lemma was used before in the text, the current sentence included; the first occurrence of a lemma is new. It grows with the length of a text, so only texts of a similar length compare.

$$
\frac{\textrm{Number of given content words}}{\textrm{Number of content words}}
$$

</div>

<div class="metric-card" markdown>

### Temporal cohesion { #temporal_cohesion }

`tense_repetition` · `aspect_repetition` · `temporal_cohesion` · [Coh-Metrix](https://doi.org/10.1017/CBO9780511894664)
{ .metric-meta }

The repetition of the tense and of the aspect of Coh-Metrix (SMTEMP): every sentence gets the most frequent tense and the most frequent aspect of its finite predicates, the first of the equally frequent, and the metric is the share of the adjacent pairs of sentences with the same value; a pair where one of the sentences has none is skipped, and without a single pair the value is `nan`.

$$
\frac{\textrm{Number of pairs with the same dominant value}}{\textrm{Number of pairs with the feature}}
$$

The tense is present, past or future (`will`, `shall`), the aspect simple, progressive (`is reading`), perfect (`has read`) or perfect progressive (`has been reading`), by the [first word of the predicate and its auxiliaries](#token_info). `mood_repetition` is an attribute outside `get_stats`.

</div>

<div class="metric-card" markdown>

### Connectors { #connectors }

`connectors` · `connectors_inter` · `connectors_intra` · `connectors_<class>` · `connectors_primary` · `connectors_secondary`
{ .metric-meta }

--8<-- "stats/cohesion_stats.md:CohesionStats-connectors"

The subordinators of English are the one-word connectors tagged `SCONJ` or `ADP` (`if`, `although`, `despite`), `when` and the phrases of `CONNECTOR_SUBORDINATORS` (`as soon as`, `because of`, `in order to`). `because` and `so` opening a sentence link it to the one before (`CONNECTOR_PARCELLATION`), though a clause with `because` may also stand before the main one, and so do the phrases with `this` and `that` (`because of this`, `after that`).

``` {.python .signature}
load_connectors()
```

The dictionary of the connectors, the file `ents/resources/connectors.tsv`: 293 connectors with their class of `CONNECTOR_CLASSES` and their kind of `CONNECTOR_KINDS` of `ents.constants`. The classes are the causal, adversative, temporal and additive connectives of Coh-Metrix with the concessive, conditional and reformulative ones added. It is read-only; a dictionary of your own goes to the parameter `connectors`.

| Class | Key | Examples |
| :---- | :-- | :------- |
| Causal | `causal` | because, so, therefore, as a result |
| Adversative | `adversative` | but, however, on the other hand, instead of |
| Concessive | `concessive` | although, even if, despite, nevertheless |
| Temporal | `temporal` | when, then, after, in the meantime |
| Additive, `firstly`, `secondly` and `thirdly` included | `additive` | and, also, moreover, first of all |
| Conditional | `conditional` | if, unless, as long as, otherwise |
| Reformulative, the examples included | `reformulative` | that is, in other words, for example, in fact |

The primary connectors are conjunctions, conjunctive phrases and adverbs (`because`, `as soon as`, `however`), the secondary ones the other phrases (`as a result`, `for example`). A connector has one class whatever its meaning in the sentence: `since` is causal, `while` temporal. `and` counts in every coordination, of phrases too, as in Coh-Metrix. `or`, `as` and a preposition before a form in `-ing` (`by doing`) are not in the dictionary.

=== "Code"

    ``` python
    from ents.cohesion_stats import load_connectors

    connectors = load_connectors()
    len(connectors), connectors["however"], connectors["as a result"]
    ```

=== "Result"

    ```
    (293, ('adversative', 'primary'), ('causal', 'secondary'))
    ```

</div>

## Accuracy of the connectors { #accuracy }

The connectors of the texts of the test part of GUM, given as plain strings, against its 909 explicit connectives annotated in the manner of the Penn Discourse Treebank:

| Measure | % |
| :------ | --: |
| Connectives found | 88 |
| Connectors that are connectives there, without `and` | 81 |
| The same class, adversative and concessive taken together, without `and` | 92 |

Most of the connectives missed are `as`, `or` and prepositions before a form in `-ing`; most of the other connectors are `so` that opens a turn of a conversation, join phrases (`such as`, `due to`, `as well as`) or are adverbs like `too`, which the annotation leaves out.

## Methods

`get_stats`, `to_dataframe`, [`by_parts`](basic_stats.md#by_parts) by lines and paragraphs, `print_stats` and `describe` are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core; the cohesion statistics have no scales, so `describe` gives `None`.

=== "Code"

    ``` python
    stats = cs.get_stats()
    stats["noun_overlap_adjacent"], stats["p_given"], stats["connectors"]
    ```

=== "Result"

    ```
    (0.3333333333333333, 0.21428571428571427, 117.6470588235294)
    ```

## Connector matcher { #EnglishConnectorMatcher }

``` {.python .signature}
EnglishConnectorMatcher(connectors)
```

--8<-- "stats/cohesion_stats.md:ConnectorMatcher"

The class sets the rules of English in the matcher of the core: the parts of speech of a connector (`CONNECTOR_POS`, `CONNECTOR_POS_EXTRA`), the words around it that make it a part of another phrase - `and so on`, `as if`, `What if`, `because of this rain` - and the adverbs that link only at the start of a clause (`Still, he left`, but not `he is still here`).

--8<-- "stats/cohesion_stats.md:ConnectorMatcher-find"

--8<-- "stats/cohesion_stats.md:ConnectorMatcher-is_subordinator"

=== "Code"

    ``` python
    from ents.cohesion_stats import EnglishConnectorMatcher

    matcher = EnglishConnectorMatcher(connectors)
    matcher.find(["He", "is", "still", "here"])
    found = matcher.find(["Because", "of", "the", "rain", "he", "left"])
    found, matcher.is_subordinator(found[0])
    ```

=== "Result"

    ```
    []
    ([Connector(sent=0, start=0, end=2, text='because of', cls='causal', kind='secondary')],
     True)
    ```

## Connector search { #find_connectors }

``` {.python .signature}
find_connectors(words, *, connectors=None, sent_index=0, pos=None, breaks=None, blocked=None)
```

The connectors of a sentence by the `find` of `EnglishConnectorMatcher` over the dictionary `connectors`, that of `load_connectors` by default; the other parameters and the errors are those of `find`. The words are the tokens of a text, a contraction one word (`that's`). With a dictionary of your own a matcher is built on every call, so over many sentences build it once.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `connectors` | `dict[str, tuple[str, str]]` | `None` | Class and kind by connector |

=== "Code"

    ``` python
    from ents.cohesion_stats import find_connectors

    find_connectors(["In", "fact", "he", "left"])
    find_connectors(["after", "the", "war"], pos=["ADP", "DET", "NOUN"])
    find_connectors(["I", "wonder", "if", "he", "came"], blocked={2})
    ```

=== "Result"

    ```
    [Connector(sent=0, start=0, end=2, text='in fact', cls='reformulative', kind='secondary')]
    []
    []
    ```

## Blocked connectors { #is_connector_blocked }

``` {.python .signature}
is_connector_blocked(word)
```

Checks whether a word of the tree opens no connector by its place in the tree: `if` of an indirect question (`I wonder if he came`), `when` of a direct question or a relative clause (`the day when he came`), an adverb that modifies the next word (`so good`, `too late`, `however hard`), `so` inside a clause or for a whole one (`I think so`, `it so happened`, `so did I`), `thus` after its verb (`he spoke thus`), `then` after a preposition (`before then`) and in `now and then`, `indeed` after a word at the end of a phrase (`very well indeed`). The rules of the parts of speech work in a `Document` without a tree too: `once`, `since`, `before` and `after` as adverbs (`once a day`), `yet` of time (`not yet`, `as yet`), `soon after` and `shortly after` before a phrase or a clause (`soon after the war`), `due to` before an infinitive (`due to arrive`), `so to speak`, `given that` and the like before a noun (`given that book`), `that is` that opens a clause (`that is a dog`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

=== "Code"

    ``` python
    from ents import parse_document
    from ents.cohesion_stats import is_connector_blocked
    from ents.utils import get_tree

    words = get_tree(parse_document("I don't know if he came. If he comes, call me.")).words
    [is_connector_blocked(word) for word in words if word.form.lower() == "if"]
    ```

=== "Result"

    ```
    [True, False]
    ```

## Word features { #token_info }

``` {.python .signature}
token_info(word)
```

The features of a word of the tree for the cohesion statistics, a `WordInfo` named tuple: `lemma` in lower case, `noun`, `pronoun`, `demonstrative`, `argument`, `content` by the table above, `tense` (`Pres`, `Past`, `Fut`) and `aspect` (`Simp`, `Prog`, `Perf`, `PerfProg`). The tense and the aspect of a predicate are those of its finite word, the first auxiliary or the verb itself, `None` for the other words; a modal verb has an aspect and no tense.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

=== "Code"

    ``` python
    from ents.cohesion_stats import token_info

    words = get_tree(parse_document("My sister has been reading this book.")).words
    token_info(words[2])
    token_info(words[5])
    ```

=== "Result"

    ```
    WordInfo(lemma='have', noun=False, pronoun=False, demonstrative=False, argument=False, content=False, tense='Pres', aspect='PerfProg')
    WordInfo(lemma='this', noun=False, pronoun=True, demonstrative=True, argument=False, content=False, tense=None, aspect=None)
    ```
