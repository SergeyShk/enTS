import hashlib
import io
import re
import tarfile
from collections import Counter
from pathlib import Path

import anyts.datasets as dataset_module
import pytest

from ents.datasets import EnglishLiterature, english_literature as module
from ents.exceptions import DatasetNotFoundError, DownloadError, ParameterError

BUNDLED_ARCHIVE = Path(module.__file__).parent / "data" / module.ARCHIVE
ROOT = f"{module.NAME}_v{module.VERSION}"
HEADER = "file\tgenre\tauthor\ttitle\tyear_from\tyear_to\tcountry\tbook\tcommit"
WORKS = [
    ("prose/twain/one.txt", "prose", "Mark Twain", "One", 1880, 1881, "United States", "1", "a"),
    ("poems/keats/two.txt", "poems", "John Keats", "Two", 1816, 1848, "England", "2", "b"),
    ("drama/synge/three.txt", "drama", "J. M. Synge", "Three", 1907, 1907, "Ireland", "3", "c"),
    (
        "nonfiction/mill/four.txt",
        "nonfiction",
        "John Stuart Mill",
        "Four",
        1859,
        1859,
        "England",
        "4",
        "d",
    ),
]


@pytest.fixture(scope="module")
def records(literature):
    return list(literature)


def _archive() -> bytes:
    """Small archive with the layout of the dataset"""
    files = {f"{ROOT}/metadata.tsv": "\n".join([HEADER] + ["\t".join(map(str, w)) for w in WORKS])}
    for work in WORKS:
        files[f"{ROOT}/{work[0]}"] = f"The text of {work[0]}\n"
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz") as tar:
        for name, content in files.items():
            data = content.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


@pytest.fixture
def small(tmp_path, monkeypatch):
    """Dataset over the small archive, with the network replaced by a copy of the archive"""
    archive = _archive()
    monkeypatch.setattr(EnglishLiterature, "checksum", hashlib.sha256(archive).hexdigest())
    calls = []

    def fake_download(url, dirpath, filename=None, force=False, **params):
        calls.append(force)
        path = Path(dirpath) / filename
        if path.is_file() and not force:
            return ""
        path.write_bytes(archive)
        return str(path)

    monkeypatch.setattr(dataset_module, "download_file", fake_download)
    return EnglishLiterature(data_dir=tmp_path), calls


def test_info():
    dataset = EnglishLiterature(data_dir="/tmp")
    assert repr(dataset) == "Dataset('english_literature')"
    assert dataset.info["license"] == "Public domain"
    assert dataset.genres == ("prose", "poems", "drama", "nonfiction")
    assert dataset.authors["henry_james"] == "Henry James"


def test_not_downloaded(tmp_path):
    dataset = EnglishLiterature(data_dir=tmp_path)
    assert dataset.filepath is None
    with pytest.raises(
        DatasetNotFoundError, match=r"^The dataset english_literature is not found"
    ):
        dataset.check_data()
    with pytest.raises(DatasetNotFoundError):
        list(dataset.get_texts())


@pytest.mark.network
def test_download(tmp_path):
    dataset = EnglishLiterature(data_dir=tmp_path)
    dataset.download()
    assert dataset.filepath == str(dataset.dirpath)
    assert not (tmp_path / module.ARCHIVE).exists()
    assert sum(1 for _ in dataset.get_records(genre="poems")) == 20


def test_download_once(small):
    dataset, calls = small
    dataset.download()
    assert dataset.check_data()
    assert not (dataset.data_dir / module.ARCHIVE).exists()
    assert [record["title"] for record in dataset] == ["One", "Two", "Three", "Four"]
    dataset.download()
    assert calls == [False]
    dataset.download(force=True)
    assert calls == [False, True]


@pytest.mark.parametrize("missing", ["metadata.tsv", "nonfiction/mill/four.txt"])
def test_download_restores_missing_files(small, missing):
    dataset, calls = small
    dataset.download()
    (dataset.dirpath / missing).unlink()
    assert dataset.filepath is None
    with pytest.raises(DatasetNotFoundError):
        list(dataset.get_texts(genre="nonfiction"))
    dataset.download()
    assert calls == [False, False]
    assert next(dataset.get_texts(genre="nonfiction")) == "The text of nonfiction/mill/four.txt"


def test_download_checksum_error(small, monkeypatch):
    dataset, calls = small
    monkeypatch.setattr(EnglishLiterature, "checksum", "0" * 64)
    with pytest.raises(DownloadError, match="checksum"):
        dataset.download()
    assert calls == [False, True]
    assert dataset.filepath is None


def test_bundled_archive_checksum():
    with BUNDLED_ARCHIVE.open("rb") as file:
        assert hashlib.file_digest(file, "sha256").hexdigest() == module.ARCHIVE_SHA256


