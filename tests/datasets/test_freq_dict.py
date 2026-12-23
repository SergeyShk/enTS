import hashlib
import os
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import anyts.datasets
import pytest

from ents.datasets import FreqDict, freq_dict as module
from ents.datasets.freq_dict import (
    Entry,
    lemma_key,
)
from ents.exceptions import DatasetNotFoundError, DownloadError, ParameterError, SourceTypeError

BUNDLED_ARCHIVE = Path(__file__).parents[2] / "ents" / "datasets" / "data" / module.ARCHIVE
FILE = Path(f"{module.NAME}_v{module.VERSION}", module.FILENAME)


@pytest.fixture(scope="module")
def records(freq_dict):
    return list(freq_dict)


def test_info():
    dictionary = FreqDict(data_dir="/tmp")
    assert repr(dictionary) == "Dataset('freq_dict')"
    assert dictionary.info["license"] == "CC BY 3.0"
    assert "Google Books Ngram" in dictionary.info["citation"]


def test_data_directory_of_the_environment(tmp_path):
    result = subprocess.run(
        [sys.executable, "-c", "from ents.datasets import FreqDict; print(FreqDict().data_dir)"],
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "ENTS_DATA_DIR": str(tmp_path)},
    )
    assert result.stdout.strip() == str((tmp_path / "dicts").resolve())


def test_not_downloaded(tmp_path):
    dictionary = FreqDict(data_dir=tmp_path)
    assert dictionary.filepath is None
    with pytest.raises(DatasetNotFoundError, match=r"^The dataset freq_dict is not found"):
        dictionary.check_data()
    with pytest.raises(DatasetNotFoundError):
        dictionary.lookup("cat")
    with pytest.raises(DatasetNotFoundError):
        list(dictionary.get_records())


def test_not_downloaded_with_another_version(tmp_path):
    old = tmp_path / f"{module.NAME}_v{module.VERSION + 1}"
    old.mkdir()
    (old / module.FILENAME).write_text("lemma\n", encoding="utf-8")
    message = f"has freq_dict_v{module.VERSION + 1}, but this version of enTS reads freq_dict_v"
    with pytest.raises(DatasetNotFoundError, match=message):
        FreqDict(data_dir=tmp_path).check_data()


def test_bundled_archive_checksum():
    with BUNDLED_ARCHIVE.open("rb") as file:
        assert hashlib.file_digest(file, "sha256").hexdigest() == module.ARCHIVE_SHA256


@pytest.mark.network
def test_download(tmp_path):
    dictionary = FreqDict(data_dir=tmp_path)
    dictionary.download()
    assert dictionary.filepath == str((tmp_path / FILE).resolve())
    assert not (tmp_path / module.ARCHIVE).exists()
    assert len(dictionary) == 90359


def test_download_as_ents(tmp_path, monkeypatch):
    agents = []

    def urlopen(request, timeout=None):
        agents.append(request.get_header("User-agent"))
        raise OSError("offline")

    monkeypatch.setattr(anyts.datasets.urllib.request, "urlopen", urlopen)
    with pytest.raises(DownloadError):
        FreqDict(data_dir=tmp_path).download(force=True)
    assert agents == ["enTS"]


def test_download_extracts_again(tmp_path):
    dictionary = FreqDict(data_dir=tmp_path)
    tables = []
    for _ in range(2):
        # The bundled archive keeps the test off the network
        shutil.copy(BUNDLED_ARCHIVE, tmp_path / module.ARCHIVE)
        dictionary.download()
        assert dictionary.ipm("cat") == 46.59
        assert dictionary.min_ipm == 0.1
        assert not (tmp_path / module.ARCHIVE).exists()
        readme = Path(dictionary.filepath).with_name("README.txt").read_text(encoding="utf-8")
        assert "Creative Commons Attribution 3.0" in readme
        tables.append((dictionary.entries, dictionary.word_ipm))
        Path(dictionary.filepath).unlink()
    # A new download reads the dictionary anew
    assert all(old is not new for old, new in zip(*tables, strict=True))


def test_lookup(freq_dict):
    entry = freq_dict.lookup("cat")
    assert entry == Entry("cat", ("NOUN",), 46.59, 40, 97, 1318315)
    assert freq_dict.lookup("Cat") == entry
    assert freq_dict.lookup("london").pos[0] == "PROPN"
    assert freq_dict.lookup("university").pos[0] == "NOUN"
    assert (freq_dict.ipm("color"), freq_dict.ipm("colour")) == (155.16, 12.3)
    assert freq_dict.ipm("felinologist") == 0
    assert freq_dict.lookup("mice") is None
    assert freq_dict.ipm(lemma_key("mice")) == freq_dict.ipm("mouse") > 50
    assert "Cat" in freq_dict
    assert "felinologist" not in freq_dict
    assert 5 not in freq_dict
    assert unicodedata.normalize("NFD", "café") in freq_dict
    with pytest.raises(SourceTypeError):
        freq_dict.lookup(5)


