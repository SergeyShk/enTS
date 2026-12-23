import csv
import re
from collections.abc import Iterator, Mapping
from functools import lru_cache
from itertools import islice
from numbers import Real
from pathlib import Path
from types import MappingProxyType
from typing import Any, NamedTuple

from anyts.datasets import Dataset, check_limit, fetch_archive, other_versions, to_path
from anyts.utils import check_word, fold_form

from ..constants import DEFAULT_DATA_DIR, USER_AGENT
from ..exceptions import DatasetNotFoundError, ParameterError, SourceTypeError
from ..utils import _first_word, _get_morph_analyzer, _load_once, _verb_lemmas, lemmatize

NAME = "freq_dict"
VERSION = 1
META = {
    "url": "https://storage.googleapis.com/books/ngrams/books/datasetsv3.html",
    "description": "Frequency dictionary of English lemmas by Google Books Ngram",
    "author": "Shkarin S.S.",
    "license": "CC BY 3.0",
    "citation": (
        "Google Books Ngram Viewer, version 20200217, American English 1-grams "
        "(Michel J.-B. et al. Quantitative analysis of culture using millions "
        "of digitized books. Science 331 (6014), 2011)"
    ),
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "cc440e5b5c27a567097b87837392f54315eb355e"
DOWNLOAD_URL = f"https://github.com/SergeyShk/enTS/raw/{COMMIT}/ents/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "57d4bf8f3c965456d9b74e2d078d5e9348b3e8930b6efa5a6f76e103d148e250"
FILENAME = "freq_dict.tsv"
CORPUS_SIZE = 414_664_252_877
POS_TAGS = (
    "NOUN",
    "PROPN",
    "VERB",
    "ADJ",
    "ADV",
    "PRON",
    "DET",
    "ADP",
    "CONJ",
    "PART",
    "NUM",
    "INTJ",
)
# Forms the dictionary and CORPUS_SIZE count: words of letters, also with an apostrophe ('s,
# o'clock), and letters with periods between them (u.s, ph.d); lemma_key cuts the last period
_LETTER = "[a-zß-öø-ž]"
WORD_PATTERN = re.compile(rf"'?{_LETTER}+(?:'{_LETTER}+)*|(?:{_LETTER}{{1,2}}\.)+{_LETTER}{{1,2}}")
# Roman numerals, which enMorph would inflect in lower case (iii - iius)
ROMAN_NUMERAL = re.compile(r"m{0,3}(?:c[md]|d?c{0,3})(?:x[cl]|l?x{0,3})(?:i[xv]|v?i{0,3})")
# The lemmas of enMorph that are one lemma of the dictionary: the possessive her is not told
# from the her of she
_SAME_LEMMA = {"her": "she", "hers": "she"}
# Forms that are their own lemmas, though enMorph reads them first as rare forms of others: the
# et of et al. as a past of eat, shore of shear, Maria as the plural of mare
_OWN_LEMMA = frozenset(
    {
        "bode", "et", "hans", "heft", "ins", "liter", "lump", "maria", "molt", "shore", "toll",
    }
)  # fmt: skip
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("dicts")


class Entry(NamedTuple):
    """
    Entry of the frequency dictionary

    Attributes:
        lemma (str): Lemma in lower case
        pos (tuple[str, ...]): Parts of speech of the lemma (NOUN, PROPN, VERB, ADJ, ADV...)
        ipm (float): Occurrences per million words, summed over the parts of speech
        range (int): Number of years out of 40 (1980-2019) in which the lemma occurs
        dispersion (int): Juilland's D over the years, from 0 to 100
        docs (int): Number of books with the most widespread form of the lemma
    """

    lemma: str
    pos: tuple[str, ...]
    ipm: float
    range: int
    dispersion: int
    docs: int


def lemma_key(word: str, *, pos: str = "") -> str:
    """
    Key of a word in the frequency dictionary

    Description:
        The word goes to lower case and then to its lemma by lemmatize with the
        part of speech, so a capitalized word at the start of a sentence finds
        its lemma; a proper noun and a Roman numeral keep their form in lower
        case. A verb and an auxiliary take the first analysis of either (is -
        be), as Google Books tags both as verbs, but a participle that is mostly
        an adjective is counted as one and keeps its form (pleased). The
        possessive her and hers are counted under she. The last period of an
        abbreviation is cut (Mr. - mr, U.S. - u.s), but an initial (J.) keeps it.
        The dictionary is built with this function and the parts of speech of
        Google Books

    Arguments:
        word (str): Word form in any case
        pos (str): Part of speech of UD, PROPN for a proper noun; without it the first
            analysis of enMorph

    Returns:
        str: Key of the dictionary

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ents.datasets.freq_dict import lemma_key
        >>> lemma_key("Mice"), lemma_key("was"), lemma_key("n't"), lemma_key("Mr.")
        ('mouse', 'be', 'not', 'mr')
        >>> lemma_key("leaves"), lemma_key("leaves", pos="NOUN")
        ('leave', 'leaf')
        >>> lemma_key("Adams"), lemma_key("Adams", pos="PROPN")
        ('adam', 'adams')
    """
    check_word(word)
    form = fold_form(word).replace("’", "'")
    if (
        pos == "PROPN"
        or form in _OWN_LEMMA
        or ROMAN_NUMERAL.fullmatch(form)
        or (pos == "VERB" and _is_participial_adjective(form))
    ):
        key = form
    elif pos in ("VERB", "AUX") and (verb := _verb_lemma(form)):
        key = verb.lower()
    else:
        key = lemmatize(form, pos=pos).lower()
    return _SAME_LEMMA.get(key) or _without_period(key)


@lru_cache(maxsize=131072)
def _verb_lemma(form: str) -> str | None:
    """The first lemma of a form, or of the first word of a contraction, as a verb or an
    auxiliary"""
    first, lemma = _first_word(form)
    return lemma or next(iter(_verb_lemmas(first)), None)


@lru_cache(maxsize=131072)
def _is_participial_adjective(form: str) -> bool:
    """Whether a participle, a verb for Google, is more often an adjective in UD by enMorph
    (pleased, concerned)"""
    if not form.endswith(("ed", "en", "ing")):
        return False
    analyses = _get_morph_analyzer().analyze(form)
    return sum(item.prob for item in analyses if item.pos == "ADJ") > 0.5 and not any(
        item.pos == "VERB" and item.lemma == form for item in analyses
    )


def _without_period(word: str) -> str:
    """A word without its last period (mr., u.s.), but for an initial (j.)"""
    return word[:-1] if len(word) > 2 and word.endswith(".") else word


class FreqDict(Dataset):
    """
    Frequency dictionary of English lemmas by Google Books Ngram

    Description:
        90,359 lemmas (108,718 rows of a lemma and a part of speech) of the
        American books of Google Books Ngram of 1980-2019, 415 billion words, with
        the frequency per million words, the range (the number of years out of
        40 in which the lemma occurs), Juilland's D over the years and the
        number of books. The forms are lower-cased and lemmatized by enMorph
        with their part of speech, so a word is looked up by its lemma_key; a
        noun form written with a capital letter in 90% of its occurrences is a
        proper noun (PROPN), as Google tags none, but for some usual nouns and
        acronyms (university, TV), and a participle that Universal Dependencies mostly
        take for an adjective is one (pleased). The rows below 0.1 ipm or
        found in fewer than 5 years are left out. The dictionary is derived
        from Google Books Ngram under CC BY 3.0 and is distributed under the
        same licence. For a lookup the parts of speech of a lemma are merged:
        the frequencies are summed, the range, the dispersion and the number of
        books are the greatest ones

    References:
        https://storage.googleapis.com/books/ngrams/books/datasetsv3.html
        https://doi.org/10.1126/science.1199644

    Example:
    Downloading and the information about the dictionary:
        >>> from ents.datasets import FreqDict
        >>> fd = FreqDict()
        >>> fd.download()  # doctest: +SKIP
        >>> fd.info["license"]
        'CC BY 3.0'

    Looking up a lemma:
        >>> fd.lookup("cat")
        Entry(lemma='cat', pos=('NOUN',), ipm=46.59, range=40, dispersion=97, docs=1318315)
        >>> fd.ipm("dog"), fd.ipm("color"), fd.ipm("colour")
        (80.81, 155.16, 12.3)

    Iterating over the dictionary:
        >>> for record in fd.get_records(pos="NOUN", limit=2):
        ...     print(record)
        {'lemma': 'state', 'pos': 'NOUN', 'ipm': 1770.88, 'range': 40, 'dispersion': 96, 'docs': 3818560}
        {'lemma': 'time', 'pos': 'NOUN', 'ipm': 1709.62, 'range': 40, 'dispersion': 99, 'docs': 4328701}

    Arguments:
        data_dir (str|Path): Directory of the dictionary

    Attributes:
        entries (Mapping[str, Entry]): Entries by lemma, the parts of speech merged
        min_ipm (float): Minimum frequency in the dictionary
        word_ipm (Mapping[str, float]): Frequencies by the key a word form reaches
            without a part of speech - the reference of keyness

    Methods:
        check_data: Checking that the file of the dictionary is in place
        download: Downloading the dictionary from the network
        lookup: Getting the entry of a lemma
        ipm: Getting the frequency of a lemma
        get_texts: Getting the lemmas of the dictionary
        get_records: Getting the records of the dictionary

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
        DatasetNotFoundError: If the dictionary is read before it is downloaded
    """

    def __init__(self, *, data_dir: str | Path = DEFAULT_DATASET_DIR) -> None:
        super().__init__(NAME, meta=META)
        self.data_dir = to_path(data_dir).resolve()
        self._archive = self.data_dir.joinpath(ARCHIVE)
        self._filepath = self.data_dir.joinpath(f"{NAME}_v{VERSION}", FILENAME)
        self._checked = False

    @property
    def filepath(self) -> str | None:
        """
        Path to the file of the dictionary
        """
        if self._filepath.is_file():
            return str(self._filepath)
        return None

    def check_data(self) -> bool:
        """
        Checking that the file of the dictionary is in place

        Description:
            A dictionary of another version in the directory is not read: the
            message names it and asks to download the version of the library

        Returns:
            bool: Result of the check

        Raises:
            DatasetNotFoundError: If the dictionary is not found
        """
        if not self._filepath.is_file():
            other = other_versions(self.data_dir, NAME, VERSION, FILENAME)
            found = (
                f"The directory has {', '.join(other)}, but this version of enTS reads "
                f"{NAME}_v{VERSION}\n"
                if other
                else ""
            )
            msg = (
                f"The dataset {NAME} is not found\n{found}"
                f"Download it with the command ents download {NAME} or in Python:\n"
                ">>> from ents.datasets import FreqDict\n"
                ">>> fd = FreqDict()\n"
                ">>> fd.download()"
            )
            raise DatasetNotFoundError(msg)
        return True

    def download(self, *, force: bool = False) -> None:
        """
        Downloading the dictionary from the network and extracting the file

        Description:
            The archive is verified against its SHA-256 checksum and downloaded
            again once if it fails, and removed once the file is in place; a
            missing file is downloaded again

        Arguments:
            force (bool): Download the dictionary even if it is already downloaded

        Raises:
            DownloadError: If the archive cannot be downloaded or fails the checksum
        """
        missing = not self._filepath.is_file()
        fetch_archive(
            DOWNLOAD_URL,
            self._archive,
            ARCHIVE_SHA256,
            missing,
            force=force,
            user_agent=USER_AGENT,
        )
        self.check_data()
        load_entries.cache_clear()
        load_min_ipm.cache_clear()
        load_word_ipm.cache_clear()

    def __iter__(self) -> Iterator[dict[str, Any]]:
        """
        Iterating over the dictionary

        Description:
            A row for every lemma and part of speech, by frequency

        Returns:
            iterator[dict[str, object]]: Records of the dictionary

        Raises:
            DatasetNotFoundError: If the dictionary is not downloaded
        """
        self.check_data()
        with self._filepath.open(encoding="utf-8", newline="") as file:
            reader = csv.reader(file, delimiter="\t", quoting=csv.QUOTE_NONE)
            next(reader)
            for lemma, pos, ipm, range_, dispersion, docs in reader:
                yield {
                    "lemma": lemma,
                    "pos": pos,
                    "ipm": float(ipm),
                    "range": int(range_),
                    "dispersion": int(dispersion),
                    "docs": int(docs),
                }

    def get_records(
        self,
        *,
        pos: str | None = None,
        min_ipm: float | None = None,
        limit: int | None = None,
    ) -> Iterator[dict[str, Any]]:
        """
        Getting the records of the dictionary

        Arguments:
            pos (str): Part of speech from POS_TAGS (NOUN, PROPN, VERB, ADJ, ADV and others)
            min_ipm (float): Minimum frequency
            limit (int): Number of records

        Returns:
            iterator[dict[str, object]]: Records of the dictionary

        Raises:
            ParameterError: If the part of speech is unknown or the minimum frequency is
                not a number
            ParameterError: If the number of records is not an integer or is negative
            DatasetNotFoundError: If the dictionary is not downloaded
        """
        if pos is not None and not isinstance(pos, str):
            raise ParameterError(f"The part of speech must be a string, not {type(pos).__name__}")
        threshold: object = min_ipm
        if threshold is not None and (
            isinstance(threshold, bool) or not isinstance(threshold, Real)
        ):
            raise ParameterError(
                f"The minimum frequency must be a number, not {type(min_ipm).__name__}"
            )
        if pos is not None and pos not in POS_TAGS:
            raise ParameterError(f"Unknown part of speech {pos}, expected one of {POS_TAGS}")
        check_limit(limit)
        records = (
            record
            for record in self
            if (pos is None or record["pos"] == pos)
            and (min_ipm is None or record["ipm"] >= min_ipm)
        )
        yield from islice(records, limit)

    def get_texts(
        self,
        *,
        pos: str | None = None,
        min_ipm: float | None = None,
        limit: int | None = None,
    ) -> Iterator[str]:
        """
        Getting the lemmas of the dictionary

        Arguments:
            pos (str): Part of speech from POS_TAGS (NOUN, PROPN, VERB, ADJ, ADV and others)
            min_ipm (float): Minimum frequency
            limit (int): Number of lemmas

        Returns:
            iterator[str]: Lemmas

        Raises:
            ParameterError: If a filter is not of its type or its set (get_records)
            DatasetNotFoundError: If the dictionary is not downloaded
        """
        for record in self.get_records(pos=pos, min_ipm=min_ipm, limit=limit):
            yield record["lemma"]

    @property
    def entries(self) -> Mapping[str, Entry]:
        """
        Entries of the dictionary by lemma, the parts of speech of a lemma merged
        """
        self._ensure_data()
        return load_entries(self._filepath)

    @property
    def word_ipm(self) -> Mapping[str, float]:
        """
        Frequencies of the dictionary by the key a word form reaches without a part of speech
        """
        self._ensure_data()
        return load_word_ipm(self._filepath)

    @property
    def min_ipm(self) -> float:
        """
        Minimum frequency of an entry of the dictionary
        """
        self._ensure_data()
        return load_min_ipm(self._filepath)

    def _ensure_data(self) -> None:
        """
        Checking once that the file of the dictionary is in place
        """
        if not self._checked:
            self.check_data()
            self._checked = True

    def lookup(self, lemma: str) -> Entry | None:
        """
        Getting the entry of a lemma

        Description:
            The lemma is the key lemma_key gives, not a word form: a word of a
            text is looked up by lookup(lemma_key(word)); the same holds for ipm
            and in

        Arguments:
            lemma (str): Lemma in any case

        Returns:
            Entry|None: Entry of the dictionary, None if the lemma is not in it

        Raises:
            SourceTypeError: If the lemma is not a string
            DatasetNotFoundError: If the dictionary is not downloaded

        Example:
            >>> from ents.datasets import FreqDict
            >>> from ents.datasets.freq_dict import lemma_key
            >>> fd = FreqDict()
            >>> fd.lookup("mice"), fd.ipm(lemma_key("mice"))
            (None, 51.13)
        """
        if not isinstance(lemma, str):
            raise SourceTypeError(f"The lemma must be a string, not {type(lemma).__name__}")
        return self.entries.get(fold_form(lemma))

    def ipm(self, lemma: str) -> float:
        """
        Getting the frequency of a lemma

        Arguments:
            lemma (str): Lemma in any case, the key lemma_key gives

        Returns:
            float: Occurrences per million words, 0 if the lemma is not in the dictionary

        Raises:
            SourceTypeError: If the lemma is not a string
            DatasetNotFoundError: If the dictionary is not downloaded
        """
        entry = self.lookup(lemma)
        return entry.ipm if entry else 0.0

    def __len__(self) -> int:
        """
        Number of the lemmas of the dictionary

        Description:
            The lemmas with their parts of speech merged, fewer than the rows of
            the iteration
        """
        return len(self.entries)

    def __contains__(self, lemma: object) -> bool:
        return isinstance(lemma, str) and fold_form(lemma) in self.entries


@_load_once
def load_entries(filepath: Path) -> Mapping[str, Entry]:
    """
    Parsing the file of the dictionary into entries by lemma

    Description:
        The rows of the parts of speech of a lemma are merged: the frequencies
        are summed, the range, the dispersion and the number of books are the
        greatest ones

    Arguments:
        filepath (Path): Path to the file of the dictionary

    Returns:
        Mapping[str, Entry]: Entries by lemma, read-only
    """
    entries: dict[str, Entry] = {}
    with filepath.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(reader)
        for lemma, pos, ipm, range_, dispersion, docs in reader:
            entry = entries.get(lemma)
            if entry is None:
                entries[lemma] = Entry(
                    lemma, (pos,), float(ipm), int(range_), int(dispersion), int(docs)
                )
            else:
                entries[lemma] = Entry(
                    lemma,
                    (*entry.pos, pos),
                    round(entry.ipm + float(ipm), 2),
                    max(entry.range, int(range_)),
                    max(entry.dispersion, int(dispersion)),
                    max(entry.docs, int(docs)),
                )
    return MappingProxyType(entries)


@_load_once
def load_min_ipm(filepath: Path) -> float:
    """
    Minimum frequency of an entry of the dictionary

    Description:
        The frequency of the words out of the dictionary in the surprisal and
        in keyness

    Arguments:
        filepath (Path): Path to the file of the dictionary

    Returns:
        float: Minimum frequency
    """
    return min(entry.ipm for entry in load_entries(filepath).values())


@_load_once
def load_word_ipm(filepath: Path) -> Mapping[str, float]:
    """
    Frequencies of the dictionary by the key that a word form reaches without a part of speech

    Description:
        The rows of the proper nouns go to lemma_key of their forms (Adams -
        adam), as a word of a text without annotation does, and every key is
        summed over the parts of speech

    Arguments:
        filepath (Path): Path to the file of the dictionary

    Returns:
        Mapping[str, float]: Occurrences per million words by key, read-only
    """
    ipm: dict[str, float] = {}
    with filepath.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(reader)
        for lemma, pos, value, *_ in reader:
            key = lemma_key(lemma) if pos == "PROPN" else lemma
            ipm[key] = ipm.get(key, 0.0) + float(value)
    return MappingProxyType(ipm)
