"""enTS without the extra viz: these tests import neither matplotlib nor graphviz and run in an
environment without them too"""

import inspect
import subprocess
import sys

import pytest

import ents.visualizers
from ents.cli import Command
from ents.exceptions import MissingDependencyError
from ents.report import Report
from ents.utils import get_document

# Functions of the package that draw nothing
NOT_PLOTS = {"highlight", "sentence_lengths"}


@pytest.fixture
def no_viz(monkeypatch):
    for package in ("matplotlib", "graphviz"):
        monkeypatch.setitem(sys.modules, package, None)


def plots():
    return [
        name
        for name in ents.visualizers.__all__
        if inspect.isfunction(getattr(ents.visualizers, name)) and name not in NOT_PLOTS
    ]


@pytest.mark.parametrize("name", plots())
def test_plot_without_viz(no_viz, name):
    plot = getattr(ents.visualizers, name)
    required = [
        parameter
        for parameter in inspect.signature(plot).parameters.values()
        if parameter.default is inspect.Parameter.empty
        and parameter.kind is not inspect.Parameter.VAR_KEYWORD
    ]
    with pytest.raises(MissingDependencyError, match=r"^Plots need \w+: install the extra viz$"):
        plot(*[None] * len(required))


def test_sentence_lengths_without_viz(no_viz):
    assert ents.visualizers.sentence_lengths("The cat sleeps. The dog barks.") == [3, 3]


def test_report_without_viz(no_viz):
    text = "The cat was seen. The dog barks."
    report = Report(text, stats_classes={"basic": ents.BasicStats})
    page = report.to_html()
    assert "ents-hl-passive" in page
    assert "<svg" not in page and report.texts["plots"] not in page


def test_report_parses_the_document():
    """The highlighted text reads the tree whatever the classes are"""
    document = get_document("The cat was seen. The dog barks.")
    page = Report(document, stats_classes={"style": ents.StyleStats}).to_html()
    assert "ents-hl-passive" in page


def test_report_marks_the_complex_words_of_the_tables():
    report = Report(
        "The family sleeps in the refrigerator.", stats_classes={"basic": ents.BasicStats}
    )
    words = report.stats["basic"].n_complex_words
    legend = f'Complex words</span><span class="ents-highlight-count">{words}</span>'
    assert words == 2 and legend in report.to_html()


def test_command_without_viz(no_viz, tmp_path):
    source, page = tmp_path / "text.txt", tmp_path / "text.html"
    source.write_text("The cat sleeps. The dog barks in the yard.", encoding="utf-8")
    assert Command().run(["stats", "-s", "basic", str(source)]) == 0
    assert Command().run(["report", "-s", "basic", str(source), "-o", str(page)]) == 0
    assert "<svg" not in page.read_text(encoding="utf-8")


def test_every_module_imports_without_viz():
    """No module imports matplotlib or graphviz when it is imported"""
    code = (
        "import importlib, pkgutil, sys\n"
        "sys.modules.update(matplotlib=None, graphviz=None, mpl_toolkits=None)\n"
        "import ents, ents.corpus, ents.visualizers\n"
        "names = [info.name for info in pkgutil.walk_packages(ents.__path__, 'ents.')]\n"
        "for name in names:\n"
        "    importlib.import_module(name)\n"
        "for package in (ents.corpus, ents.visualizers):\n"
        "    for name in package.__all__:\n"
        "        getattr(package, name)\n"
        "print('ents.visualizers.sentences' in names)\n"
    )
    found = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, check=True, text=True
    )
    assert found.stdout == "True\n"
