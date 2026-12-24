# Vocabulary growth and frequency spectrum

Two plots of the distribution of the words of a text that complement [Zipf's law](zipf.md): the growth of the vocabulary with the length of the text by Heaps' law and the frequency spectrum - how many word types occur exactly once, twice, three times. The functions take the axes `ax` and return `Axes`.

The functions are those of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/vocabulary/) core; the fit of Heaps' law is described in [`fit_heaps`](../stats/diversity_stats.md#heaps_beta) and the spectrum in [`calc_frequency_spectrum`](../stats/diversity_stats.md#frequency_spectrum). The default labels are those of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces any of them.

## Heaps' law { #heaps_plot }

--8<-- "visualizers/vocabulary.md:heaps_plot"

## Frequency spectrum { #frequency_spectrum_plot }

--8<-- "visualizers/vocabulary.md:frequency_spectrum_plot"

The lemmas of *The War of the Worlds* by H. G. Wells from the [collection of literature](../datasets/englishliterature.md):

``` python
import matplotlib.pyplot as plt

from ents import WordsExtractor
from ents.datasets import EnglishLiterature
from ents.visualizers import frequency_spectrum_plot, heaps_plot

el = EnglishLiterature()
el.download()
text = next(el.get_texts(title="The War of the Worlds"))
lemmas = WordsExtractor(use_lexemes=True, lowercase=True, filter_nums=True).extract(text)

fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
heaps_plot(lemmas, ax=left)
frequency_spectrum_plot(lemmas, ax=right)
```

![Heaps' law and the frequency spectrum](../img/vocabulary.png){: .center }

Of the 5151 lemmas of the novel 2250 occur once. The vocabulary grows faster again after 40,000 words, where the narrator describes the Martians and their machines from the ruined house.
