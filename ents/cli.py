from __future__ import annotations

import sys
from collections.abc import Mapping
from typing import TYPE_CHECKING, ClassVar

import anyts.cli
from anyts.constants import CLI_TEXTS

from . import __version__
from .basic_stats import BasicStats
from .diversity_stats import DiversityStats
from .readability_stats import ReadabilityStats
from .unadapted_readability_stats import UnadaptedReadabilityStats
from .utils import get_document

if TYPE_CHECKING:
    from anyseg import Document
    from anyts.stats import Stats


class Command(anyts.cli.Command):
    """
    The command ents: statistics of English texts and an HTML report

    Description:
        ents stats prints the statistics of texts from files or the standard
        input as tables, JSON or CSV, by parts with --parts; ents report writes
        the HTML report of a text. A text is segmented by anySeg once for all
        the classes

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
        "unadapted_readability": UnadaptedReadabilityStats,
        "diversity": DiversityStats,
    }
    texts: ClassVar[Mapping[str, str]] = {
        **CLI_TEXTS,
        "description": "Statistics of English texts",
    }
    version = __version__

    def parse(self, text: str) -> Document:
        """The document of anySeg (get_document)"""
        return get_document(text)


def main() -> None:
    """Entry point of the command ents"""
    sys.exit(Command().run())
