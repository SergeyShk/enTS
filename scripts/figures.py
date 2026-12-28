"""
The pipeline figure of enTS for the README and the documentation

The figure docs/img/pipeline.svg is drawn from the real output of the package on a short
text, so after a change of the package it only needs to be drawn again.

Usage:
    uv run python scripts/figures.py
"""

from pathlib import Path
from typing import NamedTuple

from anyseg import Document

from ents import (
    BasicStats,
    CohesionStats,
    DiversityStats,
    LexicalStats,
    MorphStats,
    PhonStats,
    ReadabilityStats,
    StyleStats,
    SyntaxStats,
    UnadaptedReadabilityStats,
    VerseStats,
    parse_document,
)

FIGURE = Path(__file__).parents[1] / "docs" / "img" / "pipeline.svg"
EXAMPLE = "The cat didn't sleep on the windowsill. Tomorrow the rain will wake it."
FONT = "PT Sans, Source Sans Pro, Arial, sans-serif"
INK, DARK, LIGHT, MUTED, SOFT = "#263238", "#2e7d32", "#66bb6a", "#78909c", "#e8f5e9"
WIDTH = 900
# The height an arc of the tree gains for every word between the head and the dependent
ARC_STEP = 30

STEPS = (
    "1. Text - a string or an anySeg document",
    "2. anySeg splits the text into sentences and tokens",
    "3. enMorph splits the contractions and gives the lemma, part of speech and features in context",
    "4. enSyntax builds the dependency tree - for the syntax and the cohesion",
    "5. Statistics classes on the anyTS core with the English layer: "
    "syllables and stress, lists of words, rules",
    "6. Result",
)
POS = {
    "DET": "det.",
    "NOUN": "noun",
    "VERB": "verb",
    "AUX": "aux.",
    "PART": "part.",
    "ADP": "prep.",
    "PRON": "pron.",
    "PUNCT": "punct.",
}
RELATIONS = {
    "det": "determiner",
    "nsubj": "subject",
    "aux": "auxiliary",
    "advmod": "negation",
    "case": "preposition",
    "obl": "adverbial",
    "obl:unmarked": "adverbial",
    "obj": "object",
    "punct": "punct.",
}
OUTPUTS = (
    "get_stats(), describe()",
    "by_parts(): per part of the text",
    "ents stats and ents report",
    "corpus measures and plots",
)


class Word(NamedTuple):
    """A word of the text with the place of its head among the words"""

    form: str
    lemma: str
    pos: str
    relation: str
    head: int | None


def width(value: str, size: float) -> float:
    return len(value) * size * 0.52 + 6


def text(
    x: float,
    y: float,
    value: str,
    size: float = 16,
    color: str = INK,
    bold: bool = False,
    anchor: str = "middle",
) -> str:
    weight = ' font-weight="bold"' if bold else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}"{weight} '
        f'text-anchor="{anchor}">{value}</text>'
    )


def heading(y: float, step: int) -> str:
    return text(20, y, STEPS[step - 1], 14, DARK, True, "start")


def arrow(x: float, y: float, size: float = 6, color: str = LIGHT) -> str:
    return (
        f'<path d="M{x - size:.1f} {y - 1.6 * size:.1f}L{x + size:.1f} {y - 1.6 * size:.1f}'
        f'L{x:.1f} {y:.1f}Z" fill="{color}"/>'
    )


def box(x: float, y: float, w: float, h: float, fill: str = SOFT, stroke: str = DARK) -> str:
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="1.5"/>'
    )


def values() -> list[tuple[str, str]]:
    """One value of each class on the text of the example"""
    basic, verse = BasicStats(EXAMPLE), VerseStats(EXAMPLE)
    return [
        ("BasicStats", f"words: {basic.n_words}, syllables: {basic.n_syllables}"),
        (
            "ReadabilityStats",
            f"reading ease: {ReadabilityStats(EXAMPLE).flesch_reading_ease:.0f}",
        ),
        (
            "UnadaptedReadabilityStats",
            f"Gulpease: {UnadaptedReadabilityStats(EXAMPLE).gulpease:.0f}",
        ),
        ("DiversityStats", f"TTR: {DiversityStats(EXAMPLE).ttr:.2f}"),
        ("PhonStats", f"share of vowels: {PhonStats(EXAMPLE).p_vowels:.2f}"),
        ("VerseStats", f"lines: {verse.n_lines}, meter: {verse.meter or 'none'}"),
        ("StyleStats", f"water content, %: {StyleStats(EXAMPLE).water:.0f}"),
        ("MorphStats", f"nouns: {MorphStats(EXAMPLE).get_stats()['pos']['NOUN']}"),
        ("LexicalStats", f"share in the top 1000: {LexicalStats(EXAMPLE).p_top1000:.2f}"),
        ("SyntaxStats", f"tree depth: {SyntaxStats(EXAMPLE).tree_depth:.0f}"),
        ("CohesionStats", f"share of pronouns: {CohesionStats(EXAMPLE).p_pronouns:.2f}"),
    ]


def read_words(document: Document) -> list[Word]:
    words: list[Word] = []
    for sentence in document.sentences:
        first = len(words)
        words.extend(
            Word(
                word.form,
                word.lemma or "",
                POS[word.upos or ""],
                RELATIONS.get(word.deprel or "", "root"),
                first + word.head - 1 if word.head else None,
            )
            for word in sentence.words
        )
    return words


