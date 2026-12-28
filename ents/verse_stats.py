from __future__ import annotations

import re
import string
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import accumulate, groupby, pairwise
from math import inf, nan
from typing import TYPE_CHECKING, NamedTuple

from anyts.constants import MESSAGES
from anyts.stats import Stats
from anyts.utils import (
    BLANK_LINE,
    LINE_BREAK,
    check_word,
    is_document,
    safe_divide,
    source_type_error,
)

from .constants import (
    RHYME_WINDOW,
    VERSE_CLAUSULAS,
    VERSE_MAX_COSTS,
    VERSE_MAX_LINE_FEET,
    VERSE_METERS,
    VERSE_MIN_FEET,
    VERSE_NEAR_VOWELS,
    VERSE_PROCLITICS,
    VERSE_RHYMES,
    VERSE_STATS_DESC,
    VERSE_STROPHES,
    VERSE_WEAK_WORDS,
    VOWEL_SOUNDS,
)
from .exceptions import SourceError
from .phon_stats import _hear
from .syllables import (
    CACHE_SIZE,
    VOWELS,
    Part,
    _divide_parts,
    _full_forms,
    _has_free_stress,
    _key,
    _plain,
    _pronounce,
    _stresses,
)
from .utils import _ENGLISH

if TYPE_CHECKING:
    from anyseg import Document

ACUTE = "\u0301"
# Sounds after the vowel of a rhyme that an imperfect one does not tell apart
SOFT_SOUNDS = str.maketrans("zðɪ", "sθə")
LETTER = re.compile(r"[^\W\d_]")
# A roman numeral of a part of a poem on a line of its own: II, IV., (VII)
ROMAN_NUMERAL = re.compile(r"\(?[IVXLCDM]+[.)]?")
# A word, the elided article apart from the next one: th'eternal
WORD_PATTERN = re.compile(
    r"[Tt][Hh]['’](?=[^\W\d_])|(?:['’‘](?=[^\W\d_]))?[^\W\d_]+(?:['’][^\W\d_]+)*['’]?"
)
# Words without a syllable, read as one with a word next to them: th' expense, 't is, there 's
SILENT_WORDS = frozenset({"th'", "'t", "'s", "'m", "'d", "'ll", "'re", "'ve"})
# A pause, after which a foot may be inverted
PAUSE = re.compile(r"[,;:.!?()—–\"“”]|--")
PATTERN_STRESSED = "+"
PATTERN_UNSTRESSED = "-"
# Mark of two syllables read as one
ELISION = "‿"
# Kinds of a syllable by its stress in the word: an article, a word without stress, a word
# stressed on an ictus alone, a word of one syllable, the primary stress of a longer word and of
# a weak one, the secondary stress, an unstressed syllable next to a stressed one and apart from it,
# a syllable of a word whose stress is not certain
ARTICLE, PROCLITIC, WEAK, SINGLE, PRIMARY, WEAK_PRIMARY, SECONDARY, NEXT, APART, FREE = range(10)
STRESSED_KINDS = frozenset({SINGLE, PRIMARY, SECONDARY})
WEAK_KINDS = frozenset({WEAK, WEAK_PRIMARY, FREE})
# Costs of a syllable of a kind on an ictus and off it
ICTUS_COSTS = (2.5, 0.8, 0.8, 0.0, 0.0, 0.3, 0.3, 2.0, 1.0, 0.0)
WEAK_COSTS = (0.0, 0.0, 0.0, 1.0, 4.0, 2.0, 1.0, 0.0, 0.0, 0.2)
# Costs of the syllables before the first ictus, between two and after the last one by meter
UPBEAT_COSTS = {
    "iambic": {1: 0.0, 0: 2.5, 2: 2.5},
    "trochaic": {0: 0.0, 1: 2.5},
    "anapestic": {2: 0.0, 1: 0.4, 0: 1.5, 3: 5.0},
    "dactylic": {0: 0.0, 1: 1.0, 2: 1.5},
    "amphibrachic": {1: 0.0, 0: 1.0, 2: 1.0},
}
GAP_COSTS = {
    2: {1: 0.0, 2: 2.5, 0: 4.0, 3: 6.0},
    3: {2: 0.0, 1: 1.5, 0: 5.0, 3: 5.0},
}
ENDING_COSTS = {
    "iambic": {0: 0.0, 1: 1.0, 2: 2.2},
    "trochaic": {0: 0.0, 1: 0.0, 2: 2.2},
    "anapestic": {0: 0.0, 1: 0.5, 2: 2.4},
    "dactylic": {2: 0.0, 1: 0.5, 0: 0.5},
    "amphibrachic": {1: 0.0, 0: 1.5, 2: 2.4},
}
# A stressed syllable after the last ictus
LATE_STRESS_COST = 4.0
ELISION_COST = 0.7
# The farthest next ictus in syllables, those read as one included
MAX_GAP = 5
# An inverted foot at the start of an iambic line, after a pause and elsewhere
INVERSION_COSTS = (1.2, 2.0, 3.5)
# An elision in an inverted foot at the start of a line
INVERSION_ELISION_COST = 1.5
# A line of another number of feet than the lines of its place in the stanzas
FEET_COST = 2.0
FEET_SHARE = 2 / 3
MAX_LINE_COST = 20.0
# The rhyme of the sonnets, . for a line that rhymes with none of the lines given by a letter
SONNET_SCHEMES = {
    "Shakespearean sonnet": "ababcdcdefefgg",
    "Spenserian sonnet": "ababbcbccdcdee",
    "Petrarchan sonnet": "abbaabba......",
}
# The fewest lines of a scheme that may miss a rhyme, and the most lines without one
MIN_LONG_SCHEME = 6
MAX_MISSED_LINES = 2
# Schemes with lines without a rhyme of their own, and one that other octaves with a missed rhyme
# look like
EXACT_SCHEMES = frozenset({"-a-a-a", "-a-a-b-b", "ababcdcd"})
# The least shares of the lines of heroic couplets that rhyme with a line next to them and that
# stand in pairs, not in triplets, and the largest share of the rhymed lines of blank verse
MIN_COUPLETS = 0.8
MIN_PAIRS = 0.5
MAX_BLANK_RHYMED = 0.2
# The fewest lines of heroic couplets and of blank verse
MIN_FORM_LINES = 6

