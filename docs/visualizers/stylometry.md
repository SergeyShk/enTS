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

Three novels by H. G. Wells and three by Henry James from the [collection of literature](../datasets/englishliterature.md):

``` python
import matplotlib.pyplot as plt

from ents import WordsExtractor
from ents.corpus import delta
from ents.datasets import EnglishLiterature
from ents.visualizers import dendrogram_plot, mds_plot, mendenhall_plot, pca_plot

el = EnglishLiterature()
el.download()
wells = ("The War of the Worlds", "The Time Machine", "Tono-Bungay")
james = ("Washington Square", "The Turn of the Screw", "The Ambassadors")
we = WordsExtractor(lowercase=True)
novels = {title: we.extract(next(el.get_texts(title=title))) for title in wells + james}
distances = delta(novels, n_mfw=200, variant="cosine")

# Dendrogram and principal components
fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
dendrogram_plot(distances, ax=left)
pca_plot(novels, n_mfw=200, ax=right)

# Multidimensional scaling and Mendenhall curves
fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
mds_plot(distances, ax=left)
mendenhall_plot({title: novels[title] for title in (wells[0], james[0], james[2])}, ax=right)
```

![Dendrogram and principal components](../img/stylometry.png){: .center }

![Multidimensional scaling and Mendenhall curves](../img/mds_mendenhall.png){: .center }

Cosine Delta over the 200 most frequent words tells the authors apart: the dendrogram joins the novels of each author before it joins the two groups, and the first principal component puts Wells on one side and James on the other. The Mendenhall curves are close to each other; James has more words of two to four letters.

Four works each by Doyle, Dickens and Woolf: the distances between all twelve, rolling Delta over *A Study in Scarlet* followed by *Mrs. Dalloway* with the other three works of every author as the reference, and the segments by the markers of Zeta of Doyle against Woolf:

``` python
from ents.corpus import rolling_delta, zeta, zeta_segments
from ents.visualizers import delta_histogram_plot, rolling_delta_plot, zeta_scatter_plot

corpus, authors = {}, {}
for author in ("Doyle", "Dickens", "Woolf"):
    for record in el.get_records(author=author, genre="prose", limit=4):
        corpus[record["title"]] = we.extract(record["text"])
        authors[record["title"]] = author
unseen = ("A Study in Scarlet", "Mrs. Dalloway")
known = {author: [] for author in authors.values()}
for title, author in authors.items():
    if title not in unseen:
        known[author] += corpus[title]

scores = zeta(known["Doyle"], known["Woolf"], segment_size=1000)
preferred = [score.word for score in scores[:200]]
avoided = [score.word for score in scores[-200:]]
groups = {
    "Doyle": known["Doyle"],
    "Woolf": known["Woolf"],
    **{title: corpus[title] for title in unseen},
}

fig, axes = plt.subplot_mosaic(
    [["rolling", "rolling"], ["histogram", "zeta"]], figsize=(11, 9), layout="constrained"
)
rolling_delta_plot(
    rolling_delta(known, corpus[unseen[0]] + corpus[unseen[1]], window=5000, step=1000),
    ax=axes["rolling"],
)
delta_histogram_plot(delta(corpus, n_mfw=100, variant="cosine"), authors, ax=axes["histogram"])
zeta_scatter_plot(zeta_segments(groups, preferred, avoided, segment_size=1000), ax=axes["zeta"])
```

![Rolling Delta, distances within and between authors and Zeta](../img/stylometry_authors.png){: .center }

Rolling Delta finds not only the border of the two novels, at the word 43,554. Doyle is the nearest author while Watson tells the story; the tale of Utah in the second part, from the word 21,905 to the word 36,921, is nearer to Dickens or to Woolf. All the distances within the authors but one are smaller than any distance between them, and on the markers of Zeta most segments of the two unseen novels fall among those of their authors.
