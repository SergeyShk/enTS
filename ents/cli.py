from __future__ import annotations

import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import TYPE_CHECKING, ClassVar

import anyts.cli
from anyts.constants import CLI_TEXTS

from . import __version__
from .cohesion_stats import CohesionStats
from .datasets.freq_dict import NAME as FREQ_DICT_NAME, FreqDict
from .lexical_stats import LexicalStats
from .morph_stats import MorphStats
from .readability_stats import ReadabilityStats
from .report import STATS_CLASSES, Report
from .style_stats import StyleStats
from .syntax_stats import SyntaxStats
from .utils import _annotated, get_document, parse_document
from .verse_stats import VerseStats

if TYPE_CHECKING:
    from anyseg import Document
    from anyts.datasets import Dataset
    from anyts.stats import Stats


class Command(anyts.cli.Command):
    """
    The command ents: statistics of English texts, an HTML report and the download of the
    frequency dictionary

    Description:
        ents stats prints the statistics of texts from files or the standard
        input as tables, JSON or CSV, by parts with --parts; ents report writes
        the HTML report of a text (Report); ents download downloads the frequency
        dictionary. A text is segmented by anySeg, analyzed by enMorph when the
        readability, the style, the morphology or the lexical sophistication is
        counted and parsed by enSyntax when the syntax or the cohesion is and
        for a report, once for all the classes. The verse statistics (verse) are
        counted only with --stats

    Methods:
        run: Running the command with arguments, those of the command line by default

    Example:
        >>> from ents.cli import Command
        >>> import pathlib, tempfile
        >>> path = pathlib.Path(tempfile.mkdtemp()) / "cat.txt"
        >>> _ = path.write_text("The cat sleeps on the windowsill.", encoding="utf-8")
        >>> Command().run(["stats", "-s", "basic", "-f", "json", str(path)])  # doctest: +ELLIPSIS
        [{"source": "...cat.txt", "stats": {"basic": {"c_letters_2": 1, ..., "n_words": 6, ...}}}]
        0
    """

    prog = "ents"
    stats_classes: ClassVar[Mapping[str, type[Stats]]] = {**STATS_CLASSES, "verse": VerseStats}
    default_stats: ClassVar[Sequence[str] | None] = tuple(STATS_CLASSES)
    datasets: ClassVar[Mapping[str, Callable[[], Dataset]]] = {FREQ_DICT_NAME: FreqDict}
    texts: ClassVar[Mapping[str, str]] = {
        **CLI_TEXTS,
        "description": "Statistics of English texts",
    }
    report_class = Report
    version = __version__
    suppliers: ClassVar[Mapping[str, str]] = {"enMorph": "enmorph", "enSyntax": "ensyntax"}

    def parse(self, text: str) -> Document:
        """The document of anySeg, with the analyses of enMorph and the tree of enSyntax when a
        class or the highlighted text of a report reads them"""
        if self.args.command == "report":
            return parse_document(text)
        return _document_for(text, (self.stats_classes[name] for name in self.names))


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


def main() -> None:
    """Entry point of the command ents"""
    sys.exit(Command().run())