Costs = Mapping[int, float]


class _Reading(NamedTuple):
    """
    A word as the verse reads it

    Attributes:
        kinds (tuple[int]): Kind of every syllable
        joins (frozenset[int]): Syllables that may be read as one with the next one
        written (tuple[str]): Written syllables
        sounds (tuple[tuple[str, ...], ...]): Sounds of the syllables
        joins_next (bool): Whether the last syllable joins a vowel of the next word
    """

    kinds: tuple[int, ...]
    joins: frozenset[int]
    written: tuple[str, ...]
    sounds: tuple[tuple[str, ...], ...]
    joins_next: bool


class _Scansion(NamedTuple):
    """
    A line fitted to a meter

    Attributes:
        cost (float): Cost of the departures from the meter
        ictuses (tuple[int]): Syllables on the strong places of the meter
        elisions (tuple[int]): Syllables read as one with the next one
        n_deviations (int): Feet that differ from the meter
    """

    cost: float
    ictuses: tuple[int, ...]
    elisions: tuple[int, ...]
    n_deviations: int


class _State(NamedTuple):
    """
    An ictus of a line on the way of a meter

    Attributes:
        ictus (int): Syllable of the ictus
        number (int): Its number from one, 0 when the number of feet is free
        inverts (int): Whether an inverted foot may follow: 1 at the start of the line,
            2 after two ictuses in a row, else 0
    """

    ictus: int
    number: int
    inverts: int


class _Way(NamedTuple):
    """
    The best way of a meter to an ictus of a line

    Attributes:
        cost (float): Cost of the syllables up to the ictus
        before (_State|None): The ictus before
        elisions (list[int]): Elisions since that ictus
        n_deviations (int): Feet that differ from the meter
    """

    cost: float
    before: _State | None
    elisions: list[int]
    n_deviations: int


class _Ending(NamedTuple):
    """The rhyming end of a line: the vowel of the last ictus, whether it is unstressed in its word,
    the sounds after it and its letters"""

    vowel: str
    is_weak: bool
    rest: tuple[str, ...]
    letters: str


@dataclass(slots=True)
class _Line:
    """Line of verse: its words with their places in it and first syllables, its syllables and the
    pauses before them"""

    text: str
    stanza: int
    words: list[tuple[int, str, int]] = field(default_factory=list)
    kinds: list[int] = field(default_factory=list)
    joins: list[int] = field(default_factory=list)
    pauses: set[int] = field(default_factory=set)
    written: list[str] = field(default_factory=list)
    sounds: list[tuple[str, ...]] = field(default_factory=list)


