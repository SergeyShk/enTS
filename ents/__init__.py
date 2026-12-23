# English Texts Statistics (enTS)
#
# Copyright (C) 2026
# Author: Sergey Shkarin <kouki.sergey@gmail.com>
# URL: <https://github.com/SergeyShk/enTS>

from importlib.metadata import PackageNotFoundError, version

from .basic_stats import BasicStats
from .cohesion_stats import CohesionStats
from .diversity_stats import DiversityStats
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
from .lexical_stats import LexicalStats
from .morph_stats import MorphStats
from .phon_stats import PhonStats
from .readability_stats import ReadabilityStats
from .style_stats import StyleStats
from .syntax_stats import SyntaxStats
from .unadapted_readability_stats import UnadaptedReadabilityStats
from .utils import parse_document
from .verse_stats import VerseStats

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
    "BasicStats",
    "CharNgramsExtractor",
    "CohesionStats",
    "DataFileError",
    "DatasetNotFoundError",
    "DiversityStats",
    "DownloadError",
    "EntsError",
    "LexicalStats",
    "MissingDependencyError",
    "MorphStats",
    "ParameterError",
    "PhonStats",
    "ReadabilityStats",
    "SentsExtractor",
    "SourceError",
    "SourceTypeError",
    "StyleStats",
    "SyntaxStats",
    "UnadaptedReadabilityStats",
    "UnknownStatError",
    "VerseStats",
    "WordsExtractor",
    "__version__",
    "parse_document",
]
