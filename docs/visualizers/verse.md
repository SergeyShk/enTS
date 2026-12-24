# Rhythm of the lines

--8<-- "visualizers/verse.md:rhythm_plot"

The function is that of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/verse/) core. The patterns of the lines are the `patterns` of [`VerseStats`](../stats/verse_stats.md), and the character of a stressed syllable is `PATTERN_STRESSED` of `ents.verse_stats`.

The sonnet of Thomas Gray on the death of Richard West from the [collection of eighteenth-century poetry](../datasets/eighteenthcenturypoetry.md):

``` python
from ents import VerseStats
from ents.datasets import EighteenthCenturyPoetry
from ents.verse_stats import PATTERN_STRESSED
from ents.visualizers import rhythm_plot

ecp = EighteenthCenturyPoetry()
ecp.download()
sonnet = next(ecp.get_texts(author="Gray", title="Sonnet"))
rhythm_plot(VerseStats(sonnet).patterns, PATTERN_STRESSED)
```

![Rhythm of the lines](../img/rhythm.png){: .center }

In ten of the lines the weak and the strong syllables alternate strictly; lines 6, 7, 8 and 10 have a stress on a weak syllable, and line 8 none on its first strong one.
