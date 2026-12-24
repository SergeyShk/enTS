import shutil
from pathlib import Path

import pytest

import ents.datasets
from ents.datasets import EnglishLiterature, FreqDict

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
    monkeypatch.setattr(FreqDict.__init__, "__kwdefaults__", {"data_dir": freq_dict.data_dir})


@pytest.fixture
def default_literature(literature, monkeypatch):
    """The literature of the tests as the one EnglishLiterature() reads"""
    monkeypatch.setattr(
        EnglishLiterature.__init__, "__kwdefaults__", {"data_dir": literature.data_dir}
    )
