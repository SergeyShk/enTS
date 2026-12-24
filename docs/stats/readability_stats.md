# Readability metrics

``` {.python .signature}
ReadabilityStats(source, *, sents_extractor=None, words_extractor=None, preset=None, filter_nums=None)
```

--8<-- "stats/readability_stats.md:ReadabilityStats"

The metrics assess readability on the side of the language - the complexity of words and syntactic constructions, not the typographic design of the text. They presume that short sentences are easier to read than long ones and long words make reading harder.

The class extends the `ReadabilityStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/readability_stats/) core, whose defaults are the original English formulas, with the [basic statistics](basic_stats.md) of enTS and the formulas fitted on English that the core keeps among the [formulas of other languages](unadapted_readability_stats.md): FORCAST, Linsear Write, Powers-Sumner-Kearl, McAlpine EFLAW, Strain, ELF and Wheeler-Smith. It also has the formulas of [Dale-Chall](#dale_chall) and [Spache](#spache), which count the words outside a list of familiar ones instead of the syllables. The `print_stats` table takes the descriptions of `READABILITY_STATS_DESC` of `ents.constants`.

=== "Code"

    ``` python
    from ents import ReadabilityStats

    text = "There are three kinds of lies: lies, damned lies, and statistics"
    rs = ReadabilityStats(text)
    rs.print_stats()
    ```

=== "Result"

    ```
               Metric            |  Value
    ----------------------------------------
    Flesch reading ease          |  95.69
    Flesch-Kincaid grade         |   2.65
    Coleman-Liau index           |   8.77
    Automated readability index  |   5.91
    SMOG index                   |   8.84
    Gunning fog index            |   8.04
    FORCAST grade                |   6.36
    Linsear Write grade          |   5.50
    Powers-Sumner-Kearl grade    |   4.03
    McAlpine EFLAW score         |  14.00
    Strain index                 |   3.90
    Easy listening formula (ELF) |   2.00
    Wheeler-Smith index          |  10.00
    Dale-Chall score             |   7.05
    Spache grade                 |   3.95
    Unfamiliar words (Dale 3000) |   0.18
    Unfamiliar words (Dale 769)  |   0.18
    LIX readability index        |  20.09
    RIX readability index        |   1.00
    Consensus grade              |   6.00
    Reading time (min)           |   0.05
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` / `BasicStats` | - | Data source (a string, a Document or ready basic statistics) |
| `sents_extractor` | `SentsExtractor` | `None` | Sentence extraction tool |
| `words_extractor` | `WordsExtractor` | `None` | Word extraction tool |
| `preset` | `str` | `None` | Coefficient preset: `original`, the only one; `None` - the class attribute `default_preset` |
| `filter_nums` | `bool` | `None` | Leave out the numbers among the words; `None` - the class attribute `filter_nums`, `True` in enTS, for ready `BasicStats` - as in them; a value that differs from theirs raises `ParameterError` |

The four metrics over the lists of familiar words need the parts of speech and the lemmas: a string is analyzed by [enMorph](https://github.com/SergeyShk/enMorph) when one of them is first read, and for a `Document` without them they are `nan`. They read the text itself, not the words and the sentences of the extractors.

The object keeps the basic statistics of the text in `bs`, the name of the preset in `preset`, read-only, and the coefficients of the preset by formula in `coefficients`, a copy that can be changed for one object. A ready `BasicStats(text)` counts the numbers as words; the formulas of `ReadabilityStats(text)` come from `BasicStats(text, filter_nums=True)`, as a number has no syllables, and the reading time counts the numbers left out.

## Metrics

A formula is computed by the function of its card on the counts of `bs`, and Dale-Chall and Spache, which count the numbers as words, on those of `BasicStats(text)`. The Flesch reading ease, Flesch-Kincaid, Coleman-Liau, ARI, SMOG and Gunning fog take their coefficients from `coefficients`, the coefficients of their authors (the preset `original` of `ents.constants.READABILITY_PRESETS`); the other formulas have none. A formula of counts gives `nan` when the number of words or of sentences it divides by is zero, and a count that is not an integer or is negative raises `ParameterError`. The formulas made for German and Italian are computed by the [`UnadaptedReadabilityStats`](unadapted_readability_stats.md) class.

| Metric | Measures | Range | Higher means |
| :----- | :------- | :---- | :----------- |
| [`flesch_reading_ease`](#flesch_reading_ease) | Ease of reading by the sentence length and the syllables per word | Nominally 0-100, above 100 for the simplest texts and below 0 for the hardest | An easier text |
| [`flesch_kincaid_grade`](#flesch_kincaid_grade) | Grade by the sentence length and the syllables per word | Years of schooling, below 0 for the simplest texts | A harder text |
| [`coleman_liau_index`](#coleman_liau_index) | Grade by the letters and the sentences per 100 words | Years of schooling, below 0 for the simplest texts | A harder text |
| [`automated_readability_index`](#automated_readability_index) | Grade by the letters per word and the sentence length | Years of schooling, below 0 for the simplest texts | A harder text |
| [`smog_index`](#smog_index) | Grade by the polysyllabic words per sentence | Years of schooling | A harder text |
| [`gunning_fog_index`](#gunning_fog_index) | Grade by the sentence length and the share of complex words | Years of schooling | A harder text |
| [`forcast`](#forcast) | Grade by the monosyllabic words, for technical texts | 5-20 | A harder text |
| [`linsear_write`](#linsear_write) | Grade by the easy and the hard words per sentence | -1 and above | A harder text |
| [`powers_sumner_kearl`](#powers_sumner_kearl) | Grade by the sentence length and the syllables per word, for primary school texts | Any | A harder text |
| [`eflaw`](#eflaw) | Words and mini words per sentence, for readers of English as a foreign language | 1 and above | A harder text |
| [`strain_index`](#strain_index) | Syllables of three sentences | 0 and above | A harder text |
| [`elf`](#elf) | Syllables above one per word, per sentence, for texts read aloud | 0 and above | A harder text |
| [`wheeler_smith`](#wheeler_smith) | Words of two syllables or more per sentence, for primary school texts | 0 and above | A harder text |
| [`dale_chall`](#dale_chall) | Sentence length and the share of the words outside the Dale list of 3000 words | 3.6 and above | A harder text |
| [`spache`](#spache) | Grade by the sentence length and the share of the words outside the Dale list of 769 words, for primary school texts | 0.8 and above | A harder text |
| [`p_unfamiliar_3000`](#dale_chall), [`p_unfamiliar_769`](#spache) | Share of the words outside the Dale lists | 0-1 | A harder text |
| [`lix`](#lix) | Sentence length and the share of long words | 0 and above | A harder text |
| [`rix`](#rix) | Long words per sentence | 0 and above | A harder text |
| [`consensus_grade`](#consensus_grade) | Median of the grade formulas and the reading ease as a grade | Years of schooling | A harder text |
| [`reading_time`](#reading_time) | Reading time at the reading speed (`reading_speed`) | Minutes, above 0 | A longer text |
| [`mu_index`](https://sergeyshk.github.io/anyTS/stats/readability_stats/#mu_index) | Legibilidad µ of the core for Spanish: mean word length in letters against its variance; outside `get_stats` | Above 0, `nan` with fewer than two words or without variability | An easier text |

<div class="metric-card" markdown>

### Flesch reading ease { #flesch_reading_ease }

`flesch_reading_ease` · Flesch, 1948
{ .metric-meta }

``` {.python .signature}
calc_flesch_reading_ease(n_syllables, n_words, n_sents, *, a=1.015, b=84.6, c=206.835, messages=None)
```

--8<-- "stats/readability_stats.md:calc_flesch_reading_ease"

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `n_syllables` | `int` | - | Number of syllables |
| `n_words` | `int` | - | Number of words |
| `n_sents` | `int` | - | Number of sentences |
| `a` | `float` | `1.015` | Coefficient a, at the mean sentence length |
| `b` | `float` | `84.6` | Coefficient b, at the mean word length |
| `c` | `float` | `206.835` | Coefficient c, the constant |
| `messages` | `dict[str, str]` | `None` | Messages of the errors by key, in place of those of the library |

The scale of `describe_level` and `describe` is that of the [scales](#scales). Source: Flesch, R. A new readability yardstick. *Journal of Applied Psychology*, 32(3), 1948.

</div>

<div class="metric-card" markdown>

### Flesch-Kincaid grade { #flesch_kincaid_grade }

`flesch_kincaid_grade` · Kincaid et al., 1975
{ .metric-meta }

``` {.python .signature}
calc_flesch_kincaid_grade(n_syllables, n_words, n_sents, *, a=0.39, b=11.8, c=15.59, messages=None)
```

--8<-- "stats/readability_stats.md:calc_flesch_kincaid_grade"

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `n_syllables` | `int` | - | Number of syllables |
| `n_words` | `int` | - | Number of words |
| `n_sents` | `int` | - | Number of sentences |
| `a` | `float` | `0.39` | Coefficient a, at the mean sentence length |
| `b` | `float` | `11.8` | Coefficient b, at the mean word length |
| `c` | `float` | `15.59` | Coefficient c, the constant |
| `messages` | `dict[str, str]` | `None` | Messages of the errors by key, in place of those of the library |

Source: Kincaid, J. P., Fishburne, R. P., Rogers, R. L., Chissom, B. S. Derivation of new readability formulas for Navy enlisted personnel. Research Branch Report 8-75, 1975.

</div>

<div class="metric-card" markdown>

### Coleman-Liau index { #coleman_liau_index }

`coleman_liau_index` · Coleman and Liau, 1975
{ .metric-meta }

``` {.python .signature}
calc_coleman_liau_index(n_letters, n_words, n_sents, *, a=0.0588, b=0.296, c=15.8, messages=None)
```

--8<-- "stats/readability_stats.md:calc_coleman_liau_index"

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `n_letters` | `int` | - | Number of letters of the words |
| `n_words` | `int` | - | Number of words |
| `n_sents` | `int` | - | Number of sentences |
| `a` | `float` | `0.0588` | Coefficient a, at the letters per 100 words |
| `b` | `float` | `0.296` | Coefficient b, at the sentences per 100 words |
| `c` | `float` | `15.8` | Coefficient c, the constant |
| `messages` | `dict[str, str]` | `None` | Messages of the errors by key, in place of those of the library |

Source: Coleman, M., Liau, T. L. A computer readability formula designed for machine scoring. *Journal of Applied Psychology*, 60(2), 1975.

</div>

<div class="metric-card" markdown>

### Automated readability index (ARI) { #automated_readability_index }

`automated_readability_index` · Smith and Senter, 1967
{ .metric-meta }

``` {.python .signature}
calc_automated_readability_index(n_letters, n_words, n_sents, *, a=4.71, b=0.5, c=21.43, messages=None)
```

--8<-- "stats/readability_stats.md:calc_automated_readability_index"

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `n_letters` | `int` | - | Number of letters of the words |
| `n_words` | `int` | - | Number of words |
| `n_sents` | `int` | - | Number of sentences |
| `a` | `float` | `4.71` | Coefficient a, at the letters per word |
| `b` | `float` | `0.5` | Coefficient b, at the mean sentence length |
| `c` | `float` | `21.43` | Coefficient c, the constant |
| `messages` | `dict[str, str]` | `None` | Messages of the errors by key, in place of those of the library |

Source: Smith, E. A., Senter, R. J. *Automated readability index*. AMRL-TR-66-220, Aerospace Medical Research Laboratories, 1967.

</div>

<div class="metric-card" markdown>

### SMOG index { #smog_index }

`smog_index` · McLaughlin, 1969
{ .metric-meta }

``` {.python .signature}
calc_smog_index(n_complex, n_sents, *, a=1.043, b=30, c=3.1291, messages=None)
```

--8<-- "stats/readability_stats.md:calc_smog_index"

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `n_complex` | `int` | - | Number of polysyllabic words |
| `n_sents` | `int` | - | Number of sentences |
| `a` | `float` | `1.043` | Coefficient a, at the square root |
| `b` | `float` | `30` | Coefficient b, the number of sentences of the sample |
| `c` | `float` | `3.1291` | Coefficient c, the constant |
| `messages` | `dict[str, str]` | `None` | Messages of the errors by key, in place of those of the library |

Source: McLaughlin, G. H. SMOG grading: a new readability formula. *Journal of Reading*, 12(8), 1969.

</div>

<div class="metric-card" markdown>

### Gunning fog index { #gunning_fog_index }

`gunning_fog_index` · Gunning, 1952
{ .metric-meta }

``` {.python .signature}
calc_gunning_fog_index(n_complex, n_words, n_sents, *, a=0.4, messages=None)
```

--8<-- "stats/readability_stats.md:calc_gunning_fog_index"

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `n_complex` | `int` | - | Number of complex words |
| `n_words` | `int` | - | Number of words |
| `n_sents` | `int` | - | Number of sentences |
| `a` | `float` | `0.4` | Coefficient a |
| `messages` | `dict[str, str]` | `None` | Messages of the errors by key, in place of those of the library |

Every word of three or more syllables is complex: the exceptions of Gunning (proper names, compounds of easy words, verbs that reach three syllables by `-ed` or `-es`) are not applied. Source: Gunning, R. *The technique of clear writing*. McGraw-Hill, 1952.

</div>

<div class="metric-card" markdown>

### FORCAST { #forcast }

`forcast` · Caylor et al., 1973
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_forcast"

</div>

<div class="metric-card" markdown>

### Linsear Write { #linsear_write }

`linsear_write`
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_linsear_write"

</div>

<div class="metric-card" markdown>

### Powers-Sumner-Kearl { #powers_sumner_kearl }

`powers_sumner_kearl` · [Powers et al. 1958](https://doi.org/10.1037/h0043254)
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_powers_sumner_kearl"

</div>

<div class="metric-card" markdown>

### McAlpine EFLAW { #eflaw }

`eflaw` · McAlpine, 2005
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_eflaw"

</div>

<div class="metric-card" markdown>

### Strain index { #strain_index }

`strain_index` · [Nirmaldasan 2007](https://strainindex.wordpress.com/2007/09/25/hello-world/)
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_strain_index"

</div>

<div class="metric-card" markdown>

### Easy listening formula { #elf }

`elf` · [Fang 1966](https://doi.org/10.1080/08838156609363529)
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_elf"

</div>

<div class="metric-card" markdown>

### Wheeler-Smith { #wheeler_smith }

`wheeler_smith` · Wheeler and Smith, 1954
{ .metric-meta }

--8<-- "stats/unadapted_readability_stats.md:calc_wheeler_smith"

</div>

<div class="metric-card" markdown>

### Dale-Chall { #dale_chall }

`dale_chall` · `p_unfamiliar_3000` · Dale and Chall, 1948
{ .metric-meta }

``` {.python .signature}
calc_dale_chall(n_unfamiliar_words, n_words, n_sents, *, a=0.1579, b=0.0496, c=3.6365)
```

$$DC = 0.1579 \cdot PDW + 0.0496 \cdot ASL + 3.6365$$

$PDW$ is the percentage of the words outside the Dale list of 3000 words, `p_unfamiliar_3000` times 100, and $ASL$ the mean sentence length in words. The words are looked up by [the rules of Dale and Chall](../familiar_words.md#find_unfamiliar_words), which tell a name and a form of a listed word by the lemma and the part of speech; they are the tokens of the text, a contraction one word (`isn't`), with the numbers among them. The constant is always added, as in the article; some tools add it only above 5% of unfamiliar words. The correction table of the article turns the score into the grades of the school whose pupils can read the text with understanding, and `describe` gives them (`ents.constants.DALE_CHALL_LEVELS`):

