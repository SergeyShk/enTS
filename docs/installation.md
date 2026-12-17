# Installation

## Requirements

*   `python` 3.11 or newer
*   [`anyts`](https://sergeyshk.github.io/anyTS/) 1.0.1 or newer within 1.0, the language-independent core of the statistics: the extractors come from it with the hooks of English
*   [`anyseg`](https://github.com/SergeyShk/anySeg) 0.7 or newer within 0.7, the segmenter into tokens and sentences
*   `matplotlib` and `graphviz` for the plots, the extra `viz`

The dependencies are installed with the package, those of the plots with the extra `viz`. anySeg is written in Rust and comes as wheels for Linux, macOS and Windows on x86-64 and arm64; elsewhere pip builds it from the source, which needs [Rust](https://rustup.rs/).

## From the repository

The library is not released yet; until the first release it is installed from the repository:

``` bash
git clone https://github.com/SergeyShk/enTS.git
cd enTS
uv sync --all-groups
```

!!! note "The name of the module"
    The distribution on PyPI will be `pyents`, the package it installs is `ents`. The unrelated distribution `ents` on PyPI installs a module of the same name: the two cannot be used in one environment.
