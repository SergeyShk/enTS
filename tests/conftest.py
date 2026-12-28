import shutil
from pathlib import Path

import pytest

import ents.datasets
from ents.datasets import EnglishLiterature, FreqDict
from ents.utils import _ENGLISH

DATA = Path(ents.datasets.__file__).parent / "data"


@pytest.fixture(scope="session")
def bundled(tmp_path_factory):
    """Dataset extracted from its archive in the repository, without the network"""

    def extract(dataset, module):
        path = tmp_path_factory.mktemp(module.NAME)
        shutil.copy(DATA / module.ARCHIVE, path / module.ARCHIVE)
        extracted = dataset(data_dir=path)
        extracted.download()
        return extracted

    return extract


@pytest.fixture(scope="session")
def freq_dict(bundled):
    return bundled(FreqDict, ents.datasets.freq_dict)


@pytest.fixture(scope="session")
def literature(bundled):
    return bundled(EnglishLiterature, ents.datasets.english_literature)


@pytest.fixture
def default_dictionary(freq_dict, monkeypatch):
    """The dictionary of the tests as the one FreqDict() reads"""
    monkeypatch.setattr(FreqDict, "default_dir", freq_dict.data_dir)


@pytest.fixture
def default_literature(literature, monkeypatch):
    """The literature of the tests as the one EnglishLiterature() reads"""
    monkeypatch.setattr(EnglishLiterature, "default_dir", literature.data_dir)


class _Counted:
    """An analyzer or a parser that notes every document it annotates"""

    def __init__(self, target, name, calls):
        self._target, self._name, self._calls = target, name, calls

    def __getattr__(self, name):
        return getattr(self._target, name)

    def annotate(self, document, **params):
        self._calls.append(self._name)
        return self._target.annotate(document, **params)


@pytest.fixture
def annotated(monkeypatch):
    """The documents annotated in a test: "morphology" by enMorph, "tree" by enSyntax"""
    calls = []
    for attribute, name in (("analyzer", "morphology"), ("parser", "tree")):
        target = getattr(_ENGLISH, attribute)
        monkeypatch.setattr(type(_ENGLISH), attribute, _Counted(target, name, calls))
    return calls
