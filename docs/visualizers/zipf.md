# Zipf's law

--8<-- "visualizers/zipf.md:zipf"

The functions are those of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/zipf/) core. The default labels are those of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces any of them, for instance `labels={"title": "Zipf's law of a story"}`.

``` python
from collections import Counter

from ents import WordsExtractor
from ents.visualizers import zipf

text = (
    "The cat was at the window and watched the birds. The birds flew away and the cat "
    "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
)
counts = Counter(WordsExtractor(lowercase=True).extract(text))

ax = zipf(counts, n_labels=5, show_theory=True, alpha=1.0, show_fit=True)
ax.figure.savefig("zipf.png")
```

## Parameters

--8<-- "visualizers/zipf.md:zipf-parameters"

The Zipf-Mandelbrot fit is described in [`fit_zipf_mandelbrot`](../stats/diversity_stats.md#fit_zipf_mandelbrot).

## Theoretical law { #zipf_theory }

--8<-- "visualizers/zipf.md:zipf_theory"
