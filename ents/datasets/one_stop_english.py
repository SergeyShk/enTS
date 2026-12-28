import json
from collections.abc import Iterator
from itertools import islice
from typing import Any

from anyts.datasets import (
    ArchiveDataset,
    Filters,
    check_limit,
    length_filters,
    substring_filter,
)

from ..constants import DEFAULT_DATA_DIR, USER_AGENT
from ..exceptions import DataFileError, ParameterError

NAME = "one_stop_english"
VERSION = 1
META = {
    "url": "https://github.com/nishkalavallabhi/OneStopEnglishCorpus",
    "description": "OneStopEnglish: articles rewritten for three levels of learners of English",
    "author": "Vajjala S., Lučić I.",
    "license": "CC BY-SA 4.0",
    "citation": (
        "Vajjala S., Lučić I. OneStopEnglish corpus: A new corpus for automatic readability "
        "assessment and text simplification. Proceedings of the Thirteenth Workshop on "
        "Innovative Use of NLP for Building Educational Applications, 2018, 297-304. "
        "https://aclanthology.org/W18-0535"
    ),
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "c037f2220c6edc635c5c265b527bb2f2d66aab57"
DOWNLOAD_URL = f"https://github.com/SergeyShk/enTS/raw/{COMMIT}/ents/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "42a19b1e8e41a699088bfa8b0566aadc7d84b7d4af71c2fb55b8da16088a1b3f"
FILENAME = "texts.jsonl"
LEVELS = ("elementary", "intermediate", "advanced")
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("texts")


class OneStopEnglish(ArchiveDataset):
    """
    Collection of articles in three levels of difficulty (OneStopEnglish)

    Description:
        186 newspaper articles, each rewritten by teachers for elementary,
        intermediate and advanced learners of English; the texts of one
        article share its title. The corpus is distributed under CC BY-SA 4.0,
        and so is this dataset; the archive is downloaded from the repository
        of the library

    References:
        https://github.com/nishkalavallabhi/OneStopEnglishCorpus
        https://aclanthology.org/W18-0535

    Example:
    Information about the dataset:
        >>> from ents.datasets import OneStopEnglish
        >>> ose = OneStopEnglish()
        >>> ose.info["license"]
        'CC BY-SA 4.0'

    Iterating over the dataset:
        >>> for record in ose.get_records(title="Banksy"):
        ...     print(record["level"], len(record["text"].split()))
        elementary 417
        intermediate 591
        advanced 770

    Arguments:
        data_dir (str|Path): Directory of the dataset; DEFAULT_DATASET_DIR by default

    Attributes:
        levels (tuple[str]): Levels, from the easiest

    Methods:
        check_data: Checking that the file of the dataset is in place
        download: Downloading the dataset from the network
        get_texts: Getting the texts (without the headers) of the dataset
        get_records: Getting the records (with the headers) of the dataset

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
    """

    name = NAME
    meta = META
    url = DOWNLOAD_URL
    archive = ARCHIVE
    checksum = ARCHIVE_SHA256
    filename = FILENAME
    default_dir = DEFAULT_DATASET_DIR
    user_agent = USER_AGENT
    levels = LEVELS

    def get_texts(
        self,
        *,
        level: str | None = None,
        title: str | None = None,
        min_len: int | None = None,
        max_len: int | None = None,
        limit: int | None = None,
    ) -> Iterator[str]:
        """
        Getting the texts (without the headers) of the dataset

        Arguments:
            level (str): Level from LEVELS - elementary, intermediate or advanced
            title (str): Title (a substring, regardless of case, accents and punctuation)
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)
            limit (int): Number of texts

        Returns:
            iterator[str]: Texts

        Raises:
            ParameterError: If the level is unknown or the title is not a string
            ParameterError: If a length is not an integer, not greater than 0 or
                the minimum is greater than the maximum
            ParameterError: If the number of records is not an integer or is negative
            DatasetNotFoundError: If the dataset is not downloaded
        """
        for record in self.get_records(
            level=level, title=title, min_len=min_len, max_len=max_len, limit=limit
        ):
            yield record["text"]

    def get_records(
        self,
        *,
        level: str | None = None,
        title: str | None = None,
        min_len: int | None = None,
        max_len: int | None = None,
        limit: int | None = None,
    ) -> Iterator[dict[str, Any]]:
        """
        Getting the records (with the headers) of the dataset

        Description:
            The fields of a record: id - the level and the name of the article
            in the corpus, level, title, text - the paragraphs separated by a
            line break

        Arguments:
            level (str): Level from LEVELS - elementary, intermediate or advanced
            title (str): Title (a substring, regardless of case, accents and punctuation)
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)
            limit (int): Number of records

        Returns:
            iterator[dict[str, object]]: Records

        Raises:
            ParameterError: If the level is unknown or the title is not a string
            ParameterError: If a length is not an integer, not greater than 0 or
                the minimum is greater than the maximum
            ParameterError: If the number of records is not an integer or is negative
            DatasetNotFoundError: If the dataset is not downloaded
        """
        filters = self._get_filters(level, title, min_len, max_len)
        check_limit(limit)
        records = (record for record in self if all(filter_(record) for filter_ in filters))
        yield from islice(records, limit)

    def __iter__(self) -> Iterator[dict[str, Any]]:
        """
        Iterating over the dataset

        Description:
            The texts in the order of LEVELS, within a level by the name of
            the article

        Returns:
            iterator[dict[str, object]]: Records

        Raises:
            DatasetNotFoundError: If the dataset is not downloaded
            DataFileError: If a line of the file cannot be read
        """
        self.check_data()
        filepath = self.dirpath / FILENAME
        with filepath.open(encoding="utf-8") as file:
            for number, line in enumerate(file, start=1):
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as e:
                    raise DataFileError(f"Line {number} of {filepath} cannot be read") from e

    @staticmethod
    def _get_filters(
        level: str | None, title: str | None, min_len: int | None, max_len: int | None
    ) -> Filters:
        """
        Filters of the records

        Arguments:
            level (str): Level from LEVELS
            title (str): Title (a substring)
            min_len (int): Minimum length of the text (in characters)
            max_len (int): Maximum length of the text (in characters)

        Returns:
            Filters: Predicates on the records

        Raises:
            ParameterError: If the level is unknown or the title is not a string
            ParameterError: If a length of the text is not greater than 0
            ParameterError: If the minimum length is greater than the maximum one
        """
        filters: Filters = []
        if level is not None:
            if level not in LEVELS:
                raise ParameterError(f"Unknown level {level}, expected one of {LEVELS}")
            filters.append(lambda record: record["level"] == level)
        if title is not None:
            filters.append(substring_filter("title", title))
        return filters + length_filters(min_len, max_len)
