"""
Building the archive of the EighteenthCenturyPoetry dataset from the Eighteenth-Century
Poetry Archive

The TEI files of ECPA (https://github.com/alhuber1502/ECPA, CC BY-SA 4.0) are taken from a
clone of its repository at a pinned commit, one zip per poem. Every poem in verse gives a
record: the identifier, the author with the years of life, the title, the lines with the
stanzas separated by a blank line, and the annotation of the editor of ECPA - the metrical
pattern, the rhyme scheme and the tags of the meter, the stanza and the genre. The
headings, epigraphs, arguments, names of the speakers, stage directions, notes and passages in
prose with their quotations are left out; a line divided between speakers is one line; a gap
of the source is an ellipsis. Works with more prose than verse are left out.

Usage:
    uv run python scripts/build_eighteenth_century_poetry.py CACHE_DIR OUTPUT_DIR

The archive is written deterministically (sorted names, zero times and owners), so a rebuild
from the same source gives the same SHA-256. A published archive is never replaced: a new
build raises VERSION in the module of the dataset.
"""

import io
import json
import re
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ET
import zipfile
from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path
from typing import Any

from ents.datasets.eighteenth_century_poetry import FILENAME, NAME, VERSION

ROOT = f"{NAME}_v{VERSION}"
COMMIT = "a1996955d98e31a4b6a2256403884d57888a4f90"
URL = "https://github.com/alhuber1502/ECPA.git"
TEI = "{http://www.tei-c.org/ns/1.0}"
# Elements that are no part of the lines
SKIPPED = {
    f"{TEI}{name}"
    for name in (
        "argument", "bibl", "byline", "closer", "dateline", "desc", "epigraph", "figure", "head",
        "milestone", "note", "opener", "orig", "pb", "salute", "sic", "signed", "speaker",
        "stage", "trailer",
    )
}  # fmt: skip
QUOTES = {f"{TEI}q", f"{TEI}quote"}
CONTAINERS = {
    f"{TEI}{name}" for name in ("body", "floatingText", "postscript", "sp", "spGrp")
} | QUOTES
# Marks of the transcription: a division of a word, an illegible character
MARKS = re.compile(r"\s*[¦▪]\s*")
# "Gray, Thomas, 1716-1771.": the years of life in the source of a poem, not "fl. 1790-1806"
LIFE = re.compile(r"(?<!fl\. )\b(\d{4})\??\s*[-–]\s*(?:ca?\. ?)?(\d{4})")
DEATH = re.compile(r"(?:\b|y)d\. ?(\d{4})")
# "aut_GrayTh1716": the year of birth in the identifier of an author
BIRTH = re.compile(r"_(?!Anon)[A-Za-z]+(\d{4})$")
# The year of the first book, not of the birth of the author
NOT_BIRTHS = {"aut_CarmRe1790", "aut_CarsCh1763"}
# "Elizabeth Rowe (née Singer)"
BRACKETS = re.compile(r"\([^)]*\)")
PATTERN = re.compile(r"(?:\(-\)|[+|-])+")
README = """\
Poems of the Eighteenth-Century Poetry Archive (ECPA)

Source: Eighteenth-Century Poetry Archive, edited by Alexander Huber.
https://www.eighteenthcenturypoetry.org
https://github.com/alhuber1502/ECPA (commit {commit}).

Licence: ECPA is distributed under the Creative Commons Attribution-ShareAlike 4.0
International License (https://creativecommons.org/licenses/by-sa/4.0/), its TEI files under
the version 3.0 of the same licence; this dataset is distributed under the version 4.0.

Changes: the TEI files are converted to JSON Lines, one poem per line, with the fields id,
author, birth, death, title, text, meter, rhyme and tags. The headings, dedications, epigraphs,
arguments, names of the speakers, stage directions, notes and passages in prose with their
quotations are left out of the text; the parts of a line divided between speakers and of a word
divided at the end of a printed line are joined. The metrical patterns, the rhyme schemes and the tags are the
annotation of ECPA: the pattern is divided into its lines, the labels of the scheme are in
upper case, with - for x, and an irregular pattern or scheme is empty. The years of life are
those of the statement of the source and of the identifiers of the authors. {kept} of the
{total} works are kept, the ones in verse.
"""


def fetch(cache: Path) -> Path:
    """Clone of ECPA at the pinned commit, with the works only"""
    path = cache / f"ecpa-{COMMIT}"
    if not (path / "web" / "works").is_dir():
        path.mkdir(parents=True, exist_ok=True)
        git = ["git", "-C", str(path)]
        subprocess.run([*git, "init", "--quiet"], check=True)
        subprocess.run([*git, "sparse-checkout", "set", "--no-cone", "/web/works/*/*.xml.zip"])
        fetching = ["fetch", "--quiet", "--depth=1", "--filter=blob:none", URL, COMMIT]
        subprocess.run([*git, *fetching], check=True)
        subprocess.run([*git, "checkout", "--quiet", COMMIT], check=True)
    return path


def inline(element: ET.Element) -> str:
    """Text of a line: its words, spaces and punctuation are elements of their own"""
    if element.tag in SKIPPED:
        return ""
    if element.tag == f"{TEI}gap":
        return "…"
    if element.tag == f"{TEI}c":
        return "".join(element.itertext()) or " "
    if element.tag == f"{TEI}lb":
        return "" if element.get("type") == "hyphenInWord" else " "
    if not len(element):
        return element.text or ""
    pieces = [element.text or ""] if (element.text or "").strip() else []
    for child in element:
        pieces.append(inline(child))
        if child.tail and child.tail.strip():
            pieces.append(child.tail)
    return "".join(pieces)


