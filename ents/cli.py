from __future__ import annotations

import sys
from collections.abc import Mapping
from typing import TYPE_CHECKING, ClassVar

import anyts.cli
from anyts.constants import CLI_TEXTS

from . import __version__
from .basic_stats import BasicStats
from .cohesion_stats import CohesionStats
from .diversity_stats import DiversityStats
from .familiar_words_stats import FamiliarWordsStats
from .morph_stats import MorphStats
from .readability_stats import ReadabilityStats
from .style_stats import StyleStats
from .syntax_stats import SyntaxStats
from .unadapted_readability_stats import UnadaptedReadabilityStats
from .utils import _annotated, get_document, parse_document

if TYPE_CHECKING:
    from anyseg import Document
    from anyts.stats import Stats


class Command(anyts.cli.Command):
    """
    The command ents: statistics of English texts and an HTML report

    Description:
        ents stats prints the statistics of texts from files or the standard
        input as tables, JSON or CSV, by parts with --parts; ents report writes
        the HTML report of a text. A text is segmented by anySeg, analyzed by
        enMorph when the morphology, the style or the familiar words are counted and parsed by
        enSyntax when the syntax or the cohesion is, once for all the classes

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
    stats_classes: ClassVar[Mapping[str, type[Stats]]] = {
        "basic": BasicStats,
        "readability": ReadabilityStats,
        "familiar_words": FamiliarWordsStats,
        "unadapted_readability": UnadaptedReadabilityStats,
        "diversity": DiversityStats,
        "style": StyleStats,
        "morph": MorphStats,
        "syntax": SyntaxStats,
        "cohesion": CohesionStats,
    }
    texts: ClassVar[Mapping[str, str]] = {
        **CLI_TEXTS,
        "description": "Statistics of English texts",
    }
    version = __version__
    suppliers: ClassVar[Mapping[str, str]] = {"enMorph": "enmorph", "enSyntax": "ensyntax"}

    def parse(self, text: str) -> Document:
        """The document of anySeg, with the analyses of enMorph and the tree of enSyntax when a
        class reads them"""
        if not {"syntax", "cohesion"}.isdisjoint(self.names):
            return parse_document(text)
        if not {"morph", "familiar_words", "style"}.isdisjoint(self.names):
            return _annotated(text)
        return get_document(text)


def main() -> None:
    """Entry point of the command ents"""
    sys.exit(Command().run())
