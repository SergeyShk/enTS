# Installation

## Requirements

*   `python` 3.11 or newer
*   [`anyts`](https://sergeyshk.github.io/anyTS/) 1.0.1 or newer within 1.0, the language-independent core of the statistics: the extractors come from it with the hooks of English
*   [`anyseg`](https://github.com/SergeyShk/anySeg) 0.7 or newer within 0.7, the segmenter into tokens and sentences
*   [`enmorph`](https://github.com/SergeyShk/enMorph) 0.1 or newer within 0.1, the morphological analyzer: the lemmas, the parts of speech and the features of a text; its dictionary, built from Wiktionary with a context model of the UD treebanks EWT and GUM, is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
*   [`ensyntax`](https://github.com/SergeyShk/enSyntax) 0.1 or newer within 0.1, the dependency parser; its model, trained on the same treebanks, is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
*   `matplotlib` and `graphviz` for the plots, the extra `viz`

The dependencies are installed with the package, those of the plots with the extra `viz`. anySeg, enMorph and enSyntax are written in Rust and come as wheels for Linux, macOS and Windows on x86-64 and arm64; elsewhere pip builds them from the source, which needs [Rust](https://rustup.rs/).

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
