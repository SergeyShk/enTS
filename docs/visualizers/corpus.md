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

The plots of novels from the [collection of literature](../datasets/englishliterature.md), *The War of the Worlds* first of all:

``` python
from ents import WordsExtractor
from ents.constants import STOPWORDS
from ents.corpus import collocations, keyness
from ents.datasets import EnglishLiterature
from ents.visualizers import collocation_network, dispersion_plot, keyness_plot

el = EnglishLiterature()
el.download()
wells = ("The War of the Worlds", "The Time Machine", "Tono-Bungay")
james = ("Washington Square", "The Turn of the Screw", "The Ambassadors")
novels = {title: next(el.get_texts(title=title)) for title in wells + james}

# Where the characters and the motifs of The War of the Worlds occur
words = WordsExtractor(lowercase=True).extract(novels["The War of the Worlds"])
dispersion_plot(
    words, ["martians", "cylinder", "ogilvy", "artilleryman", "brother", "curate", "weed"]
)

# Keywords of Wells against Henry James, lemmas without stop words
we = WordsExtractor(use_lexemes=True, lowercase=True, filter_nums=True, stopwords=STOPWORDS)
lemmas = {title: we.extract(novel) for title, novel in novels.items()}
target = [lemma for title in wells for lemma in lemmas[title]]
reference = [lemma for title in james for lemma in lemmas[title]]
keyness_plot(
    keyness(target, reference, min_freq=5, top_n=10),
    keyness(target, reference, positive=False, min_freq=5, top_n=10),
    labels=("Wells", "James"),
)

# Network of the collocations of The War of the Worlds
graph = collocation_network(
    collocations(
        lemmas["The War of the Worlds"], window=3, min_freq=5, measure="log_likelihood", top_n=30
    )
)
graph.render("network", format="png")
```

![Lexical dispersion](../img/dispersion.png){: .center }

![Chart of keywords](../img/keyness.png){: .center }

![Network of collocations](../img/network.png){: .center }

The dispersion shows how the novel is built: the astronomer Ogilvy belongs to its beginning, the artilleryman comes twice, the chapters of the narrator's brother part the first meeting with the curate from the days with him in the ruined house, and the red weed grows in the second book. Beside the names of the characters, the keywords of James are `friend`, `miss` and `mrs.`; among those of Wells are `uncle`, all of it from *Tono-Bungay*, and `machine`, `hill` and `road`. The network gathers the weapons of the Martians - the heat ray, the black smoke, the fighting machines - and the places of the war: Horsell Common, Maybury Hill, Primrose Hill.
