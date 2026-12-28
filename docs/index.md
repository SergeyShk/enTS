# English Texts Statistics (enTS)

![enTS](img/ents.svg)

**enTS** computes statistics of English texts: basic statistics, readability, lexical diversity, style, phonostatistics, verse, morphology, lexical sophistication, syntax, cohesion and corpus measures - by published formulas with the coefficients and the scales of their authors, and by the parts of speech and the features of Universal Dependencies.

The source is a string or an [anySeg](https://github.com/SergeyShk/anySeg) document; the language-independent part comes from the [anyTS](https://sergeyshk.github.io/anyTS/) core, the lemmas and the morphology from the [enMorph](https://github.com/SergeyShk/enMorph) analyzer, the dependency tree from the [enSyntax](https://github.com/SergeyShk/enSyntax) parser.

Try it without installing in the [demo on Hugging Face Spaces](https://huggingface.co/spaces/SergeyShk/enTS): paste a text and get its readability, the metrics, the plots and the highlighting of its fragments. The [notebooks](examples.md) take whole tasks from the texts to the conclusions.

![How enTS computes the statistics](img/pipeline.svg)

## Features

<div class="grid cards" markdown>

-   :material-scissors-cutting:{ .lg .middle } __Extraction__

    ---

    Tokenizers of [sentences](extractors/sentences.md), [words](extractors/words.md) and [character N-grams](extractors/char_ngrams.md) that know the abbreviations, the contractions and the numbers of English, and the [paragraphs](extractors/sentences.md#split_paragraphs) of a text

    [:octicons-arrow-right-24: Extraction](extractors/sentences.md)

-   :material-file-tree:{ .lg .middle } __Document parse__

    ---

    The lemmas, the parts of speech and the features of the words in the context of the sentence and the dependency tree, in the annotation of Universal Dependencies

    [:octicons-arrow-right-24: Document parse](document.md)

-   :material-format-letter-case:{ .lg .middle } __Syllables and stress__

    ---

    The number of the syllables of a word, its division into them and its stresses by the CMU Pronouncing Dictionary, with rules for the words it lacks

    [:octicons-arrow-right-24: Syllables and stress](syllables.md)

-   :material-counter:{ .lg .middle } __Basic statistics__

    ---

    Numbers of sentences, words, letters, syllables and punctuation marks by type, their distributions and the entropies of word lengths

    [:octicons-arrow-right-24: Basic statistics](stats/basic_stats.md)

-   :material-book-open-variant:{ .lg .middle } __Readability__

    ---

    Flesch reading ease, Flesch-Kincaid, Coleman-Liau, ARI, SMOG, Gunning fog, FORCAST, Linsear Write and other formulas of English, LIX and RIX, Dale-Chall and Spache by the [lists of familiar words](familiar_words.md), with a consensus grade, the grades of the United States, the norms of the school stages and reading time, and formulas of other languages with their own coefficients

    [:octicons-arrow-right-24: Readability metrics](stats/readability_stats.md)

-   :material-chart-bell-curve:{ .lg .middle } __Lexical diversity__

    ---

    Type-Token Ratio and its variations, MATTR, MSTTR, Measure of Textual Lexical Diversity and its moving average, HD-D, the indices of Simpson and Yule, entropy, Orlov's Z, the burstiness of the lexemes, the laws of Zipf and Heaps, over the whole text or over windows with confidence intervals

    [:octicons-arrow-right-24: Lexical diversity metrics](stats/diversity_stats.md)

-   :material-feather:{ .lg .middle } __Style metrics__

    ---

    The SEO indicators of Advego and Text.ru (nausea, water content, spam score, naturalness by Zipf's law, keyword density), the markers of the officialese style by the guides to plain English - verbal nouns, compound prepositions, parenthetical expressions and clichés - and its norms of the sentence length and the passive

    [:octicons-arrow-right-24: Style metrics](stats/style_stats.md)

-   :material-waveform:{ .lg .middle } __Phonostatistics__

    ---

    The sounds of the words by a pronouncing dictionary: the vowels, the sonorants and the obstruents, the clusters of consonants, the hiatuses, the indices of alliteration and assonance, the open syllables

    [:octicons-arrow-right-24: Phonostatistics](stats/phon_stats.md)

-   :material-music-note:{ .lg .middle } __Verse__

    ---

    The scansion of accentual-syllabic verse: the meter and the feet, the stress profile, the endings of the lines, the rhyme with its scheme, the strophes and the form from the ballad stanza to the sonnet

    [:octicons-arrow-right-24: Verse statistics](stats/verse_stats.md)

-   :material-tag-text-outline:{ .lg .middle } __Morphological statistics__

    ---

    The parts of speech and fifteen grammatical features of Universal Dependencies, with the markers of English: the modal verbs, the non-finite forms, the passive participles, the forms of `be`, the contractions, the adverbs in `-ly`

    [:octicons-arrow-right-24: Morphological statistics](stats/morph_stats.md)

-   :material-school:{ .lg .middle } __Lexical sophistication__

    ---

    How rare the words of a text are in the language, in the manner of TAALES: the frequency, the range and the dispersion of the lemmas by a [dictionary](datasets/freqdict.md) of Google Books Ngram, the surprisal, the frequency bands from the top 1000 to the top 10000, the lexical density, the shares of the proper nouns and the abbreviations

    [:octicons-arrow-right-24: Lexical sophistication statistics](stats/lexical_stats.md)

-   :material-file-tree:{ .lg .middle } __Syntactic statistics__

    ---

    The measures of the dependency tree - distances, depth, valency -, the clauses and the units of L2SCA, the passive with `be` and with `get`, the participial and gerund clauses, the infinitives, the phrasal verbs, the chains of `of`, the noun strings and the split predicates

    [:octicons-arrow-right-24: Syntactic statistics](stats/syntax_stats.md)

-   :material-link-variant:{ .lg .middle } __Cohesion statistics__

    ---

    The overlap of the nouns, the arguments and the content words between the sentences and the paragraphs, the givenness and the temporal cohesion in the manner of Coh-Metrix and TAACO, and 293 connectors by class: causal, adversative, concessive, temporal, additive, conditional and reformulative

    [:octicons-arrow-right-24: Cohesion statistics](stats/cohesion_stats.md)

-   :material-bookshelf:{ .lg .middle } __Corpus measures__

    ---

    Keywords and key n-grams, collocations, the dispersion of a word, a KWIC concordance and the stylometry of authorship: Burrows's Delta, rolling Delta, Zeta, Kilgarriff's chi-square, the Mendenhall curve, the profile of the function words; the [comparison of two corpora](corpus/compare.md) by 209 features of a text

    [:octicons-arrow-right-24: Corpus measures](corpus/keyness.md)

-   :material-database:{ .lg .middle } __Datasets__

    ---

    A [corpus of English-language literature](datasets/englishliterature.md) in the public domain (200 works by 125 authors in four genres), [poems of the eighteenth century](datasets/eighteenthcenturypoetry.md) with the meter and the rhyme given by an editor, [articles in three levels](datasets/onestopenglish.md) of difficulty and a [frequency dictionary](datasets/freqdict.md) of 90,359 lemmas by Google Books Ngram

    [:octicons-arrow-right-24: Datasets](datasets/englishliterature.md)

-   :material-chart-scatter-plot:{ .lg .middle } __Visualization__

    ---

    Zipf's law, literature fingerprinting, a word tree, plots of the corpus measures and of stylometry, vocabulary growth, sentence lengths, the rhythm of verse and the [highlighting of a text](visualizers/highlight.md) by the fragments the statistics count

    [:octicons-arrow-right-24: Visualizers](visualizers/zipf.md)

-   :material-console:{ .lg .middle } __Command line__

    ---

    The command `ents`: the statistics of text files as a table, JSON or CSV, for the whole text or by parts, and an HTML report

    [:octicons-arrow-right-24: Command line](cli.md)

-   :material-alert-circle-outline:{ .lg .middle } __Exceptions__

    ---

    The exceptions of the core under the names of enTS, with the base class `EntsError`

    [:octicons-arrow-right-24: Exceptions and logging](exceptions.md)

</div>

## Installation

Requires Python 3.11 or newer.

``` bash
pip install pyents
```

The dependencies, the frequency dictionary, the plots and the name of the module are on the [Installation](installation.md) page.

## Quick start

=== "Code"

    ``` python
    from ents import BasicStats

    text = "There are three kinds of lies: lies, damned lies, and statistics"
    BasicStats(text).print_stats()
    ```

=== "Result"

    ```
                       Statistic                    |  Value
    -----------------------------------------------------------
    Sentences                                       |    1
    Words                                           |    11
    Unique words                                    |    9
    Long words                                      |    1
    Complex words                                   |    1
    Simple words                                    |    10
    Monosyllabic words                              |    10
    Polysyllabic words                              |    1
    Characters                                      |    64
    Letters                                         |    51
    Spaces                                          |    10
    Syllables                                       |    13
    Punctuation marks                               |    3
    Entropy of the word lengths in letters (bits)   |   2.41
    Entropy of the word lengths in syllables (bits) |   0.44
    ```
