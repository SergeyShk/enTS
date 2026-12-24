import importlib
import importlib.metadata
import subprocess
import sys

import ents


def test_version():
    assert ents.__version__ == importlib.metadata.version("pyents")
    assert "__version__" in ents.__all__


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