| Score | Grades |
| :---- | :----- |
| below 5 | 4 and below |
| 5-6 | 5-6 |
| 6-7 | 7-8 |
| 7-8 | 9-10 |
| 8-9 | 11-12 |
| 9-10 | 13-15, college |
| 10 and above | 16 and above, college graduate |

The formula is made for the texts of the fourth grade and above. The New Dale-Chall formula (1995) has its own list and coefficients, which are not free; with a list of your own, [`find_unfamiliar_words`](../familiar_words.md#find_unfamiliar_words) counts the words outside it.

The article counts three samples of a pamphlet by hand; `ReadabilityStats` finds the same 6 and 20 unfamiliar words in the first two, and 16 of 17 in the third.

=== "Code"

    ``` python
    from ents.readability_stats import calc_dale_chall

    calc_dale_chall(6, 132, 7)
    ```

=== "Result"

    ```
    5.289541558441559
    ```

The medians of the two formulas by genre in the treebank [UD English GUM](https://github.com/UniversalDependencies/UD_English-GUM), by its own annotation:

| Genre | `p_unfamiliar_3000` | `dale_chall` | `p_unfamiliar_769` | `spache` |
| :---- | -----: | -----: | -----: | -----: |
| Conversation | 0.11 | 5.74 | 0.19 | 3.32 |
| Fiction | 0.12 | 6.20 | 0.23 | 5.06 |
| How-to guides | 0.17 | 7.06 | 0.28 | 5.19 |
| Interviews | 0.21 | 7.64 | 0.26 | 5.40 |
| News | 0.24 | 8.30 | 0.33 | 6.52 |
| Academic | 0.35 | 10.21 | 0.42 | 7.85 |

Source: Dale, E., Chall, J. S. A formula for predicting readability. *Educational Research Bulletin*, 27(1), 1948.

</div>

<div class="metric-card" markdown>

### Spache { #spache }

`spache` · `p_unfamiliar_769` · Spache, 1953
{ .metric-meta }

``` {.python .signature}
calc_spache(n_unfamiliar_words, n_words, n_sents, *, a=0.086, b=0.141, c=0.839)
```

$$S = 0.141 \cdot ASL + 0.086 \cdot PDW + 0.839$$

$PDW$ is the percentage of the words outside the Dale list of 769 words, `p_unfamiliar_769` times 100. The value is the grade of a text for the primary school; the formula is made for grades 1 to 3, and above the fourth Dale-Chall serves better. The revised formula (1974) has another list, which is not free.

=== "Code"

    ``` python
    from ents.readability_stats import calc_spache

    calc_spache(12, 100, 10)
    ```

=== "Result"

    ```
    3.2809999999999993
    ```

Source: Spache, G. A new readability formula for primary-grade reading materials. *The Elementary School Journal*, 53(7), 1953.

</div>

<div class="metric-card" markdown>

### LIX readability index { #lix }

`lix` · Björnsson, 1968
{ .metric-meta }

--8<-- "stats/readability_stats.md:calc_lix"

These bands, `ents.constants.LIX_LEVELS`, are the scale of `describe_level` and `describe`; its last band is open above.

</div>

<div class="metric-card" markdown>

### RIX readability index { #rix }

`rix` · Anderson, 1983
{ .metric-meta }

--8<-- "stats/readability_stats.md:calc_rix"

These bands, `ents.constants.RIX_LEVELS`, are the scale of `describe_level` and `describe`.

</div>

<div class="metric-card" markdown>

### Consensus grade { #consensus_grade }

`consensus_grade`
{ .metric-meta }

--8<-- "stats/readability_stats.md:ReadabilityStats-consensus"

The grade formulas of enTS (`ents.constants.READABILITY_GRADE_STATS`) are Flesch-Kincaid, Coleman-Liau, ARI, SMOG, Gunning fog and Linsear Write, as in `text_standard` of [textstat](https://github.com/textstat/textstat) without [Dale-Chall](#dale_chall).

--8<-- "stats/readability_stats.md:calc_consensus_grade"

``` {.python .signature}
flesch_reading_ease_to_grade(flesch_reading_ease, *, grades=((90, 5), (80, 6), (70, 7), (60, 8.5), (50, 10), (40, 11), (30, 12)), below=13, messages=None)
```

--8<-- "stats/readability_stats.md:flesch_reading_ease_to_grade"

The bands are those of `text_standard` of textstat after the table of Flesch (1948): 90-100 - 5, 80-90 - 6, 70-80 - 7, 60-70 - 8.5, 50-60 - 10, 40-50 - 11, 30-40 - 12, below 30 - 13 (`ents.constants.READING_EASE_GRADES`).

=== "Code"

    ``` python
    from ents.readability_stats import calc_consensus_grade, flesch_reading_ease_to_grade

    flesch_reading_ease_to_grade(95.69)
    calc_consensus_grade([2.65, 8.77, 5.91, 8.84, 8.04, 5.5], flesch_reading_ease=95.69)
    ```

=== "Result"

    ```
    5
    6.0
    ```

</div>

<div class="metric-card" markdown>

### Reading time { #reading_time }

`reading_time` · `reading_time_by_speed(wpm)` · `reading_time_by_norm(norm)` · Brysbaert, 2019
{ .metric-meta }

``` {.python .signature}
calc_reading_time(n_words, *, wpm=238, messages=MESSAGES)
```

--8<-- "stats/readability_stats.md:calc_reading_time"

The default speed is the silent reading speed of adults in English, 238 words per minute, and the norm `adult` of `reading_time_by_norm` gives 183 words per minute aloud and 238 silently (`READING_SPEED_NORMS` of `ents.constants`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `n_words` | `int` | - | Number of words |
| `wpm` | `float` | `238` | Reading speed, words per minute (`READING_SPEED_WPM`) |
| `messages` | `dict[str, str]` | `MESSAGES` | Messages of the errors by key, a keyword |

Source: Brysbaert, M. How many words do we read per minute? A review and meta-analysis of reading rate. *Journal of Memory and Language*, 109, 2019.

</div>

## Methods

--8<-- "stats/readability_stats.md:ReadabilityStats-describe_grade"

--8<-- "stats/readability_stats.md:ReadabilityStats-describe_level"

--8<-- "stats/readability_stats.md:ReadabilityStats-describe"

--8<-- "stats/readability_stats.md:ReadabilityStats-reading_time_by_speed"

--8<-- "stats/readability_stats.md:ReadabilityStats-reading_time_by_norm"

--8<-- "stats/readability_stats.md:ReadabilityStats-get_stats"

--8<-- "stats/readability_stats.md:ReadabilityStats-print_stats"

=== "Code"

    ``` python
    rs.describe_grade(), rs.describe_grade("smog_index")
    rs.describe_level(), rs.describe_level("lix")
    rs.reading_time_by_speed(200), rs.reading_time_by_norm("adult")
    {stat: rs.describe(stat) for stat in rs.get_stats()}
    ```

=== "Result"

    ```
    ('middle school, grades 6-8 (11-14 years)', 'high school, grades 9-12 (14-18 years)')
    ('5th grade', "very easy texts, children's books")
    (0.055, (0.060109289617486336, 0.046218487394957986))
    {'flesch_reading_ease': '5th grade',
     'flesch_kincaid_grade': 'elementary school, grades 1-5 (6-11 years)',
     'coleman_liau_index': 'high school, grades 9-12 (14-18 years)',
     'automated_readability_index': 'middle school, grades 6-8 (11-14 years)',
     'smog_index': 'high school, grades 9-12 (14-18 years)',
     'gunning_fog_index': 'middle school, grades 6-8 (11-14 years)',
     'forcast': None,
     'linsear_write': 'middle school, grades 6-8 (11-14 years)',
     'powers_sumner_kearl': None,
     'eflaw': None,
     'strain_index': None,
     'elf': None,
     'wheeler_smith': None,
     'dale_chall': 'grades 9-10',
     'spache': None,
     'p_unfamiliar_3000': None,
     'p_unfamiliar_769': None,
     'lix': "very easy texts, children's books",
     'rix': '4th grade',
     'consensus_grade': 'middle school, grades 6-8 (11-14 years)',
     'reading_time': None}
    ```

The methods `to_dataframe` and [`by_parts`](basic_stats.md#by_parts) are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core.

## Scales { #scales }

`describe_level` reads the reading ease by the school levels of Flesch (`ents.constants.READING_EASE_LEVELS`, How to Write Plain English, 1979), Dale-Chall by the grades of its [correction table](#dale_chall), LIX by the text types of Björnsson and RIX by the grades of Anderson; `describe` reads the grade formulas of the consensus grade and the consensus grade itself by the school stages of [`grade_to_age`](#grade_to_age), and the other metrics have no scale.

| Reading ease | Level |
| :----------- | :---- |
| `90-100` | 5th grade |
| `80-90` | 6th grade |
| `70-80` | 7th grade |
| `60-70` | 8th and 9th grade |
| `50-60` | 10th to 12th grade |
| `30-50` | college |
| `10-30` | college graduate |
| `< 10` | professional |

### School stage and age { #grade_to_age }

``` {.python .signature}
grade_to_age(grade, *, levels=((1, 5, 'elementary school, grades 1-5', '6-11 years'), (6, 8, 'middle school, grades 6-8', '11-14 years'), (9, 12, 'high school, grades 9-12', '14-18 years'), (13, 16, 'college', '18-22 years')), above=('graduate school', 'over 22 years'), messages=None)
```

--8<-- "stats/readability_stats.md:grade_to_age"

The stages are those of the United States (`ents.constants.GRADE_AGE_LEVELS` and `POSTGRADUATE_LEVEL`):

| Grade | Stage | Age |
| :---- | :---- | :-- |
| 1-5 | elementary school, grades 1-5 | 6-11 years |
| 6-8 | middle school, grades 6-8 | 11-14 years |
| 9-12 | high school, grades 9-12 | 14-18 years |
| 13-16 | college | 18-22 years |
| above 16 | graduate school | over 22 years |

=== "Code"

    ``` python
    from ents.readability_stats import grade_to_age

    grade_to_age(6.0), grade_to_age(17)
    ```

=== "Result"

    ```
    ('middle school, grades 6-8 (11-14 years)', 'graduate school (over 22 years)')
    ```

### Band of a scale { #scale_level }

--8<-- "stats/readability_stats.md:scale_level"

## Norms of the school stages { #level_norms }

The `ents.constants.LEVEL_NORMS` table holds the usual ranges of five features in the texts for the readers of a [school stage](#grade_to_age): the quartiles, so half of the texts of the stage lie outside a range. The texts are the prose for independent reading, 100 words and longer, of [Appendix B](https://edu.wyoming.gov/downloads/standards/ela_appendix_b.pdf) of the Common Core State Standards (2010), the exemplars that educators chose for the grades: stories (`fiction`) and essays, speeches, documents and popular science (`informational`). A stage has norms of a genre from 10 texts on, so the fiction of grades 6-8, with 9 texts, has none.

| Genre | Grades | Texts | Words per sentence | Letters per word | Share of words of 3+ syllables | MTLD | Consensus grade |
| :---- | :----- | :---- | :----------------- | :--------------- | :----------------------------- | :--- | :-------------- |
| `fiction` | 1-5 | 22 | 8.5-15.0 | 3.82-4.28 | 0.021-0.05 | 55-86 | 4.0-7.0 |
| `fiction` | 9-12 | 33 | 14.2-26.2 | 4.2-4.4 | 0.051-0.105 | 79-108 | 6.0-11.0 |
| `informational` | 1-5 | 22 | 8.8-14.2 | 3.99-4.38 | 0.031-0.094 | 51-80 | 4.5-7.0 |
| `informational` | 6-8 | 19 | 16.9-19.8 | 4.28-4.91 | 0.089-0.153 | 57-94 | 8.8-11.5 |
| `informational` | 9-12 | 57 | 18.3-25.6 | 4.39-4.84 | 0.094-0.168 | 59-92 | 9.0-14.0 |

The consensus grade of a text is not the grade of its readers: it runs above the grade in primary school and below it in the fiction of high school, so compare it with the norm of the stage. The texts for grades 1-5 include those for beginning readers, with about 8 words a sentence and a consensus grade of 3. The fiction of high school is mostly classics, from Cervantes to Morrison. The features of a text shorter than 100 words, MTLD above all, are not comparable with the norms.

``` {.python .signature}
level_features(source)
```

The features of a text that have norms: words per sentence, letters per word, the share of words of three or more syllables, MTLD and the consensus grade, without the numbers. The features of a `Document` are those of its text. A source that is neither a string nor a `Document` raises `SourceTypeError`, a source without words `SourceError`.

``` {.python .signature}
level_norms(grade, *, genre='fiction')
```

The norms of the stage of a grade by feature, or `None` for a stage without norms.

``` {.python .signature}
describe_level_norm(stat, value, grade, *, genre='fiction')
```

The value of a feature against the norm: below it, within it (the quartiles included) or above it, the bands of `ents.constants.LEVEL_NORM_BANDS`; `None` for a stage without norms and for `nan`. An unknown feature raises `UnknownStatError`, and a grade that is not a finite number, a value that is not a number and an unknown genre raise `ParameterError`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `source` | `str` / `Document` | - | Data source (a string or a Document object) |
| `stat` | `str` | - | Name of a feature of `ents.constants.LEVEL_NORMS_DESC` |
| `value` | `float` | - | Value of the feature |
| `grade` | `float` | - | Grade of the reader |
| `genre` | `str` | `'fiction'` | Genre of the norms: `fiction` or `informational` |

=== "Code"

    ``` python
    from ents.datasets import EnglishLiterature
    from ents.readability_stats import describe_level_norm, level_features, level_norms

    level_norms(4)["words_per_sent"], level_norms(7)
    level_norms(7, genre="informational")["consensus_grade"]
    text = next(EnglishLiterature().get_texts(title="Wizard of Oz"))
    features = level_features(text)
    {stat: describe_level_norm(stat, value, 4) for stat, value in features.items()}
    ```

=== "Result"

    ```
    ((8.5, 15.0), None)
    (8.8, 11.5)
    {'words_per_sent': 'above the norm of the stage',
     'letters_per_word': 'within the norm of the stage',
     'p_smog_complex_words': 'within the norm of the stage',
     'mtld': 'within the norm of the stage',
     'consensus_grade': 'within the norm of the stage'}
    ```

## Check on levelled texts { #levelled_texts }

How the metrics agree with the people who level texts, on three collections (the correlation of the reading ease with the opposite sign):

- Common Core - the rank correlation with the grades of the 162 texts of the [norms](#level_norms) and of the fiction of grades 6-8;
- CLEAR - the rank correlation with the judgements of teachers on 4,724 excerpts for grades 3-12 ([Crossley et al. 2022](https://doi.org/10.3758/s13428-022-01802-x));
- OneStopEnglish - the share of the 186 articles of the [dataset](../datasets/onestopenglish.md) whose elementary, intermediate and advanced versions the metric puts in this order.

| Metric | Common Core | CLEAR | OneStopEnglish |
| :----- | :---------- | :---- | :------------- |
| [`flesch_reading_ease`](#flesch_reading_ease) | 0.60 | 0.56 | 97 % |
| [`flesch_kincaid_grade`](#flesch_kincaid_grade) | 0.61 | 0.55 | 98 % |
| [`coleman_liau_index`](#coleman_liau_index) | 0.51 | 0.49 | 90 % |
| [`automated_readability_index`](#automated_readability_index) | 0.58 | 0.52 | 98 % |
| [`smog_index`](#smog_index) | 0.61 | 0.57 | 96 % |
| [`gunning_fog_index`](#gunning_fog_index) | 0.62 | 0.56 | 97 % |
| [`forcast`](#forcast) | 0.47 | 0.42 | 77 % |
| [`linsear_write`](#linsear_write) | 0.60 | 0.51 | 97 % |
| [`powers_sumner_kearl`](#powers_sumner_kearl) | 0.61 | 0.57 | 98 % |
| [`eflaw`](#eflaw) | 0.58 | 0.40 | 95 % |
| [`strain_index`](#strain_index) | 0.60 | 0.52 | 97 % |
| [`elf`](#elf) | 0.61 | 0.58 | 98 % |
| [`wheeler_smith`](#wheeler_smith) | 0.59 | 0.55 | 98 % |
| [`dale_chall`](#dale_chall) | 0.58 | 0.59 | 100 % |
| [`spache`](#spache) | 0.58 | 0.57 | 99 % |
| [`p_unfamiliar_3000`](#dale_chall) | 0.51 | 0.54 | 98 % |
| [`p_unfamiliar_769`](#spache) | 0.42 | 0.49 | 98 % |
| [`lix`](#lix) | 0.61 | 0.57 | 98 % |
| [`rix`](#rix) | 0.61 | 0.59 | 98 % |
| [`consensus_grade`](#consensus_grade) | 0.58 | 0.55 | 73 % |

Most metrics order the versions of one text almost without errors, except FORCAST and Coleman-Liau, and texts on different subjects only roughly. Of the formulas Dale-Chall, RIX and ELF agree with the teachers best, FORCAST, EFLAW and Coleman-Liau worst; the 162 texts of Common Core are too few to rank metrics with close values. The consensus grade, rounded to halves, gives two versions the same grade in a quarter of the articles and reverses the order in one article. The formulas of other libraries on the same texts are on the page of the [comparison](../benchmark.md).
