import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from ents.datasets import EighteenthCenturyPoetry, eighteenth_century_poetry as module
from ents.exceptions import DataFileError, DatasetNotFoundError, ParameterError

BUNDLED_ARCHIVE = Path(module.__file__).parent / "data" / module.ARCHIVE
ROOT = f"{module.NAME}_v{module.VERSION}"


@pytest.fixture(scope="module")
def dataset(bundled):
    return bundled(EighteenthCenturyPoetry, module)


@pytest.fixture(scope="module")
def records(dataset):
    return list(dataset)


def test_info():
    dataset = EighteenthCenturyPoetry(data_dir="/tmp")
    assert repr(dataset) == "Dataset('eighteenth_century_poetry')"
    assert dataset.info["license"] == "CC BY-SA 4.0"
    assert "Eighteenth-Century Poetry Archive" in dataset.info["citation"]


def test_not_downloaded(tmp_path):
    dataset = EighteenthCenturyPoetry(data_dir=tmp_path)
    assert dataset.filepath is None
    with pytest.raises(
        DatasetNotFoundError, match=r"^The dataset eighteenth_century_poetry is not found"
    ):
        dataset.check_data()
    with pytest.raises(DatasetNotFoundError):
        list(dataset.get_texts())
    with pytest.raises(DatasetNotFoundError):
        _ = dataset.authors


def test_bundled_archive_checksum():
    with BUNDLED_ARCHIVE.open("rb") as file:
        assert hashlib.file_digest(file, "sha256").hexdigest() == module.ARCHIVE_SHA256


@pytest.mark.network
def test_download(tmp_path):
    dataset = EighteenthCenturyPoetry(data_dir=tmp_path)
    dataset.download()
    assert dataset.filepath == str(tmp_path / ROOT / module.FILENAME)
    assert not (tmp_path / module.ARCHIVE).exists()
    assert sum(1 for _ in dataset.get_records(tag="sonnet")) == 209


def test_files(dataset):
    assert dataset.filepath == str(dataset.data_dir / ROOT / module.FILENAME)
    assert not (dataset.data_dir / module.ARCHIVE).exists()
    readme = (dataset.data_dir / ROOT / "README.txt").read_text(encoding="utf-8")
    assert "Attribution-ShareAlike 4.0" in readme
    assert "3720 of the\n3762" in readme


def test_records(records):
    assert len(records) == 3720
    assert len({record["id"] for record in records}) == len(records)
    assert sorted(records[0]) == [
        "author",
        "birth",
        "death",
        "id",
        "meter",
        "rhyme",
        "tags",
        "text",
        "title",
    ]
    for record in records:
        text = record["text"]
        assert record["title"] and record["author"]
        assert text and text == text.strip(), record["id"]
        assert not re.search(r"\n{3}| \n|\n |</?[a-z]+>|[¦▪]", text), record["id"]
        assert record["birth"] is None or 1650 <= record["birth"] <= 1777
        if record["birth"] and record["death"]:
            assert record["birth"] < record["death"]
    lines = sum(1 for record in records for line in record["text"].split("\n") if line)
    assert lines == 336_348


def test_annotation(records):
    for record in records:
        assert all(isinstance(record[field], tuple) for field in ("meter", "rhyme", "tags"))
        assert all(re.fullmatch(r"[+|()-]+", pattern) for pattern in record["meter"])
        assert all(re.fullmatch(r"[A-Z]+|-", label) for label in record["rhyme"])
    assert sum(bool(record["meter"]) for record in records) == 3437
    assert sum(bool(record["rhyme"]) for record in records) == 3336


@pytest.mark.parametrize(
    ("author", "years"),
    [
        ("Charles Wesley", (1707, 1788)),
        ("Lucy Terry", (1730, 1821)),
        ("Rebekah Carmichael", (None, None)),
    ],
)
def test_years_of_life(dataset, author, years):
    record = next(dataset.get_records(author=author))
    assert (record["birth"], record["death"]) == years


def test_divided_word(dataset):
    text = next(dataset.get_texts(author="Charlotte Lennox", title="Philander"))
    assert "whose wondrous form" in text


def test_elegy(dataset):
    record = next(dataset.get_records(author="Thomas Gray", title="Elegy"))
    assert (record["birth"], record["death"]) == (1716, 1771)
    assert record["text"].startswith(
        "THE curfew tolls the knell of parting day,\nThe lowing herd wind slowly o'er the lea,\n"
    )
    assert record["meter"] == ("-+|-+|-+|-+|-+",) * 4
    assert record["rhyme"] == ("A", "B", "A", "B")
    assert {"iamb", "pentameter", "quatrain"} <= set(record["tags"])


def test_authors_and_tags(dataset, records):
    assert len(dataset.authors) == 323
    assert dataset.authors.most_common(1) == [("Matthew Prior", 117)]
    assert len(dataset.tags) == 130
    assert dataset.tags == Counter(tag for record in records for tag in record["tags"])
    assert dataset.tags["iamb"] == 3342


@pytest.mark.parametrize(
    ("filters", "expected"),
    [
        ({"author": "E. Rowe"}, 54),
        ({"author": "alexander pope"}, 15),
        ({"author": "Watts", "tag": "hymn"}, 40),
        ({"author": "Milton"}, 0),
        ({"title": "nightingale"}, 10),
        ({"tag": "blankverse"}, 129),
        ({"tag": "verse"}, 0),
        ({"max_len": 100}, 8),
        ({"min_len": 50_000}, 31),
    ],
)
def test_filters(dataset, filters, expected):
    assert sum(1 for _ in dataset.get_records(**filters)) == expected


@pytest.mark.parametrize("limit", [0, 1, 3])
def test_limit(dataset, limit):
    assert sum(1 for _ in dataset.get_texts(limit=limit)) == limit
    assert sum(1 for _ in dataset.get_records(tag="ode", limit=limit)) == limit


@pytest.mark.parametrize(
    "bad_filter",
    [
        {"author": 1},
        {"title": 1},
        {"tag": 1},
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
    dataset = EighteenthCenturyPoetry(data_dir=tmp_path)
    folder = tmp_path / ROOT
    folder.mkdir()
    record = {"id": "1", "meter": ["-+"], "rhyme": ["A"], "tags": ["iamb"]}
    (folder / module.FILENAME).write_text(json.dumps(record) + "\n{broken\n", encoding="utf-8")
    records = iter(dataset)
    assert next(records)["meter"] == ("-+",)
    with pytest.raises(DataFileError, match=r"^Line 2 of .+ cannot be read"):
        next(records)
