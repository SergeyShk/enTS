# Syntactic statistics

``` {.python .signature}
SyntaxStats(source)
```

The syntactic statistics of a text by its dependency tree: the measures of the tree and of the syntactic constructions. The source is a string or a `Document` of [anySeg](https://github.com/SergeyShk/anySeg): a string and a `Document` without a dependency parse are parsed by [`parse_document`](../document.md#parse_document), and a `Document` with a parse is read as it is and must carry the parts of speech and the lemmas. The nodes of the tree are the words of Universal Dependencies with a letter or a digit, so the words of a contraction and of a possessive are counted apart (`don't` - `do`, `n't`), and the distances are counted in positions of words.

Raises:

- `SourceTypeError` - a source that is neither a string nor a `Document`;
- `SourceError` - a source without words; a `Document` with a dependency parse but without the parts of speech or the lemmas.

The class extends the `SyntaxStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/syntax_stats/) core with the English rules of the clauses, the passive, the infinitives and the split predicates, and with metrics of its own: the chains of `of`, the noun strings, the gerund clauses, the passive with `get`, the infinitives with `to` and the phrasal verbs. The [accuracy](#accuracy) of the statistics is that of the parse.

=== "Code"

    ``` python
    from ents import SyntaxStats

    text = (
        "The review of the accounts of the agency was carried out by the committee. "
        "The report, published in 2019, says that the data protection rules got changed "
        "without asking the clients, who want to find out why."
    )
    ss = SyntaxStats(text)
    ss.print_stats()
    ```

=== "Result"

    ```
                             Statistic                         |  Value
    ----------------------------------------------------------------------
    Mean dependency distance                                   |   2.14
    Standard deviation of the dependency distance              |   1.73
    Mean of the longest dependencies of the sentences          |   7.50
    Share of adjacent dependencies                             |   0.49
    Depth of the dependency tree                               |   5.00
    Leaves per sentence                                        |  10.50
    Subtrees per sentence                                      |   8.00
    Mean of the nodes per leaf of the sentences                |   1.74
    Mean number of words before the root of a sentence         |   7.00
    Valency of the finite verbs                                |   2.50
    Coordination chains per sentence                           |   0.00
    Mean length of a coordination chain                        |   nan
    Clauses per sentence                                       |   2.50
    Mean length of a clause (words)                            |   7.40
    Subordinate clauses per sentence                           |   1.00
    Share of sentences with a subordinate clause               |   0.50
    Infinitive clauses per sentence                            |   0.50
    T-units per sentence                                       |   1.00
    Mean length of a T-unit (words)                            |  18.50
    Clauses per T-unit                                         |   2.00
    Share of T-units with a subordinate clause                 |   0.50
    Verb phrases per T-unit                                    |   3.00
    Coordinate phrases per clause                              |   0.00
    Complex nominals per clause                                |   1.25
    Modifiers per noun phrase                                  |   1.22
    Prepositional chains per sentence                          |   0.50
    Maximum length of a prepositional chain                    |    2
    Chains of of per sentence                                  |   0.50
    Maximum length of a chain of of                            |    2
    Noun strings per sentence                                  |   0.50
    Maximum length of a noun string (nouns)                    |    3
    Participial clauses per sentence                           |   0.50
    Mean length of a participial clause (words)                |   3.00
    Gerund clauses per sentence                                |   0.50
    Mean length of a gerund clause (words)                     |  10.00
    Share of passive forms among the verbs                     |   0.29
    Share of agentless forms among the passive ones            |   0.50
    Passives with get per sentence                             |   0.50
    Infinitives per sentence                                   |   0.50
    Infinitives with to per sentence                           |   0.50
    Phrasal verbs per sentence                                 |   1.00
    Words of negation per sentence                             |   0.00
    Split predicates per sentence                              |   0.50
    Share of nominal subjects before their head                |   1.00
    Share of nominal objects before their head                 |   0.00
    Edit distance of the parts of speech of adjacent sentences |   0.61
    Syntactic similarity of adjacent sentences                 |   0.23
    Ratio of nouns to verbs                                    |   1.29
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` | - | Data source: a text, or a `Document` with or without a dependency parse |

## Attributes

--8<-- "stats/syntax_stats.md:SyntaxStats-attributes"

enTS adds the counts of its constructions:

| Attribute | Type | Description |
| :-------- | :--- | :---------- |
| `n_of_chains`, `n_noun_strings` | `int` | Numbers of the chains of `of` and of the noun strings |
| `n_gerund_clauses` | `int` | Number of the gerund clauses |
| `n_get_passives` | `int` | Number of the passives with `get` |
| `n_to_infinitives` | `int` | Number of the infinitives with `to` |
| `n_phrasal_verbs`, `phrasal_verbs` | `int`, `tuple[str]` | Number of the phrasal verbs and the verbs, the lemma and the particle |

=== "Code"

    ``` python
    ss.n_clauses, ss.n_nouns, ss.n_verbs
    ss.phrasal_verbs, ss.split_predicates
    ss.c_children
    [word.form for word in ss.sents[0]]
    ```

=== "Result"

    ```
    (5, 9, 7)
    (('carry out', 'find out'), ('carried review',))
    {0: 21, 1: 3, 2: 9, 3: 2, 4: 2}
    ['The',
     'review',
     'of',
     'the',
     'accounts',
     'of',
     'the',
     'agency',
     'was',
     'carried',
     'out',
     'by',
     'the',
     'committee']
    ```

## Metrics

Every metric is an attribute of the object, and `get_stats` gives the metrics of the table. The measures of a sentence (the longest dependency, the depth, the nodes per leaf) are averaged over the sentences; the constructions are given per sentence.

| Metric | Measures | Range | Higher means |
| :----- | :------- | :---- | :----------- |
| [`mean_dependency_distance`](#dependency_distances) | Mean distance between a word and its head | 1 and above, `nan` without dependencies | Harder to process |
| [`std_dependency_distance`](#dependency_distances) | Standard deviation of the dependency distance | 0 and above, `nan` without dependencies | Less even distances |
| [`max_dependency_distance`](#dependency_distances) | Mean of the longest dependencies of the sentences that have dependencies | 1 and above, `nan` without dependencies | Longer longest dependencies |
| [`p_adjacent_dependencies`](#dependency_distances) | Share of the dependencies of length 1 | 0-1, `nan` without dependencies | More links between neighbours |
| [`tree_depth`](#tree_depth) | Mean depth of the tree of a sentence | 0 and above | Deeper embedding |
| [`leaves_per_sent`](#leaves) | Leaves per sentence | 0 and above | Longer or flatter sentences |
| [`subtrees_per_sent`](#leaves) | Subtrees per sentence | 0 and above | More phrases in a sentence |
| [`nodes_per_leaf`](#leaves) | Mean over the sentences of the words per leaf | 1 and above, `nan` for a sentence without leaves | Longer branches |
| [`words_before_root`](#words_before_root) | Mean number of the words before the root of a sentence | 0 and above, `nan` without a root among the words | A later main predicate |
| [`verb_valency`](#valency) | Mean number of the dependents of a finite predicate | 0 and above, `nan` without finite predicates | More dependents of a verb |
| [`coordination_chains_per_sent`](#coordination_chains) | Coordination chains per sentence | 0 and above | More coordination |
| [`mean_coordination_chain_len`](#coordination_chains) | Mean length of a coordination chain in words | 2 and above, `nan` without chains | Longer enumerations |
| [`clauses_per_sent`](#clauses) | Clauses per sentence | 0 and above | More clauses in a sentence |
| [`mean_clause_len`](#clauses) | Mean length of a clause in words | 1 and above, `nan` without clauses | Longer clauses |
| [`subordinate_clauses_per_sent`](#subordinate_clauses) | Subordinate clauses per sentence | 0 and above | More subordination |
| [`p_complex_sents`](#subordinate_clauses) | Share of the sentences with a subordinate clause | 0-1 | More complex sentences |
| [`infinitive_clauses_per_sent`](#infinitive_clauses) | Infinitive clauses per sentence | 0 and above | More infinitive clauses |
| [`t_units_per_sent`](#l2sca) | T-units per sentence (T/S) | 0 and above | More main clauses in a sentence |
| [`mean_t_unit_len`](#l2sca) | Mean length of a T-unit in words (MLT) | 1 and above, `nan` without T-units | Longer T-units |
| [`clauses_per_t_unit`](#l2sca) | Clauses per T-unit (C/T) | 1 and above, `nan` without T-units | More subordination |
| [`p_complex_t_units`](#l2sca) | Share of the T-units with a subordinate clause (CT/T) | 0-1, `nan` without T-units | More complex T-units |
| [`verb_phrases_per_t_unit`](#l2sca) | Verb phrases per T-unit (VP/T) | 0 and above, `nan` without T-units | More verb phrases |
| [`coordinate_phrases_per_clause`](#l2sca) | Coordinate phrases per clause (CP/C) | 0 and above, `nan` without clauses | More phrasal coordination |
| [`complex_nominals_per_clause`](#l2sca) | Complex nominals per clause (CN/C) | 0 and above, `nan` without clauses | Denser noun phrases |
| [`modifiers_per_noun`](#noun_modifiers) | Mean number of the modifiers of a noun | 0 and above, `nan` without nouns | Heavier noun phrases |
| [`prep_chains_per_sent`](#prep_chains) | Chains of nested complements with a preposition per sentence | 0 and above | More nested complements |
| [`max_prep_chain_len`](#prep_chains) | Length of the longest prepositional chain | 0, or 2 and above | Longer chains |
| [`of_chains_per_sent`](#of_chains) | Chains of `of` per sentence | 0 and above | More nominal style |
| [`max_of_chain_len`](#of_chains) | Length of the longest chain of `of` | 0, or 2 and above | A longer chain |
| [`noun_strings_per_sent`](#noun_strings) | Noun strings per sentence | 0 and above | More noun strings |
| [`max_noun_string_len`](#noun_strings) | Number of the nouns in the longest noun string | 0, or 3 and above | A longer string |
| [`participle_clauses_per_sent`](#participle_clauses) | Participial clauses per sentence | 0 and above | More participial clauses |
| [`mean_participle_clause_len`](#participle_clauses) | Mean length of a participial clause in words | 1 and above, `nan` without participial clauses | Longer participial clauses |
| [`gerund_clauses_per_sent`](#participle_clauses) | Gerund clauses per sentence | 0 and above | More gerund clauses |
| [`mean_gerund_clause_len`](#participle_clauses) | Mean length of a gerund clause in words | 2 and above, `nan` without gerund clauses | Longer gerund clauses |
| [`p_passive`](#passive) | Share of the passive forms among the verb forms | 0-1, `nan` without verb forms | More passive |
| [`p_agentless_passive`](#passive) | Share of the forms with no agent among the passive ones | 0-1, `nan` without passive forms | More passive without an agent |
| [`get_passives_per_sent`](#passive) | Passives with `get` per sentence | 0 and above | More informal passive |
| [`infinitives_per_sent`](#infinitives) | Infinitives per sentence | 0 and above | More infinitives |
| [`to_infinitives_per_sent`](#infinitives) | Infinitives with `to` per sentence | 0 and above | More infinitives with `to` |
| [`phrasal_verbs_per_sent`](#infinitives) | Phrasal verbs per sentence | 0 and above | More phrasal verbs |
| [`negations_per_sent`](#constructions) | Words of negation per sentence | 0 and above | More negation |
| [`split_predicates_per_sent`](#constructions) | Split predicates per sentence | 0 and above | More split predicates |
| [`p_preverbal_subjects`](#word_order) | Share of the nominal subjects before their head | 0-1, `nan` without nominal subjects | Fewer inverted subjects |
| [`p_preverbal_objects`](#word_order) | Share of the nominal direct objects before their head | 0-1, `nan` without nominal objects | More fronted objects |
| [`pos_edit_distance`](#similarity) | Mean edit distance of the parts of speech of adjacent sentences over the longer one | 0-1, `nan` for one sentence | Less alike sentences |
| [`syntax_similarity`](#similarity) | Mean similarity of the dependency triples of adjacent sentences | 0-1, `nan` for one sentence | More alike sentences |
| [`noun_verb_ratio`](#noun_verb_ratio) | Ratio of the nouns to the verb forms | 0 and above, `nan` without verb forms | A more nominal style |

The functions of the cards are imported from `ents.syntax_stats`; those of the measures of the tree are on the [anyTS page](https://sergeyshk.github.io/anyTS/stats/syntax_stats/). A word is a `TreeWord` of [`get_tree`](../document.md#get_tree).

The medians by genre in the treebank [UD English GUM](https://github.com/UniversalDependencies/UD_English-GUM), by its own annotation:

| Genre | `mean_dependency_distance` | `mean_t_unit_len` | `clauses_per_t_unit` | `complex_nominals_per_clause` | `p_passive` | `phrasal_verbs_per_sent` | `noun_verb_ratio` |
| :---- | -----: | -----: | -----: | -----: | -----: | -----: | -----: |
| Conversation | 2.38 | 5.84 | 1.23 | 0.31 | 0.02 | 0.06 | 0.92 |
| Fiction | 2.55 | 11.27 | 1.56 | 1.05 | 0.02 | 0.09 | 1.51 |
| Interviews | 2.56 | 13.00 | 1.48 | 0.99 | 0.05 | 0.04 | 2.00 |
| How-to guides | 2.48 | 12.35 | 1.44 | 0.86 | 0.04 | 0.08 | 1.51 |
| News | 2.62 | 18.85 | 1.61 | 1.69 | 0.11 | 0.04 | 3.12 |
| Academic | 2.78 | 21.92 | 1.52 | 2.38 | 0.14 | 0.02 | 3.01 |

<div class="metric-card" markdown>

### Dependency distance { #dependency_distances }

`mean_dependency_distance` · `std_dependency_distance` · `max_dependency_distance` · `p_adjacent_dependencies`
{ .metric-meta }

The dependency distance (Liu 2008) is the distance between a word and its head in positions of words, punctuation left out; the head of a sentence has none. `max_dependency_distance` is the mean of the longest distance of every sentence that has one, and `p_adjacent_dependencies` the share of the distances of 1. One-word sentences enter none of the metrics.

</div>

<div class="metric-card" markdown>

### Tree depth { #tree_depth }

`tree_depth`
{ .metric-meta }

The longest path from the head of a sentence to a leaf, in relations between words, 0 for a sentence of one word; the metric is its mean over the sentences.

</div>

<div class="metric-card" markdown>

### Leaves and subtrees { #leaves }

`leaves_per_sent` · `subtrees_per_sent` · `nodes_per_leaf`
{ .metric-meta }

--8<-- "stats/syntax_stats.md:SyntaxStats-leaves"

</div>

<div class="metric-card" markdown>

### Words before the root { #words_before_root }

`words_before_root` · [Coh-Metrix](https://doi.org/10.1017/CBO9780511894664)
{ .metric-meta }

--8<-- "stats/syntax_stats.md:SyntaxStats-words_before_root"

</div>

<div class="metric-card" markdown>

### Verb forms { #verb_form }

``` {.python .signature}
verb_form(word)
```

The form of a word by the rules the constructions below are counted by: `Fin`, `Inf`, `Ger`, `Part` or an empty string. Universal Dependencies tells a gerund from a participle by the relation of the word alone, so enTS reads every form in `-ing` by its place in the sentence: a gerund is a subject, a complement of a verb without an object or a form after a preposition (`reading books is fun`, `enjoys reading books`, `thanks for reading it`), and any other one is a participle (`a man reading a book`, `saw him reading it`, `while reading it`), as one with an auxiliary is (`is reading`). A form that shares the auxiliary of the verb before it is finite with it (`will go and see`, `was built and sold`).

``` {.python .signature}
predicate_form(word)
```

The form of a predicate, that of its auxiliaries or its copula if there are any: `will go`, `has gone`, `doesn't know` and `is tall` are finite, `to have gone` is an infinitive, `being tall` a gerund or a participle.

``` {.python .signature}
is_predicate(word)
```

Checks whether a word can be the predicate of its clause: a verb, an auxiliary, or a word with a subject or a copula of its own.

``` {.python .signature}
is_participle(word)
```

Checks whether a word has the feature `VerbForm=Part`; a participle that the annotation takes for an adjective (`a broken window`) has none.

``` {.python .signature}
is_gerund(word)
```

Checks whether the form of a word by `verb_form` is `Ger`. The annotation gives most gerunds the feature `VerbForm=Part`, so `is_participle` is true for them too.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

=== "Code"

    ``` python
    from ents import parse_document
    from ents.syntax_stats import predicate_form, verb_form
    from ents.utils import get_tree

    words = get_tree(parse_document("He will sit and read books about people living there.")).words
    [(word.form, verb_form(word), predicate_form(word)) for word in words if verb_form(word)]
    ```

=== "Result"

    ```
    [('will', 'Fin', 'Fin'),
     ('sit', 'Inf', 'Fin'),
     ('read', 'Fin', 'Fin'),
     ('living', 'Part', 'Part')]
    ```

</div>

<div class="metric-card" markdown>

### Valency of the finite predicates { #valency }

`verb_valency`
{ .metric-meta }

The mean valency (`calc_valency`) of the verbs whose predicate is finite (`predicate_form`), without their auxiliaries: `She has never seen the sea` gives 3.

--8<-- "stats/syntax_stats.md:calc_valency"

</div>

<div class="metric-card" markdown>

### Coordination chains { #coordination_chains }

`coordination_chains_per_sent` · `mean_coordination_chain_len`
{ .metric-meta }

A coordination chain is a group of words linked by `conj`: `apples, pears and plums` is one chain of three. A nested coordination is one chain too; the length of a chain is the number of its words.

</div>

<div class="metric-card" markdown>

### Clauses { #clauses }

`clauses_per_sent` · `mean_clause_len`
{ .metric-meta }

``` {.python .signature}
is_clause_head(word)
```

Checks whether a word heads a clause: the head of the sentence, a finite predicate of a complement, adverbial, relative or parenthetical clause, a coordinated predicate, or an infinitive with a clause of its own (`wants to go`, `asked him to go`). A participial and a gerund clause are counted apart, and an infinitive that modifies a noun (`the wish to go`) or makes one predicate with the word before it (`is_infinitive_periphrasis`) heads none.

``` {.python .signature}
is_infinitive_clause(word)
```

Checks whether an infinitive under `xcomp` heads a clause of its own: `wants to go`, but not `has to go`.

``` {.python .signature}
is_infinitive_periphrasis(word)
```

Checks whether an infinitive with `to` makes one predicate with its head, a word of `INFINITIVE_PERIPHRASES`: the marginal modals (`has to go`, `needs to go`, `used to go`), the semi-auxiliaries (`is going to go`, `is able to go`, `is supposed to go`) and the catenative verbs of *A Comprehensive Grammar of the English Language* (Quirk et al. 1985; `seems to go`, `failed to go`), and the verbs of a phase (`began to go`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

The mean length of a clause is the number of the words over the number of the clauses.

</div>

<div class="metric-card" markdown>

### Subordinate clauses { #subordinate_clauses }

`subordinate_clauses_per_sent` · `p_complex_sents`
{ .metric-meta }

``` {.python .signature}
is_subordinate_clause_head(word)
```

Checks whether a word heads a subordinate clause: a clause head whose predicate is no infinitive, of a complement, adverbial, relative or subject clause, or of a clause with a conjunction of `SUBORDINATING_MARKS` (`because`, `although`, `so that`). Direct speech with a verb of speaking (`"I am tired," said John`) is a complement clause too. `p_complex_sents` is the share of the sentences with at least one subordinate clause.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

=== "Code"

    ``` python
    from ents.syntax_stats import is_clause_head, is_subordinate_clause_head

    document = parse_document("He wants to leave, but he has to stay because it is late.")
    words = get_tree(document).words
    [word.form for word in words if is_clause_head(word)]
    [word.form for word in words if is_subordinate_clause_head(word)]
    ```

=== "Result"

    ```
    ['wants', 'leave', 'has', 'late']
    ['late']
    ```

</div>

<div class="metric-card" markdown>

### Infinitive clauses { #infinitive_clauses }

`infinitive_clauses_per_sent`
{ .metric-meta }

``` {.python .signature}
is_infinitive_clause_head(word)
```

Checks whether a word heads an infinitive clause: a clause head whose own predicate is an infinitive (`wants to go`, `made him laugh`, `came to help`, `it is hard to say`). These clauses are among the clauses, but not among the subordinate ones.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

</div>

<div class="metric-card" markdown>

### Production units of L2SCA { #l2sca }

`t_units_per_sent` · `mean_t_unit_len` · `clauses_per_t_unit` · `p_complex_t_units` · `verb_phrases_per_t_unit` · `coordinate_phrases_per_clause` · `complex_nominals_per_clause` · [Lu 2010](https://doi.org/10.1075/ijcl.15.4.02lu)
{ .metric-meta }

--8<-- "stats/syntax_stats.md:SyntaxStats-l2sca"

</div>

<div class="metric-card" markdown>

### Modifiers of a noun { #noun_modifiers }

`modifiers_per_noun`
{ .metric-meta }

The mean number of the determiners, adjectives, numerals, complements and clauses that depend on a noun (`count_noun_modifiers` of the [core](https://sergeyshk.github.io/anyTS/stats/syntax_stats/#noun_modifiers)): `the new house of my father` gives `house` three, `the`, `new` and `father`. A noun before a noun (`data protection`) is no modifier here; such nouns are counted by the [noun strings](#noun_strings).

</div>

<div class="metric-card" markdown>

### Prepositional chains { #prep_chains }

`prep_chains_per_sent` · `max_prep_chain_len` · [Profiling-UD](https://aclanthology.org/2020.lrec-1.883/)
{ .metric-meta }

--8<-- "stats/syntax_stats.md:SyntaxStats-prep_chains"

</div>

<div class="metric-card" markdown>

### Chains of of { #of_chains }

`of_chains_per_sent` · `max_of_chain_len`
{ .metric-meta }

``` {.python .signature}
calc_of_chains(words)
```

The lengths of the chains of two or more nested complements with `of`, a mark of the nominal style: `the review of the accounts of the agency` is a chain of 2, and a single complement (`the use of water`) is none.

``` {.python .signature}
is_of_modifier(word)
```

Checks whether a word is a complement of a noun introduced by `of`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `words` | `list[TreeWord]` | - | Words of the tree (`calc_of_chains`) |
| `word` | `TreeWord` | - | Word of the tree (`is_of_modifier`) |

</div>

<div class="metric-card" markdown>

### Noun strings { #noun_strings }

`noun_strings_per_sent` · `max_noun_string_len` · [Plain language guide](https://digital.gov/guides/plain-language/writing/style#avoid-noun-strings)
{ .metric-meta }

``` {.python .signature}
calc_noun_strings(words)
```

The lengths of the noun strings: a common noun with two or more nouns before it that modify it or each other, which the guides to plain language advise to take apart (`mine worker safety procedures`). The length is the number of the nouns.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `words` | `list[TreeWord]` | - | Words of the tree |

=== "Code"

    ``` python
    from ents.syntax_stats import calc_noun_strings, calc_of_chains

    document = parse_document(
        "The growth of the efficiency of the use of resources changed the mine worker safety procedures."
    )
    words = get_tree(document).words
    calc_of_chains(words), calc_noun_strings(words)
    ```

=== "Result"

    ```
    ([3], [4])
    ```

</div>

<div class="metric-card" markdown>

### Participial and gerund clauses { #participle_clauses }

`participle_clauses_per_sent` · `mean_participle_clause_len` · `gerund_clauses_per_sent` · `mean_gerund_clause_len`
{ .metric-meta }

``` {.python .signature}
is_participle_clause(word)
```

Checks whether a word heads a participial clause: a participle ([`verb_form`](#verb_form)) with words of its own that is neither a part of a finite predicate nor an attribute before its noun (`a well-known writer`) - `the house built by the workers`, `a man reading a book`, `having read the book, he left`.

``` {.python .signature}
is_gerund_clause(word)
```

Checks whether a word heads a gerund clause: a gerund with words of its own besides the preposition - `reading books is fun`, `thanks for being patient`, but not `thanks for reading`. A gerund after a verb of a phase (`keep reading books`; `GERUND_PERIPHRASIS_VERBS`) and those coordinated with it make one predicate with the verb.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

The length of a clause is the number of the words of the phrase of its head (`phrase_len`), so each of the coordinated clauses counts alone.

=== "Code"

    ``` python
    from ents.syntax_stats import is_gerund_clause, is_participle_clause, phrase_len

    document = parse_document(
        "Having eaten his lunch, he thanked the man sitting next to him. "
        "Keeping old books takes a lot of space."
    )
    words = get_tree(document).words
    [(word.form, phrase_len(word)) for word in words if is_participle_clause(word)]
    [(word.form, phrase_len(word)) for word in words if is_gerund_clause(word)]
    ```

=== "Result"

    ```
    [('eaten', 4), ('sitting', 4)]
    [('Keeping', 3)]
    ```

</div>

<div class="metric-card" markdown>

### Passive { #passive }

`p_passive` · `p_agentless_passive` · `get_passives_per_sent`
{ .metric-meta }

``` {.python .signature}
is_passive(word)
```

Checks whether a word is a passive verb form: a verb with the auxiliary `be` or `get` of the passive, its own or that of the verb it is coordinated to (`was built and sold`, `got fired`), or one with a passive subject alone (`suspect arrested` in a headline). A participle that modifies a noun (`the house built by the workers`) is a participial clause instead, and one tagged as an adjective (`I was tired`) is a nominal predicate.

``` {.python .signature}
is_agentless(word)
```

Checks whether a word is a passive form with no agent: `the house was built`, but not `the house was built by the workers`.

``` {.python .signature}
is_get_passive(word)
```

Checks whether a word is a passive form with `get`, which belongs to the informal register.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

The verb forms of `p_passive` are the words tagged `VERB`.

=== "Code"

    ``` python
    from ents.syntax_stats import is_agentless, is_get_passive, is_passive

    document = parse_document("The house was built by the workers and sold in 1900. He got fired.")
    words = get_tree(document).words
    [(word.form, is_agentless(word), is_get_passive(word)) for word in words if is_passive(word)]
    ```

=== "Result"

    ```
    [('built', False, False), ('sold', True, False), ('fired', True, True)]
    ```

</div>

<div class="metric-card" markdown>

### Infinitives and phrasal verbs { #infinitives }

`infinitives_per_sent` · `to_infinitives_per_sent` · `phrasal_verbs_per_sent`
{ .metric-meta }

``` {.python .signature}
is_infinitive(word)
```

Checks whether a word is a predicate in the form of an infinitive (`wants to go`, `let him go`, `to have gone`). An infinitive after a modal verb or `do` (`will go`, `doesn't know`) is a part of a finite predicate.

``` {.python .signature}
is_to_infinitive(word)
```

Checks whether an infinitive has the particle `to` of its own: `wants to go`, but not `let him go`.

``` {.python .signature}
is_phrasal_verb(word)
```

Checks whether a word is a verb with a particle: `gave up`, `picked it up`. A verb with a preposition (`looked after the cat`) is none.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

</div>

<div class="metric-card" markdown>

### Negations and split predicates { #constructions }

`negations_per_sent` · `split_predicates_per_sent` · [Plain language guide](https://digital.gov/guides/plain-language/writing#avoid-hidden-verbs)
{ .metric-meta }

A word of negation is `not` with its contracted form or a word of `NEGATION_WORDS` (`no`, `never`, `nobody`, `nothing`, `none`, `nowhere`, `neither`), but not a conjunction (`neither... nor`).

``` {.python .signature}
is_negation(word)
```

Checks whether a word is a word of negation.

``` {.python .signature}
find_split_predicates(words)
```

The split predicates, pairs of a verb and a noun in the order of the words: the hidden verbs of the guides to plain language, `make a decision` instead of `decide`. A verb has one noun at most.

``` {.python .signature}
is_light_verb(word)
```

Checks whether a word is a verb of `LIGHT_VERBS` (`make`, `take`, `give`, `conduct`, `carry out`).

``` {.python .signature}
is_split_predicate_noun(word, *, verb=None)
```

Checks whether an object or a passive subject of a light verb is a noun derived from a verb (`is_verbal_noun` of `ents.utils`: `decision`, `use`, but not `station`), or whether a noun makes a fixed expression with its verb (`SPLIT_PREDICATE_NOUNS`: `take place`; after a preposition, `SPLIT_PREDICATE_PREPOSITIONS`: `take into account`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `words` | `list[TreeWord]` | - | Words of the tree (`find_split_predicates`) |
| `word` | `TreeWord` | - | Word of the tree |
| `verb` | `TreeWord` | `None` | Verb the noun depends on, its head by default (`is_split_predicate_noun`) |

=== "Code"

    ``` python
    from ents.syntax_stats import find_split_predicates

    document = parse_document(
        "We made a decision to take the costs into account, and an inspection was carried out."
    )
    pairs = find_split_predicates(get_tree(document).words)
    [(verb.form, noun.form) for verb, noun in pairs]
    ```

=== "Result"

    ```
    [('made', 'decision'), ('take', 'account'), ('carried', 'inspection')]
    ```

</div>

<div class="metric-card" markdown>

### Order of the subjects and the objects { #word_order }

`p_preverbal_subjects` · `p_preverbal_objects` · [Profiling-UD](https://aclanthology.org/2020.lrec-1.883/)
{ .metric-meta }

--8<-- "stats/syntax_stats.md:SyntaxStats-word_order"

The order of English is fixed, so the shares are near 1 and 0; the subjects after their head are mostly those of `there is`.

</div>

<div class="metric-card" markdown>

### Similarity of adjacent sentences { #similarity }

`pos_edit_distance` · `syntax_similarity` · [Coh-Metrix](https://doi.org/10.1017/CBO9780511894664)
{ .metric-meta }

--8<-- "stats/syntax_stats.md:SyntaxStats-similarity"

</div>

<div class="metric-card" markdown>

### Ratio of the nouns to the verbs { #noun_verb_ratio }

`noun_verb_ratio`
{ .metric-meta }

--8<-- "stats/syntax_stats.md:SyntaxStats-noun_verb_ratio"

</div>

## Accuracy { #accuracy }

The constructions found on the trees of [enSyntax](https://sergeyshk.github.io/enSyntax/) against those found by the same rules on the gold trees of the test sets of [EWT](https://github.com/UniversalDependencies/UD_English-EWT) (web texts) and [GUM](https://github.com/UniversalDependencies/UD_English-GUM) (texts of many genres) of UD 2.19, with the tokens and the sentences of the treebanks, F-measure in percent:

| Construction | EWT | GUM |
| :----------- | --: | --: |
| Clauses | 93.9 | 93.9 |
| Subordinate clauses | 89.0 | 88.2 |
| Infinitive clauses | 86.8 | 84.8 |
| Participial clauses | 78.0 | 81.5 |
| Gerund clauses | 86.3 | 82.2 |
| Passive | 92.5 | 96.5 |
| Infinitives | 92.4 | 90.9 |
| Infinitives with `to` | 98.8 | 97.7 |
| Phrasal verbs | 72.1 | 79.6 |
| Complements with `of` | 95.1 | 94.9 |
| Noun strings | 70.7 | 72.1 |

Over a whole test set the statistics move within ±8%, most of them within ±5%, but for the infinitive clauses (+12% on EWT, +7% on GUM), the phrasal verbs (+21% and +7%), the length of the participial clauses (+6% and +12%) and the rare constructions: the chains of `of`, the noun strings, the passive with `get` and the objects before their verb.

## Methods

`get_stats`, `to_dataframe`, [`by_parts`](basic_stats.md#by_parts), `print_stats` and `describe` are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core; `describe` reads `p_passive` by the [norm of plain English](style_stats.md#norms) and gives `None` for the other statistics.

=== "Code"

    ``` python
    stats = ss.get_stats()
    stats["tree_depth"], stats["p_passive"], stats["max_noun_string_len"]
    SyntaxStats.by_parts(text)[["start", "end", "clauses_per_sent", "p_passive"]]
    ```

=== "Result"

    ```
    (5.0, 0.2857142857142857, 3)
              start  end  clauses_per_sent  p_passive
    sentence
    0             0   74               1.0   1.000000
    1            75  207               4.0   0.166667
    ```

## Words of the tree { #words }

--8<-- "stats/syntax_stats.md:get_words"

--8<-- "stats/syntax_stats.md:base_dep"

--8<-- "stats/syntax_stats.md:get_children"

--8<-- "stats/syntax_stats.md:subtree_len"

--8<-- "stats/syntax_stats.md:phrase_len"

--8<-- "stats/syntax_stats.md:get_phrase"

``` {.python .signature}
is_subordinating_mark(word)
```

Checks whether a mark is a subordinating conjunction, one of `SUBORDINATING_MARKS`; the `to` of an infinitive is none.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `TreeWord` | - | Word of the tree |

## Chains of modifiers { #calc_modifier_chains }

--8<-- "stats/syntax_stats.md:calc_modifier_chains"

--8<-- "stats/syntax_stats.md:is_prep_complement"

## Comparison of two trees { #dependency_triples }

--8<-- "stats/syntax_stats.md:dependency_triples"

--8<-- "stats/syntax_stats.md:calc_edit_distance"

--8<-- "stats/syntax_stats.md:calc_multiset_similarity"
