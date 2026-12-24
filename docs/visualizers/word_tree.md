# Word tree

--8<-- "visualizers/word_tree.md:wordtree"

The function is that of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/word_tree/) core. The sentences of a text come from [`SentsExtractor`](../extractors/sentences.md), their words from [`WordsExtractor`](../extractors/words.md).

The tree of the sentences of *The War of the Worlds* by H. G. Wells from the [collection of literature](../datasets/englishliterature.md):

``` python
from ents import SentsExtractor, WordsExtractor
from ents.datasets import EnglishLiterature
from ents.visualizers import wordtree

el = EnglishLiterature()
el.download()
text = next(el.get_texts(title="The War of the Worlds"))

we = WordsExtractor(lowercase=True)
sentences = [we.extract(sentence) for sentence in SentsExtractor().extract(text)]
graph = wordtree(sentences, "martians", max_n=3)
graph.render("wordtree", format="png")
```

![Word tree](../img/wordtree.png){: .center }

## Parameters

--8<-- "visualizers/word_tree.md:wordtree-parameters"
