# Stylometric plots

Plots for [stylometry](../corpus/stylometry.md): a dendrogram, the multidimensional scaling and the histograms of the distances within and between authors of the matrix of distances of [`delta`](../corpus/stylometry.md#delta), the principal components of the frequencies of the most frequent words, the distances of rolling Delta along a text, the segments of corpora by the markers of Zeta and the Mendenhall curves of several texts. The functions take the axes `ax` and return `Axes`.

The functions are those of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/stylometry/) core; the frequencies of the principal components come from [`frequency_table`](../corpus/stylometry.md#delta), the distances along a text from [`rolling_delta`](../corpus/stylometry.md#rolling_delta), the segments from [`zeta_segments`](../corpus/stylometry.md#zeta) and the curves from [`mendenhall_curve`](../corpus/stylometry.md#mendenhall). The default labels are those of `VISUALIZER_LABELS` in `anyts.constants`; `labels` replaces any of them.

## Dendrogram { #dendrogram_plot }

--8<-- "visualizers/stylometry.md:dendrogram_plot"

## Principal components { #pca_plot }

--8<-- "visualizers/stylometry.md:pca_plot"

## Multidimensional scaling { #mds_plot }

--8<-- "visualizers/stylometry.md:mds_plot"

## Distances within and between authors { #delta_histogram_plot }

--8<-- "visualizers/stylometry.md:delta_histogram_plot"

## Rolling Delta { #rolling_delta_plot }

--8<-- "visualizers/stylometry.md:rolling_delta_plot"

## Zeta scatter { #zeta_scatter_plot }

--8<-- "visualizers/stylometry.md:zeta_scatter_plot"

## Mendenhall curves { #mendenhall_plot }

--8<-- "visualizers/stylometry.md:mendenhall_plot"

``` python
import matplotlib.pyplot as plt

from ents import WordsExtractor
from ents.corpus import delta, rolling_delta, zeta, zeta_segments
from ents.visualizers import (
    delta_histogram_plot,
    dendrogram_plot,
    mds_plot,
    mendenhall_plot,
    pca_plot,
    rolling_delta_plot,
    zeta_scatter_plot,
)

texts = {
    "A": (
        "The cat was at the window and watched the birds. "
        "The birds flew away and the cat slept at the window."
    ),
    "B": "The dog was on the floor and slept. Then the dog ate and slept on the floor again.",
    "C": "Tomorrow the cat will go back to the window and watch the birds, but the dog will sleep.",
}
we = WordsExtractor(lowercase=True)
corpus = {name: we.extract(text) for name, text in texts.items()}
distances = delta(corpus, n_mfw=5)

fig, axes = plt.subplots(2, 2, figsize=(12, 10))
dendrogram_plot(distances, ax=axes[0, 0])
mds_plot(distances, ax=axes[0, 1])
pca_plot(corpus, n_mfw=5, ax=axes[1, 0])
mendenhall_plot(corpus, ax=axes[1, 1])

scores = zeta(corpus["A"], corpus["B"], segment_size=5)
preferred = [score.word for score in scores if score.zeta > 0]
avoided = [score.word for score in scores if score.zeta < 0]
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
delta_histogram_plot(distances, {"A": "cat", "B": "dog", "C": "cat"}, bins=5, ax=axes[0])
rolling_delta_plot(
    rolling_delta(corpus, corpus["A"] + corpus["B"], window=6, step=3, n_mfw=10), ax=axes[1]
)
zeta_scatter_plot(zeta_segments(corpus, preferred, avoided, segment_size=5), ax=axes[2])
```
