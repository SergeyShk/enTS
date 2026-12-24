"""
Checking VerseStats on the annotation of the Eighteenth-Century Poetry Archive

The editor of ECPA gave every poem of EighteenthCenturyPoetry its kind of foot, metrical pattern
and rhyme scheme. The script counts, on the poems with one kind of foot, those of the same meter
and, among them, those of the same number of feet where all lines of the pattern have it; and
the pairs of neighbouring lines of one rhyme of the scheme that VerseStats joins too, on the
stanzas made of whole schemes.

Usage:
    uv run python scripts/check_scansion.py [DATA_DIR]
"""

import sys
from collections import Counter
from multiprocessing import Pool
from typing import Any

from ents import VerseStats
from ents.datasets import EighteenthCenturyPoetry

FEET = {
    "iamb": "iambic", "trochee": "trochaic", "anapaest": "anapestic", "dactyl": "dactylic",
}  # fmt: skip


def rhyming(labels: tuple[str, ...]) -> list[tuple[int, int]]:
    """Every line of a rhyme with the line of that rhyme before it"""
    pairs, last = [], {}
    for index, label in enumerate(labels):
        if label != "-":
            if label in last:
                pairs.append((last[label], index))
            last[label] = index
    return pairs


def check(record: dict[str, Any]) -> Counter[str]:
    """Counts of a poem"""
    counts: Counter[str] = Counter()
    vs = VerseStats(record["text"])
    feet = [FEET[tag] for tag in record["tags"] if tag in FEET]
    if len(feet) == 1:
        counts["poems", feet[0]] += 1
        if vs.meter == feet[0]:
            counts["meter", feet[0]] += 1
            numbers = {pattern.count("+") for pattern in record["meter"]}
            if len(numbers) == 1:
                counts["feet"] += 1
                counts["same feet"] += numbers == {vs.n_feet}
    size = len(record["rhyme"])
    stanzas = [stanza.split("\n") for stanza in record["text"].split("\n\n")]
    if not size or list(map(len, stanzas)) != list(map(len, vs.rhyme_schemes)):
        return counts
    for scheme in vs.rhyme_schemes:
        if len(scheme) % size:
            continue
        for start in range(0, len(scheme), size):
            for first, second in rhyming(record["rhyme"]):
                counts["pairs"] += 1
                label = scheme[start + second]
                counts["same pairs"] += label != "-" and label == scheme[start + first]
    return counts


def main(*data_dir: str) -> None:
    dataset = EighteenthCenturyPoetry(**({"data_dir": data_dir[0]} if data_dir else {}))
    dataset.download()
    with Pool() as pool:
        counts = sum(pool.imap_unordered(check, dataset, chunksize=20), Counter())
    total = {key: sum(counts[key, foot] for foot in FEET.values()) for key in ("poems", "meter")}
    print(f"{total['poems']} poems, the same meter {total['meter'] / total['poems']:.1%}")
    for foot in FEET.values():
        print(f"  {foot}: {counts['meter', foot]} of {counts['poems', foot]}")
    print(f"the same number of feet: {counts['same feet']} of {counts['feet']}")
    print(f"{counts['pairs']} pairs, found {counts['same pairs'] / counts['pairs']:.1%}")


if __name__ == "__main__":
    main(*sys.argv[1:])
