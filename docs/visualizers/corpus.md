# Corpus plots

Plots for the [corpus measures](../corpus/keyness.md): the lexical dispersion - where in a text a word occurs, a chart of the keywords found by [`keyness`](../corpus/keyness.md) and a network of the collocations found by [`collocations`](../corpus/collocations.md). The matplotlib functions take the axes `ax` and return `Axes`: without `ax` a new figure is created, with it the plot goes into a grid of one's own; the network of collocations is built by graphviz and returns a `Graph`, as the [word tree](word_tree.md) returns a `Digraph`.

The functions are those of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/corpus/) core. The default labels of the matplotlib plots are those of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces any of them.

## Lexical dispersion { #dispersion_plot }

--8<-- "visualizers/corpus.md:dispersion_plot"

The words are extracted by [`WordsExtractor`](../extractors/words.md), in lower case with `lowercase=True`.

## Chart of keywords { #keyness_plot }

--8<-- "visualizers/corpus.md:keyness_plot"

## Network of collocations { #collocation_network }

--8<-- "visualizers/corpus.md:collocation_network"

``` python
from ents import WordsExtractor
from ents.constants import STOPWORDS
from ents.corpus import collocations, keyness
from ents.visualizers import collocation_network, dispersion_plot, keyness_plot

we = WordsExtractor(lowercase=True)
target = we.extract(
    "The cat was at the window and watched the birds. The birds flew away and the cat "
    "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
)
reference = we.extract(
    "The dog was on the floor and slept. Then the dog ate and went back to sleep. "
    "Tomorrow the dog will go for a walk."
)

# Where the words occur in the text
dispersion_plot(target, ["cat", "window", "birds"])

# Keywords of the target against the reference
keyness_plot(
    keyness(target, reference, top_n=5),
    keyness(target, reference, positive=False, top_n=5),
    labels=("Cat", "Dog"),
)

# Network of the collocations without stop words
content = WordsExtractor(lowercase=True, stopwords=STOPWORDS).extract(
    "The cat was at the window and watched the birds. The birds flew away and the cat "
    "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
)
graph = collocation_network(collocations(content, window=2, min_freq=1, top_n=10))
graph.render("network", format="png")
```
