<h1 align="center">enTS</h1>

<p align="center">
  <b>English Texts Statistics</b> - a library for statistics extraction from texts in English
</p>

<p align="center">
  <a href="https://github.com/SergeyShk/enTS/actions/workflows/ci.yml"><img src="https://github.com/SergeyShk/enTS/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json" alt="Ruff"></a>
  <a href="https://github.com/SergeyShk/enTS/blob/master/LICENSE.txt"><img src="https://img.shields.io/github/license/sergeyshk/ents.svg" alt="License"></a>
</p>

---

**enTS** will compute statistics of English texts: basic counts, readability, lexical diversity, morphology, syntax, cohesion, lexical sophistication, style, phonostatistics, verse and corpus measures - by published formulas with the coefficients and the scales of their authors, and by the parts of speech, the features and the dependencies of [Universal Dependencies](https://universaldependencies.org/).

The source is a string or an [anySeg](https://github.com/SergeyShk/anySeg) document. The language-independent part comes from the [anyTS](https://github.com/SergeyShk/anyTS) core; the morphology will come from the [enMorph](https://github.com/SergeyShk/enMorph) analyzer and the dependency tree from the [enSyntax](https://github.com/SergeyShk/enSyntax) parser.

> [!WARNING]
> Work in progress: extraction, syllables and stress, basic statistics, readability, lexical diversity, corpus measures and plots are in place, the other statistics are not written yet. Versions `0.1.0.devN` are published on TestPyPI.

## Planned scope

* **0.1** - extraction of sentences, words and character N-grams; syllables and stress by the CMU Pronouncing Dictionary with a rule for the words it lacks; basic statistics; the English readability formulas (Flesch Reading Ease, Flesch-Kincaid, Gunning Fog, SMOG, Coleman-Liau, ARI, Linsear Write, FORCAST), LIX and RIX with reading time and the formulas of other languages; lexical diversity; corpus measures and stylometry with plots; the command `ents`
* **0.2** - morphology by enMorph and syntax by enSyntax: the passive, phrasal verbs, noun chains, the production units of L2SCA; cohesion with English discourse markers; Dale-Chall and Spache; lexical sophistication by a frequency dictionary; style metrics with the markers of plain English
* **0.3** - phonostatistics by pronunciation, accentual-syllabic verse with the rhyme by pronunciation, datasets and the HTML report

## Contributing

Bug reports, ideas and pull requests are welcome in the [issues](https://github.com/SergeyShk/enTS/issues). The development environment, the checks before a pull request and the layout of the repository are in [CONTRIBUTING.md](https://github.com/SergeyShk/enTS/blob/master/CONTRIBUTING.md); the rules of conduct are in the [code of conduct](https://github.com/SergeyShk/enTS/blob/master/CODE_OF_CONDUCT.md).

## License

[MIT](https://github.com/SergeyShk/enTS/blob/master/LICENSE.txt); the CMU Pronouncing Dictionary built into the library - [BSD 2-Clause](https://github.com/SergeyShk/enTS/blob/master/ents/resources/README.md)
