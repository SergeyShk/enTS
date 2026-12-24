import hashlib
import re
from collections import defaultdict
from pathlib import Path

import pytest

from ents import ReadabilityStats
from ents.datasets import OneStopEnglish, one_stop_english as module
from ents.exceptions import DataFileError, DatasetNotFoundError, ParameterError

BUNDLED_ARCHIVE = Path(module.__file__).parent / "data" / module.ARCHIVE
ROOT = f"{module.NAME}_v{module.VERSION}"


@pytest.fixture(scope="module")
def dataset(bundled):
    return bundled(OneStopEnglish, module)


@pytest.fixture(scope="module")
def records(dataset):
    return list(dataset)


def test_info():
    dataset = OneStopEnglish(data_dir="/tmp")
    assert repr(dataset) == "Dataset('one_stop_english')"
    assert dataset.info["license"] == "CC BY-SA 4.0"
    assert "OneStopEnglish corpus" in dataset.info["citation"]
    assert dataset.levels == ("elementary", "intermediate", "advanced")


def test_not_downloaded(tmp_path):
    dataset = OneStopEnglish(data_dir=tmp_path)
    assert dataset.filepath is None
    with pytest.raises(DatasetNotFoundError, match=r"^The dataset one_stop_english is not found"):
        dataset.check_data()
    with pytest.raises(DatasetNotFoundError):
        list(dataset.get_texts())


def test_bundled_archive_checksum():
    with BUNDLED_ARCHIVE.open("rb") as file:
        assert hashlib.file_digest(file, "sha256").hexdigest() == module.ARCHIVE_SHA256


@pytest.mark.network
def test_download(tmp_path):
    dataset = OneStopEnglish(data_dir=tmp_path)
    dataset.download()
    assert dataset.filepath == str(tmp_path / ROOT / module.FILENAME)
    assert not (tmp_path / module.ARCHIVE).exists()
    assert sum(1 for _ in dataset.get_records(level="advanced")) == 186


def test_files(dataset):
    assert dataset.filepath == str(dataset.data_dir / ROOT / module.FILENAME)
    readme = (dataset.data_dir / ROOT / "README.txt").read_text(encoding="utf-8")
    assert "Attribution-ShareAlike 4.0" in readme
    assert "186 of the 189 articles" in readme


def test_records(records):
    assert len(records) == 558
    assert sorted(records[0]) == ["id", "level", "text", "title"]
    keys = [(module.LEVELS.index(r["level"]), r["id"].split("/", 1)[1]) for r in records]
    assert [level for level, _ in keys] == sorted(level for level, _ in keys)
    articles = defaultdict(list)
    for level, name in keys:
        articles[name].append(level)
    assert len(articles) == 186
    assert all(levels == [0, 1, 2] for levels in articles.values())
    for record in records:
        assert not re.search(r"\n\n| \n|\n |[\ufb00-\ufb04\ufeff]", record["text"]), record["id"]
        assert record["text"] == record["text"].strip()
        # Split ligatures ("scientifi c"), but not "wi-fi is" and "Sufi and"
        assert not re.search(r"(?<!-)\b(?!Sufi)\w*f[il] [a-z]", record["text"]), record["id"]
        # Spaces before the marks ("Netflix , which"), but not "this ... this"
        assert not re.search(r" (?!\.\.)[.,;:?!)”]+(\s|$)| ’s\b", record["text"]), record["id"]


def test_corrections(dataset):
    assert all("BB King" in text for text in dataset.get_texts(title="BB King"))
    shark = {record["level"]: record["text"] for record in dataset.get_records(title="shark")}
    assert shark["advanced"].startswith("Opposition to Western Australia’s shark cull has")
    turner = next(dataset.get_texts(title="Turner", level="advanced"))
    assert "\nTurner was born in 1775 in London" in turner
    anita = next(dataset.get_texts(title="Anita", level="intermediate"))
    assert "\nNow, however, questions are being asked about whether" in anita
    vaping = next(dataset.get_texts(title="Vaping", level="advanced"))
    assert vaping.endswith("We have to be careful not to stigmatize e-cigarettes.”")
    # A hyphen lost at the end of a line
    space = next(dataset.get_texts(title="NASA Astronaut", level="intermediate"))
    assert "a 15-year-old space station" in space


def test_levels(dataset):
    words = {
        level: sum(len(text.split()) for text in dataset.get_texts(level=level))
        for level in dataset.levels
    }
    assert words == {"elementary": 99_515, "intermediate": 126_097, "advanced": 153_356}


def test_formulas_by_level(records):
    """The check of the metrics on the page: the share of the articles whose versions a metric
    puts in the order of the levels"""
    page = Path(__file__).parents[2] / "docs" / "stats" / "readability_stats.md"
    table = dict(
        re.findall(
            r"^\| \[`(\w+)`\]\(#\w+\) \| 0\.\d\d \| 0\.\d\d \| (\d+) % \|$",
            page.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
    )
    articles = defaultdict(dict)
    for record in records:
        level, name = record["id"].split("/", 1)
        stats = ReadabilityStats(record["text"]).get_stats()
        # The only metric that falls with the difficulty
        stats["flesch_reading_ease"] *= -1
        articles[name][level] = stats
    del stats["reading_time"]
    shares = {
        stat: sum(
            versions["elementary"][stat]
            < versions["intermediate"][stat]
            < versions["advanced"][stat]
            for versions in articles.values()
        )
        / len(articles)
        for stat in stats
    }
    assert {stat: f"{100 * share:.0f}" for stat, share in shares.items()} == table


@pytest.mark.parametrize(
    ("filters", "expected"),
    [
        ({"level": "advanced"}, 186),
        ({"title": "BANKSY"}, 3),
        ({"title": "banksy", "level": "elementary"}, 1),
        ({"title": "japan"}, 9),
        ({"max_len": 2000}, 7),
        ({"min_len": 6000}, 20),
    ],
)
def test_filters(dataset, filters, expected):
    assert sum(1 for _ in dataset.get_records(**filters)) == expected


@pytest.mark.parametrize("limit", [0, 1, 3])
def test_limit(dataset, limit):
    assert sum(1 for _ in dataset.get_texts(limit=limit)) == limit
    assert sum(1 for _ in dataset.get_records(level="advanced", limit=limit)) == limit


@pytest.mark.parametrize(
    "bad_filter",
    [
        {"level": "beginner"},
        {"title": 1},
        {"min_len": 0},
        {"max_len": -1},
        {"min_len": 10, "max_len": 5},
        {"limit": -1},
    ],
)
def test_bad_filters(dataset, bad_filter):
    with pytest.raises(ParameterError):
        list(dataset.get_texts(**bad_filter))
    with pytest.raises(ParameterError):
        list(dataset.get_records(**bad_filter))


def test_broken_line(tmp_path):
    dataset = OneStopEnglish(data_dir=tmp_path)
    folder = tmp_path / ROOT
    folder.mkdir()
    (folder / module.FILENAME).write_text('{"id": "1"}\n{broken\n', encoding="utf-8")
    records = iter(dataset)
    assert next(records) == {"id": "1"}
    with pytest.raises(DataFileError, match=r"^Line 2 of .+ cannot be read"):
        next(records)
