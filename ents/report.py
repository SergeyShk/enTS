from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from typing import TYPE_CHECKING, ClassVar

import anyts.report
from anyts.stats import Stats

from .basic_stats import BasicStats
from .cohesion_stats import CohesionStats
from .diversity_stats import DiversityStats
from .lexical_stats import LexicalStats
from .morph_stats import MorphStats
from .phon_stats import PhonStats
from .readability_stats import ReadabilityStats
from .style_stats import StyleStats
from .syntax_stats import SyntaxStats
from .unadapted_readability_stats import UnadaptedReadabilityStats
from .utils import _annotated, get_document, parse_document
from .visualizers.highlight import HighlightedText

if TYPE_CHECKING:
    from anyseg import Document

STATS_CLASSES: Mapping[str, type[Stats]] = {
    "basic": BasicStats,
    "readability": ReadabilityStats,
    "unadapted_readability": UnadaptedReadabilityStats,
    "diversity": DiversityStats,
    "style": StyleStats,
    "phon": PhonStats,
    "morph": MorphStats,
    "lexical": LexicalStats,
    "syntax": SyntaxStats,
    "cohesion": CohesionStats,
}
STATS_TITLES: Mapping[str, str] = {
    "basic": "Basic statistics",
    "readability": "Readability metrics",
    "unadapted_readability": "Formulas of other languages",
    "diversity": "Lexical diversity metrics",
    "style": "Style metrics",
    "phon": "Phonostatistics",
    "morph": "Morphological statistics",
    "lexical": "Lexical sophistication statistics",
    "syntax": "Syntactic statistics",
    "cohesion": "Cohesion statistics",
    "verse": "Verse statistics",
}


class Report(anyts.report.Report):
    """
    HTML report of the statistics of an English text

    Description:
        One HTML file without external resources: the statistics of every
        class with their descriptions and readings by the scales (describe),
        the statistics of every sentence, the highlighted text and the plots.
        A string is segmented and analyzed once for all the classes. The verse
        statistics are counted only when stats_classes names them

    Arguments:
        source (str|Document): Data source
        title (str): Title of the report; "Text statistics" by default
        stats_classes (dict[str, type[Stats]]): Classes of statistics by name;
            STATS_CLASSES by default
        skip_errors (bool): Leave out a class that cannot count the source, with its
            error in errors, instead of raising it

    Attributes:
        document (Document): Document of the source
        title (str): Title of the report
        stats (dict[str, Stats]): Statistics of every class by name
        errors (dict[str, EntsError]): Errors of the classes left out with skip_errors

    Methods:
        to_html: Getting the report as one HTML page
        save: Writing the report to a file in UTF-8

    Raises:
        ParameterError: If skip_errors is not a bool or stats_classes is not a mapping of
            classes of statistics
        SourceTypeError, SourceError: As the classes of statistics, without skip_errors

    Example:
        >>> from ents.report import Report
        >>> text = "The cat sleeps on the windowsill. The dog barks in the yard."
        >>> report = Report(text, title="Two sentences", skip_errors=True)
        >>> page = report.to_html()
        >>> page.startswith("<!DOCTYPE html>"), report.stats["basic"].n_words
        (True, 12)
    """

    stats_classes: ClassVar[Mapping[str, type[Stats]]] = STATS_CLASSES
    titles: ClassVar[Mapping[str, str]] = STATS_TITLES
    # The first column picks the hard sentences: characters are closer than words to how
    # readers rate them
    sentence_columns: ClassVar[Sequence[tuple[str, str]]] = (
        ("basic", "n_chars"),
        ("basic", "n_words"),
        ("basic", "n_syllables"),
        ("readability", "flesch_reading_ease"),
        ("style", "water"),
    )
    highlight_class = HighlightedText

    def parse(self, source: str | Document) -> Document:
        """The document of anySeg with the annotations the classes read (_document_for)"""
        return _document_for(source, self.classes.values())


def _document_for(source: str | Document, classes: Iterable[type[Stats]]) -> Document:
    """The document of a source for the classes: with the tree of enSyntax for the syntax and the
    cohesion, a string with the analyses of enMorph for the classes that read them"""
    classes = tuple(classes)
    if any(issubclass(cls, SyntaxStats | CohesionStats) for cls in classes):
        return parse_document(source)
    if isinstance(source, str) and any(
        issubclass(cls, ReadabilityStats | StyleStats | MorphStats | LexicalStats)
        for cls in classes
    ):
        return _annotated(source)
    return get_document(source)
