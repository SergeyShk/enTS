"""
Building the archive of the OneStopEnglish dataset from the OneStopEnglish corpus

The corpus (https://github.com/nishkalavallabhi/OneStopEnglishCorpus, CC BY-SA 4.0) is
taken from a clone of its repository at a pinned commit: the texts by level, the
intermediate ones from the inner folder, as those of the outer one have lost their
quotation marks and apostrophes. The passages and the words that these files have lost are
taken from the tables of the corpus, one per article, whose own texts have lost their
ligatures. The ligatures of the PDF files, the spaces around the lines, before the
punctuation marks and inside the words with a hyphen ("middle- class") are put right. An
article is left out when its elementary text is that of another article (see WRONG_TEXTS).

Usage:
    uv run python scripts/build_one_stop_english.py CACHE_DIR OUTPUT_DIR

The archive is written deterministically (sorted names, zero times and owners), so a rebuild
from the same source gives the same SHA-256. A published archive is never replaced: a new
build raises VERSION in the module of the dataset.
"""

import csv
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
TABLES = "Texts-Together-OneCSVperFile"
FOLDERS = {
    "elementary": ("Ele-Txt", "-ele"),
    "intermediate": ("Int-Txt/Int-Txt", "-int"),
    "advanced": ("Adv-Txt", "-adv"),
}
# Articles with the elementary text of another article: of "Skydiver", "Arctic mapping" and
# "WNL Tributes"
WRONG_TEXTS = {"Royal Baby", "WNL Arctic Ramadan", "WNL The millenials"}
# Articles with the elementary and the advanced texts in place of each other
SWAPPED = {"WNL shark"}
# Names that do not fit the article or have a misprint
TITLES = {
    "Loterry": "Lottery",
    "WNL Love hormonw": "Love hormone",
    "WNL Tributes": "Vaping",
    "WNL Use of e-cig": "BB King",
}
# Articles with the tables in place of each other
TABLE_OF = {"WNL Tributes": "WNL Use of e-cig", "WNL Use of e-cig": "WNL Tributes"}
# Lost passages: the words before the passage with the space after them, its first and last words
# in the table
PASSAGES = {
    "elementary/Crowdfunding": ("an entrepreneur’s idea.\n", "“It is good to test", "it started"),
    "elementary/Food shortages": ("the Middle East. ", "Food shortages in 2008", "28 countries."),
    "elementary/WNL Mars": ("sceptical about Mars One.\n", "Roche is an", "about Mars One."),
    "elementary/WNL Waiters": ("and if it’s fair.\n", "1. Rodri", "tips in America."),
    "elementary/WNL Ways Facebook changed": ("on mobiles.\n", "6 Users are", "to disappear."),
    "intermediate/Anita": ("communities below.\n", "Now, however,", "being asked"),
    "intermediate/Brazil": ("bullets or tear gas.\n", "Another protest march", "election."),
    "intermediate/Malala": ("after Malala’s speech.\n", "At the start of her", "need to worry."),
    "advanced/WNL JMW Turner": ("a British banknote.\n", "Carney overhauled", "and innovators.”"),
    "advanced/WNL Tributes": ("outdoors,” he said. ", "“The problem is", "e-cigarettes.”"),
    "advanced/WNL Wealth therapy": ("feel ashamed”.\n", "Traeger-Muney runs", "the rich”."),
}
# Lost words, cut lines and extraneous phrases of the source
CORRECTIONS = {
    "elementary/Brazil": (("Deli Borsar,", "Deli Borsari,"),),
    "elementary/Copyright": (("think reatively", "think creatively"),),
    "elementary/False memory": (("hopethe", "hope the"),),
    "elementary/NSA scandal": (("sinceits", "since its"),),
    "elementary/Spain": (("said’yes’", "said ‘yes’"),),
    "elementary/US shutdown": (
        (
            "US shutdown: Christine Lagarde calls for stability after debt crisis is averted James Meikle, Paul Lewis and Dan Roberts 17 October, 2013\n",
            "",
        ),
    ),
    "elementary/WNL Coloring Books": (("way to peace\n", "way to peace and calm”.\n"),),
    "elementary/WNL In flight": (("or very,\nvery", "or very, very"),),
    "elementary/WNL Kiruna": (("whoworks", "who works"),),
    "elementary/WNL Lego movie": (("Asiaas", "Asia as"),),
    "elementary/WNL Love hormonw": (("easierfor", "easier for"),),
    "elementary/WNL Mars": (("the Dutch\nMars One", "the Dutch Mars One"),),
    "elementary/WNL Mystery Shopper": (
        ("service is.The", "service is. The"),
        ("visits or the", "visits for the"),
    ),
    "elementary/WNL Planet": (("as much CO in", "as much CO2 in"),),
    "elementary/WNL School": (("didn ’t", "didn’t"),),
    "elementary/WNL Ten ideas": (("pedestrians ’", "pedestrians’"),),
    "elementary/WNL The Greek island": (("fisherman.6 Things", "fisherman.\nThings"),),
    "elementary/WNL The age of music": (("he said.'\n", "he said.\n"),),
    "elementary/WNL Waiters": (
        ("tips’ Average", "tips’\nAverage"),
        ("shift I think", "shift\nI think"),
    ),
    "elementary/WNL Ways Facebook changed": (("Facebook It started", "Facebook\nIt started"),),
    "elementary/WNL six well paid jobs": (("the sea ed", "the sea bed"),),
    "intermediate/Anita": (("being asked\nabout", "being asked about"),),
    "intermediate/Brazil": (("instructor. 17 After", "instructor. After"),),
    "intermediate/Crowdfunding": (
        (" 17 “It allows", "\n“It allows"),
        (" 18 With her", "\nWith her"),
        (" 19 “Ideas", "\n“Ideas"),
        (" 20 While", "\nWhile"),
    ),
    "intermediate/Facebook deserted by millions of users": (
        (" 17 Facebook founder", "\nFacebook founder"),
    ),
    "intermediate/WNL Castaway": (("unlikely. “\n", "unlikely.”\n"),),
    "intermediate/WNL Fifth of young adults": (("when she was\nbut", "when she was 14 but"),),
    "intermediate/WNL Mystery Shopper": (("delivering of", "delivering on"),),
    "intermediate/WNL Shakespeare": (("Day,\nApril", "Day, 23 April"),),
    "intermediate/WNL Ten ideas": (("engineering\ncompany", "engineering company"),),
    "advanced/Amazon": (("“.kindle.", "“.kindle”."),),
    "advanced/Blackberry": (("clips,’stickers’", "clips, ‘stickers’"),),
    "advanced/Cigarettes": (("what this mean", "what this means"),),
    "advanced/Crowdfunding": (("validateyour", "validate your"),),
    "advanced/False memory": (("genuinememories", "genuine memories"),),
    "advanced/Ferguson": (("my ability and\nI have", "my ability and I have"),),
    "advanced/Kashmir": (("the econom”", "the economy”"),),
    "advanced/Life on Mars": (("Gerard’t", "Gerard ’t"),),
    "advanced/WNL Castaway": (("\nhe major", "\nThe major"),),
    "advanced/WNL Drowning in rubbish": (("ona live", "on a live"),),
    "advanced/WNL Extinction": (("pestcontrol", "pest control"),),
    "advanced/WNL Five jobs": (("bene fits", "benefits"),),
    "advanced/WNL Loneliness": (("Hughes,\nthe British", "Hughes, the British"),),
    "advanced/WNL Mars": (("Gerard’t", "Gerard ’t"),),
    "advanced/WNL Neuroscientists": (("3,000different", "3,000 different"),),
    "advanced/WNL Planet": (("doubling of CO in", "doubling of CO2 in"),),
    "advanced/WNL Poverty": (
        ("Choose the best answer according to the text. 1. Who are the 'chronically poor'?\n", ""),
    ),
    "advanced/WNL Shakespeare": (("Titus\nAndronicus", "Titus Andronicus"),),
    "advanced/WNL Waiters": (("the US Everything", "the US\nEverything"),),
    "advanced/WNL Wealth therapy": (("a global rm", "a global firm"),),
}
# Words that have lost their hyphen at the end of a line, as the tables or the other levels show
HYPHENS = {
    "elementary/WNL Tributes": ("ex-smokers",),
    "elementary/WNL Who can stop Trump": ("free-trade",),
    "intermediate/Arctic mapping": ("snow-packed",),
    "intermediate/Blackberry": (
        "self-delete",
        "second-hand",
    ),
    "intermediate/Denmark": ("43-year-old",),
    "intermediate/Exercise": (
        "all-out",
        "ten-second",
    ),
    "intermediate/NSA 2": ("law-abiding",),
    "intermediate/Old age": ("non-contributory",),
    "intermediate/Syria": ("twenty-something",),
    "intermediate/Violence": ("low-birthweight",),
    "intermediate/WNL Bangladesh factory owners": ("fire-safety",),
    "intermediate/WNL Bangladeshi organization": ("non-governmental",),
    "intermediate/WNL Brown bears": ("non-lethal",),
    "intermediate/WNL Calais Migrants": ("tent-village",),
    "intermediate/WNL EU Pollution": ("real-world",),
    "intermediate/WNL Extinction": ("wild-animal",),
    "intermediate/WNL First female coach": ("UEFA-licensed",),
    "intermediate/WNL Glastonbury": ("ticket-holders",),
    "intermediate/WNL Goodbye fish and chips": ("Low-calorie",),
    "intermediate/WNL Google car": ("human-driven",),
    "intermediate/WNL In flight": ("lower-energy",),
    "intermediate/WNL Kate Bush": ("concert-goers",),
    "intermediate/WNL Morocco": ("mega-plants",),
    "intermediate/WNL NASA Astronaut": ("15-year-old",),
    "intermediate/WNL New Orleans": ("smoke-free",),
    "intermediate/WNL Rwanda": ("ice-cream",),
    "intermediate/WNL Scarlett": ("best-selling",),
    "intermediate/WNL Scottish referendum": ("307-year-old",),
    "intermediate/WNL Six year olds": (
        "mobile-phone",
        "catch-up",
    ),
    "intermediate/WNL Star Wars": ("stand-alones",),
    "intermediate/WNL Switched Babies": ("ex-partner",),
    "intermediate/WNL Vienna": ("worst-ranked",),
    "intermediate/WNL Ways Facebook changed": ("Ninety-one",),
    "intermediate/WNL Who can stop Trump": ("attention-grabbing",),
    "intermediate/WNL Will drones": ("radio-controlled",),
    "intermediate/WNL six well paid jobs": ("explosive-disposal",),
    "advanced/WNL Ten ideas": ("eco-cycle",),
}
LIGATURES = str.maketrans({"ﬁ": "fi", "ﬂ": "fl", "\ufeff": "", "\u00a0": " "})
# "de fi nitely", "scientifi c", "offi ce", but not "wi-fi is", "Sufi and"
BEFORE_LIGATURE = re.compile(r"\b(bene|de|horri|of(?= fi cer)|ri) (?=f[il] [a-z])")
AFTER_LIGATURE = re.compile(r"(?<!-)\b(?!Sufi)(\w*f[il]) (?=[a-z])")
# "Netflix , which", "Morocco ’s", but not "this ... this"
SPACE = re.compile(r"(?<=\() | (?!\.\.)(?=[.,;:?!)”]+(?:\s|$))|(?<=\w) (?=’s\b)", re.MULTILINE)
# "VO 2 max"
FORMULA = re.compile(r"\b(CO|VO) 2\b")
# "middle- class", but not "16- to 24-year-olds"
HYPHEN = re.compile(r"(?<=\w)- (?!(?:and|or|to)\b)(?=\w)")
README = """\
OneStopEnglish: articles rewritten for three levels of learners of English

Source: Vajjala S., Lučić I. OneStopEnglish corpus: A new corpus for automatic readability
assessment and text simplification. Proceedings of the Thirteenth Workshop on Innovative
Use of NLP for Building Educational Applications, 2018, 297-304.
https://aclanthology.org/W18-0535
https://github.com/nishkalavallabhi/OneStopEnglishCorpus (commit {commit}).

Licence: the corpus is distributed under the Creative Commons Attribution-ShareAlike 4.0
International License (https://creativecommons.org/licenses/by-sa/4.0/), and so is this
dataset.

Changes: the texts are converted to JSON Lines, one text per line, with the fields id, level,
title and text. The ligatures, the spaces around the lines, before the punctuation marks and
inside the words with a hyphen and the empty lines are put right. The elementary and the advanced texts of {swapped} are
exchanged. {kept} of the {total} articles are kept: the elementary texts of the other ones
({wrong}) are those of other articles.

The titles of these articles are corrected:
{titled}

In these texts the missing passages, words and hyphens are restored from the tables of the
corpus and from the other levels, the lines cut in the middle of a sentence are joined, and the
phrases that are no part of the text are removed:
{corrected}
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
    text = SPACE.sub("", HYPHEN.sub("-", "\n".join(line for line in lines if line)))
    text = FORMULA.sub(r"\g<1>2", text)
    return AFTER_LIGATURE.sub(r"\1", BEFORE_LIGATURE.sub(r"\1", text))


def passage(path: Path, level: str, first: str, last: str) -> str:
    """Passage of a text in the table of its article, from its first words to the last ones"""
    data = path.read_bytes()
    # The tables of the newer articles were saved on a Mac: 0xD5 is an apostrophe there
    text = data.decode("mac_roman" if re.search(rb"[a-z]\xd5[a-z]", data) else "cp1252")
    head, *rows = csv.reader(io.StringIO(text, newline=""))
    column = [name.strip().lower() for name in head].index(level)
    text = "\n".join(" ".join(row[column].split()) for row in rows if len(row) > column)
    start = text.index(first)
    return text[start : text.index(last, start) + len(last)]


def correct(text: str, key: str, tables: Path) -> str:
    """Text with its lost passages and without the defects of the source"""
    if key in PASSAGES:
        before, first, last = PASSAGES[key]
        level, name = key.split("/")
        found = passage(tables / f"{TABLE_OF.get(name, name)}.csv", level, first, last)
        assert text.count(before.rstrip()) == 1, key
        text = text.replace(before.rstrip(), before + found)
    for wrong, right in CORRECTIONS.get(key, ()):
        assert text.count(wrong) == 1, (key, wrong)
        text = text.replace(wrong, right)
    for word in HYPHENS.get(key, ()):
        assert word.replace("-", "") in text.replace("-", ""), (key, word)
        text = re.sub(rf"\b{word.replace('-', '-?')}\b", word, text)
    return text.strip()


def main(cache: Path, output: Path) -> None:
    corpus = fetch(cache)
    files: dict[str, dict[str, Path]] = {}
    for level in LEVELS:
        folder, suffix = FOLDERS[level]
        files[level] = {
            re.sub(rf"[ -]*{suffix}$", "", path.stem, flags=re.IGNORECASE).strip(): path
            for path in (corpus / TEXTS / folder).glob("*.txt")
        }
    if len(set(map(frozenset, files.values()))) != 1:
        raise ValueError("The articles of the levels differ")
    easy, hard = files["elementary"], files["advanced"]
    for name in SWAPPED:
        easy[name], hard[name] = hard[name], easy[name]
    records = []
    for level in LEVELS:
        for name in sorted(files[level].keys() - WRONG_TEXTS):
            key = f"{level}/{name}"
            record = {
                "id": key,
                "level": level,
                "title": TITLES.get(name, name.removeprefix("WNL ")),
                "text": correct(read(files[level][name]), key, corpus / TABLES),
            }
            records.append(json.dumps(record, ensure_ascii=False))
    readme = README.format(
        commit=COMMIT,
        kept=len(records) // len(LEVELS),
        total=len(files[LEVELS[0]]),
        wrong=", ".join(sorted(WRONG_TEXTS)),
        corrected="\n".join(sorted(PASSAGES.keys() | CORRECTIONS.keys() | HYPHENS.keys())),
        swapped=", ".join(sorted(SWAPPED)),
        titled="\n".join(f"{name} - {title}" for name, title in sorted(TITLES.items())),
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
