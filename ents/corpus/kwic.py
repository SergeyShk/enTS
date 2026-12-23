from __future__ import annotations

from typing import TYPE_CHECKING

import anyts.corpus
from anyts.corpus.kwic import (
    Concordance as Concordance,
    format_kwic as format_kwic,
    print_kwic as print_kwic,
)

from ..utils import (
    _OWN_LEMMA,
    _annotated,
    _first_word,
    _get_morph_analyzer,
    iter_text_sents,
    iter_tokens,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from anyseg import Document, Word

# Rarer analyses of a word of the keyword are left out: willing is hardly ever will
_MIN_KEYWORD_PROB = 0.035


def kwic(
    source: str | Document,
    keyword: str,
    *,
    window: int = 5,
    by_lemma: bool = False,
    ignore_case: bool = True,
) -> list[Concordance]:
    """
    Building a KWIC concordance (keyword in context)

    Description:
        The occurrences of a word or a phrase are looked for among the words of
        the text by the word form, ignoring case or not, or by the lemma (cats
        is found by cat); ignoring case, the curly apostrophe is the straight one
        (don't finds don’t). The text and the keyword are split into the tokens
        and the sentences of get_document; punctuation and symbols are not words,
        a contraction is one word (don't is not found by do), and a word is
        compared without the period of an abbreviation, which the end of a
        sentence splits off (U.S. and U.S).
        By lemma, a word of the text matches by its form and its lemma in the
        context of the sentence - of a Document with lemmas by those -, a
        contraction by the lemmas of all its words (don't is found by do and by
        not), and a word of the keyword, which has no context, by its form and
        the lemmas of its analyses, those of the first word of a contraction.
        A phrase does not run across the end of a paragraph or of a sentence
        unless the keyword has one in the same place.
        The context is window words on each side as written, with the
        punctuation between them; whitespace collapses to one space;
        occurrences do not overlap

    Arguments:
        source (str|Document): Text or Document
        keyword (str): Word or phrase
        window (int): Number of words of context on each side
        by_lemma (bool): Compare lemmas instead of word forms
        ignore_case (bool): Ignore case when comparing word forms

    Returns:
        list[Concordance]: Occurrences in the order of the text

    Raises:
        SourceTypeError: If the source is neither a string nor a Document or the keyword
            is not a string
        ParameterError: If the keyword has no words, the window is not an integer or is
            negative, or by_lemma or ignore_case is not a bool

    Example:
        >>> from ents.corpus import kwic
        >>> text = "The cat sleeps. The cats play in the garden, and the cat watches."
        >>> [line.keyword for line in kwic(text, "cat")]
        ['cat', 'cat']
        >>> kwic(text, "the cats", window=2)[0]
        Concordance(start=16, end=24, left='cat sleeps.', keyword='The cats', right='play in')
        >>> [line.keyword for line in kwic(text, "cat", by_lemma=True)]
        ['cat', 'cats', 'cat']
    """
    if by_lemma is True:
        source = _annotated(source)
    return anyts.corpus.kwic(
        source,
        keyword,
        window=window,
        by_lemma=by_lemma,
        ignore_case=ignore_case,
        tokenize=iter_tokens,
        lemmatize=_lemmas,
        fold=_fold,
        sentenize=iter_text_sents,
    )


def _lemmas(form: str, words: Sequence[Word]) -> list[str]:
    """The form of a word with the lemmas of its words in the text, and for a word of the keyword
    with the lemmas of its analyses"""
    if words:
        return [form, *(word.lemma for word in words if word.lemma)]
    if _fold(form) in _OWN_LEMMA:
        return [form]
    first, lemma = _first_word(form)
    if lemma:
        return [form, lemma]
    analyses = _get_morph_analyzer().analyze(first)
    return [form, *(analysis.lemma for analysis in analyses if analysis.prob >= _MIN_KEYWORD_PROB)]


def _fold(form: str) -> str:
    """Lower case with the curly apostrophe as the straight one"""
    return form.lower().replace("’", "'")
