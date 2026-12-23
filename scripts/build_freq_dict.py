"""
Building the frequency dictionary of English lemmas from Google Books Ngram

The source is the American English corpus of Google Books Ngram, version 20200217, 1-grams
(14 files, 8.2 GB), licensed under CC BY 3.0. Only the forms tagged with a part
of speech are counted (the untagged lines repeat their sums), only the years
FIRST_YEAR-LAST_YEAR, and only the forms of WORD_PATTERN: numbers in figures, punctuation
and the tag X go, but for the INTERJECTIONS. The corpus splits the contractions (they 're, do not for don't). The forms
go to their keys by lemma_key, the function by which the library looks a word up: lower case,
then the lemma of enMorph with the part of speech of Google in the tags of Universal
Dependencies (UD_TAGS); Google tags the auxiliaries and the copulas as verbs, and lemma_key
gives a verb the first analysis of a VERB or an AUX.

For every lemma and part of speech the dictionary gives:
    ipm - occurrences per million words of the period (the words are all the
        counted forms);
    range - the number of years of the period in which the lemma occurs;
    dispersion - Juilland's D over the years, times 100 (the relative frequency
        of every year, so that the unequal years weigh the same);
    docs - the number of books with the most widespread form of the lemma (a
        lower bound: a book with several forms is not counted twice).
A noun form that is written with a capital letter in at least PROPER_SHARE of its
occurrences is a proper noun (PROPN) as a whole, the lower-case occurrences
included, since the case variants are merged in the first pass: the tagset of
Google has no such tag. The nouns of COMMON_NOUNS are the exceptions. A participle that UD
takes for an adjective (pleased, concerned), a verb to Google, is counted as an adjective
(is_participial_adjective).

Usage:
    uv run python scripts/build_freq_dict.py NGRAMS_DIR OUTPUT_DIR

NGRAMS_DIR holds the files 1-000NN-of-00014.gz of
http://storage.googleapis.com/books/ngrams/books/20200217/eng-us/; the counts of the
forms are cached there in forms.tsv.gz after the first pass. The archive of the
dictionary and the list of the most frequent lemmas go to OUTPUT_DIR; the list goes on to
ents/resources, where LexicalStats reads it.
"""

import gzip
import io
import sys
import tarfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import numpy as np

from ents.datasets.freq_dict import (
    FILENAME,
    NAME,
    ROMAN_NUMERAL,
    VERSION,
    WORD_PATTERN,
    _without_period,
    lemma_key,
)
from ents.utils import _get_morph_analyzer