def layout(words: list[Word]) -> list[float]:
    """Centers of the words spread over the width, each as wide as itself and its labels"""
    widths = [max(width(w.form, 17), width(w.lemma, 12), width(w.pos, 12)) for w in words]
    gap = (WIDTH - 48 - sum(widths)) / (len(words) - 1)
    xs, x = [], 24.0
    for word_width in widths:
        xs.append(x + word_width / 2)
        x += word_width + gap
    return xs


def draw_tokens(document: Document, xs: list[float]) -> list[str]:
    body = []
    for n, sentence in enumerate(document.sentences, 1):
        edges = []
        for token in sentence.tokens:
            x = (xs[token.words[0].index] + xs[token.words[-1].index]) / 2
            w = width(token.text, 17) + 2
            body += [box(x - w / 2, 106, w, 28, "white", LIGHT), text(x, 126, token.text, 17)]
            edges += [x - w / 2, x + w / 2]
        left, right = edges[0] - 4, edges[-1] + 4
        body.append(
            f'<path d="M{left:.1f} 142L{left:.1f} 148L{right:.1f} 148L{right:.1f} 142" '
            f'fill="none" stroke="{MUTED}" stroke-width="1.5"/>'
        )
        body.append(text((left + right) / 2, 164, f"sentence {n}", 12, MUTED))
    return body


def draw_tree(words: list[Word], xs: list[float], base: float, highest: int) -> list[str]:
    arcs, labels = [], []
    for i, (word, x) in enumerate(zip(words, xs, strict=True)):
        if word.head is None:
            top = base - 38 - ARC_STEP * highest
            arcs.append(
                f'<path d="M{x:.1f} {top:.1f}L{x:.1f} {base - 18}" stroke="{DARK}" '
                f'stroke-width="2"/>'
            )
            arcs.append(arrow(x, base - 8, 6, DARK))
            labels.append(text(x, top - 6, "root", 12, DARK, True))
            continue
        # The arcs of a side leave the head apart, the longest one closest to its middle
        side = 1 if i > word.head else -1
        longer = [
            j
            for j, other in enumerate(words)
            if other.head == word.head and (j - word.head) * side > (i - word.head) * side
        ]
        x1 = xs[word.head] + side * (10 + 5 * len(longer))
        height = 18 + ARC_STEP * abs(word.head - i)
        top = base - 8 - height
        arcs.append(
            f'<path fill="none" stroke="{LIGHT}" stroke-width="2" '
            f'd="M{x1:.1f} {base - 8}C{x1:.1f} {top:.1f} {x:.1f} {top:.1f} {x:.1f} {base - 16}"/>'
        )
        arcs.append(arrow(x, base - 8))
        middle, y, w = (x1 + x) / 2, top + 0.25 * height + 4, width(word.relation, 11)
        labels.append(
            f'<rect x="{middle - w / 2:.1f}" y="{y - 12:.1f}" width="{w:.1f}" height="16" rx="4" '
            f'fill="white"/>'
        )
        labels.append(text(middle, y, word.relation, 11, DARK))
    return arcs + labels


def draw(document: Document) -> str:
    words = read_words(document)
    xs = layout(words)
    body = [heading(30, 1), text(20, 58, EXAMPLE, 19, anchor="start"), heading(96, 2)]
    body += [*draw_tokens(document, xs), heading(198, 3)]
    for word, x in zip(words, xs, strict=True):
        body.append(text(x, 224, word.form, 17))
        body.append(text(x, 242, word.lemma, 12, MUTED))
        body.append(text(x, 257, word.pos, 12, DARK))
    body.append(heading(292, 4))
    highest = max(abs(word.head - i) for i, word in enumerate(words) if word.head is not None)
    base = 372 + ARC_STEP * highest
    body += draw_tree(words, xs, base, highest)
    body += [text(x, base + 10, w.form, 17, bold=True) for w, x in zip(words, xs, strict=True)]
    y = base + 50
    body.append(heading(y, 5))
    found, columns, w, h = values(), 3, (WIDTH - 60) / 3, 46
    for k, (name, value) in enumerate(found):
        row, column = divmod(k, columns)
        left = 20 + (columns - min(columns, len(found) - row * columns)) * (w + 10) / 2
        bx, by = left + column * (w + 10), y + 14 + row * (h + 10)
        body.append(box(bx, by, w, h))
        body.append(text(bx + 12, by + 20, name, 15, DARK, True, "start"))
        body.append(text(bx + 12, by + 38, value, 13, anchor="start"))
    y += 44 + -(-len(found) // columns) * (h + 10)
    body.append(heading(y, 6))
    w = (WIDTH - 70) / 4
    for k, output in enumerate(OUTPUTS):
        bx = 20 + k * (w + 10)
        body.append(box(bx, y + 14, w, 36, "white"))
        body.append(text(bx + w / 2, y + 37, output, 12.5))
    height = y + 64
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
        f'width="{WIDTH}" height="{height}" font-family="{FONT}" role="img">\n'
        f'<rect width="{WIDTH}" height="{height}" rx="12" fill="white"/>\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


if __name__ == "__main__":
    FIGURE.write_text(draw(parse_document(EXAMPLE)), encoding="utf-8")
