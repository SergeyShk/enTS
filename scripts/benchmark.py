"""
Benchmark of enTS against textstat, textacy, py-readability-metrics and LexicalRichness

The readability formulas of the four libraries on the excerpts of the CLEAR corpus, which teachers
compared by difficulty, and on the articles of OneStopEnglish in three levels: Spearman's
correlation with the teachers, the share of the articles whose versions a formula puts in the order
of the levels, the median difference from enTS and the time. The syllables of the words of CLEAR
against the transcriptions of Wiktionary collected by WikiPron, and the measures of lexical
diversity against LexicalRichness.

The corpora, the transcriptions and the data of NLTK are downloaded into DIRECTORY on the first run.
The other libraries and the spaCy model are not dependencies of enTS - uv run --with installs them.

Usage:
    uv run --with textstat==0.7.13 --with textacy==0.13.0 --with py-readability-metrics==1.6.0 \\
        --with lexicalrichness==0.5.1 --with openpyxl \\
        --with "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl" \\
        python scripts/benchmark.py DIRECTORY
"""

import sys
import time
import warnings
from collections import Counter, defaultdict
from collections.abc import Callable
from operator import attrgetter
from pathlib import Path
from typing import Any, NamedTuple

import nltk
import numpy as np
import openpyxl
import pyphen
import readability
import spacy
import textstat
from anyts.datasets import download_file, sha256
from lexicalrichness import LexicalRichness
from readability.text.syllables import count as count_by_letters
from scipy.stats import spearmanr
from textacy.text_stats import readability as textacy_readability

from ents import DiversityStats, ReadabilityStats, WordsExtractor
from ents.datasets import OneStopEnglish
from ents.syllables import _cmudict, count_syllables

CLEAR_URL = "https://raw.githubusercontent.com/scrosseye/CLEAR-Corpus/dbf1cf0df30bf6be8b0691d2c078b75043ca6199/CLEAR_corpus_final.xlsx"
CLEAR_SHA256 = "e87a19a29c12a441e0c4f11a4e49897ff24ac7dff240ee7397283a050a902cc7"
WIKIPRON_URL = "https://raw.githubusercontent.com/CUNY-CL/wikipron/d282e848a211ea31cfd730f0ced8bc8cdab9e83d/data/scrape/tsv/eng_latn_us_broad.tsv"
WIKIPRON_SHA256 = "f304b8f0565466e8abfe4c04a30d99421e1590d2aa17c4a08ebfa5942c587e75"
LEVELS = ("elementary", "intermediate", "advanced")
FORMULAS = {
    "flesch_reading_ease": "Flesch reading ease",
    "flesch_kincaid_grade": "Flesch-Kincaid",
    "gunning_fog_index": "Gunning fog",
    "smog_index": "SMOG",
    "coleman_liau_index": "Coleman-Liau",
    "automated_readability_index": "ARI",
    "lix": "LIX",
    "linsear_write": "Linsear Write",
    "dale_chall": "Dale-Chall",
    "spache": "Spache",
    "consensus_grade": "Consensus grade",
}
COMMON = tuple(FORMULAS)[:7]  # the formulas of all four libraries, without the lists of words
VOWELS = set("aeiouyɑɒæɐɔəɚɛɜɝɞɨɪʊʉʌøœɵɤɯɘᵻ")
DIPHTHONGS = {f"{first}{second}" for first in "aɑɐæʌoɔɒeɛə" for second in "ɪʊ"} - {"əɪ"}
DIPHTHONGS |= {"ɛɚ", "ɪɚ", "ʊɚ", "ɛə"}  # care, hear, cure
SYLLABIC, NON_SYLLABIC = "\u0329", "\u032f"


class Library(NamedTuple):
    """A library: what it makes of a text and how each formula is read from it"""

    prepare: Callable[[str], Any]
    formulas: dict[str, Callable[[Any], float]]

    def scores(self, texts: list[str], formulas: tuple[str, ...]) -> dict[str, np.ndarray]:
        """The values of the formulas for every text"""
        rows = []
        for text in texts:
            prepared = self.prepare(text)
            rows.append([self.formulas[name](prepared) for name in formulas])
        return dict(zip(formulas, np.array(rows, dtype=float).T, strict=True))


