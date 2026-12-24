# Verse statistics

``` {.python .signature}
VerseStats(source)
```

The verse statistics of a text: the meter and the feet of the lines, the stresses, the endings of the lines, the rhyme with its scheme, the strophes and the form of a poem. The data source is a text with its line breaks, without the title and the name of the author, which would count as lines, or a `Document` of [anySeg](https://github.com/SergeyShk/anySeg); the statistics are computed when the object is created.

The meter of English verse is accentual-syllabic: a line is a row of feet, each with one strong place, the ictus. The text is split into lines and stanzas (by blank lines), the words take their syllables and stresses from [`ents.syllables`](../syllables.md), and every line is fitted to a meter ([algorithm](#algorithm)). A text with letters but without English words gives empty statistics - `n_lines` 0, meter `None`, shares `nan`.

Raises:

- `SourceTypeError` - a source that is neither a string nor a `Document`;
- `SourceError` - a source without letters (empty, digits and punctuation only).

=== "Code"

    ``` python
    from ents import VerseStats

    # William Shakespeare, Sonnet 18
    text = """Shall I compare thee to a summer's day?
    Thou art more lovely and more temperate:
    Rough winds do shake the darling buds of May,
    And summer's lease hath all too short a date;
    Sometime too hot the eye of heaven shines,
    And often is his gold complexion dimm'd;
    And every fair from fair sometime declines,
    By chance or nature's changing course untrimm'd;
    But thy eternal summer shall not fade,
    Nor lose possession of that fair thou ow'st;
    Nor shall death brag thou wander'st in his shade,
    When in eternal lines to time thou grow'st:
    So long as men can breathe or eyes can see,
    So long lives this, and this gives life to thee."""

    vs = VerseStats(text)
    vs.print_stats()
    ```

=== "Result"

    ```
                    Statistic                |  Value
    ----------------------------------------------------
    Number of lines                          |    14
    Number of stanzas                        |    1
    Meter                                    |  iambic
    Number of feet                           |    5
    Share of feet that depart from the meter |   0.01
    Share of ictuses without a stress        |   0.09
    Share of rhymed lines                    |   1.00
    Share of masculine endings               |   1.00
    Share of feminine endings                |   0.00
    Share of dactylic endings                |   0.00
    ```

## Attributes

| Attribute | Type | Description |
| :-------- | :--- | :---------- |
| `lines` | `tuple[str]` | Lines with English words |
| `stanzas` | `tuple[tuple[str, ...], ...]` | Lines by stanza |
| `syllables` | `tuple[tuple[str, ...], ...]` | Syllables of every line as the verse reads them, two read as one marked with `‿` |
| `stresses` | `tuple[tuple[int, ...], ...]` | Indices of the stressed syllables of every line in `syllables`, from zero |
| `patterns` | `tuple[str, ...]` | Patterns of the lines of `+` (a stressed syllable) and `-` (an unstressed one) |
| `mean_line_len` | `float` | Mean length of a line in syllables |
| `c_stressed_vowels` | `dict[str, int]` | Distribution of the vowels of the stressed syllables, in the symbols of [`transcribe`](phon_stats.md#transcribe) |
| `c_feet` | `dict[int, int]` | Distribution of the lines by the number of feet ([meter](#meter)) |
| `stress_profile` | `tuple[float, ...]` | Share of the stressed ictuses by their number in the line ([stress profile](#pyrrhics)) |
| `rhyme_schemes` | `tuple[str, ...]` | Rhyme schemes of the stanzas ([rhyme](#rhyme_scheme)) |
| `c_rhymes` | `dict[str, int]` | Distribution of the rhymed lines by the kind of the rhyme: `perfect`, `imperfect` ([rhyme](#rhyme_scheme)) |
| `strophes` | `tuple[str / None, ...]` | Names of the stanzas, `VERSE_STROPHES` ([strophes](#strophes)) |
| `form` | `str / None` | Form of the poem ([strophes](#strophes)) |
| `c_clausulas` | `dict[str, int]` | Distribution of the endings of the lines by type ([endings](#clausulas)) |

The stresses are those of the reading, not of the meter: `patterns` shows where a line departs from it. [`rhythm_plot`](../visualizers/verse.md) draws the patterns.

=== "Code"

    ``` python
    vs.syllables[6]
    vs.patterns[:4]
    vs.stresses[0]
    vs.mean_line_len
    ```

=== "Result"

    ```
    ('and', 'ev‿er', 'y', 'fair', 'from', 'fair', 'some', 'time', 'de', 'clines')
    ('-+-+---+-+', '-+-+---+-+', '++-+-+-+-+', '-+-+-+-+-+')
    (1, 3, 7, 9)
    10.0
    ```

## Metrics

Every metric is an attribute of the object; `get_stats` gives the metrics of the table, while the distributions, the schemes and the names of the cards are attributes only.

| Metric | Measures | Range | Higher means |
| :----- | :------- | :---- | :----------- |
| `n_lines`, `n_stanzas` | Number of the lines with English words and of the stanzas | 0 and above | A longer text |
| [`meter`](#meter) | Meter | `VERSE_METERS`, `None` without a meter | - |
| [`n_feet`](#meter) | Most common number of feet of a line | 1 and above, `None` without a meter | Longer lines |
| [`p_deviations`](#meter) | Share of the feet that depart from the meter | 0-1, `nan` without a meter | A freer rhythm |
| [`p_pyrrhics`](#pyrrhics) | Share of the ictuses without a stress | 0-1, `nan` without a meter | A lighter rhythm |
| [`p_rhymed`](#rhyme_scheme) | Share of the rhymed lines | 0-1, `nan` without lines | More rhymes |
| [`p_masculine`](#clausulas), [`p_feminine`](#clausulas), [`p_dactylic`](#clausulas) | Shares of the masculine, feminine and dactylic endings | 0-1, `nan` without lines | More endings of the type |

<div class="metric-card" markdown>

### Meter and feet { #meter }

`meter` · `n_feet` · `c_feet` · `p_deviations` · Tarlinskaja, 1976
{ .metric-meta }

``` {.python .signature}
detect_meter(text)
```

The meter that fits the lines of the text best (`VERSE_METERS`):

| Meter | Foot | Example |
| :---- | :--- | :------ |
| `iambic` | `-+` | The curfew tolls the knell of parting day |
| `trochaic` | `+-` | Once upon a midnight dreary, while I pondered, weak and weary |
| `anapestic` | `--+` | Not a creature was stirring, not even a mouse |
| `dactylic` | `+--` | Just for a handful of silver he left us |
| `amphibrachic` | `-+-` | Perhaps may induce you to read my petition |

`n_feet` is the most common number of feet: an iambic meter of 5 feet is the iambic pentameter. `c_feet` is the distribution of the lines, two numbers in a ballad stanza. `p_deviations` is the share of the feet that depart from the meter: an inverted foot, a missing or an extra syllable.

The meter is `None` when the departures cost more than `VERSE_MAX_COSTS`, as in free verse, the lines are longer than eight feet on average (`VERSE_MAX_LINE_FEET`), as the paragraphs of prose are, or the text has less than six feet (`VERSE_MIN_FEET`). The other statistics of such a text read its lines by the nearest meter.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Text of a poem |

The errors are those of `VerseStats`.

=== "Code"

    ``` python
    from ents.verse_stats import detect_meter

    # Edgar Allan Poe, The Raven
    detect_meter("Once upon a midnight dreary, while I pondered, weak and weary")

    # Samuel Taylor Coleridge, The Rime of the Ancient Mariner
    mariner = """Day after day, day after day,
    We stuck, nor breath nor motion;
    As idle as a painted ship
    Upon a painted ocean."""
    vs_mariner = VerseStats(mariner)
    vs_mariner.meter, vs_mariner.n_feet, vs_mariner.c_feet
    vs.meter, vs.n_feet, round(vs.p_deviations, 3)
    ```

=== "Result"

    ```
    'trochaic'
    ('iambic', 4, {3: 2, 4: 2})
    ('iambic', 5, 0.014)
    ```

</div>

<div class="metric-card" markdown>

### Stress profile { #pyrrhics }

`p_pyrrhics` · `stress_profile` · Tarlinskaja, 1976
{ .metric-meta }

`p_pyrrhics` is the share of the ictuses that fall on a syllable without a stress, as the third one of *Shall I compare thee **to** a summer's day*:

$$
\frac{\textrm{Number of ictuses without a stress}}{\textrm{Number of ictuses}}
$$

`stress_profile` is the share of the stressed ictuses by their number in the line. The last ictus counts as stressed.

=== "Code"

    ``` python
    round(vs.p_pyrrhics, 3)
    [round(share, 2) for share in vs.stress_profile]
    ```

=== "Result"

    ```
    0.086
    [0.86, 1.0, 0.79, 0.93, 1.0]
    ```

</div>

<div class="metric-card" markdown>

### Rhyme { #rhyme_scheme }

`p_rhymed` · `rhyme_schemes` · `c_rhymes`
{ .metric-meta }

``` {.python .signature}
rhyme_scheme(text)
```

The rhyme scheme of a poem: the schemes of the stanzas separated by spaces, `-` for an unrhymed line. The letters go in the order of the rhymes of the whole poem; when the 26 letters run out, the letter of the rhyme that ended first is taken again.

A line rhymes from the vowel of its last ictus on with a line at most `RHYME_WINDOW` (4) lines away, across the stanzas too. The kind of the rhyme is in `c_rhymes`:

| Rhyme | Condition | Example |
| :---- | :-------- | :------ |
| `perfect` | the same sounds | day - May, water - daughter |
| `imperfect` | the same letters | love - prove |
| | two near vowels (`VERSE_NEAR_VOWELS`) before the same sounds | heaven - given |
| | the last consonants differ in voice only | this - is |
| | an unstressed `y` with the vowel of `eye` | symmetry - eye |

The near vowels are those that rhyme in the poets of the 15th-20th centuries. The sounds are the ones of today's American pronunciation, so a rhyme that history has broken may be missed.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Text of a poem |

The errors are those of `VerseStats`.

=== "Code"

    ``` python
    from ents.verse_stats import rhyme_scheme

    # Percy Bysshe Shelley, Ode to the West Wind
    west_wind = """Make me thy lyre, even as the forest is:
    What if my leaves are falling like its own!
    The tumult of thy mighty harmonies

    Will take from both a deep, autumnal tone,
    Sweet though in sadness. Be thou, Spirit fierce,
    My spirit! Be thou me, impetuous one!"""
    rhyme_scheme(west_wind)
    VerseStats(west_wind).c_rhymes
    vs.rhyme_schemes, vs.p_rhymed
    ```

=== "Result"

    ```
    'ABA B-B'
    {'perfect': 2, 'imperfect': 3}
    (('ABABCDCDEFEFGG',), 1.0)
    ```

</div>

<div class="metric-card" markdown>

### Strophes and form { #strophes }

`strophes` · `form`
{ .metric-meta }

A stanza is named by its meter, the feet of its lines and its rhyme scheme (`VERSE_STROPHES`, the first that fits), `None` if no strophe fits:

| Strophe | Meter | Feet | Schemes |
| :------ | :---- | :--- | :------ |
| heroic couplet | iambic | 5 | aa |
| couplet | any | any | aa |
| tercet | any | any | aaa, a-a |
| elegiac stanza | iambic | 5 | abab |
| In Memoriam stanza | iambic | 4 | abba |
| rubaiyat stanza | iambic | 5 | aa-a |
| ballad stanza | iambic | 4-3-4-3 | -a-a, abab |
| short meter | iambic | 3-3-4-3 | -a-a, abab |
| quatrain | any | any | abab, abba, aabb, -a-a, aa-a, aaaa, a--a |
| limerick | any | 3-3-2-2-3 | aabba |
| quintain | any | any | ababb, abaab, aabba, abbab, ababa, abbaa, abbba |
| Venus and Adonis stanza | iambic | 5 | ababcc |
| Burns stanza | iambic | 4-4-4-2-4-2 | aaabab |
| sestet | any | any | ababcc, aabccb, aabbcc, abcabc, ababab, abbacc, -a-a-a, abccba |
| rhyme royal | iambic | 5 | ababbcc |
| ottava rima | iambic | 5 | abababcc |
| octave | any | any | ababcdcd, aabbccdd, abbacddc, abbaabba, -a-a-b-b, aaabcccb |
| Spenserian stanza | iambic | 5, the last line 6 | ababbcbcc |
| Onegin stanza | iambic | 4 | ababccddeffegg |

The form of a poem is one of these, otherwise the strophe of all its stanzas, `None` for different ones:

- a sonnet, 14 lines of iambic pentameter: `Shakespearean sonnet` (ABAB CDCD EFEF GG), `Petrarchan sonnet` (ABBA ABBA and a sestet of two or three rhymes) or `Spenserian sonnet` (ABAB BCBC CDCD EE);
- `heroic couplets`, from 6 lines on, at least two thirds of them in iambic pentameter: at least four in five of the lines rhyme with a line next to them, at least half of the lines stand in pairs and not in triplets, and the stanzas are not quintains;
- `blank verse`, of the same length and meter: at most a fifth of the lines are rhymed;
- `terza rima` (ABA BCB CDC).

A sonnet and a stanza of six lines or more keep the name when up to two lines are left without a rhyme (ABBA-BBACDECDE); only ababcdcd, -a-a-a and -a-a-b-b are matched exactly.

=== "Code"

    ``` python
    vs.form
    vs_mariner.strophes, vs_mariner.form

    # Edward Lear, A Book of Nonsense
    limerick = VerseStats("""There was an Old Man with a beard,
    Who said, 'It is just as I feared!
    Two Owls and a Hen,
    Four Larks and a Wren,
    Have all built their nests in my beard!'""")
    limerick.meter, limerick.c_feet, limerick.form
    ```

=== "Result"

    ```
    'Shakespearean sonnet'
    (('ballad stanza',), 'ballad stanza')
    ('anapestic', {2: 2, 3: 3}, 'limerick')
    ```

</div>

<div class="metric-card" markdown>

### Line endings { #clausulas }

`p_masculine` · `p_feminine` · `p_dactylic` · `c_clausulas`
{ .metric-meta }

The type of the ending of a line by the syllables after its last ictus: `masculine` - none, `feminine` - one, `dactylic` - two, `hyperdactylic` - more (`VERSE_CLAUSULAS`, as [`stress_type`](../syllables.md#stress_type) of a word). `c_clausulas` is the distribution of the lines by type, and the shares are taken over all the lines.

=== "Code"

    ``` python
    vs_mariner.c_clausulas
    vs_mariner.p_masculine, vs_mariner.p_feminine
    ```

=== "Result"

    ```
    {'masculine': 2, 'feminine': 2}
    (0.5, 0.5)
    ```

</div>

## Methods

`accentuate()` returns the text with the stresses marked: an acute accent (U+0301) is put after the vowel letter of every stressed syllable. Only the lines with English words are returned, the stanzas separated by a blank line.

=== "Code"

    ``` python
    print(vs_mariner.accentuate())
    ```

=== "Result"

    ```
    Dáy áfter dáy, dáy áfter dáy,
    We stúck, nor bréath nor mótion;
    As ídle as a páinted shíp
    Upón a páinted ócean.
    ```

The methods `get_stats`, `to_dataframe`, [`by_parts`](basic_stats.md#by_parts) (by stanzas only - the blocks between blank lines), `print_stats` and `describe` are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core. The verse statistics have no scales, so `describe` gives `None`.

=== "Code"

    ``` python
    vs.get_stats()
    ```

=== "Result"

    ```
    {'n_lines': 14,
     'n_stanzas': 1,
     'meter': 'iambic',
     'n_feet': 5,
     'p_deviations': 0.014285714285714285,
     'p_pyrrhics': 0.08571428571428572,
     'p_rhymed': 1.0,
     'p_masculine': 1.0,
     'p_feminine': 0.0,
     'p_dactylic': 0.0}
    ```

## Algorithm { #algorithm }

1.  **Syllables.** The words take the syllables and the stresses of the [pronouncing dictionary](../syllables.md). A word that the dictionary also gives with a syllable more (*temperate*, *beloved*) is read in full or short, an apostrophe for a vowel leaves it out (*heav'n*, *wander'st*), an accent marks an `e` that is read (*fixèd*).
2.  **Stresses.** Articles, possessive pronouns, short prepositions and conjunctions (`VERSE_PROCLITICS`) have no stress; other pronouns, auxiliary verbs and longer function words (`VERSE_WEAK_WORDS`) are stressed on an ictus only; the rest keep their own. A word of two syllables whose stress is not certain - the dictionary gives it on either (*present*), or lacks the word - takes the one of the meter.
3.  **Fitting.** Every line is fitted to each meter: the ictuses are the syllables that make the sum of the costs the smallest - of a stressed syllable off an ictus, an unstressed one on it, a missing and an extra syllable, an inverted foot, an ending unusual for the meter, two syllables read as one (*ev‿ery*, *many‿a*).
4.  **The meter.** The meter with the smallest sum over the text wins. A line that differs in the number of feet from more than two thirds of the lines of its place in the stanzas is fitted again, a line of another number of feet at an extra cost.

On the 1,057 lines of 73 poems of [For Better For Verse](https://prosody.lib.virginia.edu/) with the scansion of its editors, the number of feet is right for 94% of the lines, the stress for 92% of the syllables, and `meter` for 56 of the poems; 13 poems have none, 4 another one. [prosodic](https://github.com/quadrismegistus/prosodic) 3.10.0 without eSpeak reads 775 of these lines: its number of feet is right for 82% of them and its stress for 91% of the syllables, ours for 95% and 93%.

On the 93,031 lines of 1,320 English poems of the [Chicago Rhyming Poetry Corpus](https://github.com/sravanareddy/rhymedata), 97% of the pairs of rhyming lines we find are its pairs, we find 91% of its pairs, and the scheme of a stanza is the same in 73% of the stanzas. 93% of these poems have a meter; of the 694 documents of the development and the test parts of the English treebanks GUM and EWT 51 have one, all of them texts of one to five lines.

On the 3,699 poems of [`EighteenthCenturyPoetry`](../datasets/eighteenthcenturypoetry.md) with one kind of foot in the annotation of the editor, the meter is the same for 97% of the poems, and we find 92% of its 114,234 pairs of rhyming lines; `form` is `heroic couplets` for 625 of the 650 poems that the editor tagged as heroic couplets, and for one poem tagged neither as couplets nor as rhymed in pairs. The costs and the near vowels were chosen on the first two corpora, the cost of an iambus at the start of an anapestic line on the third.

## Accentuation { #accentuate }

``` {.python .signature}
accentuate(text)
```

Marks the stresses of a text by the dictionary: an acute accent (U+0301) is put after the vowel letter of the stressed syllable of every word but those of `VERSE_PROCLITICS`. The meter is not taken into account; for a poem the `VerseStats.accentuate` method serves. A text that is not a string raises `SourceTypeError`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Text |

=== "Code"

    ``` python
    from ents.verse_stats import accentuate

    print(accentuate("The statistics of the photographer are in the photograph"))
    ```

=== "Result"

    ```
    The statístics of the photógrapher áre in the phótograph
    ```

## Stanzas { #split_stanzas }

``` {.python .signature}
split_stanzas(text)
```

Splits a text into stanzas and lines: the stanzas are separated by blank lines, and the lines without an English word (numbers, asterisks, other alphabets) and the roman numerals of the parts of a poem (`II`, `IV.`) are left out. The text is normalized to NFC. A text that is not a string raises `SourceTypeError`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `str` | - | Text of a poem |

=== "Code"

    ``` python
    from ents.verse_stats import split_stanzas

    split_stanzas("We stuck, nor breath nor motion;\n\n* * *\n\nAs idle as a painted ship")
    ```

=== "Result"

    ```
    [['We stuck, nor breath nor motion;'], ['As idle as a painted ship']]
    ```
