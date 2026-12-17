# Syllables and stress

The `ents.syllables` module counts the syllables of an English word and finds its stress by the [CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict), built into the library: 126,052 words in the American pronunciation. A word takes its first pronunciation in the dictionary. A word the dictionary lacks is analyzed by its parts and by a spelling rule.

## Syllable count { #count_syllables }

``` {.python .signature}
count_syllables(word)
```

The number of vowels in the pronunciation of a word. A word missing from the dictionary is counted by its parts:

| Word | Count | Example |
| :--- | :---- | :------ |
| a possessive | the base, with a syllable more after a sibilant | Stillman's - 2, Hamas's - 3 |
| a word with a hyphen or a period | the sum of its runs of letters | COVID-19 - 2, xml-based - 4 |
| letters glued to a digit | no syllables | 21st, 1990s - 0 |
| a compound of two words of the dictionary, each of at least four letters | the sum of the two | datasheet - 3 |
| any other word | the spelling rule | gamification - 5 |

The spelling rule counts the groups of vowel letters. It splits the pairs read as two vowels (`ra-di-o`, `i-de-a`, `go-ing`), drops a silent `e` (`hope`, `makes`, `lovely`) but keeps it after a consonant and `l` or `r` (`ta-ble`, `a-cre`), and counts a syllable in a final `m` after `s` or `th` (`prism`, `rhythm`). Words missing from the dictionary are counted right in 94% of cases, as measured on a held-out fifth of the dictionary. Diacritics are dropped (`Dvořák`), and a word without a vowel letter, such as the abbreviation `CSS`, has no syllables.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.syllables import count_syllables

    count_syllables("every"), count_syllables("Hamas's"), count_syllables("1990s")
    ```

=== "Result"

    ```
    (3, 3, 0)
    ```

## Word stress { #word_stress }

``` {.python .signature}
word_stress(word)
```

The index of the stressed syllable of a word, counted from zero. It is the primary stress of the pronunciation, the last one of several (`FBI` - 2). A monosyllable is stressed on its only syllable, including the words left unstressed in the dictionary (`the`). A compound and a word of several parts are stressed on their first part (`datasheet` - 0).

A word missing from the dictionary is stressed by its ending:

| Ending | Stress | Example |
| :----- | :----- | :------ |
| `-tion`, `-ic`, `-ical`, `-ity`, `-ial`, `-ian`, `-ious`, `-ient`, `-ience` and the like | the syllable before the ending | ga-mi-fi-**ca**-tion |
| `-ee`, `-eer`, `-ese`, `-ette`, `-esque`, `-ique`, `-oon` and the like | the last syllable | brex-i-**teer** |
| any other | the third syllable from the end, the first one of a shorter word | **man**-splain-ing |

The stress of a word missing from the dictionary is right in 77% of cases, as measured on a held-out fifth of the dictionary.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Returns `None` for a word without syllables.

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.syllables import word_stress

    word_stress("today"), word_stress("water"), word_stress("gamification")
    ```

=== "Result"

    ```
    (1, 0, 3)
    ```

## All stresses { #word_stresses }

``` {.python .signature}
word_stresses(word)
```

All stressed syllables of a word in ascending order: the primary and the secondary stresses of the pronunciation (`un-der-stand` - 0 and 2), and the stresses of every part of a compound (`da-ta-sheet` - 0 and 2). A word missing from the dictionary has one stress, that of [`word_stress`](#word_stress).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Returns an empty list for a word without syllables.

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.syllables import word_stresses

    word_stresses("understand"), word_stresses("datasheet"), word_stresses("CSS")
    ```

=== "Result"

    ```
    ([0, 2], [0, 2], [])
    ```

## Stress type { #stress_type }

``` {.python .signature}
stress_type(word)
```

The class of a word by the position of its stress, that of [`word_stress`](#word_stress), with the names of the endings of verse lines:

| Type | Stress | Example |
| :--- | :----- | :------ |
| `masculine` | on the last syllable | to-**day** |
| `feminine` | on the penultimate syllable | **wa**-ter |
| `dactylic` | on the antepenultimate syllable | **beau**-ti-ful |
| `hyperdactylic` | earlier | **com**-for-ta-ble |

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Returns `None` for a word without syllables.

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.syllables import stress_type

    tuple(stress_type(word) for word in ("today", "water", "beautiful", "comfortable"))
    ```

=== "Result"

    ```
    ('masculine', 'feminine', 'dactylic', 'hyperdactylic')
    ```
