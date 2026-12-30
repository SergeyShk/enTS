# Installation

## Requirements

*   `python` 3.11 or newer
*   [`anyts`](https://sergeyshk.github.io/anyTS/) 1.1.0.dev6 or newer within 1.1, the language-independent core of the statistics: the extractors come from it with the hooks of English
*   [`anyseg`](https://github.com/SergeyShk/anySeg) 0.7 or newer within 0.7, the segmenter into tokens and sentences
*   [`enmorph`](https://github.com/SergeyShk/enMorph) 0.1.1 or newer within 0.1, the morphological analyzer: the lemmas, the parts of speech and the features of a text; its dictionary, built from Wiktionary with a context model of the UD treebanks EWT and GUM, is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
*   [`ensyntax`](https://github.com/SergeyShk/enSyntax) 0.1 or newer within 0.1, the dependency parser; its model, trained on the same treebanks, is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
*   `numpy` and `pandas`
*   `matplotlib` and `graphviz` for the plots, the extra `viz`

The dependencies are installed with the package, those of the plots with the extra `viz`. anySeg, enMorph and enSyntax are written in Rust and come as wheels for Linux, macOS and Windows on x86-64 and arm64; elsewhere pip builds them from the source, which needs [Rust](https://rustup.rs/).

!!! warning "Graphviz"
    The `graphviz` package of the extra `viz` is only a wrapper: rendering the [word tree](visualizers/word_tree.md) and the [network of collocations](visualizers/corpus.md#collocation_network) requires the executables of [Graphviz](https://graphviz.org/download/), installed separately (`brew install graphviz`, `apt install graphviz`, `conda install graphviz`), otherwise `render()` and displaying the graph in Jupyter fail with `ExecutableNotFound`. The network of collocations uses the layout engine `neato`, which newer Ubuntu ships apart (`apt install libgvplugin-neato-layout8`).

## From PyPI

The distribution on PyPI is `pyents`, the package it installs is `ents`:

``` bash
pip install pyents
pip install "pyents[viz]"  # with the plots
```

!!! note "The name of the module"
    The unrelated distribution `ents` on PyPI installs a module of the same name: the two cannot be used in one environment.

## From the repository

``` bash
git clone https://github.com/SergeyShk/enTS.git
cd enTS
uv sync --all-groups
```

## Datasets { #datasets }

The [corpus of literature](datasets/englishliterature.md), the [poems](datasets/eighteenthcenturypoetry.md), the [texts by level](datasets/onestopenglish.md) and the [frequency dictionary](datasets/freqdict.md) are downloaded once by their `download()` method; the statistics of [`LexicalStats`](stats/lexical_stats.md) by the dictionary and [`keyness`](corpus/keyness.md) against it need `FreqDict().download()` or the command [`ents download`](cli.md). The archives go to `texts` and `dicts` in the directory `ents_data` next to the installed package (`ents.constants.DEFAULT_DATA_DIR`). Where that directory cannot be written, pass another one in `data_dir` (`FreqDict(data_dir="...")`) or set the environment variable `ENTS_DATA_DIR` before the package is imported:

``` bash
export ENTS_DATA_DIR=~/ents_data
```

## Compatibility { #compatibility }

From 1.0 enTS follows [semantic versioning](https://semver.org/) by the rules of the anyTS core, [Versions and compatibility](https://sergeyshk.github.io/anyTS/versions/): they hold for what the pages of this documentation describe and for the command `ents`. The numbers of a statistic may also shift with a new version of enMorph or enSyntax, which can be installed without a new version of enTS; `ents --version` prints the versions to record with the results. The number of the records of a dataset may change too, and a record of a corpus is identified by its `id`. The default data directory does not change.
