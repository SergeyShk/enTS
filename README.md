<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/enTS/master/docs/img/ents.png" alt="enTS" width="340">
</p>

<h1 align="center">enTS</h1>

<p align="center">
  <b>English Texts Statistics</b> - a library for statistics extraction from texts in English
</p>

<p align="center">
  <a href="https://huggingface.co/spaces/SergeyShk/enTS">Demo</a> ·
  <a href="https://sergeyshk.github.io/enTS/">Documentation</a> ·
  <a href="https://sergeyshk.github.io/enTS/examples/">Examples</a> ·
  <a href="https://pypi.org/project/pyents/">PyPI</a>
</p>

<p align="center">
  <a href="https://pypi.org/project/pyents/"><img src="https://img.shields.io/pypi/v/pyents?logo=pypi&logoColor=FFE873" alt="Version"></a>
  <a href="https://pypi.org/project/pyents/"><img src="https://img.shields.io/pypi/pyversions/pyents.svg?logo=python&logoColor=FFE873" alt="Supported Python versions"></a>
  <a href="https://github.com/SergeyShk/enTS/actions/workflows/ci.yml"><img src="https://github.com/SergeyShk/enTS/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json" alt="Ruff"></a>
  <a href="https://github.com/SergeyShk/enTS/blob/master/LICENSE.txt"><img src="https://img.shields.io/github/license/sergeyshk/enTS.svg" alt="License"></a>
  <a href="https://huggingface.co/spaces/SergeyShk/enTS"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20Spaces-demo-blue" alt="Demo on Hugging Face Spaces"></a>
  <a href="https://colab.research.google.com/github/SergeyShk/enTS/blob/master/examples/01_text_walkthrough.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open in Colab"></a>
  <a href="https://doi.org/10.5281/zenodo.25426631"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25426631.svg" alt="DOI"></a>
</p>

---

