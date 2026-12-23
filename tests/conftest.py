import shutil
from pathlib import Path

import pytest

from ents.datasets import FreqDict, freq_dict as freq_dict_module

FREQ_DICT_ARCHIVE = (
    Path(__file__).parents[1] / "ents" / "datasets" / "data" / freq_dict_module.ARCHIVE
)


@pytest.fixture(scope="session")
def freq_dict(tmp_path_factory):
    """Frequency dictionary extracted from the archive in the repository, without the network"""
    path = tmp_path_factory.mktemp("ents_dicts")
    shutil.copy(FREQ_DICT_ARCHIVE, path / freq_dict_module.ARCHIVE)
    dictionary = FreqDict(data_dir=path)
    dictionary.download()
    return dictionary


@pytest.fixture
def default_dictionary(freq_dict, monkeypatch):
    """The dictionary of the tests as the one FreqDict() reads"""
    monkeypatch.setattr(FreqDict.__init__, "__kwdefaults__", {"data_dir": freq_dict.data_dir})
