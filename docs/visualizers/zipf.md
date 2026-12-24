# Zipf's law

--8<-- "visualizers/zipf.md:zipf"

The functions are those of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/zipf/) core. The default labels are those of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces any of them, for instance `labels={"title": "Zipf's law of a story"}`.

The lemmas of *The War of the Worlds* by H. G. Wells from the [collection of literature](../datasets/englishliterature.md):

``` python
from collections import Counter

from ents import WordsExtractor
from ents.datasets import EnglishLiterature
from ents.visualizers import zipf

el = EnglishLiterature()
el.download()
text = next(el.get_texts(title="The War of the Worlds"))
counts = Counter(WordsExtractor(use_lexemes=True, lowercase=True, filter_nums=True).extract(text))

ax = zipf(counts, n_labels=10, show_theory=True, alpha=1.0, show_fit=True)
ax.figure.savefig("zipf.png")
```

![Zipf's law](../img/zipf.png){: .center }

On logarithmic axes the frequencies fall close to a straight line. The eleven most frequent lemmas lie above the Zipf-Mandelbrot fit, the next ones below it; from about the two hundredth on it follows the list.

## Parameters

--8<-- "visualizers/zipf.md:zipf-parameters"

The Zipf-Mandelbrot fit is described in [`fit_zipf_mandelbrot`](../stats/diversity_stats.md#fit_zipf_mandelbrot).

## Theoretical law { #zipf_theory }

--8<-- "visualizers/zipf.md:zipf_theory"