FIRST_YEAR, LAST_YEAR = 1980, 2019
N_YEARS = LAST_YEAR - FIRST_YEAR + 1
FILES = [f"1-{number:05}-of-00014.gz" for number in range(14)]
WORKERS = 8
FORMS = "forms.tsv.gz"
# Tags of the words; the punctuation . goes, and X keeps the words of INTERJECTIONS
TAGS = {
    "NOUN": "NOUN",
    "VERB": "VERB",
    "ADJ": "ADJ",
    "ADV": "ADV",
    "PRON": "PRON",
    "DET": "DET",
    "ADP": "ADP",
    "CONJ": "CONJ",
    "PRT": "PART",
    "NUM": "NUM",
    "X": "INTJ",
}
# Parts of speech of UD for the lemmas of enMorph: Google does not tell a coordinating
# from a subordinating conjunction, and its particles are also the adverbs of the phrasal
# verbs, so the first analysis of these forms is taken
UD_TAGS = {tag: "" if tag in ("CONJ", "PART") else tag for tag in TAGS.values()}
# The interjections: Google has no tag for them, and its X is mostly foreign words, letters
# and abbreviations
INTERJECTIONS = frozenset(
    {
        "adieu", "ah", "aha", "ahem", "alas", "amen", "aw", "ay", "aye", "bah", "blah", "boo",
        "bye", "damn", "dammit", "dear", "duh", "eh", "er", "gee", "goddamn", "goddammit",
        "golly", "goodbye", "goody", "gosh", "gotcha", "ha", "hah", "hallelujah", "hee", "hell",
        "hello", "hey", "hi", "hm", "hmm", "hmmm", "ho", "howdy", "huh", "hullo", "humph",
        "hurrah", "jeez", "lo", "mmm", "nah", "naw", "no", "nope", "oh", "ok", "okay", "ooh",
        "oops", "ouch", "ow", "please", "shh", "shhh", "shucks", "sorry", "sure", "ugh", "uh",
        "um", "umm", "well", "whew", "whoa", "wow", "yah", "yay", "yea", "yeah", "yeh", "yep",
        "yes", "yo",
    }
)  # fmt: skip
# A form below this count in the period is not kept: it adds less than 0.002 ipm
MIN_FORM_COUNT = 100
PROPER_SHARE = 0.9
# Rows below this frequency or found in fewer years (the spikes of the recognition of a
# single batch of books) are left out
MIN_IPM = 0.1
MIN_RANGE = 5
ROOT = f"{NAME}_v{VERSION}"
TOP_FILE = "google_books_top10000.txt"
TOP_SIZE = 10_000
# Nouns and interjections that are no names, though names, titles and the start of a sentence
# give them a capital letter in PROPER_SHARE of the occurrences, and the usual acronyms
COMMON_NOUNS = frozenset(
    {
        "abstract", "academy", "acknowledgements", "acknowledgments", "aeronautics", "avenue",
        "bible", "bureau", "capitol", "congress", "ethernet", "gazette", "gulf", "institute",
        "internet", "madame", "monsieur", "oh", "ok", "parkway", "senate", "senator", "socialist",
        "tribune", "university", "yes", "adhd", "cd", "cds", "ceo", "ceos", "cpu", "dna", "dvd",
        "dvds", "ecg", "eeg", "gdp", "gis", "gpa", "gps", "hiv", "icu", "ip", "iq", "lcd", "mri",
        "ngo", "ngos", "pc", "pcr", "pcs", "pvc", "ptsd", "rna", "sql", "suv", "tv", "tvs", "url",
        "usb", "uv", "vhs",
    }
)  # fmt: skip
# The lemmas of one and two letters that are words; the others are initials, abbreviations,
# foreign words and parts of the words that a line breaks
SHORT_WORDS = frozenset(
    {
        "a", "i", "'s", "ad", "ah", "as", "at", "ax", "be", "by", "cd", "do", "eh", "ex", "go",
        "ha", "he", "hi", "id", "if", "in", "ip", "iq", "it", "lo", "my", "no", "of", "oh", "ok",
        "on", "or", "ox", "pa", "pc", "pi", "so", "to", "tv", "uh", "um", "up", "us", "uv", "we",
        "ye",
    }
)  # fmt: skip
# The words that a name of the same spelling outweighs (God, March)
OUTWEIGHED_WORDS = frozenset({"god", "march"})
README = """Frequency dictionary of English lemmas

Derived from the American English corpus of Google Books Ngram, version 20200217, 1-grams
(https://storage.googleapis.com/books/ngrams/books/datasetsv3.html), licensed under
the Creative Commons Attribution 3.0 Unported License
(https://creativecommons.org/licenses/by/3.0/).

Changes: the forms tagged with a part of speech of the years 1980-2019 were
lower-cased, lemmatized by enMorph {enmorph} with their part of speech and summed by
lemma and part of speech; nouns written with a capital letter in 90% of their
occurrences are proper nouns (PROPN) and keep their forms; the interjections were taken
from the forms tagged X, and the participles that are mostly adjectives (pleased) were
counted as adjectives.
{size} words; {rows} rows with at least 0.1 occurrences per million words found in
at least 5 of the 40 years.

Columns: lemma, pos, ipm (occurrences per million words), range (years with the
lemma), dispersion (Juilland's D over the years, times 100), docs (books with the
most widespread form of the lemma).
"""


