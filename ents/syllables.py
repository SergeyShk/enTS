import gzip
import re
import unicodedata
from collections.abc import Iterable, Iterator
from functools import lru_cache
from itertools import pairwise
from pathlib import Path
from string import ascii_lowercase
from typing import NamedTuple

from anyts.constants import MESSAGES
from anyts.utils import load_once

from .exceptions import SourceTypeError
from .letter_sounds import VOWEL_PHONES, align, read_letters
from .utils import _TYPESET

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
# A vowel of two letters before a consonant, long without a final e: soul, spear
LONG_VOWEL = re.compile(r"[aeiouy]{2}[^aeiouy]$")
FINAL_STRESS = re.compile(r"(?:ee|eer|ese|ette|esque|ique|oon|aire|eur|ade)s?$")
PRE_SUFFIX_STRESS = re.compile(
    r"(?:[tscgx]i?on|ic|ical|ically|ity|ities|i(?:al|an|ous|ent|ence|ency|a)"
    r"|eous|uous|ual|ually)s?$"
)
# An adverb of a place and a short preposition: whereof, thereto
PRONOMINAL_ADVERB = re.compile(r"(where|there|here)(of|on|to|in|by|at)")
# Prefixes of a word of the dictionary: unmetered, reheat
PREFIXES = {
    "un": "AH0 N", "re": "R IY0", "dis": "D IH0 S", "mis": "M IH0 S", "non": "N AA0 N",
    "pre": "P R IY0", "en": "EH0 N", "im": "IH0 M", "in": "IH0 N", "trans": "T R AE0 N Z",
    "with": "W IH0 DH",
}  # fmt: skip
MIN_PREFIXED_PART = 4
# British spellings and their American letters: organise, analysed, favourable, travelling, offence,
# ageing
BRITISH = (
    (re.compile(r"(?<=[iy])s(?=(?:e|ed|es|ers?|ing|ations?|able)$)"), "z"),
    (re.compile(r"our(?=(?:|s|ed|ing|able|ites?|ers?|ful|less|ly|y|al(?:ly)?|is[mt]s?)$)"), "or"),
    (re.compile(r"ll(?=(?:ed|ing|ers?|ors?|ous)$)"), "l"),
    (re.compile(r"(?<=en)c(?=es?$)"), "s"),
)
# Old spellings and their modern letters: confest, controul, surprize, musick, fixt
OLD_SPELLINGS = (
    (re.compile(r"(?<=[aeiou])st$"), "ssed"),
    (re.compile(r"oul$"), "ol"),
    (re.compile(r"(?<=[iy])z(?=(?:e|ed|es|ing)$)"), "s"),
    (re.compile(r"(?<=[aeiou])ck$"), "c"),
    (re.compile(r"(?<=[kpx])t$"), "ed"),
)
# Prefixes that stand before a word of the dictionary itself: imprecation has no im- and pre-
LAST_PREFIXES = frozenset({"en", "im", "in"})
# Words of in- and im- with the stress on it
FRONT_STRESSED = re.compile(r"(impost|in(dolence|grate|gress|most|rush|step))s?")
# Endings of an adverb and of its adjective, with the last sounds of the adjective that change:
# heroically, steadily, tolerably
ADVERB_ENDINGS = (
    ("ically", "ic", "", " L IY0"),
    ("ily", "y", "IY0", "AH0 L IY0"),
    ("ly", "le", "AH0 L", "L IY0"),
)
# Old endings of a verb and their sounds: growest, cometh, grow'st
OLD_VERB_ENDINGS = (("est", "IH0 S T"), ("eth", "IH0 TH"), ("'st", "S T"))
# Stems of verbs with another word in -e beside them: can'st is no cane, singeth no singe
SHORT_VERBS = frozenset(
    {"bid", "can", "cut", "had", "met", "put", "run", "sat", "sing", "sit", "win"}
)
# The last sounds of a past form in -ed
PAST_SOUNDS = re.compile(r"( [AI]H0)? [DT]$")
# A stem of a verb in -le
SYLLABIC_L = re.compile(r"[^aeiouylr]l$")
# Shortest stem before the ending of an adverb or of an old verb: hest is no he with -est
MIN_STEM = 2
# An abbreviation without a vowel letter, with the -s of the plural, and a Roman numeral
ABBREVIATION = re.compile(r"(?<![^\W_])([B-DF-HJ-NP-TV-XZ]{2,5})(['’]?s)?(?![^\W_])")
ROMAN_NUMERAL = re.compile(r"[IVXLC]+")
# Titles read in full: the dictionary has dr as drive
TITLES = {
    "dr": "doctor",
    "dr.": "doctor",
    "drs.": "doctors",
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

# Consonants of ARPAbet after which -s is voiceless
VOICELESS_PHONES = frozenset({"F", "HH", "K", "P", "S", "T", "TH"})
# Consonants after which -s is a syllable
SIBILANT_PHONES = frozenset({"CH", "JH", "S", "SH", "Z", "ZH"})

# Beginnings of a syllable inside a word: any consonant but ng, and the groups of the beginning of
# a word
ONSETS = frozenset(
    {
        "B", "CH", "D", "DH", "F", "G", "HH", "JH", "K", "L", "M", "N", "P", "R", "S", "SH", "T",
        "TH", "V", "W", "Y", "Z", "ZH", "P R", "P L", "B R", "B L", "T R", "T W", "D R", "D W",
        "K R", "K L", "K W", "G R", "G L", "G W", "F R", "F L", "TH R", "TH W", "SH R", "S P",
        "S T", "S K", "S M", "S N", "S L", "S W", "S F", "S P R", "S P L", "S T R", "S K R",
        "S K W", "P Y", "B Y", "K Y", "G Y", "F Y", "V Y", "M Y", "HH Y", "S P Y", "S K Y",
        "HH W",
    }
)  # fmt: skip
# Stressed short vowels, which do not end a syllable
CHECKED_VOWELS = frozenset(
    vowel + stress for vowel in ("AA", "AE", "AH", "EH", "IH", "UH") for stress in "12"
)
# Marks at the edges of a written syllable that are no part of it
PART_MARKS = "-‐‑.,/&_0123456789"

# The reduced vowel of a word without stress and the vowels without their stress
_BARE = {"AX1": "AH", "AX2": "AH"} | {
    vowel + stress: vowel for vowel in VOWEL_PHONES for stress in "012"
}
_NO_PHONES = str.maketrans("", "", "ABCDEFGHIJKLMNOPQRSTUVWXYZ ")


class Part(NamedTuple):
    """
    A part of a word that has sounds

    Attributes:
        start, end (int): Bounds of the part in the word
        phones (str): Sounds of the part in ARPAbet, the vowels with their stress
    """

    start: int
    end: int
    phones: str


class Run(NamedTuple):
    """
    A run of letters of a part between its hyphens

    Attributes:
        start, end (int): Bounds of the run in the word
        sounds (list[str]): Sounds of the run in ARPAbet, the vowels with their stress
        letters (list[tuple[str]]|None): Sounds of every letter, None for a run that is not read
            by its letters
    """

    start: int
    end: int
    sounds: list[str]
    letters: list[tuple[str, ...]] | None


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
        it with -s, -ed, -ing or the old -est and -eth (intuitions, growest), with an
        apostrophe for a vowel (confin'd), with a prefix (untamed), with -ly
        (sublimely) or in the British or an old spelling (organise, surprize),
        the compound of two words of it of at least four letters (datasheet)
        or, failing that, the count of a spelling rule over the vowel letters.
        Diacritics are dropped (Dvořák), the ligatures æ and œ read as ae and
        oe (Cæsar), titles in full (Dr. as doctor), a run of capitals without
        a vowel letter by the names of its letters (NHS), another run without
        one has no syllables (hmpf)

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


def syllabify(word: str) -> list[str]:
    """
    Dividing a word into syllables

    Description:
        The sounds of the word are divided first, then its letters by the
        sounds they stand for. The consonants between two vowels go to the next
        syllable as far as a word may begin with them (se-cret, coun-try), but
        a stressed short vowel keeps one of them (cit-y, sys-tem), an s before
        a consonant stays after a vowel (dis-play), and a silent e ends its
        syllable (hope-less). Of a doubled consonant every syllable has a
        letter (hap-py). The division follows the sounds, not the suffixes as
        the hyphenation of a dictionary does (rea-so-ning).
        The syllables are in lower case, without the hyphens and the digits,
        and as many as count_syllables finds; a word that is not read by its
        letters (Dr., BMW) is one piece

    Arguments:
        word (str): Word

    Returns:
        list[str]: Syllables, none for a word without them

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ents.syllables import syllabify
        >>> syllabify("beautiful"), syllabify("happiness"), syllabify("well-known")
        (['beau', 'ti', 'ful'], ['hap', 'pi', 'ness'], ['well', 'known'])
    """
    return [written for written, _ in _divide(_key(word)) if written]


def word_stress(word: str) -> int | None:
    """
    Getting the stressed syllable of a word

    Description:
        Syllables are counted from zero. The primary stress of the first
        pronunciation of the dictionary, the last one when there are several
        (FBI); without a primary stress the first secondary one, a monosyllable
        is stressed on its only syllable. A compound is stressed on its first
        part (datasheet - 0), a word with a hyphen or a period on its last part
        (post-war - 1). A form or a variant of a word of the dictionary
        (count_syllables) keeps its stress (untamed - 1); another missing word
        is stressed on the syllable before the suffixes -tion, -ic, -ity, -ial,
        -ious and the like, on the last syllable with -ee, -eer, -ese, -ette,
        -esque, -ique and the like, otherwise on the third syllable from the
        end or on the first one of a shorter word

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
    return _stresses(_key(word))


def _key(word: str) -> str:
    """A word as the pronunciations are looked up: in lower case, without the ligatures and the soft hyphens"""
    if not isinstance(word, str):
        raise SourceTypeError(MESSAGES["word_type"].format(type=type(word).__name__))
    word = ABBREVIATION.sub(_spell, word)
    key = unicodedata.normalize("NFC", word).lower().translate(_TYPESET).replace("‘", "'")
    return key.replace("æ", "ae").replace("œ", "oe")


def _spell(match: re.Match[str]) -> str:
    """An abbreviation missing from the dictionary with a period after every letter"""
    letters, ending = match.group(1), match.group(2) or ""
    key = letters.lower()
    if key in TITLES or key in _cmudict() or ROMAN_NUMERAL.fullmatch(letters):
        return match.group()
    # The last period tells PS from the plural of P
    return ".".join(letters) + (ending or ".")


@lru_cache(maxsize=CACHE_SIZE)
def _stresses(key: str) -> str:
    """Stress pattern of a lower-cased word"""
    return "".join(phones.translate(_NO_PHONES) for *_, phones in _pronounce(key))


@lru_cache(maxsize=CACHE_SIZE)
def _pronounce(key: str) -> tuple[Part, ...]:
    """Parts of a lower-cased word (see count_syllables) with their sounds"""
    phones = _look_up(TITLES.get(key, key))
    if phones is not None:
        return (Part(0, len(key), phones),)
    if key.endswith("'s") and len(key) > 2:
        *parts, last = _pronounce(key[:-2]) or (Part(0, 0, ""),)
        return (*parts, Part(last.start, len(_plain(key)), _add_s(last.phones)))
    plain = _plain(key)
    if key.endswith(("èd", "éd")) and (read := _pronounce(plain)):
        # The accent marks an e that is read: fixèd
        phones = read[-1].phones
        if phones[-3:-2] != "0":
            phones = f"{phones.rpartition(' ')[0]} IH0 D"
        return (*read[:-1], read[-1]._replace(phones=phones))
    if plain != key and (phones := _look_up(plain)) is not None:
        return (Part(0, len(plain), phones),)
    parts = []
    for match in WORD_PARTS.finditer(plain):
        start, end = match.span()
        if plain[start - 1 : start].isdigit() or plain[end : end + 1].isdigit():
            continue
        phones = _look_up(match.group())
        found = [Part(start, end, phones)] if phones else _pronounce_run(match.group(), start)
        if any("1" in part.phones for part in found):
            parts = [part._replace(phones=part.phones.replace("1", "2")) for part in parts]
        parts += found
    return tuple(parts)


def _pronounce_run(run: str, start: int) -> list[Part]:
    """Parts of a run of letters missing from the dictionary, two of a compound"""
    parts = _derive(run, start)
    if parts is not None:
        return parts
    word = _full_past(run)
    nuclei = _nuclei(word)
    sounds = read_letters(word, nuclei, _rule_stress(word, nuclei))
    return [Part(start, start + len(run), " ".join(sounds))]


def _derive(run: str, start: int) -> list[Part] | None:
    """Parts of a run of letters by the words of the dictionary it is made of, None for a run the
    spelling rule is to read"""
    word = _full_past(run)
    end = start + len(run)
    if phones := _restore(run):
        return [Part(start, end, phones)]
    if phones := _look_up_form(word):
        return [Part(start, end, phones)]
    if not _nuclei(word):
        return []
    if phones := _look_up_variant(word) or _look_up_old_verb(run):
        return [Part(start, end, phones)]
    if match := PRONOMINAL_ADVERB.fullmatch(word):
        adverb, preposition = (str(_look_up(part)) for part in match.groups())
        middle = start + match.end(1)
        return [Part(start, middle, adverb.replace("1", "2")), Part(middle, end, preposition)]
    best = None
    # The ending of a verb in -ish is no shed: ravished
    splits = 0 if word.endswith("ished") else len(word) - MIN_COMPOUND_PART + 1
    for split in range(MIN_COMPOUND_PART, splits):
        if word[split:] in SUFFIX_WORDS:
            continue
        head, tail = _look_up(word[:split]), _look_up(word[split:])
        size = min(split, len(word) - split)
        if head and tail and (best is None or size > best[0]):
            middle = end - len(word) + split
            best = (size, [Part(start, middle, head), Part(middle, end, tail.replace("1", "2"))])
    return best[1] if best else None


def _full_past(run: str) -> str:
    """A run of letters without its apostrophes, 'd as -ed"""
    return (f"{_past_stem(run)}ed" if run.endswith("'d") else run).replace("'", "")


def _has_free_stress(key: str) -> bool:
    """Whether the stress of a word is not certain: the pronunciations of the dictionary differ in
    it (present), or the spelling rule finds it"""
    word = _plain(key).removesuffix("'s")
    if _look_up(word) is not None:
        return word in _shifting_words()
    return WORD_PARTS.fullmatch(word) is not None and _derive(word, 0) is None


def _look_up_form(word: str) -> str | None:
    """The sounds of a word of the dictionary in the British spelling or with -s, -ed or -ing:
    emphasised, intuitions, furies, envied"""
    for british, american in BRITISH:
        spelling = british.sub(american, word)
        phones = _look_up(spelling) if spelling != word else None
        # One l stands for two after an unstressed vowel only: traveling, but tilling
        if phones and (american != "l" or "0 L" in phones):
            return phones
    if word.endswith("s") and not word.endswith("ss"):
        base = _look_up(word[:-1])
        if base is None and word.endswith("ies"):
            base = _look_up(f"{word[:-3]}y")
        elif base is None and word.endswith("es"):
            base = _look_up(word[:-2])
            if base and word[-3] != "o" and base.split()[-1] not in SIBILANT_PHONES:
                return None
        return _add_s(base) if base else None
    if word.endswith("ed") and not VOWELS.isdisjoint(word[:-2]):
        base = _look_up_stem(word[:-2])
        return _add_ed(base) if base else None
    if word.endswith("ing") and not VOWELS.isdisjoint(word[:-3]):
        stem = word[:-3]
        base = _look_up(stem) if stem.endswith("e") else _look_up_verb(stem)
        if base and SYLLABIC_L.search(stem):
            # Handle, but handling
            base = base.replace(" AH0 L", " L")
        return f"{base} IH0 NG" if base else None
    return None


def _look_up_verb(stem: str) -> str | None:
    """The sounds of the verb of the dictionary before -ing and the old endings: those of its past
    form, for the word itself may be a noun (present)"""
    base = _look_up_stem(stem)
    past = PAST_SOUNDS.sub("", _look_up(f"{stem}ed") or "")
    lengths = {
        len(phones.translate(_NO_PHONES))
        for phones in (base, _look_up(stem))
        if phones is not None
    }
    # Not the name Sayed for say
    return past if past and len(past.translate(_NO_PHONES)) in lengths else base


def _look_up_stem(stem: str) -> str | None:
    """The sounds of the word of the dictionary before -ed: reveng(ed), mason(ed), envi(ed),
    fre(ed)"""
    if stem.endswith("ee"):
        return _look_up(stem)
    if stem.endswith("e"):
        return _look_up(f"{stem}e")
    if stem.endswith("i"):
        return _look_up(f"{stem[:-1]}y")
    base, silent = _look_up(stem), _look_up(f"{stem}e")
    if stem[-1:] == stem[-2:-1]:
        short = _look_up(stem[:-1])
        # The verb revel, not the name Revell
        if stem.endswith("ll") and short and short.translate(_NO_PHONES).endswith("0"):
            return short
        return base or short or silent
    # An unstressed vowel or two letters of a vowel before the ending go with a base without -e
    if base and (base.translate(_NO_PHONES).endswith("0") or LONG_VOWEL.search(stem)):
        return base
    return silent or base


def _look_up_variant(word: str, *, has_prefix: bool = True) -> str | None:
    """The sounds of a word of the dictionary in an old spelling, with -ly or with a prefix,
    has_prefix off for the word after one of LAST_PREFIXES"""
    for old, modern in OLD_SPELLINGS:
        spelling = old.sub(modern, word)
        if spelling == word:
            continue
        if modern == "ed" and (base := _look_up(word[:-1])):
            # Stript is stripped, not striped
            return _add_ed(base)
        # Owest is no past of owes
        phones = _look_up(spelling) or (None if modern == "ssed" else _look_up_form(spelling))
        if phones:
            return phones
    if phones := _look_up_adverb(word):
        return phones
    for prefix, sounds in PREFIXES.items() if has_prefix else ():
        base = word.removeprefix(prefix)
        if MIN_PREFIXED_PART <= len(base) < len(word):
            phones = (
                _look_up(base)
                or _look_up_form(base)
                or _look_up_variant(base, has_prefix=prefix not in LAST_PREFIXES)
            )
            if phones and FRONT_STRESSED.fullmatch(word):
                return f"{sounds.replace('0', '1')} {phones.replace('1', '2')}"
            if phones:
                # One sound for the two letters of immodest
                is_double = prefix in LAST_PREFIXES and base[0] == prefix[-1]
                return f"{sounds.rpartition(' ')[0] if is_double else sounds} {phones}"
    return None


def _look_up_old_verb(run: str) -> str | None:
    """The sounds of a verb of the dictionary with an old ending"""
    for ending, sounds in OLD_VERB_ENDINGS:
        if run.endswith(ending):
            stem = run.removesuffix(ending)
            if len(stem) < MIN_STEM:
                return None
            if stem in SHORT_VERBS:
                base = _look_up(stem)
            else:
                # Love'st
                base = _look_up_verb(stem) or (_look_up(stem) if stem.endswith("e") else None)
            return f"{base} {sounds}" if base else None
    return None


def _look_up_adverb(word: str) -> str | None:
    """The sounds of an adverb in -ly by its adjective: sublimely, tolerably"""
    # The ending -edly has a syllable more than -ed: supposedly
    if len(word) < MIN_STEM + 2 or not word.endswith("ly"):
        return None
    if word.endswith("edly") and word[-5:-4] not in ("t", "d"):
        return None
    for ending, letters, last, sounds in ADVERB_ENDINGS:
        if word.endswith(ending):
            base = _look_up(word.removesuffix(ending) + letters)
            if base and base.endswith(last):
                return base.removesuffix(last) + sounds
    word = word[:-2]
    base = _look_up(word) or _look_up_form(word) or _look_up_variant(word)
    return base and f"{base.removesuffix(' L')} L IY0"


def _restore(run: str) -> str | None:
    """The sounds of a word of the dictionary written with an apostrophe for a vowel, without the
    vowel: confin'd, heav'n, pow'r"""
    place = run.find("'")
    if place < 0:
        return None
    if run.startswith("o'er") and len(run) > 4:
        if rest := _look_up(run[4:]) or _restore(run[4:]):
            return f"AO2 R {rest}"
        over = _look_up(f"over{run[4:]}") or _restore(f"over{run[4:]}")
        return f"AO2 R {over.partition(' ER0 ')[2]}" if over else None
    if run.endswith("e'er"):
        head, tail = run[:-4], "EH1 R"
        if not head:
            return tail
        if len(head) > 2 and head.endswith("so"):
            head, tail = head[:-2], "S OW0 EH1 R"
        first_part = _look_up(head) or _look_up(f"{head}e")
        return f"{first_part.replace('1', '0')} {tail}" if first_part else None
    if run.endswith("y'd") and (phones := _look_up(f"{_past_stem(run)}ed")):
        return phones
    for vowel in "eio":
        word = run.replace("'", vowel, 1).replace("'", "")
        phones = _look_up(word) or ""
        sounds = phones.split()
        letters = align(word, [_BARE.get(sound, sound) for sound in sounds]) if sounds else None
        if letters is None:
            continue
        first = sum(map(len, letters[:place]))
        own = sounds[first : first + len(letters[place])]
        before, after = sounds[:first], sounds[first + len(own) :]
        if any(sound[-1] == "1" for sound in own):
            # A vowel that is left out has no stress: more'n is no moreen, but pray'r is prayer
            if run[place - 1] in VOWELS and "0" not in phones and "2" not in phones:
                return phones
            continue
        left = [sound for sound in own if not sound[-1].isdigit()]
        if own and own[-1].startswith("ER"):
            is_near_vowel = any(sound[-1].isdigit() for sound in before[-1:] + after[:1])
            left.append("R" if is_near_vowel else own[-1])
        return " ".join([*before, *left, *after])
    return None


def _past_stem(run: str) -> str:
    """A past form with 'd without its ending, a y after a consonant as i: descri(ed), lov(ed)"""
    if run.endswith("y'd") and run[-4:-3] not in VOWELS:
        return f"{run[:-3]}i"
    if run.endswith("e'd") and run[-4:-3] != "e":
        return run[:-3]
    return run[:-2]


def _plain(key: str) -> str:
    """A word without diacritics"""
    if key.isascii():
        return key
    return "".join(
        char for char in unicodedata.normalize("NFKD", key) if not unicodedata.combining(char)
    )


def _add_s(phones: str) -> str:
    """The sounds of a word with -s or the possessive, a syllable after a sibilant"""
    if not phones.translate(_NO_PHONES):
        return phones
    last = phones.split()[-1]
    if last in SIBILANT_PHONES:
        return f"{phones} IH0 Z"
    return f"{phones} {'S' if last in VOICELESS_PHONES else 'Z'}"


def _add_ed(phones: str) -> str:
    """The sounds of a word with -ed or 'd, a syllable after t and d"""
    last = phones.split()[-1]
    if last in ("T", "D"):
        return f"{phones} IH0 D"
    return f"{phones} {'T' if last in VOICELESS_PHONES | {'CH', 'SH'} else 'D'}"


def _look_up(word: str) -> str | None:
    """The first pronunciation of a word in the dictionary, with a primary stress"""
    phones = _cmudict().get(word)
    if phones is None or "1" in phones:
        return phones
    if "2" in phones:
        return phones.replace("2", "1", 1)
    # The vowel of a word without stress (the, and) stays reduced
    return phones.replace("0", "1", 1).replace("AH1", "AX1")


@lru_cache(maxsize=CACHE_SIZE)
def _divide(key: str) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """Syllables of a lower-cased word as they are written, with their sounds"""
    return _divide_parts(key, _pronounce(key))


def _divide_parts(key: str, parts: Iterable[Part]) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """Syllables of the parts of a lower-cased word; a part that is not read by its letters is
    written whole with its first syllable"""
    plain = _plain(key)
    text = key if len(key) == len(plain) else plain
    is_title = key.removesuffix("'s") in TITLES
    syllables: list[tuple[str, tuple[str, ...]]] = []
    for part in parts:
        if not part.phones.translate(_NO_PHONES):
            continue
        for start, end, sounds, letters in _split(plain, part, is_title):
            places = [i for i in range(start, end) if plain[i] in ascii_lowercase]
            word = "".join(plain[i] for i in places)
            cuts = _cut_sounds(sounds, word, letters)
            begins = _cut_letters(sounds, word, letters, cuts)
            borders = [start, *(places[i] for i in begins), end]
            if text[borders[-2] - 1 : end] == "'s":
                # fox-'s
                borders[-2] -= 1
            written = [text[i:j].strip(PART_MARKS) for i, j in pairwise(borders)]
            written += [""] * (len(cuts) + 1 - len(written))
            heard = [tuple(sounds[i:j]) for i, j in pairwise((0, *cuts, len(sounds)))]
            syllables += zip(written, heard, strict=True)
    return tuple(syllables)


def _split(plain: str, part: Part, is_title: bool) -> list[Run]:
    """The runs of a part between its hyphens with the sounds of their letters; one run if a run
    has no vowel. A title is not read by its letters"""
    sounds = part.phones.split()
    if is_title:
        return [Run(part.start, part.end, sounds, None)]
    word = "".join(char for char in plain[part.start : part.end] if char in ascii_lowercase)
    letters = align(word, [_BARE.get(sound, sound) for sound in sounds])
    whole = [Run(part.start, part.end, sounds, letters)]
    hyphens = [index for index in range(part.start, part.end) if plain[index] == "-"]
    if letters is None or not hyphens:
        return whole
    runs = []
    n_letters = n_sounds = 0
    for start, end in pairwise((part.start, *hyphens, part.end)):
        size = sum(char in ascii_lowercase for char in plain[start:end])
        own = letters[n_letters : n_letters + size]
        heard = sounds[n_sounds : n_sounds + sum(map(len, own))]
        runs.append(Run(start, end, heard, own))
        n_letters += size
        n_sounds += len(heard)
    return runs if all(any(sound[-1].isdigit() for sound in run.sounds) for run in runs) else whole


def _cut_sounds(sounds: list[str], word: str, letters: list[tuple[str, ...]] | None) -> list[int]:
    """The sounds that begin the syllables of a word but for the first one - see syllabify"""
    owners = [i for i, own in enumerate(letters or ()) for _ in own]
    vowels = [i for i, sound in enumerate(sounds) if sound[-1].isdigit()]
    cuts = []
    for vowel, following in pairwise(vowels):
        cut = following
        while cut - 1 > vowel and " ".join(sounds[cut - 1 : following]) in ONSETS:
            if cut < following:
                # dis-play, but un-der-stand
                if sounds[cut - 1] == "S" and cut - 2 == vowel and sounds[vowel][:2] != "ER":
                    break
                # A silent e between the consonants: hope-less, but re-view
                if (
                    owners
                    and (sounds[cut] != "Y" or word[owners[cut]] == "y")
                    and "e" in word[owners[cut - 1] + 1 : owners[cut]]
                ):
                    break
            cut -= 1
        if cut == vowel + 1 < following and sounds[vowel] in CHECKED_VOWELS:
            # The a of father and the vowels of near and cure are long
            is_long = (sounds[vowel][:2] == "AA" and owners and word[owners[vowel]] == "a") or (
                sounds[vowel][:2] in ("IH", "UH") and sounds[cut] == "R"
            )
            cut += not is_long
        cuts.append(cut)
    return cuts


def _cut_letters(
    sounds: list[str], word: str, letters: list[tuple[str, ...]] | None, cuts: list[int]
) -> list[int]:
    """The letters that begin the syllables of a word but for the first one; none when a syllable
    has no letter of its own"""
    if letters is None:
        return []
    owners = [i for i, own in enumerate(letters) for _ in own]
    begins: list[int] = []
    start = 0
    for cut in cuts:
        before, sound = sounds[cut - 1], sounds[cut]
        begin = owners[cut]
        if owners[cut - 1] == begin:
            # The x of two syllables: ex-tra
            begin += 1
        elif (sound == "Y" and word[begin] != "y") or (
            word[begin] in VOWELS and sound not in ("W", "Y")
        ):
            begin = _first_vowel_letter(word, letters, begin, start)
            if begin == owners[cut] and not letters[begin - 1]:
                # bot-tle, fi-re
                begin -= (word[begin - 1], sound[:2]) in (("l", "AH"), ("r", "ER"))
            elif before in ("SH", "ZH") and word[begin] in "iu" and word[begin - 1] in "tcs":
                # na-tion, mea-sure
                begin -= 1
            if before[:2] == "ER" and word[begin - 2 : begin] == "rh":
                # diar-rhe-a
                begin -= 1
            if before[:2] == "ER" and sound[-1] != "0" and word[begin - 1] == "r":
                # di-rec-tor
                begin -= begin - 1 > start
            elif before[:2] == "AW" and word[begin - 1 : begin + 1] == "ou":
                # hou-r
                begin += 1
        elif word[begin - 1 : begin + 1] in ("kn", "wr") and not letters[begin - 1]:
            # un-known, re-write
            begin -= 1
        # A syllable without a letter of its own: the w of BMW
        if not start < begin < len(word):
            return []
        # The letters of a doubled consonant part: hap-py
        if word[owners[cut]] in VOWELS:
            begin -= begin - 2 >= start and word[begin - 1] == word[begin - 2] not in VOWELS
        elif word[begin + 1 : begin + 2] == word[begin] and not letters[begin + 1]:
            begin += 1
        elif (
            begin - 2 >= start
            and word[begin - 1] == word[begin - 2]
            and before != "S"
            and f"{before} {sound}" in ONSETS
        ):
            # ap-pli-cant
            begin -= 1
        begins.append(begin)
        start = begin
    return begins


def _first_vowel_letter(word: str, letters: list[tuple[str, ...]], begin: int, start: int) -> int:
    """The first of the vowel letters that spell one vowel: cof-fee, dan-ger-ous, pi-ous"""
    first = begin
    while (
        first - 1 > start
        and word[first - 1] in VOWELS
        and not letters[first - 1]
        and letters[first - 2] != ("ER",)
    ):
        first -= 1
    if word[first - 1] not in VOWELS:
        return first
    return begin - (first < begin and word[begin - 1 : begin + 1] in ("ou", "io", "ee"))


@load_once
def _cmudict() -> dict[str, str]:
    """The first pronunciations of the dictionary by word"""
    return {word: phones for word, phones in _read_cmudict() if not word.endswith(")")}


@load_once
def _full_forms() -> dict[str, str]:
    """The other pronunciations of the words of the dictionary that have a syllable more after the
    same stressed vowel: temperate, desperate, beloved"""
    forms: dict[str, str] = {}
    for word, first, phones in _read_variants():
        if "1" in first:
            head = first[: first.index("1") + 1]
            n_vowels = len(first.translate(_NO_PHONES))
            if phones.startswith(head) and len(phones.translate(_NO_PHONES)) > n_vowels:
                forms.setdefault(word, phones)
    return forms


@load_once
def _shifting_words() -> frozenset[str]:
    """The words of the dictionary with another pronunciation of as many syllables stressed on
    another one: present, content"""
    patterns = (
        (word, first.translate(_NO_PHONES), phones.translate(_NO_PHONES))
        for word, first, phones in _read_variants()
    )
    return frozenset(
        word
        for word, first, other in patterns
        if len(first) == len(other) and first.find("1") != other.find("1")
    )


def _read_variants() -> Iterator[tuple[str, str, str]]:
    """The other pronunciations of the words of the dictionary, each after the word and its first
    one"""
    first = _cmudict()
    for variant, phones in _read_cmudict():
        word, _, number = variant.partition("(")
        if number:
            yield word, first[word], phones


def _read_cmudict() -> Iterator[tuple[str, str]]:
    """The lines of the dictionary: a word, for its other pronunciations with their number in
    brackets, and the sounds"""
    with gzip.open(CMUDICT_FILE, "rt", encoding="utf-8") as file:
        for line in file:
            word, _, phones = line.partition(" ")
            yield word, phones.partition("#")[0].rstrip()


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
    # vacuity
    if left == "u" and rest in ("ity", "ities"):
        return True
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
