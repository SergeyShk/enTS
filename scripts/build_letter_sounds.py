"""
Building the table of the letters and their sounds from the CMU Pronouncing Dictionary

The words of the letters a-z take their first pronunciation. Their letters are aligned with
their sounds by the cheapest path (ents.letter_sounds.align), and the costs - the negative
logarithm of the share of the sounds among those of the letter - are counted again from the
alignment, ROUNDS times from the costs of FIRST_SOUNDS. The rules are learned from the words
whose syllables the spelling rule of ents.syllables counts right, with the vowels on the letters
that start them: a rule gives a letter the most frequent sounds of its context (context_of), and
only the contexts met MIN_COUNT times whose sounds differ from those of the shorter context are
kept (the IGTree of Daelemans, van den Bosch and Weijters, 1997).

Usage:
    uv run python scripts/build_letter_sounds.py OUTPUT_FILE

OUTPUT_FILE goes to ents/resources/letter_sounds.tsv.gz.
"""

import gzip
import sys
from collections import Counter, defaultdict
from collections.abc import Mapping
from math import log
from pathlib import Path
from string import ascii_lowercase

from ents.letter_sounds import (
    NEIGHBOURS,
    SILENT,
    STRESSED,
    UNSTRESSED,
    VOWEL_PHONES,
    Phones,
    align,
    context_of,
)
from ents.syllables import _cmudict, _nuclei, _rule_stress

ROUNDS = 4
MIN_COUNT = 2
# Sounds with which the letters start: the usual one, then the others
FIRST_SOUNDS = {
    "b": "B", "c": "K S CH", "d": "D JH T", "f": "F", "g": "G JH F", "h": "HH", "j": "JH Y HH",
    "k": "K", "l": "L", "m": "M", "n": "N NG", "p": "P F", "q": "K", "r": "R", "s": "S SH Z ZH",
    "t": "T SH CH TH DH", "v": "V", "w": "W V", "y": "Y", "z": "Z ZH",
}  # fmt: skip
# In hundredths: the sums of whole numbers are exact, and equal paths stay equal
Costs = Mapping[str, Mapping[Phones, int]]


def first_costs() -> Costs:
    """The costs of the first alignment"""
    costs: dict[str, dict[Phones, int]] = {letter: {(): 150} for letter in ascii_lowercase}
    for letter in "aeiouy":
        costs[letter].update({(vowel,): 100 for vowel in VOWEL_PHONES})
    for letter, sounds in FIRST_SOUNDS.items():
        for number, sound in enumerate(sounds.split()):
            costs[letter][(sound,)] = 100 if number else 10
    costs["x"].update({("K", "S"): 50, ("G", "Z"): 50})
    return costs


def train_costs(words: Mapping[str, Phones], nuclei: Mapping[str, list[int]] | None) -> tuple:
    """The costs of the sounds of every letter and the alignment of the words"""
    costs = first_costs()
    aligned: dict[str, list[Phones]] = {}
    for _ in range(ROUNDS):
        counts: dict[str, Counter[Phones]] = defaultdict(Counter)
        aligned = {}
        for word, phones in words.items():
            only = None if nuclei is None else frozenset(nuclei[word])
            letters = align(word, phones, costs=costs, nuclei=only)
            if letters is None:
                continue
            aligned[word] = letters
            for letter, sounds in zip(word, letters, strict=True):
                counts[letter][sounds] += 1
        costs = {
            letter: {
                sounds: round(-100 * log(count / total))
                for sounds, count in counter.items()
                if count > MIN_COUNT
            }
            for letter, counter in counts.items()
            if (total := counter.total())
        }
    return costs, aligned


def train_rules(aligned: Mapping[str, list[Phones]], nuclei: Mapping[str, list[int]]) -> dict:
    """The sounds of a letter by its context"""
    counts: dict[str, Counter[Phones]] = defaultdict(Counter)
    for word, letters in aligned.items():
        stressed = _rule_stress(word, nuclei[word])
        marks = [SILENT] * len(word)
        for number, nucleus in enumerate(nuclei[word]):
            marks[nucleus] = STRESSED if number == stressed else UNSTRESSED
        for index, sounds in enumerate(letters):
            context = context_of(word, "".join(marks), index)
            for size in range(2, len(NEIGHBOURS) + 3):
                counts[context[:size]][sounds] += 1
    rules: dict[str, Phones] = {}
    for context in sorted(counts, key=lambda item: (len(item), item)):
        sounds, count = counts[context].most_common(1)[0]
        if len(context) > 2:
            if count < MIN_COUNT:
                continue
            shorter = context[:-1]
            while shorter not in rules:
                shorter = shorter[:-1]
            if rules[shorter] == sounds:
                continue
        rules[context] = sounds
    return rules


def build(words: Mapping[str, str]) -> str:
    """The table of the costs and the rules from the pronunciations of the words"""
    sounds = {word: tuple(phones.translate(NO_STRESS).split()) for word, phones in words.items()}
    costs, _ = train_costs(sounds, None)
    nuclei = {word: _nuclei(word) for word in sounds}
    regular = {
        word: phones
        for word, phones in sounds.items()
        if len(nuclei[word]) == sum(phone in VOWEL_PHONES for phone in phones)
    }
    _, aligned = train_costs(regular, nuclei)
    lines = [
        f"{letter}\t{' '.join(phones)}\t{cost}"
        for letter, letter_costs in sorted(costs.items())
        for phones, cost in sorted(letter_costs.items(), key=lambda item: (item[1], item[0]))
    ]
    rules = train_rules(aligned, nuclei)
    lines += [f"{context}\t{' '.join(phones)}" for context, phones in sorted(rules.items())]
    return "\n".join(lines) + "\n"


NO_STRESS = str.maketrans("", "", "012")


def main(output: Path) -> None:
    words = {
        word: phones for word, phones in _cmudict().items() if word.isalpha() and word.isascii()
    }
    table = build(words)
    output.write_bytes(gzip.compress(table.encode(), 9, mtime=0))
    print(f"{output}: {table.count(chr(10))} lines, {output.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
