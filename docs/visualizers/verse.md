# Rhythm of the lines

--8<-- "visualizers/verse.md:rhythm_plot"

The function is that of the [anyTS](https://sergeyshk.github.io/anyTS/visualizers/verse/) core. The patterns of the lines are the `patterns` of [`VerseStats`](../stats/verse_stats.md), and the character of a stressed syllable is `PATTERN_STRESSED` of `ents.verse_stats`:

``` python
from ents import VerseStats
from ents.verse_stats import PATTERN_STRESSED
from ents.visualizers import rhythm_plot

# Thomas Gray, Elegy Written in a Country Churchyard
elegy = """The curfew tolls the knell of parting day,
The lowing herd wind slowly o'er the lea,
The plowman homeward plods his weary way,
And leaves the world to darkness and to me."""
rhythm_plot(VerseStats(elegy).patterns, PATTERN_STRESSED)
```
