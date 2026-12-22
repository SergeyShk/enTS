import gzip
import re
import threading
import unicodedata
from functools import lru_cache
from pathlib import Path

from anyts.constants import MESSAGES

from .exceptions import SourceTypeError

CACHE_SIZE = 1 << 16
CMUDICT_FILE = Path(__file__).parent / "resources" / "cmudict.dict.gz"
STRESS_TYPES = ("masculine", "feminine", "dactylic", "hyperdactylic")
VOWELS = frozenset("aeiouy")
# Runs of letters with the apostrophes inside them: o'clock, rock'n'roll
WORD_PARTS = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*")
MIN_COMPOUND_PART = 4
# Words of the dictionary that end a longer word as a suffix and no part of a compound: capering,
# intuitions, bakeries
SUFFIX_WORDS = frozenset(
    {
        "ally", "cation", "fier", "ines", "ions", "ling", "ning", "ours", "pier", "rally", "rate",
        "rated", "rates", "rating", "ration", "rations", "ries", "ring", "rings", "sian", "sting",
        "tics", "tier", "ting", "ying",
    }
)  # fmt: skip
# An e silent before a suffix: lovely, statement, hopeful
SILENT_E = re.compile(
    r"(?<=[^aeiouy])e(?:ly|li(?:er|est|ness)|ments?|ness|ful|less|some|man|men)$"
)
# A consonant and l or r before a final e, es or ed form a syllable: table, acre, cycles
SYLLABIC_E = re.compile(r"[^aeiouylr][lr]$")
FINAL_STRESS = re.compile(r"(?:ee|eer|ese|ette|esque|ique|oon|aire|eur|ade)s?$")
PRE_SUFFIX_STRESS = re.compile(
    r"(?:[tscgx]i?on|ic|ical|ically|ity|ities|i(?:al|an|ous|ent|ence|ency|a)"
    r"|eous|uous|ual|ually)s?$"
)
SIBILANT_ENDINGS = ("s", "x", "z", "ch", "sh", "ce", "ge", "se", "ze")
# Titles read in full: the dictionary has dr as drive
TITLES = {
    "dr": "doctor",
    "dr.": "doctor",
    "gen.": "general",
    "col.": "colonel",
    "capt": "captain",
    "capt.": "captain",
    "prof": "professor",
    "prof.": "professor",
    "lt": "lieutenant",
    "lt.": "lieutenant",
    "rev.": "reverend",
    "gov.": "governor",
    "hon.": "honorable",
}

_DIGITS = str.maketrans("", "", "ABCDEFGHIJKLMNOPQRSTUVWXYZ \n")
_CMUDICT_LOCK = threading.Lock()


def count_syllables(word: str) -> int:
    """
    Counting the syllables of a word

    Description:
        The number of vowels of the first pronunciation of the word in the CMU
        Pronouncing Dictionary. A word missing from it is analyzed by parts:
        a possessive ('s) is its base with a syllable more after a sibilant
        (Stillman's, Hamas's), a word with a hyphen, a period or a digit is
        the sum of its runs of letters, a run of letters glued to a digit
        (21st, 1990s) has none, a run missing from the dictionary is a word of
        it with -s (intuitions), the compound of two words of it of at least
        four letters (datasheet) or, failing that, the count of a spelling rule
        over the vowel letters.
        Diacritics are dropped (Dvořák), the ligatures æ and œ read as ae and
        oe (Cæsar), titles in full (Dr. as doctor), a run without a vowel
        letter has no syllables (CSS)

    References:
        The CMU Pronouncing Dictionary. Carnegie Mellon University.
        https://github.com/cmusphinx/cmudict

    Arguments:
        word (str): Word

    Returns:
        int: Number of syllables

    Raises:
        SourceTypeError: If the word is not a string
    """
    return len(_pattern(word))


def word_stress(word: str) -> int | None:
    """
    Getting the stressed syllable of a word

    Description:
        Syllables are counted from zero. The primary stress of the first
        pronunciation of the dictionary, the last one when there are several
        (FBI); without a primary stress the first secondary one, a monosyllable
        is stressed on its only syllable. A compound is stressed on its first
        part (datasheet - 0), a word with a hyphen or a period on its last part
        (post-war - 1). A word missing from the dictionary is stressed on the
        syllable before the suffixes -tion, -ic, -ity, -ial, -ious and the
        like, on the last syllable with -ee, -eer, -ese, -ette, -esque, -ique
        and the like, otherwise on the third syllable from the end or on the
        first one of a shorter word

    Arguments:
        word (str): Word

    Returns:
        int|None: Index of the stressed syllable, None for a word without syllables

    Raises:
        SourceTypeError: If the word is not a string
    """
    pattern = _pattern(word)
    return pattern.rfind("1") if pattern else None


