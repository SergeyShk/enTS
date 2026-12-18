# Literature fingerprinting

``` {.python .signature}
fingerprinting(texts, *, segment_len=10, metric=None, x_size=800, y_size=600, cmap='viridis', ax=None, labels=None, messages=None)
```

--8<-- "visualizers/fingerprinting.md:fingerprinting"

The function is that of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/fingerprinting/) core; the measures of [lexical diversity](../stats/diversity_stats.md), functions of a list of words such as `calc_ttr` or `calc_simpson_index`, serve as the `metric`. The default title is that of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces it.

The paragraphs of a text, one block each, by Simpson's index:

``` python
from ents import WordsExtractor
from ents.diversity_stats import calc_simpson_index
from ents.extractors import split_paragraphs
from ents.visualizers import fingerprinting

text = (
    "The cat was at the window and watched the birds. The birds flew away and the cat "
    "fell asleep at the window.\n\n"
    "Tomorrow the cat will be at the window again and will watch the birds, and the birds "
    "will fly away again.\n\n"
    "The dog was on the floor and slept. Then the dog ate and went back to sleep."
)
we = WordsExtractor(lowercase=True)
texts = [we.extract(paragraph) for paragraph in split_paragraphs(text)]
fingerprinting(texts, segment_len=5, metric=calc_simpson_index)
```

## Parameters

--8<-- "visualizers/fingerprinting.md:fingerprinting-parameters"
