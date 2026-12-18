# Vocabulary growth and frequency spectrum

Two plots of the distribution of the words of a text that complement [Zipf's law](zipf.md): the growth of the vocabulary with the length of the text by Heaps' law and the frequency spectrum - how many word types occur exactly once, twice, three times. The functions take the axes `ax` and return `Axes`.

The functions are those of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/vocabulary/) core; the fit of Heaps' law is described in [`fit_heaps`](../stats/diversity_stats.md#heaps_beta) and the spectrum in [`calc_frequency_spectrum`](../stats/diversity_stats.md#frequency_spectrum). The default labels are those of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces any of them.

## Heaps' law { #heaps_plot }

--8<-- "visualizers/vocabulary.md:heaps_plot"

## Frequency spectrum { #frequency_spectrum_plot }

--8<-- "visualizers/vocabulary.md:frequency_spectrum_plot"

``` python
import matplotlib.pyplot as plt

from ents import WordsExtractor
from ents.visualizers import frequency_spectrum_plot, heaps_plot

text = (
    "The cat was at the window and watched the birds. The birds flew away and the cat "
    "fell asleep at the window. Tomorrow the cat will be at the window again and will watch the birds."
)
words = WordsExtractor(lowercase=True).extract(text)

fig, (left, right) = plt.subplots(1, 2, figsize=(13, 4.5))
heaps_plot(words, ax=left)
frequency_spectrum_plot(words, ax=right)
```
