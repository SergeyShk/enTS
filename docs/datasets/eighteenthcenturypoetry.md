# Eighteenth-century poetry

``` {.python .signature}
EighteenthCenturyPoetry(*, data_dir=DEFAULT_DATASET_DIR)
```

A collection of English poems from the [Eighteenth-Century Poetry Archive](https://www.eighteenthcenturypoetry.org) (ECPA) of Alexander Huber: 3,720 poems, the known years of birth of their poets from 1650 to 1777, 336,348 lines, 2.4 million words. The editor of the archive gave the poems their meter, their rhyme scheme and the tags of their stanza and genre, so the collection suits the study of verse and the checking of a scansion against the annotation of an editor.

The meter is given for 3,437 poems and the rhyme scheme for 3,336. The tags number 130, those of the meter (`iamb`, 3,342 poems, `anapaest`, 244, `trochee`, 121), of the length of the line (`tetrameter`, 2,113, `pentameter`, 1,752), of the stanza and the form (`couplet`, 1,478, `quatrain`, 1,027, `sonnet`, 209, `blankverse`, 129) and of the genre (`ode`, 391, `ballad`, 129) among them.

The archive (4.6 MB, a JSON Lines file) is kept in the repository of the library and downloaded once into the data directory.

!!! quote "Licence and attribution"
    ECPA is distributed under the [Creative Commons Attribution-ShareAlike 4.0 International License](https://creativecommons.org/licenses/by-sa/4.0/), and so is this dataset; the archive carries a `README.txt` with the source and the changes. Cite the source as: Huber A. (ed.) Eighteenth-Century Poetry Archive (ECPA). Oxford. [https://www.eighteenthcenturypoetry.org](https://www.eighteenthcenturypoetry.org).

Raises:

- `SourceTypeError` - a `data_dir` that is neither a string nor a `Path`.

=== "Code"

    ``` python
    from ents.datasets import EighteenthCenturyPoetry

    ecp = EighteenthCenturyPoetry()
    ecp.download()
    ecp.info["license"], ecp.authors.most_common(2), ecp.tags["sonnet"]
    ```

=== "Result"

    ```
    ('CC BY-SA 4.0', [('Matthew Prior', 117), ('Isaac Watts', 111)], 209)
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `data_dir` | `str` / `Path` | `DEFAULT_DATASET_DIR` | Path to the dataset directory; `texts` in `DEFAULT_DATA_DIR` by default, the data directory is described in [Installation](../installation.md#datasets) |

## Attributes

| Attribute | Type | Description |
| :-------- | :--- | :---------- |
| `authors` | `Counter` | Number of poems by author, read from the file |
| `tags` | `Counter` | Number of poems by tag, read from the file |
| `name` | `str` | Name of the dataset, `eighteenth_century_poetry` |
| `meta` | `dict[str, str]` | Reference information: the source, the description, the editor, the licence and the citation |
| `info` | `dict[str, str]` | The name and the reference information in one dictionary |
| `data_dir` | `Path` | Absolute path to the dataset directory |
| `filepath` | `str` | Path to the file of the dataset, `None` before the download |

The dataset iterates over its records as `get_records()` without filters: `for record in ecp` goes over the poems one at a time; a line of the file that cannot be read raises `DataFileError`.

## Methods

`download(force=False)` downloads the archive, verifies its SHA-256 checksum, extracts the file and deletes the archive. A corrupted archive is downloaded again, a missing file is downloaded again; a repeated call downloads nothing.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `force` | `bool` | `False` | Download the dataset even if it is already downloaded |

An archive that cannot be downloaded or fails the checksum twice raises `DownloadError`, an archive that cannot be extracted `DataFileError`.

`check_data()` checks that the file of the dataset is in place and returns `True`; a dataset that is not downloaded raises `DatasetNotFoundError` with the commands to download it. The other methods, `authors` and `tags` check it themselves.

`get_texts(author=None, title=None, tag=None, min_len=None, max_len=None, limit=None)` extracts the texts (without headers) from the dataset: the lines of a poem, the stanzas separated by a blank line.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `author` | `str` | `None` | Author: the words of the name or the name with initials, regardless of case and accents |
| `title` | `str` | `None` | Title: a substring, regardless of case, accents and punctuation |
| `tag` | `str` | `None` | Tag of ECPA, one of the keys of `tags` |
| `min_len` | `int` | `None` | Minimum text length (in characters) |
| `max_len` | `int` | `None` | Maximum text length (in characters) |
| `limit` | `int` | `None` | Number of texts |

The filters are combined; `author="E. Rowe"` finds Elizabeth Rowe. An `author`, a `title` or a `tag` that is not a string, a length bound that is not an integer of at least one, a minimum length above the maximum one and a `limit` that is not a non-negative integer raise `ParameterError`.

=== "Code"

    ``` python
    for text in ecp.get_texts(author="Charlotte Smith", tag="sonnet", limit=1):
        print("\n".join(text.split("\n")[:4]))
    ```

=== "Result"

    ```
    THE partial Muse has, from my earliest hours,
    Smil'd on the rugged path I'm doom'd to tread,
    And still with sportive hand has snatch'd wild flow'rs,
    To weave fantastic garlands for my head:
    ```

`get_records` with the same parameters extracts the records (with headers) from the dataset. Record fields: `id` - the identifier of the poem in ECPA, `author` - author, `birth` and `death` - the years of life (`None` when the archive does not give them), `title` - title, `text` - text, `meter` - the metrical patterns of the lines of a stanza, `rhyme` - the labels of their rhymes, `tags` - the tags. In a pattern `+` is a stressed syllable, `-` an unstressed one, `|` divides the feet, `||` is a caesura and a syllable in parentheses may be missing; the label `-` is a line that rhymes with no other.

=== "Code"

    ``` python
    from ents import VerseStats

    record = next(ecp.get_records(author="Thomas Gray", title="Elegy"))
    lines = record["text"].split("\n")
    for line, pattern, label in zip(lines, record["meter"], record["rhyme"]):
        print(label, pattern, line)

    # The meter and the feet of the lines by the scansion of enTS
    vs = VerseStats(record["text"])
    vs.meter, vs.n_feet
    ```

=== "Result"

    ```
    A -+|-+|-+|-+|-+ THE curfew tolls the knell of parting day,
    B -+|-+|-+|-+|-+ The lowing herd wind slowly o'er the lea,
    A -+|-+|-+|-+|-+ The plowman homewards plods his weary way,
    B -+|-+|-+|-+|-+ And leaves the world to darkness and to me.
    ('iambic', 5)
    ```

!!! warning "The pattern is that of the poem, not of the line"
    The editor gives the meter the poem is written in, with no inversions or missing stresses of the single lines, and gives it once for all its stanzas; a poem whose lines all have one pattern may have it once, so `meter` can be shorter than `rhyme`. A poem of irregular meter or rhyme has an empty `meter` or `rhyme`.

!!! note "Sources of the poems"
    The poems keep the spelling and the capitals of the editions the archive transcribes, most of them of the eighteenth century. A few poems stand twice, by two editions.
