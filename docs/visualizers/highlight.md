# Text highlighting

``` {.python .signature}
HighlightedText(source, *, layers=None, long_sent_word_factor=26, complex_syl_factor=4, stopwords=None, cliches=None, alliteration_threshold=0.001)
```

--8<-- "visualizers/highlight.md:HighlightedText"

``` {.python .signature}
highlight(source, *, layers=None, long_sent_word_factor=26, complex_syl_factor=4, stopwords=None, cliches=None, alliteration_threshold=0.001)
```

The function `highlight` returns a `HighlightedText` object of enTS with the layers of the statistics of the library:

| Group | Layer | What it marks | Statistic |
| :---- | :---- | :------------ | :-------- |
| Readability | `long_sents` | Sentences of `long_sent_word_factor` words or more | [BasicStats](../stats/basic_stats.md) |
| | `complex_words` | Words of `complex_syl_factor` syllables or more | [BasicStats](../stats/basic_stats.md) |
| | `rare_words` | Words with a lemma beyond the 10,000 most frequent ones | [LexicalStats](../stats/lexical_stats.md#bands) |
| Syntax | `passive` | Passive verb forms with their auxiliary `be` or `get`; the note marks a passive without an agent | [SyntaxStats](../stats/syntax_stats.md#passive) |
| | `participle_clauses` | Participial clauses | [SyntaxStats](../stats/syntax_stats.md#participle_clauses) |
| | `gerund_clauses` | Gerund clauses | [SyntaxStats](../stats/syntax_stats.md#participle_clauses) |
| | `of_chains` | Chains of complements with `of` with their head | [SyntaxStats](../stats/syntax_stats.md#of_chains) |
| | `noun_strings` | Noun strings | [SyntaxStats](../stats/syntax_stats.md#noun_strings) |
| | `split_predicates` | Split predicates from the verb to the noun | [SyntaxStats](../stats/syntax_stats.md#constructions) |
| | `phrasal_verbs` | Phrasal verbs from the verb to the particle | [SyntaxStats](../stats/syntax_stats.md#infinitives) |
| Officialese | `verbal_nouns` | Nouns derived from a verb | [StyleStats](../stats/style_stats.md#verbal_nouns) |
| | `compound_prepositions` | Compound prepositions | [StyleStats](../stats/style_stats.md#phrase_density) |
| | `cliches` | Clichés of `OFFICIALESE_CLICHES` or of the parameter `cliches` | [StyleStats](../stats/style_stats.md#phrase_density) |
| Style | `stopwords` | Stopwords of `STOPWORDS` or of the parameter `stopwords`, the water of the text | [StyleStats](../stats/style_stats.md#water) |
| | `parentheticals` | Parenthetical expressions | [StyleStats](../stats/style_stats.md#parentheticals) |
| | `connectors` | Discourse markers, the class and the kind in the note | [CohesionStats](../stats/cohesion_stats.md#connectors) |
| Phonics | `alliteration` | Repetitions of a consonant sound in neighbouring words; the note gives the sound and the letters that write it | - |

The layers of `HIGHLIGHT_DEFAULT_LAYERS` are on by default: long sentences, complex words, the passive, chains of `of`, noun strings, split predicates and clichés; `layers="all"` turns on every layer. A string is analyzed by [enMorph](https://github.com/SergeyShk/enMorph); for the layers of the group "Syntax" and `connectors` a string and a `Document` without a dependency parse are parsed too ([`parse_document`](../document.md#parse_document)).

A sentence is long from 26 words: the [style guide of GOV.UK](https://insidegovuk.blog.gov.uk/2014/08/04/sentence-length-why-25-words-is-our-limit/) advises to break up the sentences longer than 25. A word is complex from four syllables; `complex_syl_factor=3`, the bound of `BasicStats`, shows the words of `n_complex_words`.

!!! note "Alliteration"
    An alliteration is a run of two neighbouring words or more of a sentence with the same consonant sound in their stems, whatever the letters: `fathom` and `phone` repeat f. The words shorter than three letters and the stopwords neither break nor continue a run. The probability of a run under an independent spread of the sounds is the product over its words of $1 - (1 - f)^n$, where $f$ is the frequency of the sound in the [corpus of literature](../datasets/englishliterature.md) and $n$ the number of the sounds of the stem; the run is highlighted when it is below `alliteration_threshold`. A rare sound shows in two or three words, a frequent one such as n or t needs a longer run.

=== "Code"

    ``` python
    from ents.visualizers import highlight

    text = (
        "The draft of the rules, prepared during the summer, was approved by the council without "
        "debate. It looks at the growth of the efficiency of the use of public resources, "
        "following the advice of the staff safety training committee. "
        "In the near future the representatives of the regional authorities will carry out a "
        "review of the questions of funding and of the division of responsibilities between the "
        "agencies, because each of them stands by its own interpretation of the agreement. "
        "However, the board has made a decision to put off the vote until the next meeting."
    )
    ht = highlight(text)
    ht.counts
    ht.highlights[:2]
    highlight(text, layers="all").counts
    ```

=== "Result"

    ```
    {'long_sents': 1,
     'complex_words': 5,
     'passive': 1,
     'of_chains': 2,
     'noun_strings': 1,
     'split_predicates': 2,
     'cliches': 1}
    (Highlight(start=52, end=64, layer='passive', note='passive with be'),
     Highlight(start=112, end=167, layer='of_chains', note='chain of 3 complements with of'))
    {'long_sents': 1,
     'complex_words': 5,
     'rare_words': 0,
     'passive': 1,
     'participle_clauses': 1,
     'gerund_clauses': 0,
     'of_chains': 2,
     'noun_strings': 1,
     'split_predicates': 2,
     'phrasal_verbs': 2,
     'verbal_nouns': 10,
     'compound_prepositions': 0,
     'cliches': 1,
     'stopwords': 56,
     'parentheticals': 1,
     'connectors': 3,
     'alliteration': 1}
    ```

In Jupyter the object `ht` displays like this (hover over a fragment to see its note):

<div class="ents-highlight"><style>.ents-highlight { line-height: 1.7; }
.ents-highlight-legend { display: flex; flex-wrap: wrap; gap: 0.4em 1.2em; margin-bottom: 0.8em; font-size: 0.9em; }
.ents-highlight-legend .ents-hl { padding: 0 0.3em; }
.ents-highlight-count { opacity: 0.6; margin-left: 0.3em; }
.ents-highlight-text { white-space: pre-wrap; }
.ents-highlight .ents-hl.ents-hl-long_sents, .ents-highlight .ents-hl.ents-hl-stopwords, .ents-highlight .ents-hl.ents-hl-complex_words, .ents-highlight .ents-hl.ents-hl-rare_words, .ents-highlight .ents-hl.ents-hl-passive, .ents-highlight .ents-hl.ents-hl-verbal_nouns, .ents-highlight .ents-hl.ents-hl-compound_prepositions, .ents-highlight .ents-hl.ents-hl-cliches, .ents-highlight .ents-hl.ents-hl-phrasal_verbs, .ents-highlight .ents-hl.ents-hl-parentheticals { color: #1f2328; border-radius: 2px; }
.ents-hl-long_sents { background: #fef9c3; }
.ents-hl-stopwords { background: #bae6fd; }
.ents-hl-complex_words { background: #fed7aa; }
.ents-hl-rare_words { background: #e5e7eb; }
.ents-hl-passive { background: #fecaca; }
.ents-hl-verbal_nouns { background: #e9d5ff; }
.ents-hl-compound_prepositions { background: #a7f3d0; }
.ents-hl-cliches { background: #fbcfe8; }
.ents-hl-phrasal_verbs { background: #fde68a; }
.ents-hl-parentheticals { background: #d9f99d; }
.ents-hl-participle_clauses { border-bottom: 2px solid #7c3aed; }
.ents-hl-gerund_clauses { border-bottom: 2px solid #0d9488; }
.ents-hl-of_chains { border-bottom: 2px solid #b45309; }
.ents-hl-noun_strings { border-bottom: 2px solid #1d4ed8; }
.ents-hl-split_predicates { border-bottom: 2px solid #dc2626; }
.ents-hl-connectors { border-bottom: 2px dashed #2563eb; }
.ents-hl-alliteration { text-decoration-line: underline; text-decoration-style: dotted; text-decoration-color: #db2777; text-decoration-thickness: 2px; text-underline-offset: 3px; }
</style><div class="ents-highlight-legend"><span><span class="ents-hl ents-hl-long_sents">Long sentences</span><span class="ents-highlight-count">1</span></span><span><span class="ents-hl ents-hl-complex_words">Complex words</span><span class="ents-highlight-count">5</span></span><span><span class="ents-hl ents-hl-passive">Passive</span><span class="ents-highlight-count">1</span></span><span><span class="ents-hl ents-hl-of_chains">Chains of of</span><span class="ents-highlight-count">2</span></span><span><span class="ents-hl ents-hl-noun_strings">Noun strings</span><span class="ents-highlight-count">1</span></span><span><span class="ents-hl ents-hl-split_predicates">Split predicates</span><span class="ents-highlight-count">2</span></span><span><span class="ents-hl ents-hl-cliches">Clichés</span><span class="ents-highlight-count">1</span></span></div><div class="ents-highlight-text">The draft of the rules, prepared during the summer, <span class="ents-hl ents-hl-passive" title="passive with be">was approved</span> by the council without debate. It looks at the <span class="ents-hl ents-hl-of_chains" title="chain of 3 complements with of">growth of the </span><span class="ents-hl ents-hl-complex_words ents-hl-of_chains" title="complex word, 4 syllables; chain of 3 complements with of">efficiency</span><span class="ents-hl ents-hl-of_chains" title="chain of 3 complements with of"> of the use of public resources</span>, following the advice of the <span class="ents-hl ents-hl-noun_strings" title="string of 4 nouns">staff safety training committee</span>. <span class="ents-hl ents-hl-long_sents ents-hl-cliches" title="long sentence, 41 words; cliché: &quot;in the near future&quot;">In the near future</span><span class="ents-hl ents-hl-long_sents" title="long sentence, 41 words"> the </span><span class="ents-hl ents-hl-long_sents ents-hl-complex_words" title="long sentence, 41 words; complex word, 5 syllables">representatives</span><span class="ents-hl ents-hl-long_sents" title="long sentence, 41 words"> of the regional </span><span class="ents-hl ents-hl-long_sents ents-hl-complex_words" title="long sentence, 41 words; complex word, 4 syllables">authorities</span><span class="ents-hl ents-hl-long_sents" title="long sentence, 41 words"> will </span><span class="ents-hl ents-hl-long_sents ents-hl-split_predicates" title="long sentence, 41 words; split predicate: carry review">carry out a </span><span class="ents-hl ents-hl-long_sents ents-hl-of_chains ents-hl-split_predicates" title="long sentence, 41 words; chain of 2 complements with of; split predicate: carry review">review</span><span class="ents-hl ents-hl-long_sents ents-hl-of_chains" title="long sentence, 41 words; chain of 2 complements with of"> of the questions of funding</span><span class="ents-hl ents-hl-long_sents" title="long sentence, 41 words"> and of the division of </span><span class="ents-hl ents-hl-long_sents ents-hl-complex_words" title="long sentence, 41 words; complex word, 6 syllables">responsibilities</span><span class="ents-hl ents-hl-long_sents" title="long sentence, 41 words"> between the agencies, because each of them stands by its own </span><span class="ents-hl ents-hl-long_sents ents-hl-complex_words" title="long sentence, 41 words; complex word, 5 syllables">interpretation</span><span class="ents-hl ents-hl-long_sents" title="long sentence, 41 words"> of the agreement.</span> However, the board has <span class="ents-hl ents-hl-split_predicates" title="split predicate: make decision">made a decision</span> to put off the vote until the next meeting.</div></div>

The layers of the words alone leave a string unparsed and are quicker:

=== "Code"

    ``` python
    from ents.visualizers import highlight

    line = "Full fathom five thy father lies; Of his bones are coral made."
    highlight(line, layers="alliteration").highlights
    memo = "In the event that the request is denied, we will notify you with regard to an appeal."
    highlight(memo, layers=["compound_prepositions", "cliches"]).highlights
    ```

=== "Result"

    ```
    (Highlight(start=0, end=16, layer='alliteration', note='alliteration on /f/ (f, ph)'),)
    (Highlight(start=0, end=17, layer='cliches', note='cliché: "in the event that"'),
     Highlight(start=60, end=74, layer='compound_prepositions', note='compound preposition: "with regard to"'))
    ```

## Parameters

--8<-- "visualizers/highlight.md:HighlightedText-parameters"

The parameters of the layers of enTS:

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `long_sent_word_factor` | `int` | `26` | Minimum number of words of a long sentence |
| `complex_syl_factor` | `int` | `4` | Minimum number of syllables of a complex word |
| `stopwords` | `list[str]` / `set[str]` | `None` | List or set of stopwords; if not given, `STOPWORDS` and the one-word parenthetical expressions |
| `cliches` | `list[str]` / `set[str]` | `None` | List or set of clichés; if not given, `OFFICIALESE_CLICHES` |
| `alliteration_threshold` | `float` | `0.001` | Probability of a repetition of a consonant under an independent spread of the sounds, below which the repetition is alliteration |

A number of words or syllables that is not an integer of at least one or a threshold outside (0, 1] raises `ParameterError`, stopwords or clichés that are not a list or a set of strings `SourceTypeError`.

## Attributes

--8<-- "visualizers/highlight.md:HighlightedText-attributes"

--8<-- "visualizers/highlight.md:Highlight"

## Methods

--8<-- "visualizers/highlight.md:HighlightedText-to_html"

--8<-- "visualizers/highlight.md:HighlightedText-css"

=== "Code"

    ``` python
    from ents.visualizers import highlight

    line = "Full fathom five thy father lies; Of his bones are coral made."
    highlight(line, layers="alliteration").to_html(legend=False, css=False)
    ```

=== "Result"

    ```
    '<div class="ents-highlight"><div class="ents-highlight-text"><span class="ents-hl ents-hl-alliteration" title="alliteration on /f/ (f, ph)">Full fathom five</span> thy father lies; Of his bones are coral made.</div></div>'
    ```

## Helpers of the layers

The words and the sentences the finders of the layers take; the helpers are in `ents.visualizers.highlight`.

--8<-- "visualizers/highlight.md:Word"

--8<-- "visualizers/highlight.md:Sent"

## Finders of the layers { #finders }

The fragments of every layer are found by a function of `ents.visualizers.highlight` that returns a list of `Highlight`, from the words and the sentences of the text or from its document.

### Sentences and words { #words }

``` {.python .signature}
find_long_sents(sents, long_sent_word_factor)
```

The layer `long_sents`: the sentences of `long_sent_word_factor` words or more.

``` {.python .signature}
find_complex_words(words, complex_syl_factor)
```

The layer `complex_words`: the words of `complex_syl_factor` syllables or more by [`count_syllables`](../syllables.md#count_syllables).

``` {.python .signature}
find_stopwords(words, *, stopwords=None)
```

The layer `stopwords`: the words of `stopwords` in any case or, without the list, those of [`is_stopword`](../stats/style_stats.md#academic_nausea).

``` {.python .signature}
find_verbal_nouns(words)
```

The layer `verbal_nouns`: the words tagged `NOUN` whose lemma is derived from a verb.

``` {.python .signature}
find_rare_words(doc)
```

The layer `rare_words`: the words `p_beyond_top10000` of [`LexicalStats`](../stats/lexical_stats.md#bands) counts, without the numbers, the abbreviations with periods and the single letters.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `sents` | `list[Sent]` | - | Sentences with their positions and numbers of words |
| `long_sent_word_factor` | `int` | - | Minimum number of words of a long sentence |
| `words` | `list[Word]` | - | Words with their positions; with their parts of speech and lemmas for `find_verbal_nouns` |
| `complex_syl_factor` | `int` | - | Minimum number of syllables of a complex word |
| `stopwords` | `list[str]` / `set[str]` | `None` | List or set of stopwords |
| `doc` | `Document` | - | Document with the parts of speech |

Raises:

- `ParameterError` - a number of words or syllables that is not an integer of at least one;
- `SourceTypeError` - stopwords that are not a list or a set of strings.

=== "Code"

    ``` python
    from ents.utils import iter_text_words, parse_document
    from ents.visualizers.highlight import (
        Sent,
        Word,
        find_complex_words,
        find_long_sents,
        find_rare_words,
        find_stopwords,
    )

    text = "The ornithologist examined the owl. It slept."
    words = [Word(*word) for word in iter_text_words(text)]
    find_long_sents([Sent(0, 35, 5), Sent(36, 45, 2)], 5)
    find_complex_words(words, 4)
    find_stopwords(words)
    find_rare_words(parse_document(text))
    ```

=== "Result"

    ```
    [Highlight(start=0, end=35, layer='long_sents', note='long sentence, 5 words')]
    [Highlight(start=4, end=17, layer='complex_words', note='complex word, 5 syllables')]
    [Highlight(start=0, end=3, layer='stopwords', note='stopword'),
     Highlight(start=27, end=30, layer='stopwords', note='stopword'),
     Highlight(start=36, end=38, layer='stopwords', note='stopword')]
    [Highlight(start=4, end=17, layer='rare_words', note='rare word: beyond the top 10000')]
    ```

### Phrases { #phrases }

``` {.python .signature}
find_phrase_highlights(words, phrases, layer, label, *, is_match=None)
```

The fragments of the phrases of a list, matched with the forms of their verbs ([`expand_phrases`](../stats/style_stats.md#phrase_density)); the note gives the label and the phrase of the list.

``` {.python .signature}
find_compound_prepositions(words)
```

The layer `compound_prepositions`: the phrases of `COMPOUND_PREPOSITIONS`.

``` {.python .signature}
find_cliches(words, *, cliches=None)
```

The layer `cliches`: the phrases of `cliches`, of `OFFICIALESE_CLICHES` if not given.

``` {.python .signature}
find_parentheticals(words, *, document=None)
```

The layer `parentheticals`: the phrases of `PARENTHETICALS`; those of `SET_OFF_PARENTHETICALS` count where marks set them off in the document, as in [`StyleStats`](../stats/style_stats.md#parentheticals), and are left out without it.

``` {.python .signature}
find_connector_highlights(words, sents, *, document)
```

The layer `connectors`: the connectors [`CohesionStats`](../stats/cohesion_stats.md#connectors) finds in every sentence, without those [`is_connector_blocked`](../stats/cohesion_stats.md#is_connector_blocked) drops.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `words` | `list[Word]` | - | Words with their positions |
| `phrases` | `list[str]` / `set[str]` | - | Phrases, words separated by spaces |
| `layer` | `str` | - | Layer of the highlighting |
| `label` | `str` | - | Label of the fragment in the note |
| `is_match` | `Callable` | `None` | Whether an occurrence counts in its context, given the words of the text, the phrase of the list and the bounds of the occurrence; every one if not given |
| `cliches` | `list[str]` / `set[str]` | `None` | List or set of clichés |
| `sents` | `list[Sent]` | - | Sentences with their positions |
| `document` | `Document` | `None` | Document of the words; parsed for the connectors |

Raises:

- `SourceTypeError` - phrases or clichés that are not a list or a set of strings.

=== "Code"

    ``` python
    from ents.utils import iter_text_words, parse_document
    from ents.visualizers.highlight import (
        Sent,
        Word,
        find_cliches,
        find_compound_prepositions,
        find_connector_highlights,
    )

    text = "However, in the event that it fails, write to us with regard to a refund."
    words = [Word(*word) for word in iter_text_words(text)]
    find_cliches(words)
    find_compound_prepositions(words)
    sents = [Sent(0, len(text), len(words))]
    find_connector_highlights(words, sents, document=parse_document(text))
    ```

=== "Result"

    ```
    [Highlight(start=9, end=26, layer='cliches', note='cliché: "in the event that"')]
    [Highlight(start=49, end=63, layer='compound_prepositions', note='compound preposition: "with regard to"')]
    [Highlight(start=0, end=7, layer='connectors', note='connector "however": adversative, primary'),
     Highlight(start=9, end=26, layer='connectors', note='connector "in the event that": conditional, primary')]
    ```

### Alliteration { #alliteration }

``` {.python .signature}
get_stem_sounds(word)
```

The sounds of the stem of a word form: the common start of the [transcriptions](../stats/phon_stats.md#transcribe) of the form and of its lemma, whatever their vowels, so that the endings repeat nothing; the whole form when it is shorter than two sounds (`went` - `go`).

``` {.python .signature}
calc_alliteration_runs(text, *, threshold=0.001)
```

The runs of a list of words: triples of the index of the first word, the index after the last one and the sound.

``` {.python .signature}
find_alliteration(words, *, threshold=0.001, sents=None)
```

The layer `alliteration`: the runs of `calc_alliteration_runs` inside every sentence, in the whole text without the sentences.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word form in lower case |
| `text` | `list[str]` | - | List of words |
| `threshold` | `float` | `0.001` | Probability threshold |
| `words` | `list[Word]` | - | Words with their positions |
| `sents` | `list[Sent]` | `None` | Sentences with their positions |

Raises:

- `SourceTypeError` - a word that is not a string, words of `calc_alliteration_runs` that are not a list of strings;
- `ParameterError` - a threshold outside (0, 1].

=== "Code"

    ``` python
    from ents.visualizers.highlight import calc_alliteration_runs, get_stem_sounds

    get_stem_sounds("dogs"), get_stem_sounds("sang"), get_stem_sounds("went")
    calc_alliteration_runs(["full", "fathom", "five"])
    calc_alliteration_runs(["nine", "new", "names"])
    ```

=== "Result"

    ```
    (('d', 'ɑ', 'g'), ('s', 'æ', 'ŋ'), ('w', 'ɛ', 'n', 't'))
    [(0, 3, 'f')]
    []
    ```

### Syntactic layers { #syntax-layers }

``` {.python .signature}
find_passive(doc)
```

The layer `passive`: every [passive form](../stats/syntax_stats.md#passive) with its auxiliary; the note tells the passive with `get` from the one with `be` and marks a passive without an agent.

``` {.python .signature}
find_participle_clauses(doc)
```

The layer `participle_clauses`: the [participial clauses](../stats/syntax_stats.md#participle_clauses), the note with the number of words.

``` {.python .signature}
find_gerund_clauses(doc)
```

The layer `gerund_clauses`: the [gerund clauses](../stats/syntax_stats.md#participle_clauses), the note with the number of words.

``` {.python .signature}
find_of_chains(doc)
```

The layer `of_chains`: the [chains of `of`](../stats/syntax_stats.md#of_chains) from the head to the last complement, the note with their length.

``` {.python .signature}
find_noun_strings(doc)
```

The layer `noun_strings`: the [noun strings](../stats/syntax_stats.md#noun_strings), the note with the number of nouns.

``` {.python .signature}
find_split_predicate_highlights(doc)
```

The layer `split_predicates`: the pairs of a light verb and a noun of [`find_split_predicates`](../stats/syntax_stats.md#constructions), the note with their lemmas.

``` {.python .signature}
find_phrasal_verbs(doc)
```

The layer `phrasal_verbs`: the [phrasal verbs](../stats/syntax_stats.md#infinitives) from the verb to the particle, the note with the lemma.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `doc` | `Document` | - | Document with a dependency parse and the lemmas |

=== "Code"

    ``` python
    from ents import parse_document
    from ents.visualizers.highlight import (
        find_gerund_clauses,
        find_noun_strings,
        find_of_chains,
        find_participle_clauses,
        find_passive,
        find_phrasal_verbs,
        find_split_predicate_highlights,
    )

    doc = parse_document(
        "The report, written by the staff safety committee, was approved after making a review "
        "of the use of the funds, and we put it off."
    )
    find_passive(doc)
    find_participle_clauses(doc)
    find_gerund_clauses(doc)
    find_of_chains(doc)
    find_noun_strings(doc)
    find_split_predicate_highlights(doc)
    find_phrasal_verbs(doc)
    ```

=== "Result"

    ```
    [Highlight(start=51, end=63, layer='passive', note='passive with be, no agent')]
    [Highlight(start=12, end=49, layer='participle_clauses', note='participial clause, 6 words')]
    [Highlight(start=64, end=109, layer='gerund_clauses', note='gerund clause, 10 words')]
    [Highlight(start=79, end=109, layer='of_chains', note='chain of 2 complements with of')]
    [Highlight(start=27, end=49, layer='noun_strings', note='string of 3 nouns')]
    [Highlight(start=70, end=85, layer='split_predicates', note='split predicate: make review')]
    [Highlight(start=118, end=128, layer='phrasal_verbs', note='phrasal verb: put off')]
    ```