class VerseStats(Stats):
    """
    Class for computing the verse statistics of a text

    Description:
        Stanzas are separated by blank lines. The syllables and the stresses of
        the words are those of the pronouncing dictionary (ents.syllables), and
        every line is fitted to a meter at the smallest cost of its departures:
        a stressed syllable off an ictus, an unstressed one on it, a missing or
        an extra syllable, two syllables read as one (heav'n). The meter is the
        one of VERSE_METERS that fits the text best, None when a foot costs more
        than VERSE_MAX_COSTS, as in free verse and in prose, the lines are longer
        than VERSE_MAX_LINE_FEET feet or the text has less than VERSE_MIN_FEET.
        A line rhymes from the vowel of its last ictus on with a line at most
        RHYME_WINDOW lines away; a perfect rhyme has the same sounds, an
        imperfect one the same letters (love - prove) or close sounds. A text
        without English words gives n_lines 0, the meter None and nan shares

    References:
        Tarlinskaja M. English Verse: Theory and History. The Hague: Mouton, 1976
        Reddy S., Knight K. Unsupervised Discovery of Rhyme Schemes. ACL, 2011
        https://aclanthology.org/P11-2014

    Example:
        >>> from ents import VerseStats
        >>> text = '''Shall I compare thee to a summer's day?
        ... Thou art more lovely and more temperate:
        ... Rough winds do shake the darling buds of May,
        ... And summer's lease hath all too short a date.'''
        >>> vs = VerseStats(text)
        >>> vs.meter, vs.n_feet, vs.p_pyrrhics, vs.rhyme_schemes, vs.strophes
        ('iambic', 5, 0.1, ('ABAB',), ('elegiac stanza',))
        >>> vs.patterns[0], vs.syllables[0]
        ('-+-+---+-+', ('shall', 'i', 'com', 'pare', 'thee', 'to', 'a', 'sum', "mer's", 'day'))
        >>> print(vs.accentuate())
        Shall Í compáre thee to a súmmer's dáy?
        Thou árt more lóvely and more témperáte:
        Róugh wínds do sháke the dárling búds of Máy,
        And súmmer's léase hath áll too shórt a dáte.

    Arguments:
        source (str|Document): Data source (a string or a Document)

    Attributes:
        lines (tuple[str]): Lines with English words
        stanzas (tuple[tuple[str, ...], ...]): Lines by stanza
        n_lines (int): Number of lines
        n_stanzas (int): Number of stanzas
        meter (str|None): Meter - iambic, trochaic, anapestic, dactylic, amphibrachic or None
        n_feet (int|None): Most common number of feet of a line, None without a meter
        c_feet (dict[int, int]): Distribution of the lines by the number of feet
        p_deviations (float): Share of the feet that depart from the meter: an inverted foot,
            a missing or an extra syllable; nan without a meter
        p_pyrrhics (float): Share of the ictuses on a syllable without a stress
        stress_profile (tuple[float, ...]): Share of the stressed ictuses by their number in
            the line
        syllables (tuple[tuple[str, ...], ...]): Syllables of every line as the verse reads
            them, two read as one marked with ‿ (heav‿en)
        stresses (tuple[tuple[int, ...], ...]): Indices of the stressed syllables of every line
            in syllables, from zero
        patterns (tuple[str, ...]): Patterns of the lines of + (a stressed syllable) and -
            (an unstressed one)
        c_clausulas (dict[str, int]): Distribution of the endings of the lines by type
        p_masculine (float): Share of masculine endings, with the last ictus on the last syllable
        p_feminine (float): Share of feminine endings, with a syllable after the last ictus
        p_dactylic (float): Share of dactylic endings, with two syllables after it
        c_stressed_vowels (dict[str, int]): Distribution of the vowels of the stressed syllables
        mean_line_len (float): Mean length of a line in syllables
        rhyme_schemes (tuple[str, ...]): Rhyme schemes of the stanzas, - for an unrhymed line
        p_rhymed (float): Share of the rhymed lines
        c_rhymes (dict[str, int]): Distribution of the rhymed lines by the kind of the rhyme:
            perfect, imperfect
        strophes (tuple[str|None, ...]): Names of the stanzas: quatrain, ballad stanza, rhyme
            royal, Spenserian stanza... (VERSE_STROPHES)
        form (str|None): Form of the poem: Shakespearean sonnet, Petrarchan sonnet, Spenserian
            sonnet, terza rima, heroic couplets, blank verse, the strophe of all its stanzas

    Methods:
        describe: Reading of a statistic by its scale, None for every statistic
        get_stats: Getting the computed verse statistics
        to_dataframe: Getting the statistics as a table of one row
        print_stats: Printing the computed verse statistics with descriptions
        by_parts: Getting the statistics of every stanza
        accentuate: Getting the text with the stresses marked

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words
    """

    language = _ENGLISH

    stats_desc = VERSE_STATS_DESC
    # A line of verse is no line or sentence of a document, a stanza is a paragraph
    part_kinds = ("paragraphs",)

    def __init__(self, source: str | Document):
        if is_document(source):
            text = source.text
        elif isinstance(source, str):
            text = source
        else:
            raise source_type_error(source, messages=self.messages)
        if not LETTER.search(text):
            raise SourceError(self.messages["no_words"])
        lines = _parse_lines(text)
        self._lines = lines
        self.lines = tuple(line.text for line in lines)
        stanzas = [
            list(own) for _, own in groupby(range(len(lines)), lambda number: lines[number].stanza)
        ]
        self.stanzas = tuple(tuple(self.lines[number] for number in own) for own in stanzas)
        self.n_lines = len(lines)
        self.n_stanzas = len(stanzas)

        meter, scansions = _fit_meter(lines)
        feet = Counter(len(scansion.ictuses) for scansion in scansions)
        n_feet = sum(len(scansion.ictuses) for scansion in scansions)
        cost = sum(scansion.cost for scansion in scansions)
        is_metrical = (
            VERSE_MIN_FEET <= n_feet <= VERSE_MAX_LINE_FEET * len(lines)
            and cost <= VERSE_MAX_COSTS[VERSE_METERS[meter][0]] * n_feet
        )
        self.meter = meter if is_metrical else None
        self.c_feet = dict(sorted(feet.items())) if is_metrical else {}
        self.n_feet = feet.most_common(1)[0][0] if is_metrical else None
        self.p_deviations = (
            sum(scansion.n_deviations for scansion in scansions) / n_feet if is_metrical else nan
        )

        stressed = [
            _stressed(line, scansion) for line, scansion in zip(lines, scansions, strict=True)
        ]
        self._stressed = stressed
        ictuses = Counter(
            number for scansion in scansions for number in range(len(scansion.ictuses))
        )
        hits = Counter(
            number
            for scansion, own in zip(scansions, stressed, strict=True)
            for number, syllable in enumerate(scansion.ictuses)
            if syllable in own
        )
        self.p_pyrrhics = (n_feet - hits.total()) / n_feet if is_metrical else nan
        self.stress_profile = (
            tuple(hits[number] / ictuses[number] for number in sorted(ictuses))
            if is_metrical
            else ()
        )
        read = [
            _join_syllables(line, scansion, own)
            for line, scansion, own in zip(lines, scansions, stressed, strict=True)
        ]
        self.syllables = tuple(syllables for syllables, _ in read)
        self.stresses = tuple(stresses for _, stresses in read)
        self.patterns = tuple(
            "".join(
                PATTERN_STRESSED if index in stresses else PATTERN_UNSTRESSED
                for index in range(len(syllables))
            )
            for syllables, stresses in read
        )
        self.mean_line_len = safe_divide(
            sum(len(syllables) for syllables in self.syllables), len(lines), default=nan
        )

        clausulas = Counter(
            VERSE_CLAUSULAS[min(_tail(line, scansion), len(VERSE_CLAUSULAS) - 1)]
            for line, scansion in zip(lines, scansions, strict=True)
        )
        self.c_clausulas = {name: clausulas[name] for name in VERSE_CLAUSULAS if clausulas[name]}
        self.p_masculine, self.p_feminine, self.p_dactylic = (
            safe_divide(clausulas[name], len(lines), default=nan) for name in VERSE_CLAUSULAS[:3]
        )
        vowels = Counter(
            next(sound for sound in line.sounds[syllable] if sound in VOWEL_SOUNDS)
            for line, own in zip(lines, stressed, strict=True)
            for syllable in own
        )
        self.c_stressed_vowels = dict(vowels.most_common())

        endings = [
            _ending(line, scansion) for line, scansion in zip(lines, scansions, strict=True)
        ]
        groups, kinds = _rhyme_groups(endings)
        labels = _scheme_labels(groups)
        self.rhyme_schemes = tuple("".join(labels[number] for number in own) for own in stanzas)
        rhymes = Counter(kind for kind in kinds if kind is not None)
        self.c_rhymes = {name: rhymes[name] for name in VERSE_RHYMES if rhymes[name]}
        self.p_rhymed = safe_divide(rhymes.total(), len(lines), default=nan)
        sizes = [len(scansion.ictuses) for scansion in scansions]
        self.strophes = tuple(
            _strophe(
                self.meter, [sizes[number] for number in own], [groups[number] for number in own]
            )
            for own in stanzas
        )
        self.form = _form(self, groups)

    def accentuate(self) -> str:
        """
        Getting the text with the stresses marked

        Description:
            An acute accent (U+0301) is put after the vowel letter of every stressed
            syllable. Only the lines with words are returned (as in lines), the
            stanzas separated by a blank line

        Returns:
            str: Text with the stresses
        """
        stanzas: dict[int, list[str]] = {}
        for line, stressed in zip(self._lines, self._stressed, strict=True):
            words = [
                (start, word, [index - first for index in stressed if index >= first])
                for start, word, first in line.words
            ]
            stanzas.setdefault(line.stanza, []).append(_accentuate(line.text, words))
        return "\n\n".join("\n".join(lines) for lines in stanzas.values())


