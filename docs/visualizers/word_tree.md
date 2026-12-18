# Word tree

--8<-- "visualizers/word_tree.md:wordtree"

The function is that of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/word_tree/) core. The sentences of a text come from [`SentsExtractor`](../extractors/sentences.md), their words from [`WordsExtractor`](../extractors/words.md):

``` python
from ents import SentsExtractor, WordsExtractor
from ents.visualizers import wordtree

text = (
    "The cat was at the window and watched the birds. The birds flew away and the cat "
    "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
)
we = WordsExtractor(lowercase=True)
sentences = [we.extract(sentence) for sentence in SentsExtractor().extract(text)]
graph = wordtree(sentences, "cat", max_n=3)
graph.render("wordtree", format="png")
```

## Parameters

--8<-- "visualizers/word_tree.md:wordtree-parameters"
