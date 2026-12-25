"""The command ents and the HTML report"""

import json
import re
import runpy
import sys
from importlib.metadata import entry_points, version
from importlib.util import find_spec

import anyts
import pytest

import ents
from ents.cli import Command
from ents.datasets import FreqDict
from ents.utils import _annotated, _get_morph_analyzer, parse_document

TEXT = (
    "The cat sleeps on the windowsill. The dog barks in the yard.\n\n"
    "A bird sings in the garden. No, it doesn't sing!"
)


pytestmark = pytest.mark.usefixtures("default_dictionary")


@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "text.txt"
    path.write_text(TEXT, encoding="utf-8")
    return str(path)


def by_source(out: str) -> dict:
    """Statistics of the JSON records of the command by source"""
    return {record["source"]: record["stats"] for record in json.loads(out)}


def finite(stats):
    return {
        key: None if isinstance(value, float) and value != value else value
        for key, value in stats.items()
    }


def test_json_is_the_flat_statistics(capsys, text_file):
    """JSON is get_stats(flat=True) of every class on the document of the text, nan null"""
    command = Command()
    assert command.run(["stats", "-f", "json", text_file]) == 0
    found = by_source(capsys.readouterr().out)[text_file]
    assert list(found) == [
        "basic",
        "readability",
        "unadapted_readability",
        "diversity",
        "morph",
        "lexical",
        "style",
        "phon",
        "cohesion",
        "syntax",
    ]
    for name in found:
        cls = command.stats_classes[name]
        assert found[name] == finite(cls(parse_document(TEXT)).get_stats(flat=True)), name


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("basic", []),
        ("phon", []),
        ("morph", ["_annotated"]),
        ("lexical", ["_annotated"]),
        ("readability", ["_annotated"]),
        ("style", ["_annotated"]),
        ("syntax", ["parse_document"]),
        ("cohesion", ["parse_document"]),
    ],
)
def test_analyzed_when_read(capsys, monkeypatch, text_file, name, expected):
    """A text is analyzed by enMorph and parsed by enSyntax only for the classes that read it"""
    calls = []

    def spy(function):
        return lambda text: calls.append(function.__name__) or function(text)

    for function in (_annotated, parse_document):
        monkeypatch.setattr(f"ents.cli.{function.__name__}", spy(function))
    assert Command().run(["stats", "-s", name, text_file]) == 0
    assert calls == expected


def test_a_report_is_analyzed_once(monkeypatch, text_file):
    calls = []
    analyzer = _get_morph_analyzer()

    class Spy:
        analyze = analyzer.analyze

        def annotate(self, document):
            calls.append(document)
            return analyzer.annotate(document)

    monkeypatch.setattr("ents.utils._get_morph_analyzer", Spy)
    assert Command().run(["report", "-s", "style", text_file]) == 0
    assert len(calls) == 1


def test_default_classes(capsys):
    """Without --stats the verse statistics are not counted"""
    assert Command().run(["stats", "--help"]) == 0
    help_text = " ".join(capsys.readouterr().out.split())
    assert (
        "basic, readability, unadapted_readability, diversity, morph, lexical, "
        "style, phon, cohesion, syntax, verse; basic, readability, unadapted_readability, "
        "diversity, morph, lexical, style, phon, cohesion, syntax by default"
    ) in help_text


def test_verse(capsys, text_file):
    assert (
        Command().run(["stats", "-p", "paragraphs", "-s", "verse", "-f", "json", text_file]) == 0
    )
    stanzas = by_source(capsys.readouterr().out)[text_file]["verse"]
    assert [record["n_stanzas"] for record in stanzas] == [1] * len(stanzas)


def test_parts(capsys, text_file):
    """Parts without --stats: the classes that count them"""
    assert Command().run(["stats", "-p", "sentences", "-f", "json", text_file]) == 0
    found = by_source(capsys.readouterr().out)[text_file]
    assert list(found) == [
        "basic",
        "readability",
        "unadapted_readability",
        "morph",
        "lexical",
        "style",
        "phon",
        "syntax",
    ]
    assert [record["n_words"] for record in found["basic"]] == [6, 6, 6, 4]


def test_report(tmp_path, text_file):
    """The report opens without the network: no scripts, no external resources"""
    output = tmp_path / "report.html"
    assert Command().run(["report", "-t", "Example", "-o", str(output), text_file]) == 0
    page = output.read_text(encoding="utf-8")
    assert page.startswith('<!DOCTYPE html>\n<html lang="en">')
    assert not re.search(r"<script|<link|<img|(src|href)=\"(https?:)?//", page)
    assert ">Example<" in page
    for heading in ("Basic statistics", "Sentences", "Highlighted text"):
        assert f">{heading}<" in page
    assert (">Plots<" in page) is (find_spec("matplotlib") is not None)
    header = re.search(r"<tr><th>#</th>.*</tr>", page)[0]
    assert re.findall(r"<th>([^<]*)</th>", header)[2:] == [
        "Characters",
        "Words",
        "Syllables",
        "Flesch reading ease",
        "Water content (%)",
    ]


def test_report_of_verse(capsys, text_file):
    """The verse statistics are in the report only by name, with their heading"""
    assert Command().run(["report", "-s", "basic", text_file]) == 0
    assert ">Verse statistics<" not in capsys.readouterr().out
    assert Command().run(["report", "-s", "basic,verse", text_file]) == 0
    assert ">Verse statistics<" in capsys.readouterr().out


def test_missing_dictionary(capsys, text_file, tmp_path, monkeypatch):
    """A class without the downloaded dictionary is left out with the command that downloads it"""
    monkeypatch.setattr(FreqDict.__init__, "__kwdefaults__", {"data_dir": tmp_path})
    assert Command().run(["stats", "-s", "basic,lexical", "-f", "json", text_file]) == 1
    out, err = capsys.readouterr()
    assert list(by_source(out)[text_file]) == ["basic"]
    assert "lexical: The dataset freq_dict is not found" in err
    assert "ents download freq_dict" in err


def test_datasets():
    command = Command()
    assert list(command.datasets) == ["freq_dict"]
    assert command.run(["download", "freq"]) == 2


def test_version_and_file_errors(capsys, tmp_path):
    """--version names the versions of enTS, of the core, of anySeg, of enMorph and of
    enSyntax"""
    assert Command().run(["--version"]) == 0
    assert capsys.readouterr().out == (
        f"ents {ents.__version__} (anyTS {anyts.__version__}, anySeg {version('anyseg')}, "
        f"enMorph {version('enmorph')}, enSyntax {version('ensyntax')})\n"
    )
    missing = str(tmp_path / "no.txt")
    assert Command().run(["stats", missing, str(tmp_path)]) == 1
    assert capsys.readouterr().err.splitlines() == [
        f"ents: {missing}: no such file or directory",
        f"ents: {tmp_path}: is a directory",
    ]


def test_entry_points(capsys, monkeypatch):
    """The command ents is an entry point of the package and python -m ents"""
    (script,) = entry_points(group="console_scripts", name="ents")
    assert script.value == "ents.cli:main"
    monkeypatch.setattr(sys, "argv", ["ents", "--help"])
    with pytest.raises(SystemExit) as exit_info:
        runpy.run_module("ents", run_name="__main__")
    assert exit_info.value.code == 0
    assert "Statistics of English texts" in capsys.readouterr().out