@lru_cache(maxsize=CACHE_SIZE)
def _read_word(word: str) -> _Reading:
    """A word as the pronunciations are looked up with the kinds of its syllables and its elisions"""
    if word in SILENT_WORDS:
        return _Reading((), frozenset(), (), (), False)
    key = word if word in VERSE_PROCLITICS or word in VERSE_WEAK_WORDS else word.strip("'")
    # The verse reads our in one syllable
    full = "AW1 R" if key == "our" else _full_forms().get(key)
    syllables = _divide_parts(key, (Part(0, len(key), full),) if full else _pronounce(key))
    marks = "".join(phone[-1] for _, own in syllables for phone in own if phone[-1].isdigit())
    is_weak = key in VERSE_PROCLITICS or key in VERSE_WEAK_WORDS
    kinds = []
    for index, mark in enumerate(marks):
        if len(marks) == 1:
            kind = SINGLE
            if key in ("a", "an", "the"):
                kind = ARTICLE
            elif is_weak:
                kind = PROCLITIC if key in VERSE_PROCLITICS else WEAK
        elif mark == "1":
            kind = WEAK_PRIMARY if is_weak else PRIMARY
        elif mark == "2":
            kind = SECONDARY
        else:
            kind = NEXT if {"1", "2"} & {*marks[max(index - 1, 0) : index + 2]} else APART
        kinds.append(kind)
    if len(kinds) == 2 and not is_weak and _has_free_stress(key):
        kinds = [FREE, FREE]
    phones = [own for _, own in syllables]
    joins = {
        index
        for index, (first, second) in enumerate(pairwise(phones))
        if marks[index + 1] == "0"
        and (_joins(first, second, marks[index] == "0") or (full and index >= marks.index("1")))
    }
    ends_open = bool(phones) and phones[-1][-1][-1].isdigit()
    return _Reading(
        tuple(kinds),
        frozenset(joins),
        tuple(written for written, _ in syllables),
        _hear(syllables),
        ends_open and (marks[-1] == "0" or (is_weak and phones[-1][-1][:2] in ("AX", "IY", "UW"))),
    )


