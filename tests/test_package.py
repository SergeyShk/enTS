import importlib
import importlib.metadata
import importlib.util
import re
import subprocess
import sys
import time
import tomllib
from itertools import chain
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from packaging.requirements import Requirement
from packaging.version import Version

import ents
import ents.datasets

ROOT = Path(__file__).parent.parent
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
VERSION = Version(PROJECT["version"])


def test_version():
    assert ents.__version__ == importlib.metadata.version("pyents")
    assert "__version__" in ents.__all__


def test_version_of_the_citation():
    """Zenodo takes the version of a release from the file"""
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    cited = Version(re.search(r"^version: (\S+)$", citation, re.MULTILINE)[1])
    assert cited < VERSION if VERSION.is_devrelease else cited == VERSION


@pytest.mark.skipif(VERSION.is_devrelease, reason="the files name the last release")
def test_version_of_a_release():
    version = f"{VERSION.major}.{VERSION.minor}"
    notebooks = sorted((ROOT / "examples").glob("*.ipynb"))
    for path in (*notebooks, ROOT / "examples" / "README.md", ROOT / "docs" / "examples.md"):
        assert f"enTS {version} or newer" in path.read_text(encoding="utf-8"), path.name
    for path in notebooks:
        text = path.read_text(encoding="utf-8")
        assert f"< ({VERSION.major}, {VERSION.minor}):" in text, path.name
        assert f">={version}" in text, path.name
    template = ROOT / ".github" / "ISSUE_TEMPLATE" / "bug_report.yml"
    assert f"ents {VERSION} (" in template.read_text(encoding="utf-8")
    extras = chain.from_iterable(PROJECT["optional-dependencies"].values())
    assert ".dev" not in " ".join((*PROJECT["dependencies"], *extras))


def test_metadata():
    assert "English" in ents.__description__


def test_version_fallback(monkeypatch):
    def missing(name):
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", missing)
    try:
        assert importlib.reload(ents).__version__ == "0.0.0"
    finally:
        monkeypatch.undo()
        importlib.reload(ents)
    assert ents.__version__ != "0.0.0"


def _run(code: str) -> str:
    """Output of the code in a process of its own, where nothing is imported beforehand"""
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


def test_imports_are_light():
    loaded = _run("import sys\nimport ents\nprint(' '.join(sorted(sys.modules)))").split()
    assert not {"scipy", "pandas", "matplotlib"} & set(loaded)


def test_corpus_and_visualizers_are_the_core():
    """Every name is that of the core, but the functions that read a text with the segmenter"""
    import anyts.corpus
    import anyts.visualizers

    import ents.corpus
    import ents.visualizers

    own = {
        "keyness",
        "kwic",
        "split_windows",
        "sentence_lengths",
        "sentence_lengths_plot",
        "HighlightedText",
    }
    english = {
        "function_words_profile",
        "compare_corpora",
        "corpus_features",
        "text_features",
        "highlight",
    }
    for package, core in ((ents.corpus, anyts.corpus), (ents.visualizers, anyts.visualizers)):
        for name in set(package.__all__) - english:
            assert (getattr(package, name) is getattr(core, name)) is (name not in own), name


def test_kwic_loads_no_pandas():
    loaded = _run(
        "import sys\nfrom ents.corpus import kwic\nkwic('The cat sleeps.', 'cat')\n"
        "print(' '.join(sorted(sys.modules)))"
    ).split()
    assert "pandas" not in loaded


def test_demo_gradio_version():
    """The Space installs Gradio by sdk_version, which meets the requirement of demo/requirements.txt"""
    readme = (ROOT / "demo" / "README.md").read_text(encoding="utf-8")
    sdk_version = re.search(r"^sdk_version: (\S+)$", readme, re.MULTILINE)[1]
    requirements = (ROOT / "demo" / "requirements.txt").read_text(encoding="utf-8").split("\n")
    (gradio,) = (Requirement(line) for line in requirements if line.startswith("gradio"))
    assert gradio.specifier.contains(sdk_version)


@pytest.fixture
def demo(monkeypatch, freq_dict):
    """The module of the demo with gradio stubbed"""
    pytest.importorskip("matplotlib")
    monkeypatch.setitem(sys.modules, "gradio", MagicMock())
    monkeypatch.setattr(ents.datasets, "FreqDict", lambda: freq_dict)
    spec = importlib.util.spec_from_file_location("ents_demo", ROOT / "demo" / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_demo_computes_its_examples(demo):
    for text in demo.EXAMPLES.values():
        result = demo.compute(text, demo.DEFAULT_LAYERS)
        assert result["text"] == text
        assert result["readable"] and result["enough_sents"]
        assert not result["lexical"].empty and not result["keywords"].empty
        assert '<span class="ents-hl' in result["highlight"]
        assert len(demo.analyze(text, demo.DEFAULT_LAYERS)) == len(demo.outputs)
    sonnet = demo.compute(demo.EXAMPLES["Sonnet"], [])["verse"].set_index("Metric")["Value"]
    assert (sonnet["Meter"], sonnet["Number of feet"]) == ("iambic", "5")


def test_demo_computes_other_texts(demo):
    """A text without English words and a text of long runs of marks"""
    result = demo.compute("Привет, мир!", demo.DEFAULT_LAYERS)
    assert not result["readable"] and result["summary"] == demo.NO_WORDS_NOTE
    text = "Hello, " + "!?" * 5000 + " " + "_" * 5000 + " world."
    start = time.perf_counter()
    result = demo.compute(text, [])
    assert time.perf_counter() - start < 10
    assert result["text"] == text
    for text in ("", " \n", "12 34"):
        with pytest.raises(
            ValueError, match=r"^(Paste a text to analyze|The data source has no words)$"
        ):
            demo.compute(text, [])
