# Syllables and stress

The `ents.syllables` module counts the syllables of an English word, divides it into them and finds its stress by the [CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict), built into the library: 126,052 words in the American pronunciation. A word takes its first pronunciation in the dictionary. A word the dictionary lacks is analyzed by its parts and by a spelling rule.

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
| a word of the dictionary with `-s`, `-ed` or `-ing` | the word, with a syllable more for `-ing`, for `-s` after a sibilant and for `-ed` after `t` and `d` | intuitions - 4, affectioned - 3, clasping - 2 |
| a verb with the old `-est` or `-eth` | the verb with a syllable | growest - 2 |
| an apostrophe for a vowel, as in verse | the word of the dictionary without the vowel | heav'n - 1, confin'd - 2 |
| an `e` with an accent in `-èd` | a syllable | fixèd - 2 |
| a British or an old spelling | the American word of the dictionary | organised - 3, favourable - 4, surprized - 2 |
| an adverb in `-ly` | the adjective of the dictionary with a syllable | sublimely - 3, tolerably - 4 |
| `un-`, `re-`, `dis-`, `mis-`, `non-`, `pre-`, `en-`, `im-`, `in-`, `trans-` or `with-` before a word of the dictionary | the word with the syllable of the prefix | untamed - 2 |
| capitals without a vowel letter | the names of the letters | NHS - 3, MPs - 2 |
| a compound of two words of the dictionary, each of at least four letters | the sum of the two | datasheet - 3 |
| any other word | a spelling rule over the vowel letters | gamification - 5 |

Words missing from the dictionary are counted right in 95% of cases, as measured on a held-out fifth of the dictionary. Diacritics are dropped (`Dvořák`), the ligatures `æ` and `œ` read as `ae` and `oe` (`Cæsar` - 2), titles in full (`Dr.` - 2, as doctor), and another word without a vowel letter (`hmpf`) has no syllables. An abbreviation with a vowel letter that the dictionary lacks is read as a word (`IMF` - 1).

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

## Division into syllables { #syllabify }

``` {.python .signature}
syllabify(word)
```

The written syllables of a word. The sounds of its pronunciation are divided first, then its letters by the sounds they stand for:

| Rule | Example |
| :--- | :------ |
| the consonants between two vowels go to the next syllable as far as a word may begin with them | se-cret, coun-try |
| a stressed short vowel keeps one of them | cit-y, sys-tem |
| an `s` before a consonant stays after a vowel | dis-play |
| a silent `e` ends its syllable | hope-less |
| every syllable has a letter of a doubled consonant | hap-py |

The division follows the sounds, not the suffixes, so it differs from the hyphenation of a dictionary in words such as rea-so-ning. The syllables are in lower case, without hyphens and digits. They are as many as [`count_syllables`](#count_syllables) finds, but a word that is not read by its letters (`Dr.`, `BMW`) is one piece.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Returns an empty list for a word without syllables.

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.syllables import syllabify

    syllabify("beautiful"), syllabify("happiness"), syllabify("well-known")
    ```

=== "Result"

    ```
    (['beau', 'ti', 'ful'], ['hap', 'pi', 'ness'], ['well', 'known'])
    ```

## Word stress { #word_stress }

``` {.python .signature}
word_stress(word)
```

The index of the stressed syllable of a word, counted from zero. It is the primary stress of the pronunciation, the last one of several (`FBI` - 2). A monosyllable is stressed on its only syllable, including the words left unstressed in the dictionary (`the`). A compound is stressed on its first part (`datasheet` - 0), a word with a hyphen or a period on its last part (`post-war` - 1).

A form or a variant of a word of the dictionary ([above](#count_syllables)) keeps its stress (`untamed` - 1). Any other missing word is stressed by its ending:

| Ending | Stress | Example |
| :----- | :----- | :------ |
| `-tion`, `-ic`, `-ical`, `-ity`, `-ial`, `-ian`, `-ious`, `-ient`, `-ience` and the like | the syllable before the ending | ga-mi-fi-**ca**-tion |
| `-ee`, `-eer`, `-ese`, `-ette`, `-esque`, `-ique`, `-oon` and the like | the last syllable | brex-i-**teer** |
| any other | the third syllable from the end, the first one of a shorter word | **man**-splai-ning |

The stress of a word missing from the dictionary is right in 81% of cases, as measured on a held-out fifth of the dictionary.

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

All stressed syllables of a word in ascending order: the primary and the secondary stresses of the pronunciation (`un-der-stand` - 0 and 2), and the stresses of every part of a compound or a word with a hyphen (`da-ta-sheet` - 0 and 2, `post-war` - 0 and 1). A word counted by the spelling rule has one stress, that of [`word_stress`](#word_stress).

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word |

Returns an empty list for a word without syllables.

Raises:

- `SourceTypeError` - a word that is not a string.

=== "Code"

    ``` python
    from ents.syllables import word_stresses

    word_stresses("understand"), word_stresses("datasheet"), word_stresses("hmpf")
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