def _joins(first: Sequence[str], second: Sequence[str], is_unstressed: bool) -> bool:
    """Whether the verse may read an unstressed syllable as one with the syllable before it: pow-er,
    glo-ri-ous, gen-er-al, heav-en"""
    opens = second[0][-1].isdigit()
    vowel = next(phone for phone in second if phone[-1].isdigit())
    if first[-1][-1].isdigit() and opens:
        return True
    if is_unstressed:
        own = next(phone for phone in first if phone[-1].isdigit())
        return own[:2] in ("AH", "ER", "IH") and (
            second[0] in ("L", "M", "N", "R")
            or (opens and (first[-1] in ("L", "M", "N", "R") or own[:2] == "ER"))
        )
    return (
        vowel[:2] in ("AH", "ER", "IH")
        and (second[-1] in ("L", "N", "R", "T") or second[-1][:2] == "ER")
        and (
            (opens and first[-1] in ("DH", "L", "R", "V"))
            or (first[-1][-1].isdigit() and second[0] in ("DH", "R", "V"))
        )
    )


def _parse_lines(text: str) -> list[_Line]:
    """The lines of a text with their words and syllables"""
    lines = []
    for number, stanza in enumerate(split_stanzas(text)):
        for line_text in stanza:
            line = _Line(line_text, number)
            position = 0
            joins_next = False
            for match in WORD_PATTERN.finditer(line_text):
                reading = _read_word(_key(match.group()))
                size = len(line.kinds)
                if not reading.kinds:
                    continue
                if not size or PAUSE.search(line_text, position, match.start()):
                    line.pauses.add(size)
                elif joins_next and (
                    reading.sounds[0][0] in VOWEL_SOUNDS
                    or (reading.sounds[0][0] == "h" and reading.kinds[0] in (PROCLITIC, WEAK))
                ):
                    line.joins.append(size - 1)
                line.words.append((match.start(), match.group(), size))
                line.kinds += reading.kinds
                line.joins += [size + index for index in sorted(reading.joins)]
                line.written += reading.written
                line.sounds += reading.sounds
                joins_next = reading.joins_next
                position = match.end()
            lines.append(line)
    return lines


def split_stanzas(text: str) -> list[list[str]]:
    """
    Dividing a text into stanzas and lines

    Description:
        Stanzas are separated by blank lines; lines without English words (asterisks) and
        roman numerals of the parts of a poem are left out. The text is normalized to NFC

    Arguments:
        text (str): Text of a poem

    Returns:
        list[list[str]]: Lines by stanza

    Raises:
        SourceTypeError: If the text is not a string
    """
    check_word(text, "text", message=MESSAGES["text_type"])
    stanzas = []
    for block in BLANK_LINE.split(unicodedata.normalize("NFC", text).strip()):
        lines = [line.strip() for line in LINE_BREAK.split(block)]
        lines = [
            line
            for line in lines
            if not ROMAN_NUMERAL.fullmatch(line)
            and any(_read_word(_key(match.group())).kinds for match in WORD_PATTERN.finditer(line))
        ]
        if lines:
            stanzas.append(lines)
    return stanzas


def _cheapest(costs: Costs, size: int, n_joins: int) -> tuple[float, int]:
    """The cheapest number of elisions among a number of syllables and its cost"""
    return min(
        (costs.get(size - n, inf) + ELISION_COST * n, n) for n in range(min(n_joins, size) + 1)
    )


def _fit(line: _Line, meter: str, n_feet: int | None = None) -> _Scansion:
    """
    Fitting a line to a meter

    Description:
        The ictuses are the syllables that make the sum of the costs the
        smallest: of the syllables before the first one, between two and after
        the last one, of the elisions, of a weak syllable on an ictus and
        a stressed one off it. A line of an iambic meter may begin with an
        inverted foot, an ictus and two weak syllables, or have one after two
        ictuses in a row. With n_feet a line of another number of feet costs
        FEET_COST more
    """
    kinds, joins = line.kinds, frozenset(line.joins)
    size = len(kinds)
    on = [ICTUS_COSTS[kind] for kind in kinds]
    off = [0.0, *accumulate(WEAK_COSTS[kind] for kind in kinds)]
    foot, _ = VERSE_METERS[meter]
    gaps, is_iambic = GAP_COSTS[foot], meter == "iambic"
    ways: list[dict[_State, _Way]] = [{} for _ in kinds]

    def add(state: _State, way: _Way) -> None:
        own = ways[state.ictus]
        if state not in own or way.cost < own[state].cost:
            own[state] = way

    for first in range(min(size, MAX_GAP)):
        own = [index for index in range(first) if index in joins]
        cost, n = _cheapest(UPBEAT_COSTS[meter], first, len(own))
        if cost < inf:
            add(
                _State(first, int(n_feet is not None), int(is_iambic and first == 0)),
                _Way(
                    cost + off[first] + on[first],
                    None,
                    own[:n],
                    int(UPBEAT_COSTS[meter][first - n] > 0),
                ),
            )
    for last in range(size):
        for state, way in ways[last].items():
            for ictus in range(last + 1, min(size, last + 1 + MAX_GAP)):
                own = [index for index in range(last, ictus) if index in joins]
                cost, n = _cheapest(gaps, ictus - last - 1, len(own))
                between = ictus - last - 1 - n
                is_irregular = between != foot - 1
                if state.inverts and between == 2:
                    is_irregular = False
                    cost -= gaps[2]
                    if state.inverts == 1:
                        cost += (
                            INVERSION_COSTS[0]
                            - UPBEAT_COSTS[meter][0]
                            + INVERSION_ELISION_COST * n
                        )
                    else:
                        cost += INVERSION_COSTS[1 if last in line.pauses else 2] - gaps[0]
                add(
                    _State(
                        ictus,
                        0 if n_feet is None else min(state.number, n_feet) + 1,
                        2 if is_iambic and between == 0 else 0,
                    ),
                    _Way(
                        way.cost + cost + off[ictus] - off[last + 1] + on[ictus],
                        state,
                        own[:n],
                        way.n_deviations + is_irregular,
                    ),
                )
    best = _Way(inf, None, [], 0)
    for last in range(max(0, size - MAX_GAP), size):
        own = [index for index in range(last, size) if index in joins]
        ending, n = _cheapest(ENDING_COSTS[meter], size - last - 1, len(own))
        ending += off[size] - off[last + 1]
        ending += LATE_STRESS_COST * any(kind in (SINGLE, PRIMARY) for kind in kinds[last + 1 :])
        for state, way in ways[last].items():
            cost = way.cost + ending + FEET_COST * (state.number != (n_feet or 0))
            if cost < best.cost:
                best = _Way(cost, state, own[:n], way.n_deviations)
    ictuses: list[int] = []
    elisions = best.elisions[::-1]
    before = best.before
    while before is not None:
        ictuses.append(before.ictus)
        way = ways[before.ictus][before]
        elisions += reversed(way.elisions)
        before = way.before
    return _Scansion(best.cost, tuple(ictuses[::-1]), tuple(elisions[::-1]), best.n_deviations)


