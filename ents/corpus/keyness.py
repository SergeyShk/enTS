from collections.abc import Callable, Mapping, Sequence
from functools import lru_cache
from typing import cast

import anyts.corpus
from anyts.corpus.keyness import (
    FrequencyReference as FrequencyReference,
    Keyword as Keyword,
    calc_bic as calc_bic,
    calc_chi2 as calc_chi2,
    calc_diff as calc_diff,
    calc_ell as calc_ell,
    calc_log_likelihood as calc_log_likelihood,
    calc_log_ratio as calc_log_ratio,
    calc_odds_ratio as calc_odds_ratio,
    calc_p_value as calc_p_value,
    check_keyness_params as check_keyness_params,
)
from anyts.utils import has_words

from ..datasets.freq_dict import (
    _SAME_LEMMA,
    CORPUS_SIZE,
    WORD_PATTERN,
    FreqDict,
    _without_period,
    lemma_key,
)
from ..exceptions import ParameterError
from ..lexical_stats import _dictionary_lemma
from ..utils import _annotated, _fold, _get_morph_analyzer

# A lemma rarer than this in ipm may be a wrong analysis of a word without context
_RARE_IPM = 1.0


def keyness(
    target: str | Sequence[str] | Sequence[Sequence[str]] | Mapping[str, int],
    reference: Sequence[str]
    | Sequence[Sequence[str]]
    | Mapping[str, float]
    | FreqDict
    | FrequencyReference,
    *,
    measure: str = "log_likelihood",
    min_freq: int = 1,
    positive: bool = True,
    top_n: int | None = None,
    n: int = 1,
    lemmatize: bool = True,
    messages: Mapping[str, str] | None = None,
) -> list[Keyword]:
    """
    Finding the keywords of a target corpus against a reference one

    Description:
        For every word the log-likelihood G² with its p-value (significance)
        and Log Ratio (effect size) are computed, as Gabrielatos and Hardie
        recommend, with the chosen measure score, which sorts the list. The
        measures of significance (G², chi-square, BIC) and ELL, the effect size
        of G², are negative when the word is more frequent in the reference. A zero frequency is
        replaced with 0.5 for %DIFF, Log Ratio and the odds ratio (Hardie 2014)
        A corpus of several texts is a list of their lists of words; with n
        above 1 the keywords are the n-grams of the words of every text, not
        across two texts
        A target text is split into the words of WordsExtractor, analyzed by
        enMorph in the context of its sentences. The reference may be a list of
        words, their frequencies (the size is their sum), FreqDict or a
        FrequencyReference. Against FreqDict the target is to be word forms in
        their case and with the stop words kept, or lemmas with
        lemmatize=False, looked up in lower case as they are; the words not made
        of the letters of WORD_PATTERN are left out, and the word forms go to keys
        by lemma_key, so the keywords are lemmas, some with the label of another
        lemma (Adams - adam). A contraction is two words in a text (do, n't)
        and its first word in a list of words (don't - do). The words of a text,
        or of every list of words, take the lemma of their part of speech by
        enMorph in context (raked the leaves - leaf, he leaves - leave), a proper
        noun and the words of frequencies the key of a word alone (sang - sing), to which the
        rows of the proper nouns go. The reference frequency of a key is its ipm times CORPUS_SIZE;
        a word out of the dictionary gets its least frequency, an upper bound,
        so it may be a positive keyword but never a negative one
        Positive keywords are more frequent in the target corpus, negative ones
        in the reference; min_freq is the least frequency of a word in the
        corpus where it is more frequent

    References:
        https://ucrel.lancs.ac.uk/llwizard.html
        http://eprints.lancs.ac.uk/51449/4/Gabrielatos_Marchi_Keyness.pdf
        http://cass.lancs.ac.uk/log-ratio-an-informal-introduction/

    Arguments:
        target (str|list[str]|list[list[str]]|dict[str, int]): Text of the target
            corpus, its words - one text or a list of texts - or their frequencies;
            word forms against the frequency dictionary
        reference (list[str]|list[list[str]]|dict[str, float]|FreqDict|FrequencyReference):
            Words of the reference corpus - one text or a list of texts, not a
            string - their frequencies, the frequency dictionary or a reference by
            frequencies
        measure (str): Measure of KEYNESS_MEASURES for score and the sorting
        min_freq (int): Minimum frequency of a keyword in its own corpus
        positive (bool): Positive keywords (True) or negative ones (False)
        top_n (int): Number of keywords; None - all of them
        n (int): Length of the n-grams of the words of every text, joined by
            underscores as the n-grams of WordsExtractor; 1 - the words
        lemmatize (bool): Target of word forms, False - of lemmas (only with FreqDict)
        messages (dict[str, str]): Messages of the errors by key; None - MESSAGES of
            the core

    Returns:
        list[Keyword]: Keywords by descending keyness, then by descending
            frequency and alphabetically; words of an undefined measure last

    Raises:
        SourceTypeError: If a corpus is not of the types of its argument, or its words are
            mostly texts holding a space
        ParameterError: If the measure is unknown, top_n or n is below one, or n is above
            one with frequencies, a FrequencyReference or the frequency dictionary
        SourceError: If one of the corpora is empty or shorter than n words
        DatasetNotFoundError: If the frequency dictionary is not downloaded

    Example:
        >>> from ents.corpus import keyness
        >>> target = "the cat sleeps and the cat eats".split()
        >>> reference = "the dog sleeps and the dog eats".split()
        >>> [(k.word, round(k.g2, 2)) for k in keyness(target, reference)]
        [('cat', 2.77)]
    """
    context: dict[tuple[str, ...], tuple[str, ...]] | None = None
    is_text = isinstance(target, str)
    if isinstance(target, str):
        words, tags = _text_words(target, split=isinstance(reference, FreqDict))
        context = {words: tags}
        target = list(words)
    if isinstance(reference, FreqDict):
        check_keyness_params(
            measure=measure,
            min_freq=min_freq,
            top_n=top_n,
            target=target,
            n=n,
            positive=positive,
            messages=messages,
        )
        if n > 1:
            raise ParameterError(
                "The frequency dictionary holds words: the n-grams need the words of both "
                f"corpora, not n={n}"
            )
        if context is None and lemmatize and not isinstance(target, Mapping):
            context = _target_tags(_target_texts(target))
        reference = _frequency_reference(reference, context, lemmatize=lemmatize)
        if not (is_text or _counts_possessive(target)):
            # Such words keep the possessive in them, the dictionary counts it apart
            counts = {key: count for key, count in reference.counts.items() if key != "'s"}
            reference = reference._replace(counts=counts)
    return anyts.corpus.keyness(
        target,
        reference,
        measure=measure,
        min_freq=min_freq,
        positive=positive,
        top_n=top_n,
        n=n,
        messages=messages,
    )


