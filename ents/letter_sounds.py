from __future__ import annotations

import gzip
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import NamedTuple

from .utils import _load_once

LETTER_SOUNDS_FILE = Path(__file__).parent / "resources" / "letter_sounds.tsv.gz"
# Vowels of ARPAbet
VOWEL_PHONES = frozenset(
    ("AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW")
)
# Neighbours of a letter in the order in which a rule adds them to its context
NEIGHBOURS = (1, -1, 2, -2, 3, -3, 4, -4)
# Marks of a letter in the rules: no syllable, an unstressed and a stressed syllable
SILENT, UNSTRESSED, STRESSED = "-", "0", "1"
# Costs of the sounds of a letter that the training has not met, and of those that no letter has
RARE_COST = 12.0
ODD_COST = 25.0
MAX_PHONES = 3

Phones = tuple[str, ...]


class LetterSounds(NamedTuple):
    """
    Sounds of the letters of English words

    Attributes:
        costs (dict[str, dict[tuple[str], float]]): Cost of the sounds of every letter, the
            negative logarithm of their share
        rules (dict[str, tuple[str]]): Sounds of a letter by its context: the letter, its mark
            and its neighbours in the order of NEIGHBOURS
    """

    costs: Mapping[str, Mapping[Phones, float]]
    rules: Mapping[str, Phones]


@_load_once
def load_letter_sounds() -> LetterSounds:
    """The table of the letters and their sounds, built by scripts/build_letter_sounds.py"""
    costs: dict[str, dict[Phones, float]] = {}
    rules: dict[str, Phones] = {}
    sounds: dict[str, Phones] = {}
    with gzip.open(LETTER_SOUNDS_FILE, "rt", encoding="utf-8") as file:
        for line in file:
            context, phones, *cost = line.rstrip("\n").split("\t")
            value = sounds.setdefault(phones, tuple(phones.split()))
            if cost:
                costs.setdefault(context, {})[value] = float(cost[0])
            else:
                rules[context] = value
    return LetterSounds(costs, rules)


def context_of(word: str, marks: str, index: int) -> str:
    """The longest context of a letter: the letter, its mark and its neighbours, _ past an end"""
    size = len(word)
    neighbours = (index + shift for shift in NEIGHBOURS)
    return (
        word[index] + marks[index] + "".join(word[i] if 0 <= i < size else "_" for i in neighbours)
    )


def read_letters(word: str, nuclei: Sequence[int], stress: int) -> list[str]:
    """
    Reading a word by its letters

    Description:
        Every letter takes the sounds of the longest context of the rules; the
        letters that start a syllable have one vowel each, the others none. Of
        a doubled consonant one sound is left

    Arguments:
        word (str): Word of the letters a-z
        nuclei (list[int]): Positions of the letters that start its syllables
        stress (int): Stressed syllable

    Returns:
        list[str]: Sounds in ARPAbet, the vowels with their stress
    """
    rules = load_letter_sounds().rules
    marks = [SILENT] * len(word)
    for number, nucleus in enumerate(nuclei):
        marks[nucleus] = STRESSED if number == stress else UNSTRESSED
    sounds: list[str] = []
    for index, mark in enumerate(marks):
        context = context_of(word, "".join(marks), index)
        while context and context not in rules:
            context = context[:-1]
        # A letter of another alphabet has no rule
        for phone in rules.get(context, () if mark == SILENT else ("AH",)):
            if phone in VOWEL_PHONES:
                sounds.append(phone + mark)
            # The r of a vowel with an r: cerebellum
            elif not sounds or (sounds[-1] != phone and (phone != "R" or sounds[-1][:2] != "ER")):
                sounds.append(phone)
    return sounds


def align(
    word: str,
    phones: Sequence[str],
    costs: Mapping[str, Mapping[Phones, float]] | None = None,
    nuclei: frozenset[int] | None = None,
) -> list[Phones] | None:
    """
    Aligning the letters of a word with its sounds

    Description:
        The cheapest way to give every letter from none to MAX_PHONES sounds,
        at most one of them a vowel

    Arguments:
        word (str): Word of the letters a-z
        phones (list[str]): Sounds in ARPAbet without stress
        costs (dict[str, dict[tuple[str], float]]|None): Costs of the sounds by letter,
            those of load_letter_sounds by default
        nuclei (frozenset[int]|None): Positions of the only letters that may have a vowel,
            and must have one

    Returns:
        list[tuple[str]]|None: Sounds of every letter, None when the word is not read by its
            letters (BMW)
    """
    costs = load_letter_sounds().costs if costs is None else costs
    n_phones = len(phones)
    best = {0: 0.0}
    steps: list[dict[int, int]] = []
    for index, letter in enumerate(word):
        current: dict[int, float] = {}
        step: dict[int, int] = {}
        letter_costs = costs.get(letter, {})
        least = n_phones - MAX_PHONES * (len(word) - index - 1)
        for start, cost in best.items():
            for end in range(max(start, least), min(start + MAX_PHONES, n_phones) + 1):
                sounds = tuple(phones[start:end])
                n_vowels = sum(phone in VOWEL_PHONES for phone in sounds)
                if n_vowels > 1 or (nuclei is not None and n_vowels != (index in nuclei)):
                    continue
                price = letter_costs.get(sounds)
                if "ER" in sounds and "r" not in word[index : index + 2]:
                    # a-round, pow-ered
                    price = ODD_COST
                elif price is None:
                    price = RARE_COST if is_usual(letter, sounds) else ODD_COST
                if end not in current or cost + price < current[end]:
                    current[end] = cost + price
                    step[end] = start
        steps.append(step)
        best = current
    if n_phones not in best:
        return None
    letters: list[Phones] = []
    end = n_phones
    for step in reversed(steps):
        start = step[end]
        letters.append(tuple(phones[start:end]))
        end = start
    return letters[::-1]


def is_usual(letter: str, sounds: Phones) -> bool:
    """Whether a letter may spell the sounds: a consonant letter consonants, two of them for some
    letters, a vowel letter a vowel, also after y or w (use, one), and e, l, m, n, r and s a syllabic
    consonant (table, prism, church's)"""
    vowels = [index for index, phone in enumerate(sounds) if phone in VOWEL_PHONES]
    if len(sounds) < 2:
        return not sounds or (letter in "aeiouyw") == bool(vowels) or sounds[0] in ("Y", "W")
    if not vowels:
        return letter in "cqwxz" and len(sounds) == 2
    if vowels == [1] and len(sounds) == 2:
        return letter in "aeiouyw" and sounds[0] in ("Y", "W")
    return (
        len(sounds) == 2
        and sounds[0] in ("AH", "IH")
        and letter in "elmnrs"
        and sounds[1] in "LMNRZ"
    )