def _fit_meter(lines: Sequence[_Line]) -> tuple[str, list[_Scansion]]:
    """The meter that fits the lines at the smallest cost, and the lines fitted to it and to the
    number of feet of their place in the stanzas"""
    fitted = {meter: [_fit(line, meter) for line in lines] for meter in VERSE_METERS}
    meter = min(
        fitted, key=lambda name: sum(min(scan.cost, MAX_LINE_COST) for scan in fitted[name])
    )
    scansions = fitted[meter]
    sizes = Counter(line.stanza for line in lines)
    places = []
    index = 0
    for number, line in enumerate(lines):
        index = index + 1 if number and lines[number - 1].stanza == line.stanza else 0
        places.append((sizes[line.stanza], index))
    by_place: dict[tuple[int, int], Counter[int]] = defaultdict(Counter)
    for place, scansion in zip(places, scansions, strict=True):
        by_place[place][len(scansion.ictuses)] += 1
    total = Counter(len(scansion.ictuses) for scansion in scansions)
    result = []
    for line, place, scansion in zip(lines, places, scansions, strict=True):
        counts = by_place[place] if by_place[place].total() > 2 else total
        n_feet, count = counts.most_common(1)[0]
        if len(scansion.ictuses) != n_feet and count > FEET_SHARE * counts.total():
            scansion = _fit(line, meter, n_feet)
        result.append(scansion)
    return meter, result


def _ending(line: _Line, scansion: _Scansion) -> _Ending:
    """The rhyming end of a line"""
    last = scansion.ictuses[-1]
    sounds = [sound for own in line.sounds[last:] for sound in own]
    place = next(index for index, sound in enumerate(sounds) if sound in VOWEL_SOUNDS)
    if sounds[place] in ("aɪ", "aʊ", "ɔɪ") and sounds[place + 1 : place + 3] == ["ə", "r"]:
        # The dictionary has fire in two syllables and lyre in one
        del sounds[place + 1]
    if sounds[-1] == "n" and sounds[-2] not in VOWEL_SOUNDS and sounds[-2] != "r":
        # heav'n as heaven
        sounds.insert(-1, "ə")
    first, *others = ("".join(filter(str.isalpha, own)) for own in line.written[last:])
    start = _vowel_letter(first, line.sounds[last]) or 0
    return _Ending(
        sounds[place],
        line.kinds[last] in (NEXT, APART),
        tuple(sounds[place + 1 :]),
        first[start:] + "".join(others),
    )


def _vowel_letter(syllable: str, sounds: Sequence[str]) -> int | None:
    """Place of the first letter of the vowel in a syllable: not the y of yes, nor the u of quick,
    guess, build and suite"""
    place = next((index for index, letter in enumerate(syllable) if letter in VOWELS), None)
    if place is None or syllable[place + 1 : place + 2] not in {*VOWELS}:
        return place
    before = syllable[:place][-1:]
    is_silent = syllable[place] == "u" and (
        before == "q"
        or (before in ("b", "g") and "u" not in sounds)
        or (before == "s" and "w" in sounds)
    )
    return place + (is_silent or (syllable[place] == "y" and not before))


def _rhyme(first: _Ending, second: _Ending) -> str | None:
    """
    Kind of the rhyme of two lines

    Description:
        A perfect rhyme has the same sounds from the vowel of the last ictus on.
        An imperfect one has the same letters (love - prove) or, before the same
        sounds, two vowels of VERSE_NEAR_VOWELS (heaven - given), or an
        unstressed y with the vowel of eye (symmetry)
    """
    if first.rest == second.rest and first.vowel == second.vowel:
        return VERSE_RHYMES[0]
    if _soften(first.rest) == _soften(second.rest):
        if first.vowel == second.vowel:
            return VERSE_RHYMES[1]
        pair = frozenset((first.vowel, second.vowel))
        if pair in VERSE_NEAR_VOWELS or (
            pair == {"i", "aɪ"} and (first if first.vowel == "i" else second).is_weak
        ):
            return VERSE_RHYMES[1]
    if first.letters == second.letters:
        return VERSE_RHYMES[1]
    return None


