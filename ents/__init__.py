# English Texts Statistics (enTS)
#
# Copyright (C) 2026
# Author: Sergey Shkarin <kouki.sergey@gmail.com>
# URL: <https://github.com/SergeyShk/enTS>

from importlib.metadata import PackageNotFoundError, version

from .exceptions import (
    DataFileError,
    DatasetNotFoundError,
    DownloadError,
    EntsError,
    MissingDependencyError,
    ParameterError,
    SourceError,
    SourceTypeError,
    UnknownStatError,
)
from .extractors import CharNgramsExtractor, SentsExtractor, WordsExtractor

# The distribution is pyents, the package it installs is ents
try:
    __version__ = version("pyents")
except PackageNotFoundError:
    __version__ = "0.0.0"
__description__ = (
    "A library for extracting statistics from texts in English. Requires Python 3.11+"
)
__author__ = "Sergey Shkarin"
__author_email__ = "kouki.sergey@gmail.com"

__all__ = [
    "CharNgramsExtractor",
    "DataFileError",
    "DatasetNotFoundError",
    "DownloadError",
    "EntsError",
    "MissingDependencyError",
    "ParameterError",
    "SentsExtractor",
    "SourceError",
    "SourceTypeError",
    "UnknownStatError",
    "WordsExtractor",
    "__version__",
]
