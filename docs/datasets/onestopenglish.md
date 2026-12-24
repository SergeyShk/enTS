# Texts by level

``` {.python .signature}
OneStopEnglish(*, data_dir=DEFAULT_DATASET_DIR)
```

The [OneStopEnglish](https://github.com/nishkalavallabhi/OneStopEnglishCorpus) corpus of Sowmya Vajjala and Ivana Lučić: 186 newspaper articles, each rewritten by teachers for three levels of learners of English, 558 texts and 379,000 words. The texts of an article tell the same story in simpler and in harder words, so the collection suits the [checking of readability formulas](../stats/readability_stats.md#levelled_texts) and the study of text simplification.

| Level | Key | Texts | Words | Words in a text |
| :---- | :-- | :---- | :---- | :-------------- |
| Elementary | `elementary` | 186 | 99,515 | 535 |
| Intermediate | `intermediate` | 186 | 126,097 | 678 |
| Advanced | `advanced` | 186 | 153,356 | 824 |

The archive (0.4 MB, a JSON Lines file) is kept in the repository of the library and downloaded once into the data directory.

!!! quote "Licence and attribution"
    The corpus is distributed under the [Creative Commons Attribution-ShareAlike 4.0 International License](https://creativecommons.org/licenses/by-sa/4.0/), and so is this dataset; the archive carries a `README.txt` with the source and the changes. Cite the source as: Vajjala S., Lučić I. [OneStopEnglish corpus: A new corpus for automatic readability assessment and text simplification](https://aclanthology.org/W18-0535). Proceedings of the Thirteenth Workshop on Innovative Use of NLP for Building Educational Applications, 2018, 297-304.

Raises:

- `SourceTypeError` - a `data_dir` that is neither a string nor a `Path`.

=== "Code"

    ``` python
    from ents.datasets import OneStopEnglish

    ose = OneStopEnglish()
    ose.download()
    ose.info["license"], ose.levels
    ```

=== "Result"

    ```
    ('CC BY-SA 4.0', ('elementary', 'intermediate', 'advanced'))
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `data_dir` | `str` / `Path` | `DEFAULT_DATASET_DIR` | Path to the dataset directory; `texts` in `DEFAULT_DATA_DIR` by default, the data directory is described in [Installation](../installation.md#datasets) |

## Attributes

| Attribute | Type | Description |
| :-------- | :--- | :---------- |
| `levels` | `tuple[str]` | Tuple of levels, from the easiest: `elementary`, `intermediate`, `advanced` |
| `name` | `str` | Name of the dataset, `one_stop_english` |
| `meta` | `dict[str, str]` | Reference information: the source, the description, the authors, the licence and the citation |
| `info` | `dict[str, str]` | The name and the reference information in one dictionary |
| `data_dir` | `Path` | Absolute path to the dataset directory |
| `filepath` | `str` | Path to the file of the dataset, `None` before the download |

The dataset iterates over its records as `get_records()` without filters: `for record in ose` goes over the texts one at a time; a line of the file that cannot be read raises `DataFileError`.

## Methods

`download(force=False)` downloads the archive, verifies its SHA-256 checksum, extracts the file and deletes the archive. A corrupted archive is downloaded again, a missing file is downloaded again; a repeated call downloads nothing.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `force` | `bool` | `False` | Download the dataset even if it is already downloaded |

An archive that cannot be downloaded or fails the checksum twice raises `DownloadError`, an archive that cannot be extracted `DataFileError`.

`check_data()` checks that the file of the dataset is in place and returns `True`; a dataset that is not downloaded raises `DatasetNotFoundError` with the commands to download it. The other methods check it themselves.

`get_texts(level=None, title=None, min_len=None, max_len=None, limit=None)` extracts the texts (without headers) from the dataset, a paragraph on a line.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `level` | `str` | `None` | Level: `elementary`, `intermediate` or `advanced` |
| `title` | `str` | `None` | Title: a substring, regardless of case, accents and punctuation |
| `min_len` | `int` | `None` | Minimum text length (in characters) |
| `max_len` | `int` | `None` | Maximum text length (in characters) |
| `limit` | `int` | `None` | Number of texts |

The filters are combined. An unknown level, a `title` that is not a string, a length bound that is not an integer of at least one, a minimum length above the maximum one and a `limit` that is not a non-negative integer raise `ParameterError`.

=== "Code"

    ``` python
    for text in ose.get_texts(title="Banksy"):
        print(text.split("\n")[0])
    ```

=== "Result"

    ```
    The auction of a Banksy painting that disappeared from the wall of a north London shop was stopped just moments before it was going to be sold.
    The controversial auction of a Banksy mural that disappeared from the wall of a north London shop was dramatically stopped just moments before it was going to be sold.
    The controversial auction of a Banksy mural that disappeared from the wall of a north London shop in mysterious circumstances was dramatically halted just moments before it was due to go under the hammer.
    ```

`get_records` with the same parameters extracts the records (with headers) from the dataset. Record fields: `id` - the level and the name of the article in the corpus (`elementary/Banksy`), `level` - level, `title` - title, `text` - text. The records go by level in the order of `levels`, within a level by the name of the article.

=== "Code"

    ``` python
    from statistics import mean

    from ents import ReadabilityStats

    # The mean consensus grade of the readability formulas by level
    for level in ose.levels:
        texts = ose.get_texts(level=level)
        print(level, round(mean(ReadabilityStats(text).consensus_grade for text in texts), 1))
    ```

=== "Result"

    ```
    elementary 9.2
    intermediate 10.7
    advanced 12.1
    ```

!!! note "Titles"
    The texts of one article share the title, the name of its file in the corpus; `Billionaires` and `Japan` are the titles of two articles each, and `id` tells them apart.
