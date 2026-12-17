import anyts
import pytest

import ents
from ents import EntsError
from ents.exceptions import (
    DataFileError,
    DatasetNotFoundError,
    DownloadError,
    MissingDependencyError,
    ParameterError,
    SourceError,
    SourceTypeError,
    UnknownStatError,
)


@pytest.mark.parametrize(
    "exception, builtin",
    [
        (SourceTypeError, TypeError),
        (SourceError, ValueError),
        (ParameterError, ValueError),
        (UnknownStatError, KeyError),
        (DatasetNotFoundError, OSError),
        (DataFileError, ValueError),
        (DownloadError, RuntimeError),
        (MissingDependencyError, ImportError),
    ],
)
def test_hierarchy(exception, builtin):
    assert issubclass(exception, EntsError)
    assert issubclass(exception, builtin)
    assert getattr(ents, exception.__name__) is exception
    assert exception.__name__ in ents.__all__


def test_errors_of_the_core():
    """The classes are those of the core, so they catch the errors its own code raises"""
    with pytest.raises(EntsError):
        anyts.WordsExtractor(min_len=-1)
    with pytest.raises(ParameterError):
        anyts.WordsExtractor(ngram_range=(0, 1))
    with pytest.raises(SourceTypeError):
        anyts.WordsExtractor(tokenizer=42).extract("The cat sleeps.")  # type: ignore
