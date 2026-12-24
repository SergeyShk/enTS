import os
import subprocess
import sys

import anyts.datasets
import pytest

from ents.datasets import EighteenthCenturyPoetry, EnglishLiterature, FreqDict, OneStopEnglish
from ents.exceptions import DownloadError

DATASETS = [EighteenthCenturyPoetry, EnglishLiterature, FreqDict, OneStopEnglish]


def test_data_directory_of_the_environment(tmp_path):
    code = (
        "from ents.datasets import *;"
        "print(*(dataset().data_dir for dataset in"
        " (EighteenthCenturyPoetry, EnglishLiterature, FreqDict, OneStopEnglish)), sep='\\n')"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "ENTS_DATA_DIR": str(tmp_path)},
    )
    texts, dicts = str((tmp_path / "texts").resolve()), str((tmp_path / "dicts").resolve())
    assert result.stdout.splitlines() == [texts, texts, dicts, texts]


@pytest.mark.parametrize("dataset", DATASETS)
def test_download_as_ents(dataset, tmp_path, monkeypatch):
    agents = []

    def urlopen(request, timeout=None):
        agents.append(request.get_header("User-agent"))
        raise OSError("offline")

    monkeypatch.setattr(anyts.datasets.urllib.request, "urlopen", urlopen)
    with pytest.raises(DownloadError):
        dataset(data_dir=tmp_path).download(force=True)
    assert agents == ["enTS"]