def _soften(sounds: Sequence[str]) -> str:
    """The sounds after the vowel of a rhyme without the difference of is and kiss"""
    return "".join(sounds).translate(SOFT_SOUNDS)


def _rhyme_groups(endings: Sequence[_Ending]) -> tuple[list[int | None], list[str | None]]:
    """The group of the rhyming lines of every line and the kind of its rhyme: a line rhymes with
    the nearest one of the RHYME_WINDOW lines before it, a line without a perfect rhyme imperfectly
    with the nearest one around it"""
    size = len(endings)
    mates: list[list[int]] = [[] for _ in range(size)]
    kinds: list[str | None] = [None] * size
    perfect, imperfect = VERSE_RHYMES
    for number, ending in enumerate(endings):
        for other in range(number - 1, max(-1, number - 1 - RHYME_WINDOW), -1):
            if _rhyme(ending, endings[other]) == perfect:
                mates[other].append(number)
                mates[number].append(other)
                kinds[number] = kinds[other] = perfect
                break
    for number, ending in enumerate(endings):
        if kinds[number] == perfect:
            continue
        near = range(max(0, number - RHYME_WINDOW), min(size, number + RHYME_WINDOW + 1))
        for other in sorted(near, key=lambda index: abs(index - number)):
            if other != number and _rhyme(ending, endings[other]):
                mates[other].append(number)
                mates[number].append(other)
                kinds[number] = imperfect
                kinds[other] = kinds[other] or imperfect
                break
    groups: list[int | None] = [None] * size
    n_groups = 0
    for number in range(size):
        if groups[number] is None and mates[number]:
            queue = [number]
            while queue:
                line = queue.pop()
                if groups[line] is None:
                    groups[line] = n_groups
                    queue += mates[line]
            n_groups += 1
    return groups, kinds


def _stressed(line: _Line, scansion: _Scansion) -> list[int]:
    """Stressed syllables of a line: those of the words with a stress of their own, the weak words
    on an ictus and the last ictus"""
    ictuses = set(scansion.ictuses)
    return [
        index
        for index, kind in enumerate(line.kinds)
        if kind in STRESSED_KINDS
        or (index in ictuses and (kind in WEAK_KINDS or index == scansion.ictuses[-1]))
    ]


def _join_syllables(
    line: _Line, scansion: _Scansion, stressed: Sequence[int]
) -> tuple[tuple[str, ...], tuple[int, ...]]:
    """The syllables of a line with those read as one joined, and the stressed ones among them"""
    syllables: list[str] = []
    stresses: list[int] = []
    for index, syllable in enumerate(line.written):
        if index and index - 1 in scansion.elisions:
            syllables[-1] += ELISION + syllable
        else:
            syllables.append(syllable)
        if index in stressed and (not stresses or stresses[-1] != len(syllables) - 1):
            stresses.append(len(syllables) - 1)
    return tuple(syllables), tuple(stresses)


def _tail(line: _Line, scansion: _Scansion) -> int:
    """Number of the syllables of a line after its last ictus"""
    last = scansion.ictuses[-1]
    return len(line.kinds) - last - 1 - sum(index >= last for index in scansion.elisions)


def _scheme_labels(groups: Sequence[int | None]) -> list[str]:
    """
    Letters of the rhyme groups in the order of appearance, - for an unrhymed line

    Description:
        When the 26 letters run out, the letter of the group that ended first
        is taken again
    """
    last_lines = {group: number for number, group in enumerate(groups) if group is not None}
    letters: dict[int, str] = {}
    used: dict[str, int] = {}
    labels = []
    for group in groups:
        if group is None:
            labels.append("-")
            continue
        if group not in letters:
            free = [letter for letter in string.ascii_uppercase if letter not in used]
            letters[group] = free[0] if free else min(used, key=lambda key: last_lines[used[key]])
            used[letters[group]] = group
        labels.append(letters[group])
    return labels


def _relabel(groups: Sequence[int | None]) -> str:
    """Scheme of lines in lower case, from a in the order of their appearance; - for a line that
    rhymes with none of them"""
    counts = Counter(groups)
    letters: dict[int, str] = {}
    scheme = []
    for group in groups:
        if group is None or counts[group] < 2:
            scheme.append("-")
            continue
        scheme.append(letters.setdefault(group, string.ascii_lowercase[len(letters) % 26]))
    return "".join(scheme)


def _agrees(scheme: str, pattern: str) -> bool:
    """Whether the rhymes of a long scheme are those of a pattern, one or two lines without a rhyme"""
    if len(scheme) != len(pattern) or scheme.count("-") > MAX_MISSED_LINES:
        return False
    pairs = {(own, other) for own, other in zip(scheme, pattern, strict=True) if own != "-"}
    named = {own: other for own, other in pairs if other != "."}
    free = {own for own, other in pairs if other == "."}
    n_named = sum(other != "." for _, other in pairs)
    return len(named) == len({*named.values()}) == n_named and not free & named.keys()


