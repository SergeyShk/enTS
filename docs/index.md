# English Texts Statistics (enTS)

**enTS** will compute statistics of English texts: basic counts, readability, lexical diversity, morphology, syntax, cohesion, lexical sophistication, style, phonostatistics, verse and corpus measures - by published formulas with the coefficients and the scales of their authors, and by the parts of speech, the features and the dependencies of [Universal Dependencies](https://universaldependencies.org/).

The source is a string or an [anySeg](https://github.com/SergeyShk/anySeg) document. The language-independent part comes from the [anyTS](https://sergeyshk.github.io/anyTS/) core; the morphology will come from the [enMorph](https://github.com/SergeyShk/enMorph) analyzer and the dependency tree from the [enSyntax](https://github.com/SergeyShk/enSyntax) parser.

!!! warning "Work in progress"
    Extraction, syllables and stress, basic statistics, readability, lexical diversity, corpus measures and plots are in place, the other statistics are not written yet. Versions `0.1.0.devN` are published on TestPyPI.

## Planned scope

*   **0.1** - extraction of sentences, words and character N-grams; syllables and stress by the CMU Pronouncing Dictionary with a rule for the words it lacks; basic statistics; the English readability formulas (Flesch Reading Ease, Flesch-Kincaid, Gunning Fog, SMOG, Coleman-Liau, ARI, Linsear Write, FORCAST), LIX and RIX with reading time and the formulas of other languages; lexical diversity; corpus measures and stylometry with plots; the command `ents`
*   **0.2** - morphology by enMorph and syntax by enSyntax: the passive, phrasal verbs, noun chains, the production units of L2SCA; cohesion with English discourse markers; Dale-Chall and Spache; lexical sophistication by a frequency dictionary; style metrics with the markers of plain English
*   **0.3** - phonostatistics by pronunciation, accentual-syllabic verse with the rhyme by pronunciation, datasets and the HTML report

The library is installed from the repository until its first release: see [Installation](installation.md).
