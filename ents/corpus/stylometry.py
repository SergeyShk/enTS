from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from typing import TYPE_CHECKING, cast

from anyts.corpus.stylometry import (
    ZetaScore as ZetaScore,
    delta as delta,
    delta_profiles as delta_profiles,
    frequency_table as frequency_table,
    kilgarriff_chi2 as kilgarriff_chi2,
    mendenhall_curve as mendenhall_curve,
    mendenhall_distance as mendenhall_distance,
    rolling_delta as rolling_delta,
    z_scores as z_scores,
    zeta as zeta,
    zeta_segments as zeta_segments,
)
from anyts.utils import check_words, has_words, is_document, is_punctuation

from ..constants import FUNCTION_UD_POS
from ..exceptions import SourceError
from ..utils import _SEGMENTER, _annotated_copy, _get_morph_analyzer, get_document

if TYPE_CHECKING:
    from anyseg import Document


def function_words_profile(source: Sequence[str] | Document) -> dict[str, float]:
    """
    Computing the profile of the function words - the shares of the function parts of speech

    Description:
        The shares of the parts of speech of FUNCTION_UD_POS among the words
        of the text, the words of a contraction and of a possessive apart (don't -
        do + n't). A Document keeps its own tags, an untagged one and the words
        of a list get the parts of speech of enMorph in context, so the words go
        in the order of the text; punctuation helps the analysis and is not
        counted

    Arguments:
        source (list[str]|Document): Words of the text or Document

    Returns:
        dict[str, float]: Shares by the parts of speech of FUNCTION_UD_POS

    Raises:
        SourceTypeError: If the words are not a list of strings
        SourceError: If there are no words

    Example:
        >>> from ents.corpus import function_words_profile
        >>> profile = function_words_profile("the cat sleeps in the house".split())
        >>> profile["DET"], profile["ADP"]
        (0.3333333333333333, 0.16666666666666666)
    """
    if is_document(source):
        document = get_document(source)
        if not any(document.column("upos")):
            document = _annotated_copy(document)
        tags = [word.upos or "" for word in document.words if has_words(word.form)]
    else:
        items = cast("Sequence[str]", source)
        check_words(items)
        tags = _tag_words([word.form for item in items for word in _SEGMENTER.segment(item).words])
    if not tags:
        raise SourceError("The data source has no words")
    counts = Counter(tags)
    return {pos: counts[pos] / len(tags) for pos in FUNCTION_UD_POS}


def _tag_words(words: Sequence[str]) -> list[str]:
    """Parts of speech of the words that are not punctuation, by enMorph in context; X for a
    word without analyses"""
    analyses = _get_morph_analyzer().analyze_sentence(words)
    return [
        found[0].pos if found else "X"
        for word, found in zip(words, analyses, strict=True)
        if not is_punctuation(word)
    ]