def test_records(records):
    assert len(records) == 200
    assert Counter(record["genre"] for record in records) == {
        "prose": 122,
        "drama": 30,
        "nonfiction": 28,
        "poems": 20,
    }
    assert Counter(record["country"] for record in records) == {
        "England": 101,
        "United States": 58,
        "Ireland": 22,
        "Scotland": 15,
        "Australia": 2,
        "Canada": 2,
    }
    assert {record["file"].parent.name: record["author"] for record in records} == module.AUTHORS
    assert sorted(records[0]) == [
        "author",
        "country",
        "file",
        "genre",
        "id",
        "text",
        "title",
        "year_from",
        "year_to",
    ]
    assert len({record["id"] for record in records}) == len(records)
    for record in records:
        assert record["file"].is_file()
        assert 1590 <= record["year_from"] <= record["year_to"] <= 1930


def test_records_order(records):
    keys = [
        (module.GENRES.index(r["genre"]), r["file"].parent.name, r["year_from"]) for r in records
    ]
    assert keys == sorted(keys)


def test_texts_are_clean(records):
    for record in records:
        text = record["text"]
        assert len(text) > 10_000 and text == text.strip(), record["title"]
        assert not re.search(r"standard ?ebooks|project gutenberg", text, re.I), record["title"]
        # No markup, soft hyphens, non-breaking spaces, word joiners or blank lines in a row
        assert not re.search(r"</?[a-z]+[ >/]|&[a-z]+;", text), record["title"]
        assert not re.search("[\u00ad\u00a0\u200a\u2060\ufeff]|\n{3}| \n|\n ", text), record[
            "title"
        ]


def test_layout(literature):
    macbeth = next(literature.get_texts(title="Macbeth"))
    assert "\n\nFIRST WITCH.\nWhen shall we three meet again" in macbeth
    paradise = next(literature.get_texts(author="Milton"))
    assert (
        "\n\nOf Man’s first disobedience, and the fruit\nOf that forbidden Tree, whose mortal taste\n"
    ) in paradise
    hamlet = next(literature.get_texts(title="Hamlet"))
    assert "\n\nCORNELIUS, VOLTIMAND.\nIn that and all things will we show our duty." in hamlet
    # A prelude is a part of the work, a table stands in a figure
    assert next(literature.get_texts(title="Middlemarch")).startswith("Prelude\n\nWho that cares")
    assert "\n\nTable I\n\n" in next(literature.get_texts(title="Rights of Man"))


@pytest.mark.parametrize(
    ("filters", "expected"),
    [
        ({"genre": "poems"}, 20),
        ({"author": "dickens"}, 5),
        ({"author": "G. B. Shaw"}, 5),
        ({"author": "Edgar Poe"}, 3),
        ({"author": "E. O'Neill"}, 1),
        ({"author": "bronte"}, 3),
        ({"author": "Tolstoy"}, 0),
        ({"genre": "drama", "author": "SHAKESPEARE"}, 12),
        ({"country": "ireland"}, 22),
        ({"country": "united"}, 58),
        ({"year_to": 1700}, 22),
        ({"year_from": 1920}, 10),
        ({"author": "twain", "year_from": 1880, "year_to": 1884}, 1),
        ({"title": "huckleberry finn"}, 1),
        ({"title": "The Life and Opinions of Tristram Shandy Gentleman"}, 1),
    ],
)
def test_filters(literature, filters, expected):
    assert sum(1 for _ in literature.get_records(**filters)) == expected


def test_filters_before_reading(literature, monkeypatch):
    read = []
    read_text = Path.read_text

    def counting(path, *args, **kwargs):
        read.append(path.name)
        return read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", counting)
    assert [record["title"] for record in literature.get_records(author="synge")] == [
        "The Playboy of the Western World"
    ]
    assert read == ["the-playboy-of-the-western-world.txt"]


def test_length_filters(literature):
    short = [len(text) for text in literature.get_texts(max_len=100_000)]
    assert short and max(short) <= 100_000
    long = [len(text) for text in literature.get_texts(min_len=1_500_000)]
    assert long and min(long) >= 1_500_000


@pytest.mark.parametrize("limit", [0, 1, 3])
def test_limit(literature, limit):
    assert sum(1 for _ in literature.get_texts(limit=limit)) == limit
    assert sum(1 for _ in literature.get_records(genre="drama", limit=limit)) == limit


@pytest.mark.parametrize(
    "bad_filter",
    [
        {"genre": "novel"},
        {"author": 1},
        {"title": 1},
        {"country": 1},
        {"year_from": "1900"},
        {"year_from": 1900, "year_to": 1800},
        {"min_len": 0},
        {"max_len": -1},
        {"min_len": 10, "max_len": 5},
        {"limit": -1},
    ],
)
def test_bad_filters(literature, bad_filter):
    with pytest.raises(ParameterError):
        list(literature.get_texts(**bad_filter))
    with pytest.raises(ParameterError):
        list(literature.get_records(**bad_filter))