def _text_words(text: str, *, split: bool) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Words of a text with their parts of speech by enMorph in the context of the sentence: the
    tokens of WordsExtractor with the part of speech of their first word, or, split, both words of
    a contraction, as the frequency dictionary counts them"""
    tokens = [token for token in _annotated(text).tokens if has_words(token.text)]
    if split:
        words = [word for token in tokens for word in token.words if has_words(word.form)]
        return tuple(word.form for word in words), tuple(word.upos or "" for word in words)
    return (
        tuple(token.text for token in tokens),
        tuple(token.words[0].upos or "" for token in tokens),
    )


def _counts_possessive(
    target: Mapping[str, int] | Sequence[str] | Sequence[Sequence[str]],
) -> bool:
    """Whether a target has the possessive as a word, as the text and the words of a Document do"""
    texts = (target,) if isinstance(target, Mapping) else _target_texts(target)
    return any(mark in text for text in texts for mark in ("'s", "’s"))


def _target_texts(target: Sequence[str] | Sequence[Sequence[str]]) -> tuple[tuple[str, ...], ...]:
    """Texts of a target, one list of words or a list of texts"""
    if not target or isinstance(target[0], str):
        return (tuple(cast(Sequence[str], target)),)
    return tuple(tuple(text) for text in target)


@lru_cache(maxsize=1)
def _target_tags(texts: tuple[tuple[str, ...], ...]) -> dict[tuple[str, ...], tuple[str, ...]]:
    """Parts of speech of the words of every text of a target by enMorph in the context of the
    text; the last target is kept, so the positive and the negative keywords of one target
    analyze it once"""
    analyzer = _get_morph_analyzer()
    return {
        text: tuple(found[0].pos if found else "" for found in analyzer.analyze_sentence(text))
        for text in texts
    }


def _dictionary_keys(
    tags_of: Mapping[tuple[str, ...], tuple[str, ...]], word_key: Callable[[str], str]
) -> Callable[[Sequence[str]], list[str]]:
    """Keys of the words of a text of the target by their parts of speech in context; a proper
    noun takes the key of the word alone, to which word_ipm brings the rows of proper nouns"""

    def keys(words: Sequence[str]) -> list[str]:
        return [
            word_key(word) if tag == "PROPN" else _dictionary_lemma(word, tag)
            for word, tag in zip(words, tags_of[tuple(words)], strict=True)
        ]

    return keys


def _frequency_reference(
    freq_dict: FreqDict,
    tags_of: Mapping[tuple[str, ...], tuple[str, ...]] | None,
    *,
    lemmatize: bool,
) -> FrequencyReference:
    """The reference corpus of the frequency dictionary, as the docstring of keyness describes it"""
    size = float(CORPUS_SIZE)
    keys = None
    if lemmatize:
        ipms = freq_dict.word_ipm
        key = _word_key(ipms)
        if tags_of is not None:
            keys = _dictionary_keys(tags_of, key)
    else:
        ipms = {lemma: entry.ipm for lemma, entry in freq_dict.entries.items()}
        key = _dictionary_form
    return FrequencyReference(
        {lemma: ipm * size / 1e6 for lemma, ipm in ipms.items()},
        size,
        freq_dict.min_ipm * size / 1e6,
        key,
        _is_dictionary_word,
        keys,
    )


def _word_key(ipms: Mapping[str, float]) -> Callable[[str], str]:
    """The key of a word without its part of speech: lemma_key, or, when the dictionary hardly has
    it (shorter, sang), the most frequent lemma of the other analyses (short, sing); a name and a
    form in -er or -ing with a row of its own (gamer) keep theirs"""

    def key(word: str) -> str:
        lemma = lemma_key(word)
        ipm = ipms.get(lemma, 0)
        if ipm >= _RARE_IPM or (ipm and lemma.endswith(("er", "ing"))):
            return lemma
        analyses = _get_morph_analyzer().analyze(_dictionary_form(word))
        if analyses and analyses[0].pos == "PROPN":
            return lemma
        lemmas = {lemma_key(word, pos=item.pos): None for item in analyses if item.pos != "PROPN"}
        # A plural in -s of two letters is a word of its own (ins)
        return max(
            (lemma, *(item for item in lemmas if len(item) > 2)),
            key=lambda item: ipms.get(item, 0),
        )

    return key


def _is_dictionary_word(word: str) -> bool:
    """Whether a word is made of the letters of the forms the frequency dictionary counts"""
    return WORD_PATTERN.fullmatch(_dictionary_form(word)) is not None


def _dictionary_form(word: str) -> str:
    """A form or a lemma as the frequency dictionary writes it (Mr. - mr, her - she)"""
    form = _without_period(_fold(word))
    return _SAME_LEMMA.get(form, form)
