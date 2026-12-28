import os
import subprocess
import sys
from pathlib import Path

import anyts.datasets
import pytest

from ents.datasets import EighteenthCenturyPoetry, EnglishLiterature, FreqDict, OneStopEnglish
from ents.exceptions import DownloadError

ROOT = Path(__file__).parents[2]
DATASETS = [EighteenthCenturyPoetry, EnglishLiterature, FreqDict, OneStopEnglish]


def test_data_directory_of_the_environment(tmp_path):
    """A relative path is that of the directory the package is imported in"""
    code = (
        "import os;"
        "from ents.datasets import *;"
        "os.chdir('..');"
        "print(*(dataset().data_dir for dataset in"
        " (EighteenthCenturyPoetry, EnglishLiterature, FreqDict, OneStopEnglish)), sep='\\n')"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
        cwd=tmp_path,
        env={**os.environ, "ENTS_DATA_DIR": "data", "PYTHONPATH": str(ROOT)},
    )
    data = (tmp_path / "data").resolve()
    texts, dicts = str(data / "texts"), str(data / "dicts")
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
