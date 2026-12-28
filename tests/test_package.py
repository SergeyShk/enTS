import importlib
import importlib.metadata
import importlib.util
import inspect
import re
import shutil
import subprocess
import sys
import time
import tomllib
import zipfile
from itertools import chain
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from anyts.stats import Stats
from packaging.requirements import Requirement
from packaging.version import Version

import ents
import ents.datasets
from ents.utils import get_document

ROOT = Path(__file__).parent.parent
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
PROJECT = PYPROJECT["project"]
VERSION = Version(PROJECT["version"])
# The last release: the version itself or, for a dev version, the one before it
RELEASE = Version(
    re.search(
        r"^version: (\S+)$", (ROOT / "CITATION.cff").read_text(encoding="utf-8"), re.MULTILINE
    )[1]
)
STATS_CLASSES = [
    "BasicStats",
    "CohesionStats",
    "DiversityStats",
    "LexicalStats",
    "MorphStats",
    "PhonStats",
    "ReadabilityStats",
    "StyleStats",
    "SyntaxStats",
    "UnadaptedReadabilityStats",
    "VerseStats",
]


def test_version():
    assert ents.__version__ == importlib.metadata.version("pyents")
    assert "__version__" in ents.__all__


def test_version_of_the_citation():
    """Zenodo takes the version of a release from the file"""
    assert RELEASE < VERSION if VERSION.is_devrelease else RELEASE == VERSION


def test_version_of_the_files():
    """The notebooks, their pages and the template of an issue name the last release"""
    version = f"{RELEASE.major}.{RELEASE.minor}"
    notebooks = sorted((ROOT / "examples").glob("*.ipynb"))
    for path in (*notebooks, ROOT / "examples" / "README.md", ROOT / "docs" / "examples.md"):
        assert f"enTS {version} or newer" in path.read_text(encoding="utf-8"), path.name
    for path in notebooks:
        text = path.read_text(encoding="utf-8")
        assert f"< ({RELEASE.major}, {RELEASE.minor})\\n" in text, path.name
        assert 'find_spec(\\"matplotlib\\") is None' in text, path.name
        assert f"pyents[viz]>={version}" in text, path.name
    template = ROOT / ".github" / "ISSUE_TEMPLATE" / "bug_report.yml"
    assert f"ents {RELEASE} (" in template.read_text(encoding="utf-8")


@pytest.mark.skipif(VERSION.is_devrelease, reason="a dev version may depend on dev versions")
def test_requirements_of_a_release():
    """A release depends on released versions only and takes nothing from TestPyPI"""
    extras = chain.from_iterable(PROJECT["optional-dependencies"].values())
    assert ".dev" not in " ".join((*PROJECT["dependencies"], *extras))
    assert "sources" not in PYPROJECT["tool"].get("uv", {})


@pytest.mark.skipif(shutil.which("uv") is None, reason="the wheel is built by uv")
def test_wheel_contents(tmp_path):
    subprocess.run(
        ["uv", "build", "--no-build-isolation", "--python", sys.executable, "-o", tmp_path, ROOT],
        capture_output=True,
        check=True,
    )
    (wheel,) = tmp_path.glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
    modules = {path.relative_to(ROOT).as_posix() for path in (ROOT / "ents").rglob("*.py")}
    assert {"ents/py.typed", *modules} <= names
    resources = [path.name for path in (ROOT / "ents/resources").iterdir()]
    assert {f"ents/resources/{name}" for name in resources if name[0] != "."} <= names
    # The archives of the datasets are downloaded, not installed
    assert not any(name.startswith("ents/datasets/data/") for name in names)


def test_license_of_the_resources():
    """The metadata names the licences of the resources and ships the README that states them"""
    readme = "ents/resources/README.md"
    assert readme in PROJECT["license-files"]
    text = (ROOT / readme).read_text(encoding="utf-8")
    assert "Redistribution and use in source and binary forms" in text
    versions = sorted(set(re.findall(r"creativecommons\.org/licenses/by/([\d.]+)/", text)))
    licenses = ["MIT", "BSD-2-Clause", *(f"CC-BY-{version}" for version in versions)]
    assert PROJECT["license"] == " AND ".join(licenses)


def test_installation_bounds():
    """The installation page states the bounds of the packages of the family"""
    text = (ROOT / "docs" / "installation.md").read_text(encoding="utf-8")
    bounds = re.findall(
        r"(anyts|anyseg|enmorph|ensyntax)>=([\w.]+),<(\d+)\.(\d+)",
        " ".join(PROJECT["dependencies"]),
    )
    assert len(bounds) == 4
    for name, lower, major, minor in bounds:
        stated = rf"\[`{name}`\]\(\S+\) {lower} or newer within {major}\.{int(minor) - 1},"
        assert re.search(stated, text), name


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


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_stats_interface(name):
    stats_class = getattr(ents, name)
    assert issubclass(stats_class, Stats)
    assert stats_class.stats_desc


def _attributes(stats_class: type[Stats]) -> str:
    """Section Attributes of the docstring of a class"""
    return re.search(r"Attributes:\n(.*?)\n\n", inspect.getdoc(stats_class), re.DOTALL)[1]


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_stats_in_docstring(name):
    """Every statistic of get_stats is described in the docstring of its class"""
    stats_class = getattr(ents, name)
    attributes = _attributes(stats_class)
    assert [key for key in stats_class.stats_desc if f" {key} (" not in attributes] == []


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_docstring_attributes_exist(name, freq_dict):
    """Every attribute of the docstring of a class is one of its object"""
    stats_class = getattr(ents, name)
    names = [
        attribute
        for line in re.findall(
            r"^    (\w+(?:,\s+\w+)*) \(", _attributes(stats_class), re.MULTILINE
        )
        for attribute in re.split(r",\s+", line)
    ]
    assert names
    options = {"LexicalStats": {"freq_dict": freq_dict}, "BasicStats": {"normalize": True}}
    stats = stats_class("The cat sleeps in the house. The dog barks.", **options.get(name, {}))
    assert [attribute for attribute in names if not hasattr(stats, attribute)] == []


@pytest.mark.parametrize("name", STATS_CLASSES)
def test_document_counts_as_its_string(name, freq_dict):
    """A class counts the document of a string as the string, with the analyses and without"""
    options = {"freq_dict": freq_dict} if name == "LexicalStats" else {}
    stats_class = getattr(ents, name)
    for text in (
        "The report prepared by the committee was approved yesterday, and the accounts are "
        "being reviewed. It’s necessary to carry out a review of the use of the resources.",
        "Don’t give it up, they’re gone. The U.S. team’s well-known coach, etc.\n\n"
        "Mrs. Smith arrived on the 3rd day.",
    ):
        expected = repr(stats_class(text, **options).get_stats(flat=True))
        for document in (ents.parse_document(text), get_document(text)):
            assert repr(stats_class(document, **options).get_stats(flat=True)) == expected
        assert not any(document.column("upos"))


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