def count_file(path: Path) -> tuple[dict[tuple[str, str], list[int]], np.ndarray]:
    """
    Counts of the forms of one file

    Returns:
        forms: (form, tag) - [count, books, capitals, count of every year...]
        totals: number of words in every year
    """
    forms: dict[tuple[str, str], list[int]] = {}
    totals = np.zeros(N_YEARS, dtype=np.int64)
    with gzip.open(path, "rt", encoding="utf-8") as file:
        for line in file:
            ngram, _, rest = line.partition("\t")
            word, sep, tag = ngram.rpartition("_")
            if not sep or tag not in TAGS:
                continue
            form = _without_period(word.lower())
            if not WORD_PATTERN.fullmatch(form):
                continue
            years = [0] * N_YEARS
            books = 0
            # The years go in order up to LAST_YEAR, so the period is the last fields
            for field in reversed(rest.rstrip("\n").rsplit("\t", N_YEARS)):
                if field < str(FIRST_YEAR):
                    break
                year, match, volumes = field.split(",")
                years[int(year) - FIRST_YEAR] = int(match)
                books += int(volumes)
            count = sum(years)
            if not count:
                continue
            if tag != "X":
                totals += years
            if count < MIN_FORM_COUNT:
                continue
            key = (form, TAGS[tag])
            capitals = count if word[0].isupper() else 0
            stored = forms.get(key)
            if stored is None:
                forms[key] = [count, books, capitals, *years]
            else:
                stored[0] += count
                stored[1] = max(stored[1], books)
                stored[2] += capitals
                for index, value in enumerate(years, 3):
                    stored[index] += value
    return forms, totals


def count_forms(ngrams: Path) -> Path:
    """Counts of the forms of all the files, cached in FORMS"""
    cache = ngrams / FORMS
    if cache.is_file():
        return cache
    forms: dict[tuple[str, str], list[int]] = {}
    totals = np.zeros(N_YEARS, dtype=np.int64)
    with ProcessPoolExecutor(WORKERS) as pool:
        for part, part_totals in pool.map(count_file, [ngrams / name for name in FILES]):
            totals += part_totals
            for key, values in part.items():
                stored = forms.get(key)
                if stored is None:
                    forms[key] = values
                else:
                    stored[0] += values[0]
                    stored[1] = max(stored[1], values[1])
                    for index in range(2, len(values)):
                        stored[index] += values[index]
    with gzip.open(cache, "wt", encoding="utf-8") as file:
        file.write("\t".join(["#total", "", *map(str, totals)]) + "\n")
        for (form, tag), values in sorted(forms.items()):
            file.write("\t".join([form, tag, *map(str, values)]) + "\n")
    return cache


def aggregate(cache: Path) -> tuple[np.ndarray, dict[tuple[str, str], list]]:
    """
    Counts by lemma and part of speech

    Returns:
        totals: number of words in every year
        lemmas: (lemma, tag) - [count, books, count of every year]
    """
    lemmas: dict[tuple[str, str], list] = {}
    with gzip.open(cache, "rt", encoding="utf-8") as file:
        totals = np.array(file.readline().rstrip("\n").split("\t")[2:], dtype=np.int64)
        for line in file:
            form, tag, count, books, capitals, *years = line.rstrip("\n").split("\t")
            counts = np.array(years, dtype=np.int64)
            if tag == "INTJ":
                if form not in INTERJECTIONS:
                    continue
                totals += counts
            elif tag == "VERB" and is_participial_adjective(form):
                tag = "ADJ"
            # A proper noun keeps its form: a lemma would read Morales as moral
            proper = (
                tag == "NOUN"
                and int(capitals) >= PROPER_SHARE * int(count)
                and form not in COMMON_NOUNS
            )
            key = (
                lemma_key(form, pos="PROPN" if proper else UD_TAGS[tag]),
                "PROPN" if proper else tag,
            )
            stored = lemmas.get(key)
            if stored is None:
                lemmas[key] = [int(count), int(books), counts]
            else:
                stored[0] += int(count)
                stored[1] = max(stored[1], int(books))
                stored[2] = stored[2] + counts
    return totals, lemmas


def is_participial_adjective(form: str) -> bool:
    """Whether a participle, which Google tags as a verb, is more often an adjective in UD by
    enMorph (pleased, concerned)"""
    if not form.endswith(("ed", "en", "ing")):
        return False
    analyses = _get_morph_analyzer().analyze(form)
    return sum(item.prob for item in analyses if item.pos == "ADJ") > 0.5 and not any(
        item.pos == "VERB" and item.lemma == form for item in analyses
    )


