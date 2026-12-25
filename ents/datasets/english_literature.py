import csv
from collections.abc import Iterator
from itertools import islice
from pathlib import Path
from typing import Any

from anyts.datasets import (
    Dataset,
    Filters,
    check_limit,
    fetch_archive,
    length_filters,
    name_filter,
    substring_filter,
    to_path,
)
from anyts.utils import check_integer

from ..constants import DEFAULT_DATA_DIR, USER_AGENT
from ..exceptions import DatasetNotFoundError, ParameterError

NAME = "english_literature"
VERSION = 2
META = {
    "url": "https://standardebooks.org",
    "description": "English-language literature in the public domain",
    "author": "Shkarin S.S.",
    "license": "Public domain",
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "fef590ea779848e5c007300ddd20fe37a563752a"
DOWNLOAD_URL = f"https://github.com/SergeyShk/enTS/raw/{COMMIT}/ents/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "75d7df4af4e447f6c2b32c9f15c63dbf42e43e6cebe7fb46f35baa7a6f1810fa"
GENRES = ("prose", "poems", "drama", "nonfiction")
AUTHORS = {
    "adams": "Henry Adams",
    "addams": "Jane Addams",
    "alcott": "Louisa May Alcott",
    "anderson": "Sherwood Anderson",
    "anne_bronte": "Anne Brontë",
    "arnold": "Matthew Arnold",
    "austen": "Jane Austen",
    "bagehot": "Walter Bagehot",
    "barrie": "J. M. Barrie",
    "baum": "L. Frank Baum",
    "belloc": "Hilaire Belloc",
    "benjamin_franklin": "Benjamin Franklin",
    "bennett": "Arnold Bennett",
    "bierce": "Ambrose Bierce",
    "browning": "Elizabeth Barrett Browning",
    "burke": "Edmund Burke",
    "burnett": "Frances Hodgson Burnett",
    "butler": "Samuel Butler",
    "byron": "Lord Byron",
    "carlyle": "Thomas Carlyle",
    "carroll": "Lewis Carroll",
    "cather": "Willa Cather",
    "charlotte_bronte": "Charlotte Brontë",
    "chesterton": "G. K. Chesterton",
    "chopin": "Kate Chopin",
    "collins": "Wilkie Collins",
    "congreve": "William Congreve",
    "conrad": "Joseph Conrad",
    "cooper": "James Fenimore Cooper",
    "crane": "Stephen Crane",
    "darwin": "Charles Darwin",
    "de_quincey": "Thomas De Quincey",
    "defoe": "Daniel Defoe",
    "dickens": "Charles Dickens",
    "donne": "John Donne",
    "douglass": "Frederick Douglass",
    "doyle": "Arthur Conan Doyle",
    "dreiser": "Theodore Dreiser",
    "edgeworth": "Maria Edgeworth",
    "eliot": "George Eliot",
    "emerson": "Ralph Waldo Emerson",
    "emily_bronte": "Emily Brontë",
    "fielding": "Henry Fielding",
    "fitzgerald": "F. Scott Fitzgerald",
    "ford": "Ford Madox Ford",
    "gaskell": "Elizabeth Gaskell",
    "gay": "John Gay",
    "gilman": "Charlotte Perkins Gilman",
    "gissing": "George Gissing",
    "goldsmith": "Oliver Goldsmith",
    "grahame": "Kenneth Grahame",
    "gray": "Thomas Gray",
    "haggard": "H. Rider Haggard",
    "hardy": "Thomas Hardy",
    "harper": "Frances Ellen Watkins Harper",
    "hawthorne": "Nathaniel Hawthorne",
    "hazlitt": "William Hazlitt",
    "henry_james": "Henry James",
    "hobbes": "Thomas Hobbes",
    "howells": "William Dean Howells",
    "hume": "David Hume",
    "irving": "Washington Irving",
    "james_weldon_johnson": "James Weldon Johnson",
    "jerome": "Jerome K. Jerome",
    "jewett": "Sarah Orne Jewett",
    "jonson": "Ben Jonson",
    "joyce": "James Joyce",
    "keats": "John Keats",
    "kipling": "Rudyard Kipling",
    "lawrence": "D. H. Lawrence",
    "lawson": "Henry Lawson",
    "leacock": "Stephen Leacock",
    "lear": "Edward Lear",
    "lewis": "Sinclair Lewis",
    "locke": "John Locke",
    "london": "Jack London",
    "macdonald": "George MacDonald",
    "marlowe": "Christopher Marlowe",
    "masters": "Edgar Lee Masters",
    "melville": "Herman Melville",
    "miles_franklin": "Miles Franklin",
    "mill": "John Stuart Mill",
    "milton": "John Milton",
    "montgomery": "L. M. Montgomery",
    "norris": "Frank Norris",
    "oneill": "Eugene O'Neill",
    "owen": "Wilfred Owen",
    "paine": "Thomas Paine",
    "poe": "Edgar Allan Poe",
    "radcliffe": "Ann Radcliffe",
    "riis": "Jacob Riis",
    "ruskin": "John Ruskin",
    "samuel_johnson": "Samuel Johnson",
    "scott": "Walter Scott",
    "shakespeare": "William Shakespeare",
    "shaw": "George Bernard Shaw",
    "shelley": "Mary Shelley",
    "sheridan": "Richard Brinsley Sheridan",
    "sterne": "Laurence Sterne",
    "stevenson": "Robert Louis Stevenson",
    "stoker": "Bram Stoker",
    "stowe": "Harriet Beecher Stowe",
    "strachey": "Lytton Strachey",
    "swift": "Jonathan Swift",
    "synge": "J. M. Synge",
    "tarkington": "Booth Tarkington",
    "tennyson": "Alfred, Lord Tennyson",
    "thackeray": "William Makepeace Thackeray",
    "thomas": "Edward Thomas",
    "thoreau": "Henry David Thoreau",
    "trollope": "Anthony Trollope",
    "twain": "Mark Twain",
    "walpole": "Horace Walpole",
    "washington": "Booker T. Washington",
    "webster": "John Webster",
    "wells": "H. G. Wells",
    "wharton": "Edith Wharton",
    "wheatley": "Phillis Wheatley",
    "whitman": "Walt Whitman",
    "wilde": "Oscar Wilde",
    "william_james": "William James",
    "wollstonecraft": "Mary Wollstonecraft",
    "woolf": "Virginia Woolf",
    "wycherley": "William Wycherley",
    "yeats": "W. B. Yeats",
}
METADATA = "metadata.tsv"
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("texts")


class EnglishLiterature(Dataset):
    """
    Collection of English-language literature in the public domain

    Description:
        200 works by 125 authors from England, Scotland, Ireland, the United
        States, Australia and Canada, from the 1590s to the 1920s, in four
        genres: prose, poems, drama and nonfiction. The texts are those of
        Standard Ebooks, cut to the work itself (no title pages, prefaces,
        lists of characters or notes); their spelling is lightly modernized
        (today for to-day). Every work is in the public domain
        both in the United States (published before 1931) and in the
        countries of life plus 70 years (the author died before 1956). The
        years are those of the first publication, in a magazine or in a
        book. The archive is downloaded from the repository of the library

    References:
        https://standardebooks.org

    Example:
    Information about the dataset:
        >>> from pprint import pprint
        >>> from ents.datasets import EnglishLiterature
        >>> el = EnglishLiterature()
        >>> pprint(el.info)
        {'author': 'Shkarin S.S.',
         'description': 'English-language literature in the public domain',
         'license': 'Public domain',
         'name': 'english_literature',
         'url': 'https://standardebooks.org'}

    Iterating over the dataset:
        >>> record = next(el.get_records(genre="drama", title="Macbeth"))
        >>> sorted(record)
        ['author', 'country', 'file', 'genre', 'id', 'text', 'title', 'year_from', 'year_to']
        >>> record["title"], record["year_from"], record["country"], record["file"].name
        ('Macbeth', 1623, 'England', 'macbeth.txt')
        >>> for record in el.get_records(author="twain", year_from=1880):
        ...     print(record["title"], record["year_from"], len(record["text"]))
        The Adventures of Huckleberry Finn 1884 560744
        A Connecticut Yankee in King Arthur's Court 1889 632947

    Arguments:
        data_dir (str|Path): Directory of the dataset

    Attributes:
        genres (tuple[str]): Genres
        authors (dict[str, str]): Names of the authors by the names of their folders

    Methods:
        check_data: Checking that the directories and files of the dataset are in place
        download: Downloading the dataset from the network
        get_texts: Getting the texts (without the headers) of the dataset
        get_records: Getting the records (with the headers) of the dataset

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
    """

    def __init__(self, *, data_dir: str | Path = DEFAULT_DATASET_DIR) -> None:
        super().__init__(NAME, meta=META)
        self.data_dir = to_path(data_dir).resolve()
        self.genres = GENRES
        self.authors = AUTHORS
        self._filepath = self.data_dir.joinpath(ARCHIVE)
        self._dirpath = self.data_dir.joinpath(f"{NAME}_v{VERSION}")

    @property
    def filepath(self) -> str | None:
        """
        Path to the directory of the texts of the dataset; None before the download
        """
        return None if self._missing() else str(self._dirpath)

    def _rows(self) -> list[dict[str, str]]:
        """Rows of the list of works"""
        with self._dirpath.joinpath(METADATA).open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file, delimiter="\t", quoting=csv.QUOTE_NONE))

    def _missing(self) -> bool:
        """Whether the list of works or the file of a work is missing"""
        if not self._dirpath.joinpath(METADATA).is_file():
            return True
        return any(not self._dirpath.joinpath(row["file"]).is_file() for row in self._rows())

    def check_data(self) -> bool:
        """
        Checking that the list of works and the file of every work are in place

        Returns:
            bool: Result of the check

        Raises:
            DatasetNotFoundError: If the dataset is not found
        """
        if self._missing():
            msg = (
                f"The dataset {NAME} is not found\n"
                "Download it with the commands:\n"
                ">>> from ents.datasets import EnglishLiterature\n"
                ">>> el = EnglishLiterature()\n"
                ">>> el.download()"
            )
            raise DatasetNotFoundError(msg)
        return True

    def download(self, *, force: bool = False) -> None:
        """
        Downloading the dataset from the network and extracting the files

        Description:
            The archive is verified against its SHA-256 checksum and downloaded
            again once if it fails, and removed once the files are in place;
            missing files are downloaded again

        Arguments:
            force (bool): Download the dataset even if it is already downloaded

        Raises:
            DownloadError: If the archive cannot be downloaded or fails the checksum
            DataFileError: If the archive cannot be extracted
        """
        fetch_archive(
            DOWNLOAD_URL,
            self._filepath,
            ARCHIVE_SHA256,
            self._missing(),
            force=force,
            user_agent=USER_AGENT,
        )
        self.check_data()

    def get_texts(
        self,
        *,
        genre: str | None = None,
        author: str | None = None,
        title: str | None = None,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        min_len: int | None = None,
        max_len: int | None = None,
        limit: int | None = None,
    ) -> Iterator[str]:
        """
        Getting the texts (without the headers) of the dataset

        Arguments:
            genre (str): Genre from GENRES - prose, poems, drama or nonfiction
            author (str): Author (the words of the name or the name with initials,
                regardless of case and accents)
            title (str): Title (a substring, regardless of case, accents and punctuation)
            country (str): Country (a substring of the name, regardless of case and accents)
            year_from (int): Earliest year of the first publication
            year_to (int): Latest year of the first publication
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)
            limit (int): Number of texts

        Returns:
            iterator[str]: Texts

        Raises:
            ParameterError: If the genre is unknown, the author, the title or the country is not
                a string or a year is not an integer, or the earliest year is greater than
                the latest
            ParameterError: If a length is not an integer, not greater than 0 or the minimum is
                greater than the maximum
            ParameterError: If the number of records is not an integer or is negative
            DatasetNotFoundError: If the dataset is not downloaded
        """
        fields, lengths = self._get_filters(
            genre, author, title, country, year_from, year_to, min_len, max_len
        )
        check_limit(limit)
        for record in islice(self._filtered_iter(fields, lengths), limit):
            yield record["text"]

    def get_records(
        self,
        *,
        genre: str | None = None,
        author: str | None = None,
        title: str | None = None,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        min_len: int | None = None,
        max_len: int | None = None,
        limit: int | None = None,
    ) -> Iterator[dict[str, Any]]:
        """
        Getting the records (with the headers) of the dataset

        Arguments:
            genre (str): Genre from GENRES - prose, poems, drama or nonfiction
            author (str): Author (the words of the name or the name with initials,
                regardless of case and accents)
            title (str): Title (a substring, regardless of case, accents and punctuation)
            country (str): Country (a substring of the name, regardless of case and accents)
            year_from (int): Earliest year of the first publication
            year_to (int): Latest year of the first publication
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)
            limit (int): Number of records

        Returns:
            iterator[dict[str, object]]: Records

        Raises:
            ParameterError: If the genre is unknown, the author, the title or the country is not
                a string or a year is not an integer, or the earliest year is greater than
                the latest
            ParameterError: If a length is not an integer, not greater than 0 or the minimum is
                greater than the maximum
            ParameterError: If the number of records is not an integer or is negative
            DatasetNotFoundError: If the dataset is not downloaded
        """
        fields, lengths = self._get_filters(
            genre, author, title, country, year_from, year_to, min_len, max_len
        )
        check_limit(limit)
        yield from islice(self._filtered_iter(fields, lengths), limit)

    def __iter__(self) -> Iterator[dict[str, Any]]:
        """
        Iterating over the dataset

        Description:
            The works in the order of the list of works: the genres in the
            order of GENRES, within a genre the authors by the names of their
            folders and their works by year; the texts are read one at a time

        Returns:
            iterator[dict[str, object]]: Records
        """
        yield from self._filtered_iter([], [])

    def _filtered_iter(self, fields: Filters, lengths: Filters) -> Iterator[dict[str, Any]]:
        """
        Records that pass every filter

        Description:
            The filters on the fields go before the text is read, the filters
            on the length after

        Arguments:
            fields (Filters): Predicates on the fields of a record
            lengths (Filters): Predicates on the length of the text

        Returns:
            iterator[dict[str, object]]: Records
        """
        self.check_data()
        for row in self._rows():
            filepath = self._dirpath.joinpath(row["file"])
            record = {
                "id": row["file"],
                "genre": row["genre"],
                "author": row["author"],
                "title": row["title"],
                "year_from": int(row["year_from"]),
                "year_to": int(row["year_to"]),
                "country": row["country"],
                "text": "",
                "file": filepath,
            }
            if not all(filter_(record) for filter_ in fields):
                continue
            record["text"] = filepath.read_text(encoding="utf-8").strip()
            if all(filter_(record) for filter_ in lengths):
                yield record

    @staticmethod
    def _get_filters(
        genre: str | None,
        author: str | None,
        title: str | None,
        country: str | None,
        year_from: int | None,
        year_to: int | None,
        min_len: int | None,
        max_len: int | None,
    ) -> tuple[Filters, Filters]:
        """
        Filters of the records: on the fields of the list of works and on the length of the text

        Arguments:
            genre (str): Genre from GENRES
            author (str): Author (the words of the name or the name with initials,
                regardless of case and accents)
            title (str): Title (a substring, regardless of case, accents and punctuation)
            country (str): Country (a substring of the name, regardless of case and accents)
            year_from (int): Earliest year of the first publication
            year_to (int): Latest year of the first publication
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)

        Returns:
            tuple[Filters, Filters]: Predicates on the fields and on the length of the text

        Raises:
            ParameterError: If the genre is unknown, or the author, the title or the country
                is not a string
            ParameterError: If a year is not an integer or the earliest year is greater
                than the latest one
            ParameterError: If a length of the text is not greater than 0
            ParameterError: If the minimum length is greater than the maximum one
        """
        for year, what in ((year_from, "earliest year"), (year_to, "latest year")):
            if year is not None:
                check_integer(year, what)
        filters: Filters = []
        if genre is not None:
            if genre not in GENRES:
                raise ParameterError(f"Unknown genre {genre}, expected one of {GENRES}")
            filters.append(lambda record: record["genre"] == genre)
        if author is not None:
            filters.append(name_filter("author", author))
        if title is not None:
            filters.append(substring_filter("title", title))
        if country is not None:
            filters.append(substring_filter("country", country))
        if year_from is not None and year_to is not None and year_from > year_to:
            raise ParameterError("The earliest year is greater than the latest one")
        if year_from is not None:
            filters.append(lambda record: record["year_from"] >= year_from)
        if year_to is not None:
            filters.append(lambda record: record["year_to"] <= year_to)
        return filters, length_filters(min_len, max_len)