def test_interjections_and_participles(freq_dict):
    """The words Google tags as X and the participles UD takes for adjectives"""
    for lemma in ("oh", "yeah", "hello", "alas"):
        assert "INTJ" in freq_dict.lookup(lemma).pos, lemma
    assert freq_dict.ipm("hello") > 10
    for lemma in ("pleased", "involved", "worried"):
        assert freq_dict.lookup(lemma).pos[0] == "ADJ", lemma
        assert freq_dict.ipm(lemma) > 15
    assert freq_dict.lookup("open").pos[:2] == ("ADJ", "VERB")
    assert lemma_key("pleased", pos="VERB") == "pleased"
    assert "roads" not in freq_dict


def test_word_ipm(freq_dict, records):
    """The row of the name Adams goes to adam, the key the word reaches without a tag"""
    word_ipm = freq_dict.word_ipm
    assert "adams" not in word_ipm
    assert word_ipm["adam"] >= freq_dict.ipm("adam") + freq_dict.ipm("adams")
    assert sum(word_ipm.values()) == pytest.approx(sum(r["ipm"] for r in records))


def test_entries(freq_dict, records):
    assert len(freq_dict) == 90359
    assert freq_dict.min_ipm == 0.1
    rows = [record for record in records if record["lemma"] == "run"]
    entry = freq_dict.lookup("run")
    assert entry.pos == tuple(record["pos"] for record in rows) == ("VERB", "NOUN", "ADJ")
    assert entry.ipm == round(sum(record["ipm"] for record in rows), 2)
    assert entry.docs == max(record["docs"] for record in rows)


def test_records(records):
    assert len(records) == 108718
    assert list(records[0].values()) == ["the", "DET", 60911.65, 40, 100, 4535685]
    ipms = [record["ipm"] for record in records]
    assert ipms == sorted(ipms, reverse=True)
    assert set(Counter(record["pos"] for record in records)) == set(module.POS_TAGS)
    for record in records:
        assert record["lemma"] == record["lemma"].lower()
        assert record["ipm"] >= 0.1
        assert 5 <= record["range"] <= 40
        assert 0 <= record["dispersion"] <= 100
        assert record["docs"] > 0


def test_get_records(freq_dict):
    assert list(freq_dict.get_texts(pos="NOUN", limit=3)) == ["state", "time", "year"]
    verbs = list(freq_dict.get_records(pos="VERB", min_ipm=2000))
    assert [record["lemma"] for record in verbs][:3] == ["be", "have", "do"]
    assert all(record["ipm"] >= 2000 for record in verbs)
    assert list(freq_dict.get_texts(limit=0)) == []


@pytest.mark.parametrize(
    "bad_filter", [{"pos": "AUX"}, {"pos": "noun"}, {"pos": 5}, {"limit": -1}, {"min_ipm": "1"}]
)
def test_bad_filters(freq_dict, bad_filter):
    with pytest.raises(ParameterError):
        list(freq_dict.get_records(**bad_filter))


@pytest.mark.parametrize(
    ("word", "pos", "key"),
    [
        ("Mice", "", "mouse"),
        ("was", "", "be"),
        ("was", "AUX", "be"),
        ("leaves", "", "leave"),
        ("leaves", "NOUN", "leaf"),
        ("n’t", "PART", "not"),
        ("wo", "AUX", "will"),
        ("her", "PRON", "she"),
        ("Hers", "", "she"),
        ("dais", "NOUN", "dais"),
        ("'s", "AUX", "be"),
        ("'s", "PART", "'s"),
        ("Mr.", "PROPN", "mr"),
        ("U.S.", "PROPN", "u.s"),
        ("J.", "PROPN", "j."),
        ("III", "NUM", "iii"),
        ("Adams", "", "adam"),
        ("Adams", "PROPN", "adams"),
        ("O’Brien", "PROPN", "o'brien"),
        ("roads", "NOUN", "road"),
        ("crises", "NOUN", "crisis"),
        ("et", "CCONJ", "et"),
        ("shore", "VERB", "shore"),
        ("awaken", "VERB", "awaken"),
        ("liter", "", "liter"),
        ("Maria", "", "maria"),
    ],
)
def test_lemma_key(freq_dict, word, pos, key):
    assert lemma_key(word, pos=pos) == key
    assert (key in freq_dict) is (key != "j.")


def test_lemma_key_checks_the_word():
    with pytest.raises(SourceTypeError):
        lemma_key(5)