def juilland(counts: np.ndarray, totals: np.ndarray) -> float:
    """Juilland's D over the years by the relative frequencies, from 0 to 1"""
    shares = counts / totals
    return max(0.0, 1 - shares.std() / shares.mean() / (len(shares) - 1) ** 0.5)


def build_rows(totals: np.ndarray, lemmas: dict[tuple[str, str], list]) -> list[tuple]:
    """Rows of the dictionary above MIN_IPM and MIN_RANGE, by frequency"""
    size = totals.sum()
    rows = []
    for (lemma, tag), (count, books, counts) in lemmas.items():
        ipm = count / size * 1_000_000
        years = int((counts > 0).sum())
        if ipm < MIN_IPM or years < MIN_RANGE:
            continue
        dispersion = round(100 * juilland(counts, totals))
        rows.append((lemma, tag, round(ipm, 2), years, dispersion, books))
    rows.sort(key=lambda row: (-row[2], row[0], row[1]))
    return rows


def is_vocabulary(lemma: str) -> bool:
    """
    Whether a lemma belongs to the list of the most frequent lemmas

    Description:
        One or two letters are a word only in SHORT_WORDS; Roman numerals (iii, but mix)
        and the lemmas unknown to enMorph (ofthe) go
    """
    if len(lemma) <= 2:
        return lemma in SHORT_WORDS
    if ROMAN_NUMERAL.fullmatch(lemma) and lemma != "mix":
        return False
    return _get_morph_analyzer().is_known(lemma)


def is_adjective(lemma: str) -> bool:
    """Whether enMorph knows a lemma as an adjective"""
    return any(item.pos == "ADJ" for item in _get_morph_analyzer().analyze(lemma))


def top_lemmas(rows: list[tuple], size: int) -> list[str]:
    """
    The most frequent lemmas of the vocabulary, the parts of speech summed, without the
    proper nouns: a lemma whose rows of PROPN outweigh the others goes too (january, which
    Google also tags as an adjective), but for the adjectives, nouns to Google within a
    name (National Institute), and OUTWEIGHED_WORDS
    """
    ipm: dict[str, float] = defaultdict(float)
    proper: dict[str, float] = defaultdict(float)
    adjective: dict[str, float] = defaultdict(float)
    for lemma, tag, value, *_ in rows:
        if tag == "PROPN":
            proper[lemma] += value
        elif is_vocabulary(lemma):
            ipm[lemma] += value
            if tag == "ADJ":
                adjective[lemma] += value
    kept = [
        lemma
        for lemma in ipm
        if ipm[lemma] > proper[lemma]
        or lemma in OUTWEIGHED_WORDS
        or (adjective[lemma] >= ipm[lemma] / 2 and is_adjective(lemma))
    ]
    return sorted(kept, key=lambda lemma: (-ipm[lemma], lemma))[:size]


def main(ngrams: Path, output: Path) -> None:
    totals, lemmas = aggregate(count_forms(ngrams))
    rows = build_rows(totals, lemmas)
    header = "lemma\tpos\tipm\trange\tdispersion\tdocs"
    table = "\n".join([header, *("\t".join(map(str, row)) for row in rows)]) + "\n"
    files = {
        f"{ROOT}/{FILENAME}": table.encode("utf-8"),
        f"{ROOT}/README.txt": README.format(
            size=totals.sum(), rows=len(rows), enmorph=version("enmorph")
        ).encode("utf-8"),
    }
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"{ROOT}.tar.xz"
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz", format=tarfile.PAX_FORMAT) as tar:
        for member in sorted(files):
            data = files[member]
            info = tarfile.TarInfo(member)
            info.size, info.mtime, info.mode = len(data), 0, 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tar.addfile(info, io.BytesIO(data))
    archive.write_bytes(buffer.getvalue())
    top = output / TOP_FILE
    top.write_text("\n".join(top_lemmas(rows, TOP_SIZE)) + "\n", encoding="utf-8")
    print(
        f"{archive}: {len(rows)} rows, {totals.sum()} words, {archive.stat().st_size / 1e6:.1f} MB"
    )
    print("sha256", sha256(archive.read_bytes()).hexdigest())
    print(top)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