def stanzas(work: ET.Element) -> list[list[str]]:
    """Lines of a work by stanzas"""
    found: list[list[str]] = [[]]

    def walk(element: ET.Element) -> None:
        is_prose = element.find(f"{TEI}p") is not None
        for child in element:
            if child.tag == f"{TEI}l":
                line = " ".join(MARKS.sub("", inline(child)).split())
                if child.get("part") in ("M", "F") and any(found):
                    last = next(lines for lines in reversed(found) if lines)
                    last[-1] += f" {line}"
                elif line:
                    found[-1].append(line)
            elif child.tag in (f"{TEI}lg", f"{TEI}div"):
                found.append([])
                walk(child)
                found.append([])
            elif child.tag in CONTAINERS and not (is_prose and child.tag in QUOTES):
                walk(child)

    walk(work)
    return [lines for lines in found if lines]


def prose(element: ET.Element) -> int:
    """Number of words in the paragraphs of a work, without its notes"""
    if element.tag in SKIPPED:
        return 0
    if element.tag == f"{TEI}p":
        return len(inline(element).split())
    return sum(map(prose, element))


def name(author: ET.Element) -> str:
    """Name of an author without the other names in brackets"""
    return " ".join(BRACKETS.sub(" ", author.text or "").split()).replace(" ,", ",")


def poem(path: Path) -> tuple[dict[str, Any], list[str], str]:
    """Record of a poem without the years of life, the identifiers of its authors and the
    statement of its source; the text is empty for a work in prose"""
    with zipfile.ZipFile(path) as file:
        member = next(member for member in file.namelist() if member.endswith(".xml"))
        root = ET.fromstring(file.read(member))
    heading = root.find(f".//{TEI}titleStmt")
    source = root.find(f".//{TEI}sourceDesc")
    assert heading is not None and source is not None
    work = next(div for div in root.iter(f"{TEI}div") if div.get("subtype") == "eceptext")
    lines = stanzas(work)
    n_words = sum(len(line.split()) for stanza in lines for line in stanza)
    text = "\n\n".join("\n".join(stanza) for stanza in lines) if n_words > prose(work) else ""
    patterns = [part.strip("|") for part in re.split(r"[/\s]+", work.get("met") or "") if part]
    scheme = work.get("rhyme") or ""
    authors = heading.findall(f"{TEI}author")
    title = heading.find(f"{TEI}title")
    assert title is not None
    record = {
        "id": path.parent.name,
        "author": " and ".join(name(author) for author in authors),
        "birth": None,
        "death": None,
        "title": " ".join("".join(title.itertext()).split()),
        "text": text,
        "meter": patterns if all(map(PATTERN.fullmatch, patterns)) else [],
        "rhyme": [] if scheme == "irregular" else list(scheme.upper().replace("X", "-")),
        "tags": [tag.lstrip("#") for tag in (work.get("ana") or "").split()],
    }
    keys = [(author.get("corresp") or "").partition("#")[2] for author in authors]
    names = [" ".join("".join(a.itertext()).split()) for a in source.iter(f"{TEI}author")]
    return record, keys, " ".join(names)


def life(key: str, author: str, sources: set[str]) -> tuple[int | None, int | None]:
    """Years of birth and death of an author by the statements of the sources of the poems"""
    match = BIRTH.search(key)
    birth = int(match[1]) if match and key not in NOT_BIRTHS else None
    surname = author.split(",")[0].split()[-1]
    named = [source for source in sorted(sources) if surname in source]
    # A statement may name other persons and differ from the identifier by some years
    lives = [(int(years[1]), int(years[2])) for source in named for years in LIFE.finditer(source)]
    lives = [years for years in lives if birth is None or abs(years[0] - birth) < 10]
    if lives:
        first, last = min(lives, key=lambda years: abs(years[0] - (birth or years[0])))
        return birth or first, last
    deaths = [int(death[1]) for source in named if (death := DEATH.search(source))]
    return birth, deaths[0] if deaths else None


def main(cache: Path, output: Path) -> None:
    paths = sorted((fetch(cache) / "web" / "works").glob("*/*.xml.zip"))
    with Pool() as pool:
        poems = pool.map(poem, paths, chunksize=20)
    sources: dict[str, set[str]] = {}
    for _, keys, source in poems:
        for key in keys:
            sources.setdefault(key, set()).add(source)
    records = []
    for record, keys, _ in poems:
        if not record["text"]:
            continue
        if len(keys) == 1 and record["author"] != "Anonymous":
            years = life(keys[0], record["author"], sources[keys[0]])
            record["birth"], record["death"] = years
        records.append(json.dumps(record, ensure_ascii=False))
    readme = README.format(commit=COMMIT, kept=len(records), total=len(poems))
    files = {
        f"{ROOT}/{FILENAME}": ("\n".join(records) + "\n").encode("utf-8"),
        f"{ROOT}/README.txt": readme.encode("utf-8"),
    }
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz", format=tarfile.PAX_FORMAT) as tar:
        for member in sorted(files):
            info = tarfile.TarInfo(member)
            info.size, info.mode = len(files[member]), 0o644
            tar.addfile(info, io.BytesIO(files[member]))
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"{ROOT}.tar.xz"
    archive.write_bytes(buffer.getvalue())
    size = archive.stat().st_size / 1e6
    print(f"{archive}: {len(records)} of {len(poems)} works, {size:.2f} MB")
    print("sha256", sha256(archive.read_bytes()).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