def word_stresses(word: str) -> list[int]:
    """
    Getting all stressed syllables of a word

    Description:
        The primary and the secondary stresses of the first pronunciation of
        the dictionary (understand - 0 and 2), the stresses of every part of
        a compound or a word with a hyphen or a period. A word counted by the
        spelling rule has one stress, that of word_stress

    Arguments:
        word (str): Word

    Returns:
        list[int]: Indices of the stressed syllables in ascending order

    Raises:
        SourceTypeError: If the word is not a string
    """
    return [index for index, stress in enumerate(_pattern(word)) if stress != "0"]


def stress_type(word: str) -> str | None:
    """
    Classifying a word by the position of its stress

    Description:
        The names of the endings of verse lines: "masculine" for the stress on
        the last syllable (today), "feminine" on the penultimate (water),
        "dactylic" on the antepenultimate (beautiful), "hyperdactylic" earlier
        (comfortable); the stress is that of word_stress

    Arguments:
        word (str): Word

    Returns:
        str|None: Type of the stress, None for a word without syllables

    Raises:
        SourceTypeError: If the word is not a string
    """
    pattern = _pattern(word)
    if not pattern:
        return None
    return STRESS_TYPES[min(len(pattern) - pattern.rfind("1") - 1, len(STRESS_TYPES) - 1)]


def _pattern(word: str) -> str:
    """Stress of every syllable of a word: 1 primary, 2 secondary, 0 none"""
    if not isinstance(word, str):
        raise SourceTypeError(MESSAGES["word_type"].format(type=type(word).__name__))
    key = unicodedata.normalize("NFC", word).lower().replace("’", "'")
    return _analyze(key.replace("æ", "ae").replace("œ", "oe"))


@lru_cache(maxsize=CACHE_SIZE)
def _analyze(key: str) -> str:
    """Stress pattern of a lower-cased word - see count_syllables"""
    cmudict = _cmudict()
    key = TITLES.get(key, key)
    if key in cmudict:
        return cmudict[key]
    if key.endswith("'s") and len(key) > 2:
        base = key[:-2]
        pattern = _analyze(base)
        return pattern + "0" if pattern and base.endswith(SIBILANT_ENDINGS) else pattern
    if not key.isascii():
        key = "".join(
            char for char in unicodedata.normalize("NFKD", key) if not unicodedata.combining(char)
        )
        if key in cmudict:
            return cmudict[key]
    pattern = ""
    for match in WORD_PARTS.finditer(key):
        start, end = match.span()
        if key[start - 1 : start].isdigit() or key[end : end + 1].isdigit():
            continue
        part_pattern = cmudict.get(match.group())
        if part_pattern is None:
            part_pattern = _part_pattern(match.group().replace("'", ""))
        if part_pattern:
            pattern = pattern.replace("1", "2") + part_pattern
    return pattern


def _part_pattern(part: str) -> str:
    """Stress pattern of a run of letters missing from the dictionary"""
    cmudict = _cmudict()
    # A plural or the third person of a word of the dictionary: intuitions
    if part.endswith("s") and not part.endswith("ss") and _nuclei(part):
        base = cmudict.get(part[:-1])
        if base:
            return base + "0" * part[:-1].endswith(SIBILANT_ENDINGS)
    best = None
    for split in range(MIN_COMPOUND_PART, len(part) - MIN_COMPOUND_PART + 1):
        if part[split:] in SUFFIX_WORDS:
            continue
        head, tail = cmudict.get(part[:split]), cmudict.get(part[split:])
        size = min(split, len(part) - split)
        if head and tail and (best is None or size > best[0]):
            best = (size, head + tail.replace("1", "2"))
    if best:
        return best[1]
    nuclei = _nuclei(part)
    stress = _rule_stress(part, nuclei)
    return "".join("1" if index == stress else "0" for index in range(len(nuclei)))


def _cmudict() -> dict[str, str]:
    """Stress patterns of the first pronunciations of the dictionary by word"""
    # Threads that meet the first use wait for one load instead of reading the file each
    with _CMUDICT_LOCK:
        return _load_cmudict()