def _strophe(meter: str | None, sizes: Sequence[int], groups: Sequence[int | None]) -> str | None:
    """Name of a stanza by its meter, the feet of its lines and its rhyme (VERSE_STROPHES), that of
    a long one also with a rhyme missed"""
    scheme = _relabel(groups)
    named = []
    for name, (own_meter, feet, schemes) in VERSE_STROPHES.items():
        if isinstance(feet, int):
            feet = (feet,) * len(sizes)
        if own_meter in (None, meter) and (
            feet is None or (meter is not None and feet == tuple(sizes))
        ):
            named.append((name, schemes))
    for name, schemes in named:
        if scheme in schemes:
            return name
    if len(scheme) >= MIN_LONG_SCHEME:
        for name, schemes in named:
            if any(_agrees(scheme, own) for own in schemes if own not in EXACT_SCHEMES):
                return name
    return None


def _form(verse: VerseStats, groups: Sequence[int | None]) -> str | None:
    """
    Form of a poem

    Description:
        A sonnet has 14 lines of iambic pentameter, one of the three kinds by
        its scheme. The iambic pentameter is also of the heroic couplets, four
        in five of the lines rhymed with a line next to them and half of them
        in pairs, and of the blank verse, at most a fifth of the lines rhymed
        (from MIN_FORM_LINES lines on). Terza rima is ABA BCB CDC. Otherwise
        the strophe of all the stanzas, None for different ones
    """
    size = verse.n_lines
    strophe = verse.strophes[0] if len(set(verse.strophes)) == 1 else None
    if verse.meter == "iambic" and verse.c_feet.get(5, 0) >= FEET_SHARE * size:
        if size == 14:
            scheme = _relabel(groups)
            for name, pattern in SONNET_SCHEMES.items():
                if _agrees(scheme, pattern):
                    return name
        if size >= MIN_FORM_LINES:
            runs = [len([*run]) for group, run in groupby(groups) if group is not None]
            if (
                sum(run for run in runs if run > 1) >= MIN_COUPLETS * size
                and sum(run for run in runs if run % 2 == 0) >= MIN_PAIRS * size
                # AABBA has the shares of the couplets
                and strophe != "quintain"
            ):
                return "heroic couplets"
            if verse.p_rhymed <= MAX_BLANK_RHYMED:
                return "blank verse"
    if size >= 7 and all(
        groups[number] is not None
        and groups[number] == groups[number + 2]
        and groups[number + 1] == groups[number + 3]
        and groups[number + 1] not in groups[: number + 1]
        for number in range(0, size - 3, 3)
    ):
        return "terza rima"
    return strophe


def _accentuate(text: str, words: Sequence[tuple[int, str, Sequence[int]]]) -> str:
    """A text with an acute accent after the vowel of the given syllables of its words, each with
    its place"""
    pieces = []
    position = 0
    for first, written, stressed in words:
        # The letters as the syllables have them, without diacritics and ligatures, by their places
        letters = [
            (letter, place)
            for place, char in enumerate(written, first)
            for letter in _plain(_key(char))
        ]
        word = "".join(letter for letter, _ in letters)
        end = 0
        reading = _read_word(_key(written))
        for index, (syllable, sounds) in enumerate(
            zip(reading.written, reading.sounds, strict=True)
        ):
            start = word.find(_plain(syllable), end) if syllable else -1
            if start < 0:
                break
            end = start + len(syllable)
            if index not in stressed:
                continue
            vowel = _vowel_letter(word[start:end], sounds)
            if vowel is not None:
                place = letters[start + vowel][1]
                if ACUTE not in unicodedata.normalize("NFD", text[place]):
                    pieces.append(text[position : place + 1] + ACUTE)
                    position = place + 1
    pieces.append(text[position:])
    return "".join(pieces)


def accentuate(text: str) -> str:
    """
    Marking the stresses in a text by the pronouncing dictionary

    Description:
        An acute accent (U+0301) is put after the vowel letter of the stressed
        syllable of every word (word_stress), the words that the verse leaves
        without a stress (VERSE_PROCLITICS) unmarked. The meter is not taken
        into account, as VerseStats.accentuate does

    Arguments:
        text (str): Text

    Returns:
        str: Text with the stresses

    Raises:
        SourceTypeError: If the text is not a string
    """
    check_word(text, "text", message=MESSAGES["text_type"])
    text = unicodedata.normalize("NFC", text)
    words = []
    for match in WORD_PATTERN.finditer(text):
        word = match.group().lower().replace("’", "'")
        marks = _stresses(_key(word))
        if word not in VERSE_PROCLITICS and marks:
            words.append((match.start(), match.group(), [marks.rfind("1")]))
    return _accentuate(text, words)


def detect_meter(text: str) -> str | None:
    """
    Detecting the meter of a poem

    Arguments:
        text (str): Text of the poem

    Returns:
        str|None: Meter - iambic, trochaic, anapestic, dactylic, amphibrachic; None if no meter
            fits the text

    Raises:
        SourceTypeError: If the text is not a string
        SourceError: If the text has no words
    """
    check_word(text, "text", message=MESSAGES["text_type"])
    return VerseStats(text).meter


def rhyme_scheme(text: str) -> str:
    """
    Detecting the rhyme scheme of a poem

    Arguments:
        text (str): Text of the poem

    Returns:
        str: Schemes of the stanzas separated by a space, - for an unrhymed line: ABAB, -A-A, AABB CC

    Raises:
        SourceTypeError: If the text is not a string
        SourceError: If the text has no words
    """
    check_word(text, "text", message=MESSAGES["text_type"])
    return " ".join(VerseStats(text).rhyme_schemes)
