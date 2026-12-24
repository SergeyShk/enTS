# Literature fingerprinting

``` {.python .signature}
fingerprinting(texts, *, segment_len=10, metric=None, x_size=800, y_size=600, cmap='viridis', ax=None, labels=None, messages=None)
```

--8<-- "visualizers/fingerprinting.md:fingerprinting"

The function is that of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/fingerprinting/) core; the measures of [lexical diversity](../stats/diversity_stats.md), functions of a list of words such as `calc_ttr` or `calc_simpson_index`, serve as the `metric`. The default title is that of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces it.

*Ulysses* by James Joyce from the [collection of literature](../datasets/englishliterature.md), a block for every 5000 words, by the type-token ratio, the default `metric`:

``` python
from ents import WordsExtractor
from ents.corpus import split_windows
from ents.datasets import EnglishLiterature
from ents.visualizers import fingerprinting

el = EnglishLiterature()
el.download()
text = next(el.get_texts(title="Ulysses"))

we = WordsExtractor(lowercase=True)
texts = [we.extract(window) for window in split_windows(text, window=5000)]
fingerprinting(texts, segment_len=500, x_size=1000, y_size=300)
```

![Literature fingerprinting](../img/fingerprinting.png){: .center }

The blocks go in the order of the novel. The last four, the monologue of Molly Bloom, are among the darkest: her words repeat. The two brightest places are lists of words that do not: the medley of slang that ends the episode of the hospital, in the fifth block of the fourth row, and the inventory of the house Leopold Bloom dreams of, in the second block of the last row.

## Parameters

--8<-- "visualizers/fingerprinting.md:fingerprinting-parameters"
