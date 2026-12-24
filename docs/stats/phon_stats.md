# Phonostatistics

``` {.python .signature}
PhonStats(source, *, words_extractor=None, window_len=3)
```

--8<-- "stats/phon_stats.md:PhonStats"

The class extends the `PhonStats` of the [anyTS](https://sergeyshk.github.io/anyTS/stats/phon_stats/) core with the sounds of English. The sounds are those of the American pronunciation of the words ([`transcribe`](#transcribe)), not their letters: `th`, `sh` and `ng` are one sound, the `gh` of `night` none, and `x` two. The classes of the sounds are the constants of `ents.constants` in the table below. The syllables are those of [`syllabify`](../syllables.md#syllabify). The `print_stats` table has the English descriptions of the core, `anyts.constants.PHON_STATS_DESC`.

| Class | Sounds | Constant |
| :---- | :----- | :------- |
| Vowels | ɑ (`hot`), æ (`cat`), ʌ (`cut`), ə (`sofa`), ɔ (`law`), ɛ (`bed`), ɜ (`bird`), ɪ (`sit`), i (`see`), ʊ (`book`), u (`blue`), and the diphthongs aʊ (`now`), aɪ (`time`), eɪ (`day`), oʊ (`go`), ɔɪ (`boy`) | `VOWEL_SOUNDS` |
| Sonorants | m, n, ŋ (`sing`), l, r, w, j (`yes`) | `SONORANT_SOUNDS` |
| Voiced obstruents | b, d, g, v, ð (`this`), z, ʒ (`measure`), dʒ (`joy`) | `VOICED_SOUNDS` |
| Voiceless obstruents | p, t, k, f, θ (`thing`), s, ʃ (`ship`), h, tʃ (`chin`) | `VOICELESS_SOUNDS` |

=== "Code"

    ``` python
    from ents import PhonStats

    # The first stanza of The Raven by Edgar Allan Poe (1845)
    raven = (
        "Once upon a midnight dreary, while I pondered, weak and weary,\n"
        "Over many a quaint and curious volume of forgotten lore-\n"
        "While I nodded, nearly napping, suddenly there came a tapping,\n"
        "As of some one gently rapping, rapping at my chamber door.\n"
        '"\'Tis some visitor," I muttered, "tapping at my chamber door-\n'
        'Only this and nothing more."'
    )
    ps = PhonStats(raven)
    ps.print_stats()
    ```

=== "Result"

    ```
                          Statistic                       |  Value
    -----------------------------------------------------------------
    Share of vowels                                       |   0.40
    Share of sonorant consonants                          |   0.33
    Share of voiced obstruents                            |   0.12
    Share of voiceless obstruents                         |   0.15
    Ratio of consonants to vowels                         |   1.52
    Share of clusters of 3 consonants or more             |   0.01
    Hiatuses per word                                     |   0.02
    Share of junctions of words with a hiatus             |   0.02
    Share of junctions of words with 4 consonants or more |   0.02
    Entropy of the CV patterns of words (bits)            |   3.75
    Hardness                                              |   0.20
    Alliteration index                                    |   0.97
    Assonance index                                       |   1.08
    Share of open syllables                               |   0.26
    Mean length of a syllable (sounds)                    |   2.52
    ```

## Parameters

--8<-- "stats/phon_stats.md:PhonStats-parameters"

`PHON_WINDOW_LEN` is a constant of `anyts.constants`.

--8<-- "stats/phon_stats.md:PhonStats-check_params"

## Attributes

--8<-- "stats/phon_stats.md:PhonStats-attributes"

=== "Code"

    ``` python
    ps.syllables[:5]
    ps.sounds[:3]
    ps.c_clusters
    ps.c_syllable_patterns
    ```

=== "Result"

    ```
    (('once',), ('u', 'pon'), ('a',), ('mid', 'night'), ('drea', 'ry'))
    (('w', 'ʌ', 'n', 's'), ('ə', 'p', 'ɑ', 'n'), ('ə',))
    {1: 90, 2: 19, 3: 1}
    {'CCV': 2, 'CCVCC': 1, 'CV': 10, 'CVC': 40, 'CVCC': 3, 'V': 10, 'VC': 16, 'VCC': 4}
    ```

## Transcription { #transcribe }

``` {.python .signature}
transcribe(word)
```

Transcribes a word into its sounds, those `PhonStats` counts: the first pronunciation of the [CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict), American, in the symbols of the International Phonetic Alphabet. The vowel of `cut` is ə without stress (`sofa`), and the vowel of `bird` and `water` is two sounds, ɜ r and ə r. The pronunciation is that of the word alone, so `the` is ð ə before a vowel too.

A word missing from the dictionary is read by its parts, as [`count_syllables`](../syllables.md#count_syllables) counts it, and a part that is no word of the dictionary by its letters: every letter takes the sounds it most often has in the dictionary among the same neighbours. On a held-out fifth of the dictionary these rules read 89% of the sounds right and more than half of the words without a mistake. Digits and words without a vowel letter (`hmpf`) have no sounds, but an abbreviation in capitals is read by its letters (`NHS`).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.phon_stats import transcribe

    transcribe("thought")
    transcribe("water")
    transcribe("gamification")
    ```

=== "Result"

    ```
    ('θ', 'ɔ', 't')
    ('w', 'ɔ', 't', 'ə', 'r')
    ('g', 'ə', 'm', 'ə', 'f', 'ə', 'k', 'eɪ', 'ʃ', 'ə', 'n')
    ```

### Sounds of the syllables { #syllable_sounds }

``` {.python .signature}
syllable_sounds(word)
```

The sounds of `transcribe` by syllable, as many syllables as [`count_syllables`](../syllables.md#count_syllables) finds. One of the letters of a doubled consonant is silent, so `hap-py` is h æ p and i. The parameter and the exception are those of `transcribe`.

=== "Code"

    ``` python
    from ents.phon_stats import syllable_sounds

    syllable_sounds("happy")
    syllable_sounds("director")
    ```

=== "Result"

    ```
    (('h', 'æ', 'p'), ('i',))
    (('d', 'ə'), ('r', 'ɛ', 'k'), ('t', 'ə', 'r'))
    ```

## Metrics

--8<-- "stats/phon_stats.md:PhonStats-metrics"

The functions of the cards are imported from `ents.phon_stats`; those that take words take them as strings and count over the sounds of their transcription.

<div class="metric-card" markdown>

### Shares of the classes of the sounds { #sound_shares }

`p_vowels` · `p_sonorants` · `p_voiced` · `p_voiceless`
{ .metric-meta }

--8<-- "stats/phon_stats.md:PhonStats-sound_shares"

</div>

<div class="metric-card" markdown>

### Ratio of the consonants to the vowels { #consonant_vowel_ratio }

`consonant_vowel_ratio`
{ .metric-meta }

--8<-- "stats/phon_stats.md:PhonStats-consonant_vowel_ratio"

</div>

<div class="metric-card" markdown>

### Consonant clusters { #consonant_clusters }

`p_heavy_clusters` · `c_clusters`
{ .metric-meta }

``` {.python .signature}
calc_consonant_clusters(text)
```

The distribution of the consonant clusters of the words by length, the attribute `c_clusters`. A cluster is a run of consonant sounds inside a word, across the syllables, a single consonant included: `country` has the clusters k (1) and n t r (3). `p_heavy_clusters` is the share of the heavy clusters:

$$
\frac{\textrm{Number of clusters of 3 consonants or more}}{\textrm{Number of clusters}}
$$

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words |

Raises:

- `SourceTypeError` - words that are not a list of strings.

=== "Code"

    ``` python
    from ents.phon_stats import calc_consonant_clusters

    calc_consonant_clusters(["country", "thing", "extra"])
    ```

=== "Result"

    ```
    {1: 3, 3: 1, 4: 1}
    ```

</div>

<div class="metric-card" markdown>

### Hiatuses { #hiatus }

`hiatuses_per_word`
{ .metric-meta }

``` {.python .signature}
calc_hiatus(text)
```

The number of hiatuses: two vowels next to each other in a word - `po-et`, `cre-ate`, `ra-di-o`. A diphthong is one vowel (`time`), and the r of `er-a` parts the vowels. `hiatuses_per_word` is the number of hiatuses of the text per word.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words |

Raises:

- `SourceTypeError` - words that are not a list of strings.

=== "Code"

    ``` python
    from ents.phon_stats import calc_hiatus

    calc_hiatus(["poet", "radio", "time", "era"])
    ```

=== "Result"

    ```
    2
    ```

</div>

<div class="metric-card" markdown>

### Junctions of words { #junctions }

`p_junction_hiatus` · `p_junction_clusters`
{ .metric-meta }

--8<-- "stats/phon_stats.md:PhonStats-junctions"

The sounds of the junction are those of the words alone: `the apple` meets two vowels, and `next street` k s t and s t r, six consonants.

=== "Code"

    ``` python
    from ents import PhonStats

    ps = PhonStats("The apple on the next street is a real treat")
    ps.p_junction_hiatus, ps.p_junction_clusters
    ```

=== "Result"

    ```
    (0.1111111111111111, 0.1111111111111111)
    ```

</div>

<div class="metric-card" markdown>

### Entropy of the CV patterns { #cv_entropy }

`cv_entropy`
{ .metric-meta }

--8<-- "stats/phon_stats.md:PhonStats-cv_entropy"

``` {.python .signature}
calc_cv_entropy(text)
```

The entropy of the CV patterns of a list of words: the higher it is, the more varied the phonetic shape of the words of the text. Words without sounds (numbers) are left out; `nan` for a text without other words.

``` {.python .signature}
cv_pattern(word)
```

The CV pattern of a word: the vowels are written V and the consonants C, over the sounds of the transcription - `thought` is CVC, `box` CVCC, `queue` CCV.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words (`calc_cv_entropy`) |
| `word` | `str` | - | Word (`cv_pattern`) |

Raises:

- `SourceTypeError` - words that are not a list of strings (`calc_cv_entropy`), a word that is not a string (`cv_pattern`).

=== "Code"

    ``` python
    from ents.phon_stats import calc_cv_entropy, cv_pattern

    cv_pattern("queue"), cv_pattern("strengths")
    calc_cv_entropy(["poet", "radio", "time", "sun"])
    ```

=== "Result"

    ```
    ('CCV', 'CCCVCCCC')
    1.5
    ```

</div>

<div class="metric-card" markdown>

### Hardness { #hardness }

`hardness`
{ .metric-meta }

--8<-- "stats/phon_stats.md:PhonStats-hardness"

A text of p, t, k and s sounds harder than a text of vowels and m, n, l, r.

</div>

<div class="metric-card" markdown>

### Alliteration and assonance { #repetition_index }

`alliteration` · `assonance`
{ .metric-meta }

``` {.python .signature}
calc_alliteration(text, *, window_len=3)
```

``` {.python .signature}
calc_assonance(text, *, window_len=3)
```

The alliteration and assonance indices of a list of words: the repetition index `calc_repetition_index` of `anyts.phon_stats` over the consonant and over the vowel sounds of the transcription of the words. The sounds count, not the letters: `city` and `sun` repeat s, `city` and `cake` nothing; every vowel counts, stressed or not.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `text` | `list[str]` | - | List of words |
| `window_len` | `int` | `3` | Window in words (`PHON_WINDOW_LEN`) |

Raises:

- `SourceTypeError` - words that are not a list of strings;
- `ParameterError` - a window that is not an integer of at least 2.

--8<-- "stats/phon_stats.md:calc_repetition_index"

--8<-- "stats/phon_stats.md:calc_repetition_index-parameters"

=== "Code"

    ``` python
    from ents.phon_stats import calc_alliteration, calc_assonance

    # Gerard Manley Hopkins, The Windhover
    line = (
        "i caught this morning morning's minion kingdom of daylight's dauphin "
        "dapple dawn drawn falcon in his riding"
    )
    words = line.split()
    calc_alliteration(words), calc_assonance(words)
    ```

=== "Result"

    ```
    (1.1513227513227515, 0.9921436588103254)
    ```

</div>

<div class="metric-card" markdown>

### Syllables { #syllables }

`p_open_syllables` · `mean_syllable_len`
{ .metric-meta }

--8<-- "stats/phon_stats.md:PhonStats-syllables"

The sounds of the syllables are those of [`syllable_sounds`](#syllable_sounds).

``` {.python .signature}
is_open_syllable(sounds)
```

Checks whether a syllable is open: an open syllable ends in a vowel, as the first one of `ta-ble`. The syllable is given by its sounds, as its letters alone do not tell how the word reads them.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `sounds` | `list[str]` | - | Sounds of the syllable, one of `syllable_sounds` |

Raises:

- `SourceTypeError` - sounds that are not a list of strings.

=== "Code"

    ``` python
    from ents.phon_stats import is_open_syllable, syllable_sounds

    [is_open_syllable(sounds) for sounds in syllable_sounds("table")]
    ```

=== "Result"

    ```
    [True, False]
    ```

</div>

## Methods

The methods `get_stats`, `to_dataframe`, [`by_parts`](basic_stats.md#by_parts), `print_stats` and `describe` are those of the [statistics interface](https://sergeyshk.github.io/anyTS/stats/stats/) of the anyTS core; the phonostatistics have no scales, so `describe` gives `None` for the statistics of `get_stats`.

=== "Code"

    ``` python
    from ents import PhonStats

    PhonStats("Peter Piper picked a peck of pickled peppers").get_stats()
    ```

=== "Result"

    ```
    {'p_vowels': 0.375,
     'p_sonorants': 0.125,
     'p_voiced': 0.09375,
     'p_voiceless': 0.40625,
     'consonant_vowel_ratio': 1.6666666666666667,
     'p_heavy_clusters': 0.0,
     'hiatuses_per_word': 0.0,
     'p_junction_hiatus': 0.0,
     'p_junction_clusters': 0.0,
     'cv_entropy': 2.5,
     'hardness': 0.8125,
     'alliteration': 0.9545454545454545,
     'assonance': 0.5384615384615384,
     'p_open_syllables': 0.25,
     'mean_syllable_len': 2.6666666666666665}
    ```
