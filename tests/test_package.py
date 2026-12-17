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