def libraries() -> dict[str, Library]:
    """The four libraries with their formulas"""
    textacy = textacy_readability
    return {
        "enTS": Library(ReadabilityStats, {name: attrgetter(name) for name in FORMULAS}),
        "textstat": Library(
            str,
            {
                "flesch_reading_ease": textstat.flesch_reading_ease,
                "flesch_kincaid_grade": textstat.flesch_kincaid_grade,
                "gunning_fog_index": textstat.gunning_fog,
                "smog_index": textstat.smog_index,
                "coleman_liau_index": textstat.coleman_liau_index,
                "automated_readability_index": textstat.automated_readability_index,
                "lix": textstat.lix,
                "linsear_write": textstat.linsear_write_formula,
                "dale_chall": textstat.dale_chall_readability_score,
                "spache": textstat.spache_readability,
                "consensus_grade": lambda text: textstat.text_standard(text, float_output=True),
            },
        ),
        "textacy": Library(
            spacy.load("en_core_web_sm"),
            {
                "flesch_reading_ease": lambda doc: textacy.flesch_reading_ease(doc, lang="en"),
                "flesch_kincaid_grade": textacy.flesch_kincaid_grade_level,
                "gunning_fog_index": textacy.gunning_fog_index,
                "smog_index": textacy.smog_index,
                "coleman_liau_index": textacy.coleman_liau_index,
                "automated_readability_index": textacy.automated_readability_index,
                "lix": textacy.lix,
            },
        ),
        "py-readability-metrics": Library(
            lambda text: readability.Readability(text, min_words=1),
            {
                "flesch_reading_ease": lambda text: text.flesch().score,
                "flesch_kincaid_grade": lambda text: text.flesch_kincaid().score,
                "gunning_fog_index": lambda text: text.gunning_fog().score,
                "smog_index": lambda text: text.smog(all_sentences=True).score,
                "coleman_liau_index": lambda text: text.coleman_liau().score,
                "automated_readability_index": lambda text: text.ari().score,
                "lix": lambda text: text.lix().score,
                "linsear_write": lambda text: text.linsear_write().score,
                "dale_chall": lambda text: text.dale_chall().score,
                "spache": lambda text: text.spache().score,
            },
        ),
    }


def fetch(url: str, directory: Path, checksum: str) -> Path:
    """The file of the address, downloaded once and checked"""
    path = directory / url.rpartition("/")[2]
    download_file(url, directory)
    if sha256(path) != checksum:
        raise SystemExit(f"{path} is not the file the benchmark was made with")
    return path


def load_excerpts(directory: Path) -> tuple[list[str], np.ndarray]:
    """The excerpts of CLEAR and their ease by the comparisons of teachers"""
    path = fetch(CLEAR_URL, directory, CLEAR_SHA256)
    header, *rows = openpyxl.load_workbook(path, read_only=True)["Data"].values
    text, ease = header.index("Excerpt"), header.index("BT_easiness")
    rows = [row for row in rows if row[text]]
    return [row[text] for row in rows], np.array([row[ease] for row in rows], dtype=float)


def load_versions(directory: Path) -> list[str]:
    """The texts of OneStopEnglish, the three versions of an article in a row"""
    dataset = OneStopEnglish(data_dir=directory)
    dataset.download()
    texts = {record["id"]: record["text"] for record in dataset.get_records()}
    articles = [name.partition("/")[2] for name in texts if name.startswith(LEVELS[0])]
    return [texts[f"{level}/{article}"] for article in articles for level in LEVELS]


def count_vowels(transcription: str) -> int:
    """Syllables of a transcription of WikiPron, which writes a diphthong as two sounds"""
    n_syllables, previous = 0, ""
    for sound in transcription.split():
        vowel = "".join(char for char in sound if char in VOWELS)
        if NON_SYLLABIC in sound or previous + vowel in DIPHTHONGS:
            previous = ""
        else:
            n_syllables += bool(vowel) or SYLLABIC in sound
            previous = vowel
    return n_syllables


def load_transcriptions(directory: Path) -> dict[str, set[int]]:
    """The numbers of syllables of a word by its American transcriptions of Wiktionary"""
    path = fetch(WIKIPRON_URL, directory, WIKIPRON_SHA256)
    words = defaultdict(set)
    for line in path.read_text(encoding="utf-8").splitlines():
        word, transcription = line.split("\t")
        words[word.lower()].add(count_vowels(transcription))
    return words


def compare_formulas(
    excerpts: list[str], ease: np.ndarray, versions: list[str], tools: dict[str, Library]
) -> None:
    """The agreement of every formula with the teachers and the levels, the difference from enTS"""
    print(
        "\n| Formula | Library | ρ with the teachers | Order of the levels | Median difference |"
    )
    print("| :------ | :------ | :------------------ | :------------------ | :---------------- |")
    scores, orders = {}, {}
    for name, tool in tools.items():
        scores[name] = tool.scores(excerpts, tuple(tool.formulas))
        orders[name] = tool.scores(versions, tuple(tool.formulas))
    for key, label in FORMULAS.items():
        sign = 1 if key == "flesch_reading_ease" else -1
        for name in tools:
            if key not in scores[name]:
                continue
            values = scores[name][key]
            rho = spearmanr(sign * values, ease).statistic
            steps = np.diff(-sign * orders[name][key].reshape(-1, len(LEVELS)))
            difference = np.median(values - scores["enTS"][key])
            print(
                f"| {label} | {name} | {rho:.2f} | {(steps > 0).all(1).mean():.0%} | {difference:+.1f} |"
            )


