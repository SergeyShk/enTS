# Examples

Jupyter notebooks in the [examples/](https://github.com/SergeyShk/enTS/tree/master/examples) directory of the repository, with the library at work on its datasets. Each opens in Google Colab with a button and installs the library - enTS 1.0 or newer; the outputs of all cells are stored in the files, so the notebooks can be read without running.

## Text walkthrough

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/enTS/blob/master/examples/01_text_walkthrough.ipynb)

[01_text_walkthrough.ipynb](https://github.com/SergeyShk/enTS/blob/master/examples/01_text_walkthrough.ipynb) - a short story by James Joyce, *Araby*, through the tools of the library - extraction, syllables, the statistics classes, the highlighting, the plots and the corpus measures - and the same classes over the 15 stories of *Dubliners* in one table.

## Text complexity

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/enTS/blob/master/examples/02_text_complexity.ipynb)

[02_text_complexity.ipynb](https://github.com/SergeyShk/enTS/blob/master/examples/02_text_complexity.ipynb) - the 186 newspaper articles of `OneStopEnglish` in three levels: how the readability formulas order the versions of one article and the texts on different topics, what the teachers changed in the vocabulary, the grammar and the cohesion, and the norms of the school stages.

## Prose writers

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/enTS/blob/master/examples/03_prose_authors.ipynb)

[03_prose_authors.ipynb](https://github.com/SergeyShk/enTS/blob/master/examples/03_prose_authors.ipynb) - twelve novelists of `EnglishLiterature`, from Austen to Woolf: the variants of Burrows's Delta between their works, the attribution of held-out works, Zeta and the chi-square of Kilgarriff for Dickens and Austen, the comparison of James and Woolf feature by feature and the Mendenhall curves.

## Eighteenth-century verse

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/enTS/blob/master/examples/04_eighteenth_century_verse.ipynb)

[04_eighteenth_century_verse.ipynb](https://github.com/SergeyShk/enTS/blob/master/examples/04_eighteenth_century_verse.ipynb) - the 3,720 poems of `EighteenthCenturyPoetry`: meters and rhymes checked against the annotation of the editor, the stresses of the iambic pentameter in couplets, blank verse and sonnets, the forms over the century and the schemes of the sonnets.

## Corpus measures

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SergeyShk/enTS/blob/master/examples/05_corpus_measures.ipynb)

[05_corpus_measures.ipynb](https://github.com/SergeyShk/enTS/blob/master/examples/05_corpus_measures.ipynb) - American and British prose around 1900: keywords against each other and against the frequency dictionary, pairs such as `toward` and `towards`, dispersion, collocations, a concordance of `store`, the laws of Zipf and Heaps and the comparison of the corpora.

## Running locally

``` bash
uv sync --group examples
uv run jupyter lab examples/
```