**enTS** computes statistics of English texts: basic statistics, readability, lexical diversity, style, phonostatistics, verse, morphology, lexical sophistication, syntax, cohesion and corpus measures - by published formulas with the coefficients and the scales of their authors, and by the parts of speech and the features of Universal Dependencies. The source is a string or an [anySeg](https://github.com/SergeyShk/anySeg) document; the language-independent part comes from the [anyTS](https://github.com/SergeyShk/anyTS) core, the lemmas and the morphology from the [enMorph](https://github.com/SergeyShk/enMorph) analyzer, the dependency tree from the [enSyntax](https://github.com/SergeyShk/enSyntax) parser.

Try it without installing in the [demo on Hugging Face Spaces](https://huggingface.co/spaces/SergeyShk/enTS): paste a text and get its readability, the metrics, the plots and the highlighting of its fragments. The [notebooks](https://sergeyshk.github.io/enTS/examples/) show the library on its datasets: a short story through all the tools, texts by level, prose authors, verse and corpus measures.

<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/enTS/master/docs/img/pipeline.svg" alt="How enTS computes the statistics" width="760">
</p>

* **[Object extraction](https://sergeyshk.github.io/enTS/extractors/sentences/)** - configurable sentence, word and character N-gram tokenizers that know the abbreviations, the contractions and the numbers of English, the lemmas of the words and the paragraphs of a text
* **[Document parse](https://sergeyshk.github.io/enTS/document/)** - the lemmas, the parts of speech and the features of the words in the context of the sentence and the dependency tree, in the annotation of Universal Dependencies
* **[Syllables and stress](https://sergeyshk.github.io/enTS/syllables/)** - the number of the syllables of a word, its division into them and its stresses by the CMU Pronouncing Dictionary, with rules for the words it lacks
* **[Basic statistics](https://sergeyshk.github.io/enTS/stats/basic_stats/)** - counts of sentences, words, letters, syllables and punctuation marks by type, with distributions, normalized shares and the entropies of word lengths
* **[Readability metrics](https://sergeyshk.github.io/enTS/stats/readability_stats/)** - Flesch reading ease, Flesch-Kincaid, Coleman-Liau, ARI, SMOG, Gunning fog, FORCAST, Linsear Write, Powers-Sumner-Kearl, EFLAW, the Strain index, ELF, Wheeler-Smith, LIX and RIX, Dale-Chall and Spache by the lists of familiar words, with a consensus grade, the grades of the United States, the norms of the school stages and reading time, and formulas of other languages with their own coefficients
* **[Lexical diversity metrics](https://sergeyshk.github.io/enTS/stats/diversity_stats/)** - 34 metrics: TTR and its variations, MATTR, MSTTR, MTLD and MAMTLD, HD-D, Simpson's and Yule's indices, entropy, Orlov's Z, the burstiness of the lexemes, Zipf's and Heaps' laws
* **[Style metrics](https://sergeyshk.github.io/enTS/stats/style_stats/)** - the SEO indicators of Advego and Text.ru (nausea, water content, spam score, naturalness by Zipf's law, keyword density), the markers of the officialese style by the guides to plain English - verbal nouns, compound prepositions, parenthetical expressions and clichés - and its norms of the sentence length and the passive
* **[Phonostatistics](https://sergeyshk.github.io/enTS/stats/phon_stats/)** - the sounds of the words by the pronouncing dictionary: the vowels, the sonorants and the obstruents, the clusters of consonants, the hiatuses, the indices of alliteration and assonance, the open syllables
* **[Verse statistics](https://sergeyshk.github.io/enTS/stats/verse_stats/)** - the scansion of accentual-syllabic verse: the meter and the feet, the stress profile, the endings of the lines, the perfect and the imperfect rhyme with its scheme, the strophes and the form from the ballad stanza to the sonnet
* **[Morphological statistics](https://sergeyshk.github.io/enTS/stats/morph_stats/)** - the parts of speech and fifteen grammatical features of Universal Dependencies, with the markers of English: the modal verbs, the non-finite forms, the passive participles, the forms of `be`, the contractions, the adverbs in `-ly`
* **[Lexical sophistication statistics](https://sergeyshk.github.io/enTS/stats/lexical_stats/)** - how rare the words of a text are in the language, in the manner of TAALES: the frequency, the range and the dispersion of the lemmas by a dictionary of Google Books Ngram, the surprisal, the frequency bands from the top 1000 to the top 10000, the lexical density, the shares of the proper nouns and the abbreviations
* **[Syntactic statistics](https://sergeyshk.github.io/enTS/stats/syntax_stats/)** - the measures of the dependency tree - distances, depth, valency -, the clauses and the units of L2SCA, the passive with `be` and with `get`, the participial and gerund clauses, the infinitives, the phrasal verbs, the chains of `of`, the noun strings and the split predicates
* **[Cohesion statistics](https://sergeyshk.github.io/enTS/stats/cohesion_stats/)** - the overlap of the nouns, the arguments and the content words between the sentences and the paragraphs, the givenness and the temporal cohesion in the manner of Coh-Metrix and TAACO, and 293 connectors by class: causal, adversative, concessive, temporal, additive, conditional and reformulative
* **[Corpus measures](https://sergeyshk.github.io/enTS/corpus/keyness/)** - keywords and key n-grams against a reference corpus, collocations, the dispersion of a word over the parts of a text, a KWIC concordance and the stylometry of authorship: Burrows's Delta with its variants and rolling Delta, Zeta, Kilgarriff's chi-square, the Mendenhall curve, the profile of the function words; the comparison of two corpora by 209 features of a text with effect sizes
* **[Datasets](https://sergeyshk.github.io/enTS/datasets/englishliterature/)** - English-language literature in the public domain: 200 works by 125 authors in four genres; 3,720 poems of the eighteenth century with the meter and the rhyme given by an editor; 186 articles in three levels of difficulty; a frequency dictionary of 90,359 lemmas by Google Books Ngram
* **[Visualizers](https://sergeyshk.github.io/enTS/visualizers/zipf/)** - Zipf's law, literature fingerprinting, a word tree, lexical dispersion and keywords, a network of collocations, a dendrogram, PCA and MDS by Delta, the distances within and between authors, rolling Delta and Zeta, the Mendenhall curves, vocabulary growth and the frequency spectrum, sentence lengths, the rhythm of verse, and the highlighting of the fragments the statistics count, such as complex words and passives
* **[Command line](https://sergeyshk.github.io/enTS/cli/)** - the command `ents`: the statistics of text files as a table, JSON or CSV, for the whole text or by sentences, lines and paragraphs, and an HTML report of a text in one page

## Installation

Requires Python 3.11 or newer.

```bash
pip install pyents
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv add pyents
```

The plots need matplotlib and graphviz of the extra `viz`: `pip install "pyents[viz]"`. The distribution on PyPI is `pyents`, the package it installs is `ents`. More in the [documentation](https://sergeyshk.github.io/enTS/installation/), with what a version promises in [Compatibility](https://sergeyshk.github.io/enTS/installation/#compatibility).

The statistics by the [frequency dictionary](https://sergeyshk.github.io/enTS/datasets/freqdict/) need it downloaded once with `ents download` or `FreqDict().download()`. The datasets go to the directory `ents_data` next to the installed package, or to the one passed in `data_dir` or set in `ENTS_DATA_DIR` before the package is imported.

## Quick start

```python
>>> from ents import BasicStats, DiversityStats, ReadabilityStats

>>> text = "There are three kinds of lies: lies, damned lies, and statistics"

>>> bs = BasicStats(text)
>>> bs.n_words, bs.n_syllables, bs.n_complex_words
(11, 13, 1)

>>> ReadabilityStats(text).flesch_reading_ease
95.68818181818183

>>> DiversityStats(text).ttr
0.8181818181818182
```

All the statistics of a class come as the dictionary `get_stats()` and the table `print_stats()`, those of every sentence, line or paragraph as the table `BasicStats.by_parts(text, kind="sentences")` with a row per part, and so for the other classes, but for `DiversityStats`, which counts a whole text, and `CohesionStats`, which takes lines and paragraphs.

The same statistics without Python - with the command `ents` (a table, JSON or CSV, by parts of a text) and an HTML report in one page:

```bash
ents download  # the frequency dictionary, once
ents stats text.txt
ents stats -f json -p sentences text.txt
ents report text.txt -o report.html
```

<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/enTS/master/docs/img/cli.gif" alt="The ents command in a terminal" width="640">
</p>

More in the [documentation](https://sergeyshk.github.io/enTS/cli/).

## Comparison with other libraries

The libraries compute the readability formulas with the same coefficients, but count sentences and syllables in their own ways. The syllables are checked against the transcriptions of Wiktionary on the words that the CMU Pronouncing Dictionary lacks, the formulas against the judgements of teachers on the 4,724 excerpts of the CLEAR corpus:

| Library | Right syllables | Flesch-Kincaid: Spearman's ρ with teachers | Dale-Chall: Spearman's ρ with teachers | Thousand characters per second |
| :------ | :-------------- | :----------------------------------------- | :------------------------------------- | :----------------------------- |
| enTS | 91% | 0.55 | 0.59 | 2674, with the word lists 463 |
| textstat | 57% | 0.53 | 0.54 | 2686, with the word lists 2341 |
| textacy | 51% | 0.54 | - | 58 |
| py-readability-metrics | 78% | 0.55 | 0.58 | 339, with the word lists 342 |

The other formulas, the lexical diversity against LexicalRichness, the method and the run are on the [comparison](https://sergeyshk.github.io/enTS/benchmark/) page.

## Features

### Object extraction

A contraction is one word; `Dr.` does not end a sentence, `p.m.` before a capital does:

```python
>>> from ents import CharNgramsExtractor, SentsExtractor, WordsExtractor

>>> SentsExtractor().extract('"Are you coming?" she asked. Dr. Smith said yes at 5 p.m. He left.')
('"Are you coming?" she asked.', 'Dr. Smith said yes at 5 p.m.', 'He left.')

>>> we = WordsExtractor(lowercase=True, stopwords=["of", "and"], filter_nums=True, ngram_range=(1, 2))
>>> we.extract("Don't count 3 kinds of lies and statistics")
("don't", 'count', 'kinds', 'lies', 'statistics', "don't_count", 'count_kinds', 'kinds_lies', 'lies_statistics')

>>> WordsExtractor(use_lexemes=True).extract("The children didn't sleep")
('the', 'child', 'do', 'sleep')

>>> CharNgramsExtractor(n=3, lowercase=True).extract("statistics")[:5]
('sta', 'tat', 'ati', 'tis', 'ist')
```

More in the [documentation](https://sergeyshk.github.io/enTS/extractors/sentences/).

<details>
<summary><b>Document parse</b></summary>

<br>

`parse_document` gives the document of a text with the analyses of enMorph in the context of the sentence and the dependency tree of enSyntax; the words of a contraction are analyzed apart:

```python
>>> from ents import parse_document

>>> document = parse_document("She didn't sleep.")
>>> [(word.form, word.lemma, word.upos, word.head, word.deprel) for word in document.words]
[('She', 'she', 'PRON', 4, 'nsubj'),
 ('did', 'do', 'AUX', 4, 'aux'),
 ("n't", 'not', 'PART', 4, 'advmod'),
 ('sleep', 'sleep', 'VERB', 0, 'root'),
 ('.', '.', 'PUNCT', 4, 'punct')]
```

More in the [documentation](https://sergeyshk.github.io/enTS/document/).

</details>

<details>
<summary><b>Syllables and stress</b></summary>

<br>

The syllables and the stresses come from the CMU Pronouncing Dictionary (`fire` has two syllables there); a word it lacks, as the compound `windowsill`, is analyzed by a rule:

```python
>>> from ents.syllables import count_syllables, stress_type, syllabify, word_stress, word_stresses

>>> count_syllables("statistics"), word_stress("statistics"), stress_type("statistics")
(3, 1, 'feminine')

>>> count_syllables("fire")
2

>>> syllabify("statistics"), syllabify("windowsill")
(['sta', 'tis', 'tics'], ['win', 'dow', 'sill'])

>>> count_syllables("windowsill"), word_stresses("windowsill")
(3, [0, 2])

>>> word_stress("understand"), word_stresses("understand")
(2, [0, 2])
```

More in the [documentation](https://sergeyshk.github.io/enTS/syllables/).

</details>

<details>
<summary><b>Basic statistics</b></summary>

<br>

A complex word has three or more syllables, a long word seven or more letters:

```python
>>> from ents import BasicStats

>>> text = "There are three kinds of lies: lies, damned lies, and statistics"
>>> BasicStats(text).print_stats()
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

More in the [documentation](https://sergeyshk.github.io/enTS/stats/basic_stats/).

</details>

<details>
<summary><b>Readability metrics</b></summary>

<br>

The formulas keep the coefficients of their authors; the grades are those of the United States. The [formulas of other languages](https://sergeyshk.github.io/enTS/stats/unadapted_readability_stats/) (`UnadaptedReadabilityStats`) - Wiener Sachtextformel, Gulpease and others - have no calibration for English: they suit comparing texts, not an English grade.

```python
>>> from ents import ReadabilityStats

>>> text = "There are three kinds of lies: lies, damned lies, and statistics"
>>> rs = ReadabilityStats(text)

>>> rs.print_stats()
           Metric            |  Value
----------------------------------------
Flesch reading ease          |  95.69
Flesch-Kincaid grade         |   2.65
Coleman-Liau index           |   8.77
Automated readability index  |   5.91
SMOG index                   |   8.84
Gunning fog index            |   8.04
FORCAST grade                |   6.36
Linsear Write grade          |   5.50
Powers-Sumner-Kearl grade    |   4.03
McAlpine EFLAW score         |  14.00
Strain index                 |   3.90
Easy listening formula (ELF) |   2.00
Wheeler-Smith index          |  10.00
Dale-Chall score             |   7.05
Spache grade                 |   3.95
Unfamiliar words (Dale 3000) |   0.18
Unfamiliar words (Dale 769)  |   0.18
LIX readability index        |  20.09
RIX readability index        |   1.00
Consensus grade              |   6.00
Reading time (min)           |   0.05

>>> rs.describe_level()
'5th grade'

>>> rs.describe_grade()
'middle school, grades 6-8 (11-14 years)'
```

The formulas of Dale-Chall and Spache look the words up in the [lists of familiar words](https://sergeyshk.github.io/enTS/familiar_words/):

```python
>>> from ents import ReadabilityStats
>>> from ents.familiar_words import find_unfamiliar_words

>>> text = "Physicians usually give injections of toxoid when a baby is six months old."
>>> rs = ReadabilityStats(text)
>>> round(rs.dale_chall, 2), rs.describe("dale_chall")
(9.14, 'grades 13-15, college')

>>> [word for *_, word in find_unfamiliar_words(text)]
['Physicians', 'usually', 'injections', 'toxoid']
```

More in the [documentation](https://sergeyshk.github.io/enTS/stats/readability_stats/).

</details>

<details>
<summary><b>Lexical diversity metrics</b></summary>

<br>

Any metric can be computed over windows of equal length, to compare texts of different lengths, with a confidence interval of the mean.

```python
>>> from ents import DiversityStats

>>> text = "There are three kinds of lies: lies, damned lies, and statistics"
>>> ds = DiversityStats(text)

>>> ds.ttr, ds.mtld, ds.yule_k
(0.8181818181818182, 16.940000000000005, 495.8677685950413)

>>> ds.frequency_spectrum
{1: 8, 3: 1}

>>> DiversityStats("The readability of a text depends on the length of its sentences and of its "
...                "words. The classic formulas measure these two quantities and combine them into "
...                "a single number. None of them measures comprehension: they measure the surface "
...                "of the text.").windowed("ttr", window_len=10)
WindowStats(mean=0.9, std=0.08164965809277258, lower=0.770077173637489, upper=1.029922826362511, n_windows=4)
```

More in the [documentation](https://sergeyshk.github.io/enTS/stats/diversity_stats/).

</details>

<details>
<summary><b>Style metrics</b></summary>

<br>

```python
>>> from ents import StyleStats

>>> ss = StyleStats("However, prior to the completion of the review the agency shall utilize the form.")
>>> ss.compound_prepositions, ss.cliches, ss.verbal_nouns
(7.142857142857142, 7.142857142857142, 50.0)

>>> ss.markers()
{'verbal_nouns': ('completion', 'review'), 'compound_prepositions': ('prior to',), 'parentheticals': ('however',), 'cliches': ('utilize',)}

>>> ss.mean_sentence_len, ss.describe("mean_sentence_len")
(14.0, 'plain English')
```

More in the [documentation](https://sergeyshk.github.io/enTS/stats/style_stats/).

</details>

<details>
<summary><b>Phonostatistics</b></summary>

<br>

The statistics are counted over the sounds of the American pronunciation, not the letters:

```python
>>> from ents import PhonStats
>>> from ents.phon_stats import transcribe

>>> transcribe("thought"), transcribe("box")
(('θ', 'ɔ', 't'), ('b', 'ɑ', 'k', 's'))

>>> ps = PhonStats("The fair breeze blew, the white foam flew, the furrow followed free")
>>> ps.n_vowels, ps.n_consonants, ps.n_sonorants, ps.n_voiced, ps.n_voiceless
(14, 23, 9, 7, 7)

>>> round(ps.p_open_syllables, 2), round(ps.mean_syllable_len, 2), ps.p_junction_hiatus
(0.5, 2.64, 0.0)
```

More in the [documentation](https://sergeyshk.github.io/enTS/stats/phon_stats/).

</details>

<details>
<summary><b>Verse statistics</b></summary>

<br>

The lines are fitted to a meter by the stresses of the pronouncing dictionary:

```python
>>> from ents import VerseStats

>>> text = """Shall I compare thee to a summer's day?
... Thou art more lovely and more temperate:
... Rough winds do shake the darling buds of May,
... And summer's lease hath all too short a date."""

>>> vs = VerseStats(text)
>>> vs.meter, vs.n_feet, vs.rhyme_schemes, vs.strophes
('iambic', 5, ('ABAB',), ('elegiac stanza',))

>>> vs.patterns
('-+-+---+-+', '-+-+---+-+', '++-+-+-+-+', '-+-+-+-+-+')
```

More in the [documentation](https://sergeyshk.github.io/enTS/stats/verse_stats/).

</details>

<details>
<summary><b>Morphological statistics</b></summary>

<br>

The words of a contraction are counted apart; the markers are shares of the finite forms, of the verb forms and of the adverbs:

```python
>>> from ents import MorphStats

>>> ms = MorphStats("If the weather is fine, we'll walk to the old bridge that was built by the Romans")

>>> ms.get_stats("verb_form", "tense", filter_none=True)
{'verb_form': {'Fin': 3, 'Inf': 1, 'Part': 1}, 'tense': {'Pres': 1, 'Past': 2}}

>>> ms.explain_text("pos", "voice", filter_none=True)[-4:]
(('built', {'pos': 'VERB', 'voice': 'Pass'}), ('by', {'pos': 'ADP'}), ('the', {'pos': 'DET'}), ('Romans', {'pos': 'PROPN'}))

>>> ms.print_markers()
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

More in the [documentation](https://sergeyshk.github.io/enTS/stats/morph_stats/).

</details>

<details>
<summary><b>Lexical sophistication statistics</b></summary>

<br>

The words are compared with a frequency dictionary of 90,359 English lemmas from the books of Google Books Ngram of 1980-2019:

```python
>>> from ents import LexicalStats
>>> from ents.datasets import FreqDict

>>> FreqDict().download()
>>> ls = LexicalStats("The felinologist examined the tabby with equanimity")
>>> round(ls.coverage, 2), round(ls.p_top1000, 2), round(ls.surprisal, 2)
(0.86, 0.57, 13.28)
```

More in the [documentation](https://sergeyshk.github.io/enTS/stats/lexical_stats/).

</details>

<details>
<summary><b>Syntactic statistics</b></summary>

<br>

```python
>>> from ents import SyntaxStats

>>> ss = SyntaxStats("The review of the accounts of the agency was carried out by the committee. The report, "
...                  "published in 2019, says that the data protection rules got changed without asking the "
...                  "clients, who want to find out why.")

>>> ss.n_clauses, ss.n_subordinate_clauses, ss.n_passive, ss.n_participle_clauses, ss.n_gerund_clauses
(5, 2, 2, 1, 1)

>>> round(ss.mean_dependency_distance, 2), ss.tree_depth, ss.mean_t_unit_len, ss.max_noun_string_len
(2.14, 5.0, 18.5, 3)

>>> ss.phrasal_verbs
('carry out', 'find out')
```

More in the [documentation](https://sergeyshk.github.io/enTS/stats/syntax_stats/).

</details>

<details>
<summary><b>Cohesion statistics</b></summary>

<br>

```python
>>> from ents import CohesionStats

>>> cs = CohesionStats("The committee approved the report. However, the report does not solve the problem. "
...                    "In other words, the committee has put off the decision because the costs are high.")

>>> cs.noun_overlap_adjacent, cs.tense_repetition, cs.n_given
(0.5, 0.5, 2)

>>> cs.c_connectors
{'because': 1, 'however': 1, 'in other words': 1}
```

More in the [documentation](https://sergeyshk.github.io/enTS/stats/cohesion_stats/).

</details>

<details>
<summary><b>Corpus measures</b></summary>

<br>

```python
>>> from ents import WordsExtractor
>>> from ents.corpus import collocations, keyness, kwic, zeta

>>> we = WordsExtractor(lowercase=True)
>>> target = we.extract("The cat was at the window and watched the birds. The birds flew away and the cat "
...                     "fell asleep at the window. Tomorrow the cat will be at the window again and will "
...                     "watch the birds.")
>>> reference = we.extract("The dog was on the floor and slept. Then the dog ate and went back to sleep. "
...                        "Tomorrow the dog will go for a walk.")

>>> [(k.word, round(k.g2, 2)) for k in keyness(target, reference, n=2, top_n=2)]
[('at_the', 3.13), ('the_birds', 3.13)]

>>> [(c.left, c.right, round(c.score, 1)) for c in collocations(target, window=2, top_n=2)]
[('at', 'window', 13.0), ('window', 'and', 12.4)]

>>> [line.keyword for line in kwic("I don’t know. Dr Smith said: “Don't go.”", "don't")]
['don’t', "Don't"]

>>> [line.keyword for line in kwic("She left early. The leaves fell.", "leave", by_lemma=True)]
['left']

>>> scores = zeta(target, reference, segment_size=10)
>>> [z.word for z in scores[:2]], [z.word for z in scores[-2:]]
(['at', 'cat'], ['went', 'dog'])
```

Words are compared as they are, so case and stop words are chosen at the extraction.

More in the [documentation](https://sergeyshk.github.io/enTS/corpus/keyness/).

</details>

<details>
<summary><b>Datasets</b></summary>

<br>

*   [english_literature](https://sergeyshk.github.io/enTS/datasets/englishliterature/) - English-language literature in the public domain: 200 works by 125 authors from England, Scotland, Ireland, the United States, Australia and Canada, from the 1590s to the 1920s, in prose, poems, drama and publicism
*   [eighteenth_century_poetry](https://sergeyshk.github.io/enTS/datasets/eighteenthcenturypoetry/) - 3,720 poems of the Eighteenth-Century Poetry Archive (ECPA) with the meter, the rhyme scheme and the tags of the stanza and the genre given by its editor (CC BY-SA 4.0)
*   [one_stop_english](https://sergeyshk.github.io/enTS/datasets/onestopenglish/) - the OneStopEnglish corpus: 186 newspaper articles, each rewritten for elementary, intermediate and advanced learners of English (CC BY-SA 4.0)
*   [freq_dict](https://sergeyshk.github.io/enTS/datasets/freqdict/) - a frequency dictionary of 90,359 English lemmas from the books of Google Books Ngram of 1980-2019: ipm, range and Juilland's D over the years, the number of books and the part of speech (CC BY 3.0)

The works of the literature come with the genre, the author, the title, the years of the first publication and the country; the records can be filtered by any of them and by the length of the text.

```python
>>> from ents.datasets import EnglishLiterature

>>> el = EnglishLiterature()
>>> el.download()
>>> for record in el.get_records(author="twain"):
...     print(record["title"], record["year_from"], len(record["text"]))
The Adventures of Tom Sawyer 1876 385319
The Adventures of Huckleberry Finn 1884 560744
A Connecticut Yankee in King Arthur's Court 1889 632947
```

The archive (27 MB) is downloaded once by `download()` into the data directory; before that `get_texts()` and `get_records()` raise `DatasetNotFoundError`.

More in the [documentation](https://sergeyshk.github.io/enTS/datasets/englishliterature/).

</details>

<details>
<summary><b>Visualizers</b></summary>

<br>

The matplotlib plots take the axes `ax` and return `Axes`; the network of collocations and the word tree are rendered by the executables of Graphviz:

```python
import matplotlib.pyplot as plt
from ents import WordsExtractor
from ents.corpus import delta
from ents.datasets import EnglishLiterature
from ents.visualizers import dendrogram_plot, pca_plot

# Three novels by H. G. Wells and three by Henry James
titles = (
    "The War of the Worlds",
    "The Time Machine",
    "Tono-Bungay",
    "Washington Square",
    "The Turn of the Screw",
    "The Ambassadors",
)
el = EnglishLiterature()
el.download()
we = WordsExtractor(lowercase=True)
novels = {title: we.extract(next(el.get_texts(title=title))) for title in titles}

fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
dendrogram_plot(delta(novels, n_mfw=200, variant="cosine"), ax=left)
pca_plot(novels, n_mfw=200, ax=right)
```

<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/enTS/master/docs/img/stylometry.png" alt="Dendrogram and principal components of six novels" width="760">
</p>

More in the [documentation](https://sergeyshk.github.io/enTS/visualizers/zipf/).

</details>

## Contributing

Bug reports, ideas and pull requests are welcome in the [issues](https://github.com/SergeyShk/enTS/issues). The development environment, the checks before a pull request and the layout of the repository are in [CONTRIBUTING.md](https://github.com/SergeyShk/enTS/blob/master/CONTRIBUTING.md); the rules of conduct are in the [code of conduct](https://github.com/SergeyShk/enTS/blob/master/CODE_OF_CONDUCT.md).

## Authors

*   Sergey Shkarin (kouki.sergey@gmail.com)

## License

[MIT](https://github.com/SergeyShk/enTS/blob/master/LICENSE.txt); the CMU Pronouncing Dictionary built into the library - [BSD 2-Clause](https://github.com/SergeyShk/enTS/blob/master/ents/resources/README.md), the word lists of Dale - public domain, the frequency dictionary of Google Books Ngram and its list of lemmas - [CC BY 3.0](https://github.com/SergeyShk/enTS/blob/master/ents/resources/README.md); of the datasets downloaded separately, the works of English literature - public domain, the poems of ECPA and the texts of OneStopEnglish - [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

## Citation

Please use the following BibTeX entry for citing **enTS** if you use it in your research or software. The same metadata is in [CITATION.cff](https://github.com/SergeyShk/enTS/blob/master/CITATION.cff) ("Cite this repository" on GitHub). The Concept DOI [10.5281/zenodo.25426631](https://doi.org/10.5281/zenodo.25426631) points at every version of the library; the DOI of a single version is on the page of its release.

```bibtex
@software{enTS,
  author = {Sergey Shkarin},
  title = {{enTS, a library for statistics extraction from texts in English}},
  year = 2026,
  doi = {10.5281/zenodo.25426631},
  url = {https://github.com/SergeyShk/enTS}
}
```