def compare_syllables(excerpts: list[str], transcriptions: dict[str, set[int]]) -> None:
    """The share of the words of CLEAR with the syllables of Wiktionary"""
    extractor = WordsExtractor(lowercase=True, filter_nums=True)
    counts = Counter(
        word.replace("’", "'") for text in excerpts for word in extractor.extract(text)
    )
    # textstat reads the edition of NLTK, enTS a newer one
    dictionary = nltk.corpus.cmudict.dict().keys() | _cmudict().keys()
    hyphenator = pyphen.Pyphen(lang="en")
    counters = {
        "enTS": count_syllables,
        "textstat": textstat.syllable_count,
        "textacy (pyphen)": lambda word: len(hyphenator.positions(word)) + 1,
        "py-readability-metrics": count_by_letters,
    }
    words = [word for word in counts if word in transcriptions]
    groups = {
        "all words": words,
        "in CMUdict": [word for word in words if word in dictionary],
        "outside it": [word for word in words if word not in dictionary],
    }
    print(
        "\n| Library | "
        + " | ".join(f"{k}: {len(v)}" for k, v in groups.items())
        + " | in the text |"
    )
    print("| :------ |" + " :-- |" * (len(groups) + 1))
    for name, count in counters.items():
        right = {word for word in words if count(word) in transcriptions[word]}
        shares = [np.mean([word in right for word in group]) for group in groups.values()]
        shares.append(sum(counts[word] for word in right) / sum(counts[word] for word in words))
        print(f"| {name} | " + " | ".join(f"{share:.1%}" for share in shares) + " |")


def compare_diversity(texts: list[str]) -> None:
    """The measures of LexicalRichness over its own words and over the words of enTS"""
    extractor = WordsExtractor(lowercase=True)
    measures = {
        "TTR": ("ttr", lambda text: text.ttr),
        "MATTR": ("mattr", lambda text: text.mattr(window_size=50)),
        "MTLD": ("mtld", lambda text: text.mtld()),
        "HD-D": ("hdd", lambda text: text.hdd()),
    }
    stats = [DiversityStats(text, mtld_min_len=1) for text in texts]
    own = [LexicalRichness(text) for text in texts]
    same = [LexicalRichness(list(extractor.extract(text)), None, None) for text in texts]
    print("\n| Measure | ρ over its own words | Largest difference over the words of enTS |")
    print("| :------ | :------------------- | :---------------------------------------- |")
    for label, (attribute, measure) in measures.items():
        values = np.array([getattr(item, attribute) for item in stats])
        rho = spearmanr(values, [measure(text) for text in own]).statistic
        largest = np.abs(values - [measure(text) for text in same]).max()
        print(f"| {label} | {rho:.2f} | {largest:.1g} |")


def compare_speed(texts: list[str], tools: dict[str, Library]) -> None:
    """Thousands of characters per second, the median of three passes, each over its own texts"""
    print("\n| Library | Common formulas | With Dale-Chall and Spache |")
    print("| :------ | :-------------- | :------------------------- |")
    sentencizer = spacy.blank("en")
    sentencizer.add_pipe("sentencizer")
    # Before textacy, which leaves the words of the same texts in the cache of pyphen
    tools = {"textacy, sentencizer": tools["textacy"]._replace(prepare=sentencizer), **tools}
    parts = [texts[start::6] for start in range(6)]
    for name, tool in tools.items():
        speeds = []
        for formulas, passes in (
            (COMMON, parts[:3]),
            ((*COMMON, "dale_chall", "spache"), parts[3:]),
        ):
            if not tool.formulas.keys() >= set(formulas):
                speeds.append("-")
                continue
            tool.scores(["A text to load the dictionaries and the models."], formulas)
            values = []
            for part in passes:
                start = time.perf_counter()
                tool.scores(part, formulas)
                values.append(sum(map(len, part)) / (time.perf_counter() - start) / 1000)
            speeds.append(f"{np.median(values):.0f}")
        print(f"| {name} | " + " | ".join(speeds) + " |")


def main() -> None:
    directory = Path(sys.argv[1])
    nltk.data.path.insert(0, str(directory / "nltk_data"))
    for package in ("cmudict", "punkt_tab"):
        nltk.download(package, download_dir=directory / "nltk_data", quiet=True)
    warnings.filterwarnings("ignore", module="readability|__main__")
    excerpts, ease = load_excerpts(directory)
    versions = load_versions(directory)
    tools = libraries()
    compare_speed(excerpts, tools)
    compare_formulas(excerpts, ease, versions, tools)
    compare_syllables(excerpts, load_transcriptions(directory))
    compare_diversity(versions)


if __name__ == "__main__":
    main()
