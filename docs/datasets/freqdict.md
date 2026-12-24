# Frequency dictionary

``` {.python .signature}
FreqDict(*, data_dir=DEFAULT_DATASET_DIR)
```

A frequency dictionary of English lemmas built from the American books of [Google Books Ngram](https://storage.googleapis.com/books/ngrams/books/datasetsv3.html) (version 20200217): 90,359 lemmas (108,718 rows of a lemma and a part of speech) of the books of 1980-2019, 415 billion words. Every row has the frequency per million words (ipm), the range (the number of years out of 40 in which the lemma occurs), Juilland's D over the years (0-100) and the number of books with the most widespread form of the lemma. The parts of speech are those of Google, with the names of Universal Dependencies: `NOUN`, `PROPN`, `VERB`, `ADJ`, `ADV`, `PRON`, `DET`, `ADP`, `CONJ` (coordinating and subordinating together), `PART` (with the adverbs of the phrasal verbs), `NUM` and `INTJ`.

The dictionary is built by `scripts/build_freq_dict.py` from the 1-grams: only the forms tagged with a part of speech and made of letters are counted (numbers in figures, punctuation and the tag `X` are dropped, but for the interjections: `oh`, `yeah`), and every form goes to its key by [`lemma_key`](#lemma_key). Google splits the contractions, and so does enTS: `they're` is `they` and `be`, `don't` is `do` and `not`, and the possessive `'s` is a lemma of its own. Google has no tag for proper nouns, so a noun form capitalized in at least 90% of its occurrences is `PROPN` and keeps its form, but for some usual nouns and acronyms (`university`, `internet`, `TV`). A participle that is more often an adjective in the treebanks of Universal Dependencies (`pleased`, `involved`), a verb to Google, is `ADJ` and a lemma of its own. The rows below 0.1 ipm or found in fewer than 5 years are left out. The dispersion is computed on the relative frequency of every year; the number of books is a lower bound, as a book with several forms of the lemma is counted once.

For a lookup the parts of speech of a lemma are merged: the frequencies are summed, the range, the dispersion and the number of books are the greatest ones. The dictionary is read once per process, so a `FreqDict()` for every text is cheap. It is the source of the frequencies of [`LexicalStats`](../stats/lexical_stats.md), and the embedded list of the [frequency bands](../stats/lexical_stats.md#bands) holds its 10,000 most frequent lemmas, without the proper nouns and the lemmas that are not words. The dictionary size is `CORPUS_SIZE`, 414,664,252,877 words.

The archive (0.9 MB) is kept in the repository of the library and downloaded once into the data directory, by `download()` or by the command [`ents download`](../cli.md).

!!! quote "Licence and attribution"
    The dictionary is derived from Google Books Ngram, which is licensed under the [Creative Commons Attribution 3.0 Unported License](https://creativecommons.org/licenses/by/3.0/), and is distributed under the same licence; the archive carries a `README.txt` with the source and the changes. Cite the source as: Michel J.-B. et al. Quantitative analysis of culture using millions of digitized books. Science 331 (6014), 2011.

Raises:

- `SourceTypeError` - a `data_dir` that is neither a string nor a `Path`.

=== "Code"

    ``` python
    from ents.datasets import FreqDict

    fd = FreqDict()
    fd.download()
    fd.info["license"]
    ```

=== "Result"

    ```
    'CC BY 3.0'
    ```

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `data_dir` | `str` / `Path` | `DEFAULT_DATASET_DIR` | Path to the dictionary directory; `dicts` in `DEFAULT_DATA_DIR` by default, the data directory is described in [Installation](../installation.md#datasets) |

## Attributes

| Attribute | Type | Description |
| :-------- | :--- | :---------- |
| `name` | `str` | Name of the dataset, `freq_dict` |
| `meta` | `dict[str, str]` | Reference information: the source, the description, the author, the licence and the citation |
| `info` | `dict[str, str]` | The name and the reference information in one dictionary |
| `data_dir` | `Path` | Absolute path to the dictionary directory |
| `filepath` | `str` | Path to the file of the dictionary, `None` before the download |
| `entries` | `Mapping[str, Entry]` | Entries by lemma, the parts of speech merged, read-only |
| `min_ipm` | `float` | Minimum frequency in the dictionary (0.1) |
| `word_ipm` | `Mapping[str, float]` | Frequencies by the key a word form reaches without a part of speech, read-only: the rows of the proper nouns go to `lemma_key` of their forms (`adams` to `adam`); the reference of [`keyness`](../corpus/keyness.md) |

``` {.python .signature}
Entry(lemma, pos, ipm, range, dispersion, docs)
```

An entry of the dictionary: a named tuple.

| Field | Type | Description |
| :---- | :--- | :---------- |
| `lemma` | `str` | Lemma in lower case |
| `pos` | `tuple[str, ...]` | Parts of speech of the lemma |
| `ipm` | `float` | Frequency per million words, summed over the parts of speech |
| `range` | `int` | Number of years out of 40 (1980-2019) in which the lemma occurs |
| `dispersion` | `int` | Juilland's D over the years, from 0 to 100 |
| `docs` | `int` | Number of books with the most widespread form of the lemma |

The dictionary iterates over its records as `get_records()` without filters: `for record in fd` goes over the 108,718 rows of a lemma and a part of speech, while `len(fd)` counts the 90,359 lemmas with their parts of speech merged, as `lookup` and `in` see them.

## Methods

`download(force=False)` downloads the archive, verifies its SHA-256 checksum, extracts the file and deletes the archive. A corrupted archive is downloaded again, a missing file is downloaded again; after the call the dictionary is read anew.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `force` | `bool` | `False` | Download the dictionary even if it is already downloaded |

An archive that cannot be downloaded or fails the checksum twice raises `DownloadError`, an archive that cannot be extracted `DataFileError`.

`check_data()` checks that the file of the dictionary is in place and returns `True`; a dictionary that is not downloaded raises `DatasetNotFoundError` with the commands to download it, and names a dictionary of another version in the directory, which this version of enTS does not read. The other methods and the attributes of the entries and frequencies check it themselves.

`lookup(lemma)` returns the entry of a lemma in any case, `None` for a lemma out of the dictionary; `ipm(lemma)` returns the frequency of a lemma per million words, 0 for a lemma out of the dictionary. The argument is a key of the dictionary, not a word form: `mice` is looked up by `lemma_key("mice")` (`mouse`). The same holds for `in`; [`LexicalStats`](../stats/lexical_stats.md) and [`keyness`](../corpus/keyness.md) go to the keys themselves.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `lemma` | `str` | - | Lemma |

A lemma that is not a string raises `SourceTypeError`.

=== "Code"

    ``` python
    from ents.datasets.freq_dict import lemma_key

    fd.lookup("Cat")
    fd.lookup("god")
    fd.lookup("mice"), fd.ipm(lemma_key("mice"))
    fd.ipm("color"), fd.ipm("colour")
    "cat" in fd, len(fd), sum(1 for _ in fd)
    ```

=== "Result"

    ```
    Entry(lemma='cat', pos=('NOUN',), ipm=46.59, range=40, dispersion=97, docs=1318315)
    Entry(lemma='god', pos=('PROPN', 'NOUN', 'ADJ'), ipm=357.15, range=40, dispersion=95, docs=2076337)
    (None, 51.13)
    (155.16, 12.3)
    (True, 90359, 108718)
    ```

`get_records(pos=None, min_ipm=None, limit=None)` returns the records of the dictionary - a row for every lemma and part of speech, by frequency - filtered by the part of speech and the minimum frequency; `get_texts` with the same parameters returns the lemmas.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `pos` | `str` | `None` | Part of speech: `NOUN`, `PROPN`, `VERB`, `ADJ`, `ADV`, `PRON`, `DET`, `ADP`, `CONJ`, `PART`, `NUM` or `INTJ` |
| `min_ipm` | `float` | `None` | Minimum frequency |
| `limit` | `int` | `None` | Number of records |

An unknown part of speech, a minimum frequency that is not a number and a `limit` that is not a non-negative integer raise `ParameterError`.

=== "Code"

    ``` python
    for record in fd.get_records(pos="PROPN", limit=3):
        print(record)
    list(fd.get_texts(pos="ADV", limit=5))
    ```

=== "Result"

    ```
    {'lemma': 'new', 'pos': 'PROPN', 'ipm': 785.17, 'range': 40, 'dispersion': 98, 'docs': 4025454}
    {'lemma': 'u.s', 'pos': 'PROPN', 'ipm': 644.41, 'range': 40, 'dispersion': 94, 'docs': 3196247}
    {'lemma': 'united', 'pos': 'PROPN', 'ipm': 590.33, 'range': 40, 'dispersion': 96, 'docs': 3826843}
    ['not', 'when', 'also', 'only', 'so']
    ```

!!! warning "The register of the books"
    The dictionary describes the written language of American books, a good part of them scholarly and official (`state` is the most frequent noun), and keeps what the books have: the abbreviations of the references (`vol`, `ibid`) are frequent words. The texts are recognized from scans and tagged automatically, so misreadings and tagging errors remain, mostly among the rare lemmas. A form gets the lemma of enMorph for the part of speech Google gives it, without the context of its sentence.

## Key of a word { #lemma_key }

``` {.python .signature}
lemma_key(word, *, pos='')
```

The key by which a word is looked up in the dictionary, and by which the dictionary is built (`ents.datasets.freq_dict.lemma_key`): the word goes to lower case, so that a word at the start of a sentence finds its lemma (`Mice` - `mouse`), and then to its lemma by [`lemmatize`](../document.md#lemmatize) - of enMorph, with the part of speech of Universal Dependencies when it is given (`leaves` - `leave`, as a noun `leaf`). A verb and an auxiliary take the first analysis of either (`was` - `be`), as Google tags both as verbs. The possessive `her` and `hers` are counted under `she`. A proper noun keeps its form in lower case (`pos="PROPN"`): `Adams` is `adams`, not `adam`. The ending of the possessive is cut (`Adams's` - `adams`). The last period of an abbreviation is cut (`Mr.` - `mr`, `U.S.` - `u.s`), but an initial keeps it (`J.` - `j.`) and is out of the dictionary. The dictionary is built with the lemmas of enMorph 0.1.1. A word that is not a string raises `SourceTypeError`.

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `word` | `str` | - | Word form in any case |
| `pos` | `str` | `''` | Part of speech of UD, `PROPN` for a proper noun; without it the first analysis of enMorph |

=== "Code"

    ``` python
    from ents.datasets.freq_dict import lemma_key

    lemma_key("Mice"), lemma_key("was"), lemma_key("n't"), lemma_key("Mr.")
    lemma_key("leaves"), lemma_key("leaves", pos="NOUN")
    lemma_key("Adams"), lemma_key("Adams", pos="PROPN")
    ```

=== "Result"

    ```
    ('mouse', 'be', 'not', 'mr')
    ('leave', 'leaf')
    ('adam', 'adams')
    ```