@lru_cache(maxsize=1)
def _load_cmudict() -> dict[str, str]:
    """Reading the dictionary - see _cmudict"""
    patterns: dict[str, str] = {}
    words: dict[str, str] = {}
    with gzip.open(CMUDICT_FILE, "rt", encoding="utf-8") as file:
        for line in file:
            word, _, phones = line.partition(" ")
            # Variants word(2), word(3) follow the first pronunciation
            if word.endswith(")"):
                continue
            digits = phones.partition("#")[0].translate(_DIGITS)
            if digits and "1" not in digits:
                stress = max(digits.find("2"), 0)
                digits = digits[:stress] + "1" + digits[stress + 1 :]
            words[word] = patterns.setdefault(digits, digits)
    return words


def _nuclei(word: str) -> list[int]:
    """Positions of the letters that start the syllables of a word of the letters a-z"""
    nuclei: list[int] = []
    index, size = 0, len(word)
    while index < size:
        if not _is_vowel(word, index):
            index += 1
            continue
        start, first = index, not nuclei
        while index < size and _is_vowel(word, index):
            index += 1
        nuclei.append(start)
        nuclei.extend(k for k in range(start + 1, index) if _hiatus(word, k, start, index, first))
    if not nuclei:
        return nuclei
    if len(nuclei) > 1:
        nuclei = _drop_silent(word, nuclei)
    # Syllabic m: prism, rhythm
    if word.endswith(("sm", "thm")):
        nuclei.append(size - 1)
    if word.startswith("mc"):
        nuclei.insert(0, 1)
    return nuclei


def _is_vowel(word: str, index: int) -> bool:
    """Whether a letter of a word is a vowel"""
    letter = word[index]
    if letter == "y":
        following = word[index + 1 : index + 2]
        if not following or following not in "aeiou":
            return index > 0
        if index == 0 or word[index - 1] in VOWELS:
            return False
        # bye, lying, hyena: after a consonant, before i, a final e or in the first syllable
        return (
            following == "i" or word[index + 1 :] == "e" or not VOWELS.intersection(word[:index])
        )
    if letter == "u" and index > 0 and word[index - 1] == "q":
        return False
    return letter in VOWELS


def _hiatus(word: str, index: int, start: int, end: int, first: bool) -> bool:
    """Whether a vowel inside the vowel group word[start:end] starts a syllable"""
    left, right, rest = word[index - 1], word[index], word[index:]
    before = word[start - 1] if start else ""
    # nation, social, ocean, cushion: the i or e is a part of the consonant
    palatal = before in "tcsgx" or word[start - 2 : start] in ("sh", "ch")
    if left == "y" or (right == "i" and rest == "ing"):
        return True
    if index - 1 != start:
        return False
    # Comparatives and superlatives after a consonant: wittier, loftiest
    if left == "i" and right == "e" and rest in ("er", "est") and not first:
        return before not in VOWELS
    if left == "i" and right in "aou":
        return not (palatal and (rest[1:2] in ("n", "l") or rest.startswith("ou") or rest == "a"))
    if left == "e" and right == "o":
        return not (before in "gc" and (rest[1:3] == "us" or rest[1:2] == "n"))
    if left == "u" and right in "ao":
        return not (before == "g" and right == "a")
    if left == "e" and right == "a" and not first and end - start == 2:
        return rest == "a" or (rest in ("an", "ans") and not palatal)
    return False


def _drop_silent(word: str, nuclei: list[int]) -> list[int]:
    """Nuclei without a silent e: hope, makes, jumped, unique, lovely"""
    size, last = len(word), nuclei[-1]
    head, tail = word[:last], word[last:]
    if tail == "e" or (tail in ("es", "ed") and last == size - 2):
        keep = bool(SYLLABIC_E.search(head))
        if tail == "es" and head.endswith(("s", "x", "z", "c", "g", "ch", "sh")):
            keep = True
        if tail == "ed" and head[-1] in "td":
            keep = True
        if not keep:
            return nuclei[:-1]
    elif tail == "ue" and head.endswith("g"):
        return nuclei[:-1]
    match = SILENT_E.search(word)
    if match and match.start() in nuclei[1:] and not SYLLABIC_E.search(word[: match.start()]):
        nuclei.remove(match.start())
    return nuclei


def _rule_stress(word: str, nuclei: list[int]) -> int:
    """Stressed syllable of a word missing from the dictionary - see word_stress"""
    size = len(nuclei)
    if size <= 1:
        return 0
    if FINAL_STRESS.search(word):
        return size - 1
    match = PRE_SUFFIX_STRESS.search(word)
    if match:
        return max(0, sum(1 for nucleus in nuclei if nucleus < match.start()) - 1)
    return max(0, size - 3)
