"""
Building the archive of the OneStopEnglish dataset from the OneStopEnglish corpus

The corpus (https://github.com/nishkalavallabhi/OneStopEnglishCorpus, CC BY-SA 4.0) is
taken from a clone of its repository at a pinned commit: the texts by level, the
intermediate ones from the inner folder, as those of the outer one have lost their
quotation marks and apostrophes. The ligatures of the PDF files, the spaces around the
lines and inside the words with a hyphen ("middle- class") are put right. An article is
left out when its elementary text is that of another article (see WRONG_TEXTS).

Usage:
    uv run python scripts/build_one_stop_english.py CACHE_DIR OUTPUT_DIR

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
from hashlib import sha256
from pathlib import Path

from ents.datasets.one_stop_english import FILENAME, LEVELS, NAME, VERSION

ROOT = f"{NAME}_v{VERSION}"
COMMIT = "37f8db3945cd2f3cc0caafe45674147b224349be"
URL = "https://github.com/nishkalavallabhi/OneStopEnglishCorpus.git"
TEXTS = "Texts-SeparatedByReadingLevel"
FOLDERS = {
    "elementary": ("Ele-Txt", "-ele"),
    "intermediate": ("Int-Txt/Int-Txt", "-int"),
    "advanced": ("Adv-Txt", "-adv"),
}
# Articles with the elementary text of another article: of "Skydiver", "Arctic mapping" and
# "WNL Tributes"
WRONG_TEXTS = {"Royal Baby", "WNL Arctic Ramadan", "WNL The millenials"}
# Names that do not fit the article or have a misprint
TITLES = {"WNL Tributes": "Vaping", "WNL Love hormonw": "Love hormone", "Loterry": "Lottery"}
LIGATURES = str.maketrans({"ﬁ": "fi", "ﬂ": "fl", "\ufeff": "", "\u00a0": " "})
# "middle- class", but not "16- to 24-year-olds"
HYPHEN = re.compile(r"(?<=\w)- (?!(?:and|or|to)\b)(?=\w)")
README = """\
OneStopEnglish: articles rewritten for three levels of learners of English

Source: Vajjala S., Lučić A. OneStopEnglish corpus: A new corpus for automatic readability
assessment and text simplification. Proceedings of the Thirteenth Workshop on Innovative
Use of NLP for Building Educational Applications, 2018, 297-304.
https://aclanthology.org/W18-0535
https://github.com/nishkalavallabhi/OneStopEnglishCorpus (commit {commit}).

Licence: the corpus is distributed under the Creative Commons Attribution-ShareAlike 4.0
International License (https://creativecommons.org/licenses/by-sa/4.0/), and so is this
dataset.

Changes: the texts are converted to JSON Lines, one text per line, with the fields id, level,
title and text. The ligatures, the spaces around the lines and inside the words with a hyphen
and the empty lines are put right. {kept} of the {total} articles are kept: the elementary
texts of the other ones ({wrong}) are those of other articles.
"""


def fetch(cache: Path) -> Path:
    """Clone of the corpus at the pinned commit"""
    path = cache / f"one-stop-english-{COMMIT}"
    if not (path / TEXTS).is_dir():
        path.mkdir(parents=True, exist_ok=True)
        git = ["git", "-C", str(path)]
        subprocess.run([*git, "init", "--quiet"], check=True)
        subprocess.run([*git, "fetch", "--quiet", "--depth=1", URL, COMMIT], check=True)
        subprocess.run([*git, "checkout", "--quiet", COMMIT], check=True)
    return path


def read(path: Path) -> str:
    """Text of a file, the paragraphs separated by a line break"""
    data = path.read_bytes()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        text = data.decode("cp1252")
    lines = (" ".join(line.split()) for line in text.translate(LIGATURES).splitlines())
    return HYPHEN.sub("-", "\n".join(line for line in lines if line))


def main(cache: Path, output: Path) -> None:
    source = fetch(cache) / TEXTS
    records = []
    names = {}
    for level in LEVELS:
        folder, suffix = FOLDERS[level]
        files = {
            re.sub(rf"[ -]*{suffix}$", "", path.stem, flags=re.IGNORECASE).strip(): path
            for path in (source / folder).glob("*.txt")
        }
        names[level] = set(files)
        for name in sorted(files.keys() - WRONG_TEXTS):
            title = TITLES.get(name, name.removeprefix("WNL "))
            record = {
                "id": f"{level}/{name}",
                "level": level,
                "title": title,
                "text": read(files[name]),
            }
            records.append(json.dumps(record, ensure_ascii=False))
    if len(set(map(frozenset, names.values()))) != 1:
        raise ValueError("The articles of the levels differ")
    total = len(names[LEVELS[0]])
    readme = README.format(
        commit=COMMIT,
        kept=len(records) // len(LEVELS),
        total=total,
        wrong=", ".join(sorted(WRONG_TEXTS)),
    )
    contents = {
        f"{ROOT}/{FILENAME}": ("\n".join(records) + "\n").encode("utf-8"),
        f"{ROOT}/README.txt": readme.encode("utf-8"),
    }
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz", format=tarfile.PAX_FORMAT) as tar:
        for name in sorted(contents):
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(contents[name]), 0o644
            tar.addfile(info, io.BytesIO(contents[name]))
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"{ROOT}.tar.xz"
    archive.write_bytes(buffer.getvalue())
    print(f"{archive}: {len(records)} texts, {archive.stat().st_size / 1e6:.2f} MB")
    print("sha256", sha256(archive.read_bytes()).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
