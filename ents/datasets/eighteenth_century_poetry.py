import json
from collections import Counter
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

from ..constants import DEFAULT_DATA_DIR, USER_AGENT
from ..exceptions import DataFileError, DatasetNotFoundError, ParameterError

NAME = "eighteenth_century_poetry"
VERSION = 1
META = {
    "url": "https://www.eighteenthcenturypoetry.org",
    "description": "Poems of the Eighteenth-Century Poetry Archive (ECPA)",
    "author": "Huber A.",
    "license": "CC BY-SA 4.0",
    "citation": (
        "Huber A. (ed.) Eighteenth-Century Poetry Archive (ECPA). Oxford. "
        "https://www.eighteenthcenturypoetry.org"
    ),
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "effdf432d8bb8830b59a5847aeda521ff69edc0a"
DOWNLOAD_URL = f"https://github.com/SergeyShk/enTS/raw/{COMMIT}/ents/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "ab8e7b3914d25fec90dd81c5cbba941ae4ebecfa6485b8a58a63d9434660e6aa"
FILENAME = "poems.jsonl"
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("texts")


class EighteenthCenturyPoetry(Dataset):
    """
    Collection of English poems of the Eighteenth-Century Poetry Archive (ECPA)

    Description:
        3,720 poems, the known years of birth of their poets from 1650 to
        1777. The editor of ECPA gave the poems their metrical pattern (+ for
        a stressed syllable, - for an unstressed one, | between the feet),
        their rhyme scheme (- for a line that rhymes with no other) and the
        tags of their meter, stanza and genre; the pattern and the scheme are
        those of one stanza, or of a line or a couplet that repeats through
        the poem, and are empty for an irregular poem. ECPA is distributed
        under CC BY-SA 4.0, and so is this dataset; the archive is downloaded
        from the repository of the library

    References:
        https://www.eighteenthcenturypoetry.org
        https://github.com/alhuber1502/ECPA

    Example:
    Information about the dataset:
        >>> from ents.datasets import EighteenthCenturyPoetry
        >>> ecp = EighteenthCenturyPoetry()
        >>> ecp.info["license"]
        'CC BY-SA 4.0'

    Iterating over the dataset:
        >>> record = next(ecp.get_records(author="Thomas Gray", title="Elegy"))
        >>> sorted(record)
        ['author', 'birth', 'death', 'id', 'meter', 'rhyme', 'tags', 'text', 'title']
        >>> print(record["text"].split("\\n")[0])
        THE curfew tolls the knell of parting day,
        >>> record["meter"][0], "".join(record["rhyme"])
        ('-+|-+|-+|-+|-+', 'ABAB')

    Arguments:
        data_dir (str|Path): Directory of the dataset

    Attributes:
        authors (Counter): Number of poems by author
        tags (Counter): Number of poems by tag

    Methods:
        check_data: Checking that the file of the dataset is in place
        download: Downloading the dataset from the network
        get_texts: Getting the texts (without the headers) of the dataset
        get_records: Getting the records (with the headers) of the dataset

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
    """

    def __init__(self, *, data_dir: str | Path = DEFAULT_DATASET_DIR) -> None:
        super().__init__(NAME, meta=META)
        self.data_dir = to_path(data_dir).resolve()
        self._archive = self.data_dir.joinpath(ARCHIVE)
        self._filepath = self.data_dir.joinpath(f"{NAME}_v{VERSION}", FILENAME)

    @property
    def filepath(self) -> str | None:
        """
        Path to the file of the dataset; None before the download
        """
        return str(self._filepath) if self._filepath.is_file() else None

    @property
    def authors(self) -> Counter[str]:
        """
        Number of poems by author
        """
        return Counter(record["author"] for record in self)

    @property
    def tags(self) -> Counter[str]:
        """
        Number of poems by tag
        """
        return Counter(tag for record in self for tag in record["tags"])

    def check_data(self) -> bool:
        """
        Checking that the file of the dataset is in place

        Returns:
            bool: Result of the check

        Raises:
            DatasetNotFoundError: If the dataset is not found
        """
        if not self._filepath.is_file():
            msg = (
                f"The dataset {NAME} is not found\n"
                "Download it with the commands:\n"
                ">>> from ents.datasets import EighteenthCenturyPoetry\n"
                ">>> ecp = EighteenthCenturyPoetry()\n"
                ">>> ecp.download()"
            )
            raise DatasetNotFoundError(msg)
        return True

    def download(self, *, force: bool = False) -> None:
        """
        Downloading the dataset from the network and extracting the file

        Description:
            The archive is verified against its SHA-256 checksum and downloaded
            again once if it fails, and removed once the file is in place; a
            missing file is downloaded again

        Arguments:
            force (bool): Download the dataset even if it is already downloaded

        Raises:
            DownloadError: If the archive cannot be downloaded or fails the checksum
            DataFileError: If the archive cannot be extracted
        """
        fetch_archive(
            DOWNLOAD_URL,
            self._archive,
            ARCHIVE_SHA256,
            not self._filepath.is_file(),
            force=force,
            user_agent=USER_AGENT,
        )
        self.check_data()

    def get_texts(
        self,
        *,
        author: str | None = None,
        title: str | None = None,
        tag: str | None = None,
        min_len: int | None = None,
        max_len: int | None = None,
        limit: int | None = None,
    ) -> Iterator[str]:
        """
        Getting the texts (without the headers) of the dataset

        Arguments:
            author (str): Author (the words of the name or the name with initials,
                regardless of case and accents)
            title (str): Title (a substring, regardless of case, accents and punctuation)
            tag (str): Tag of ECPA (iamb, couplet, sonnet...)
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)
            limit (int): Number of texts

        Returns:
            iterator[str]: Texts of the poems

        Raises:
            ParameterError: If the author, the title or the tag is not a string
            ParameterError: If a length is not an integer, not greater than 0 or
                the minimum is greater than the maximum
            ParameterError: If the number of records is not an integer or is negative
            DatasetNotFoundError: If the dataset is not downloaded
        """
        for record in self.get_records(
            author=author, title=title, tag=tag, min_len=min_len, max_len=max_len, limit=limit
        ):
            yield record["text"]

    def get_records(
        self,
        *,
        author: str | None = None,
        title: str | None = None,
        tag: str | None = None,
        min_len: int | None = None,
        max_len: int | None = None,
        limit: int | None = None,
    ) -> Iterator[dict[str, Any]]:
        """
        Getting the records (with the headers) of the dataset

        Description:
            The fields of a record: id - the identifier of the poem in ECPA,
            author, birth and death - the years of life (None when unknown),
            title, text - the lines, the stanzas separated by a blank line,
            meter - the metrical patterns of the lines of a stanza, rhyme - the
            labels of their rhymes, tags - the tags of ECPA

        Arguments:
            author (str): Author (the words of the name or the name with initials,
                regardless of case and accents)
            title (str): Title (a substring, regardless of case, accents and punctuation)
            tag (str): Tag of ECPA (iamb, couplet, sonnet...)
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)
            limit (int): Number of records

        Returns:
            iterator[dict[str, object]]: Records

        Raises:
            ParameterError: If the author, the title or the tag is not a string
            ParameterError: If a length is not an integer, not greater than 0 or
                the minimum is greater than the maximum
            ParameterError: If the number of records is not an integer or is negative
            DatasetNotFoundError: If the dataset is not downloaded
        """
        filters = self._get_filters(author, title, tag, min_len, max_len)
        check_limit(limit)
        records = (record for record in self if all(filter_(record) for filter_ in filters))
        yield from islice(records, limit)

    def __iter__(self) -> Iterator[dict[str, Any]]:
        """
        Iterating over the dataset

        Description:
            The poems in the order of their identifiers

        Returns:
            iterator[dict[str, object]]: Records

        Raises:
            DataFileError: If a line of the file cannot be read
        """
        self.check_data()
        with self._filepath.open(encoding="utf-8") as file:
            for number, line in enumerate(file, start=1):
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as e:
                    raise DataFileError(f"Line {number} of {self._filepath} cannot be read") from e
                for field in ("meter", "rhyme", "tags"):
                    record[field] = tuple(record[field])
                yield record

    @staticmethod
    def _get_filters(
        author: str | None,
        title: str | None,
        tag: str | None,
        min_len: int | None,
        max_len: int | None,
    ) -> Filters:
        """
        Filters of the records

        Arguments:
            author (str): Author (the words of the name or the name with initials)
            title (str): Title (a substring)
            tag (str): Tag of ECPA
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)

        Returns:
            Filters: Predicates on the records

        Raises:
            ParameterError: If the author, the title or the tag is not a string
            ParameterError: If a length of the text is not greater than 0
            ParameterError: If the minimum length is greater than the maximum one
        """
        filters: Filters = []
        if author is not None:
            filters.append(name_filter("author", author))
        if title is not None:
            filters.append(substring_filter("title", title))
        if tag is not None:
            if not isinstance(tag, str):
                raise ParameterError(f"The tag must be a string, not {type(tag).__name__}")
            filters.append(lambda record: tag in record["tags"])
        return filters + length_filters(min_len, max_len)
