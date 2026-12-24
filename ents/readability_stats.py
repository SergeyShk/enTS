from __future__ import annotations

from collections.abc import Mapping
from functools import cached_property
from math import floor, isnan, nan
from numbers import Real
from typing import TYPE_CHECKING, Any, ClassVar

import anyts.readability_stats
import anyts.unadapted_readability_stats
from anyts.constants import MESSAGES, SMOG_COMPLEX_SYL_FACTOR
from anyts.diversity_stats import calc_mtld
from anyts.document import document_words
from anyts.readability_stats import (
    calc_automated_readability_index as calc_automated_readability_index,
    calc_coleman_liau_index as calc_coleman_liau_index,
    calc_consensus_grade as calc_consensus_grade,
    calc_flesch_kincaid_grade as calc_flesch_kincaid_grade,
    calc_flesch_reading_ease as calc_flesch_reading_ease,
    calc_gunning_fog_index as calc_gunning_fog_index,
    calc_lix as calc_lix,
    calc_mu_index as calc_mu_index,
    calc_reading_time as calc_reading_time,
    calc_rix as calc_rix,
    calc_smog_index as calc_smog_index,
    flesch_reading_ease_to_grade as flesch_reading_ease_to_grade,
    grade_to_age as grade_to_age,
    scale_level as scale_level,
)
from anyts.unadapted_readability_stats import (
    calc_eflaw as calc_eflaw,
    calc_elf as calc_elf,
    calc_forcast as calc_forcast,
    calc_linsear_write as calc_linsear_write,
    calc_powers_sumner_kearl as calc_powers_sumner_kearl,
    calc_strain_index as calc_strain_index,
    calc_wheeler_smith as calc_wheeler_smith,
)
from anyts.utils import (
    check_integer,
    check_number,
    fold_form,
    is_document,
    is_number,
    safe_divide,
)

from .basic_stats import BasicStats
from .constants import (
    DALE_CHALL_LEVELS,
    GRADE_AGE_LEVELS,
    LEVEL_NORM_BANDS,
    LEVEL_NORMS,
    LEVEL_NORMS_DESC,
    READABILITY_GRADE_STATS,
    READABILITY_STATS_DESC,
)
from .exceptions import ParameterError, UnknownStatError
from .familiar_words import _count_unfamiliar_words
from .utils import _annotated, get_document

if TYPE_CHECKING:
    from anyseg import Document


class ReadabilityStats(anyts.readability_stats.ReadabilityStats):
    """
    Class for computing the readability metrics of a text

    Description:
        The readability formulas of English with the coefficients of their
        authors, LIX and RIX, over the syllables of the CMU Pronouncing
        Dictionary; the original formulas of Dale-Chall (1948) and Spache (1953) over the
        words outside the lists of Edgar Dale (find_unfamiliar_words), for which a string is
        analyzed by enMorph when they are first read; the school stages of the United States
        and the silent reading speed of adults in English

    Example:
        >>> from ents import ReadabilityStats
        >>> text = "There are three kinds of lies: lies, damned lies, and statistics"
        >>> rs = ReadabilityStats(text)
        >>> rs.get_stats()
        {'flesch_reading_ease': 95.68818181818183,
         'flesch_kincaid_grade': 2.6454545454545446,
         'coleman_liau_index': 8.77090909090909,
         'automated_readability_index': 5.90727272727273,
         'smog_index': 8.841846274778883,
         'gunning_fog_index': 8.036363636363637,
         'forcast': 6.363636363636363,
         'linsear_write': 5.5,
         'powers_sumner_kearl': 4.030172727272728,
         'eflaw': 14.0,
         'strain_index': 3.9,
         'elf': 2.0,
         'wheeler_smith': 10.0,
         'dale_chall': 7.053009090909091,
         'spache': 3.9536363636363636,
         'p_unfamiliar_3000': 0.18181818181818182,
         'p_unfamiliar_769': 0.18181818181818182,
         'lix': 20.090909090909093,
         'rix': 1.0,
         'consensus_grade': 6.0,
         'reading_time': 0.046218487394957986}
        >>> rs.describe_level()
        '5th grade'
        >>> rs.describe_grade()
        'middle school, grades 6-8 (11-14 years)'

    Arguments:
        source (str|Document|BasicStats): Data source - a string, a
            Document or a ready BasicStats object to reuse
        sents_extractor (SentsExtractor): Sentence extraction tool
        words_extractor (WordsExtractor): Word extraction tool
        preset (str): Coefficient preset; original, the only one
        filter_nums (bool): Leave out the numbers among the words; None - the class
            attribute filter_nums (True), for ready basic statistics - as in them

    Attributes:
        bs (BasicStats): Basic statistics of the text
        preset (str): Name of the coefficient preset
        coefficients (dict[str, tuple[float, ...]]): Coefficients of the preset, a
            copy that can be changed for one object
        flesch_reading_ease (float): Flesch reading ease
        flesch_kincaid_grade (float): Flesch-Kincaid grade
        coleman_liau_index (float): Coleman-Liau index
        automated_readability_index (float): Automated readability index
        smog_index (float): SMOG index
        gunning_fog_index (float): Gunning fog index
        forcast (float): FORCAST grade
        linsear_write (float): Linsear Write grade
        powers_sumner_kearl (float): Powers-Sumner-Kearl grade
        eflaw (float): McAlpine EFLAW score
        strain_index (float): Strain index
        elf (float): Easy listening formula (ELF)
        wheeler_smith (float): Wheeler-Smith index
        dale_chall (float): Raw score of the Dale-Chall formula; nan, as the next three, for a
            Document without the parts of speech or the lemmas
        spache (float): Grade of the Spache formula
        p_unfamiliar_3000 (float): Share of the words outside the Dale list of 3000 words
        p_unfamiliar_769 (float): Share of the words outside the Dale list of 769 words
        lix (float): LIX readability index
        rix (float): RIX readability index
        mu_index (float): Legibilidad µ of the core for Spanish, outside get_stats
        consensus_grade (float): Consensus grade over the grade formulas and the reading ease
        reading_time (float): Reading time in minutes at 238 words per minute

    Methods:
        reading_ease_to_grade: Years of schooling for a value of the reading ease
        level_scale: Interpretation scale of a metric
        describe_level: Band of the scale of the reading ease, Dale-Chall, LIX or RIX
        describe_grade: School stage and reader age for the consensus grade or a grade formula
        describe: Reading of any metric by its scale, None for a metric without one
        reading_time_by_speed: Reading time at a given speed
        reading_time_by_norm: Reading time aloud and silently by a norm of READING_SPEED_NORMS
        get_stats: Getting the computed readability metrics of the text
        by_parts: Getting the metrics of every sentence, line or paragraph
        print_stats: Printing the computed readability metrics with descriptions

    Raises:
        SourceTypeError: If the source is neither a string, a Document nor a
            BasicStats object, the basic statistics are not those of enTS, or an
            extractor is of another type
        SourceError: If the source has no words or no sentences
        ParameterError: If the coefficient preset is not a string or is unknown, or
            filter_nums is not a bool or differs from the ready basic statistics
    """

    bs: BasicStats
    basic_stats_class = BasicStats
    grade_stats = READABILITY_GRADE_STATS
    stats_desc = READABILITY_STATS_DESC
    level_scales: ClassVar[Mapping[str, tuple[tuple[float, str], ...]]] = {
        **anyts.readability_stats.ReadabilityStats.level_scales,
        "dale_chall": DALE_CHALL_LEVELS,
    }

    @classmethod
    def parts_document(cls, source: str | Document, /, **params: Any) -> Document:
        """The document of parse, a string with the analyses of enMorph in the context of its
        sentences, so that the unfamiliar words of a part are those of the whole text"""
        if isinstance(source, str):
            return _annotated(source)
        return super().parts_document(source, **params)

    def _english(self) -> anyts.unadapted_readability_stats.UnadaptedReadabilityStats:
        """The formulas of other languages of the core over the basic statistics, of which
        the English ones are read"""
        return anyts.unadapted_readability_stats.UnadaptedReadabilityStats(self.bs)

    @property
    def forcast(self) -> float:
        return self._english().forcast

    @property
    def linsear_write(self) -> float:
        return self._english().linsear_write

    @property
    def powers_sumner_kearl(self) -> float:
        return self._english().powers_sumner_kearl

    @property
    def eflaw(self) -> float:
        return self._english().eflaw

    @property
    def strain_index(self) -> float:
        return self._english().strain_index

    @property
    def elf(self) -> float:
        return self._english().elf

    @property
    def wheeler_smith(self) -> float:
        return self._english().wheeler_smith

    @cached_property
    def _unfamiliar_words(self) -> dict[int, tuple[int, int, int]]:
        """Counts of the source of the basic statistics by the list of Dale"""
        found = self.bs._unfamiliar_words
        return _count_unfamiliar_words(found) if isinstance(found, str) else found

    @property
    def dale_chall(self) -> float:
        return calc_dale_chall(*self._unfamiliar_words[3000])

    @property
    def spache(self) -> float:
        return calc_spache(*self._unfamiliar_words[769])

    @property
    def p_unfamiliar_3000(self) -> float:
        n_unfamiliar_words, n_words, _ = self._unfamiliar_words[3000]
        return safe_divide(n_unfamiliar_words, n_words, default=nan)

    @property
    def p_unfamiliar_769(self) -> float:
        n_unfamiliar_words, n_words, _ = self._unfamiliar_words[769]
        return safe_divide(n_unfamiliar_words, n_words, default=nan)


def calc_dale_chall(
    n_unfamiliar_words: int,
    n_words: int,
    n_sents: int,
    *,
    a: float = 0.1579,
    b: float = 0.0496,
    c: float = 3.6365,
) -> float:
    """
    Computing the raw score of the Dale-Chall formula

    Description:
        a * PDW + b * ASL + c with the percentage of the words outside the Dale list
        of 3000 words and the mean sentence length in words. The bands of the score
        (DALE_CHALL_LEVELS) are the grades of the school whose pupils can read the
        text with understanding

    References:
        Dale, E., Chall, J. S. A formula for predicting readability. Educational
            Research Bulletin 27(1), 1948

    Arguments:
        n_unfamiliar_words (int): Number of words outside the list
        n_words (int): Number of words
        n_sents (int): Number of sentences
        a (float): Coefficient a, at the percentage of the unfamiliar words
        b (float): Coefficient b, at the mean sentence length
        c (float): Coefficient c, the constant

    Returns:
        float: Value of the score, nan without words or sentences

    Raises:
        ParameterError: If a count is not an integer or is negative

    Example:
        >>> from ents.readability_stats import calc_dale_chall
        >>> round(calc_dale_chall(5, 100, 5), 2)
        5.42
    """
    counts = {"n_unfamiliar_words": n_unfamiliar_words, "n_words": n_words, "n_sents": n_sents}
    for name, count in counts.items():
        check_integer(count, name)
        if count < 0:
            raise ParameterError(MESSAGES["negative_param"].format(param=name))
    return (
        safe_divide(100 * a * n_unfamiliar_words, n_words, default=nan)
        + safe_divide(b * n_words, n_sents, default=nan)
        + c
    )


def calc_spache(
    n_unfamiliar_words: int,
    n_words: int,
    n_sents: int,
    *,
    a: float = 0.086,
    b: float = 0.141,
    c: float = 0.839,
) -> float:
    """
    Computing the grade of the Spache formula

    Description:
        a * PDW + b * ASL + c with the percentage of the words outside the Dale list
        of 769 words and the mean sentence length in words: the grade of a text for
        the primary grades, 1 to 3

    References:
        Spache, G. A new readability formula for primary-grade reading materials. The
            Elementary School Journal 53(7), 1953

    Arguments:
        n_unfamiliar_words (int): Number of words outside the list
        n_words (int): Number of words
        n_sents (int): Number of sentences
        a (float): Coefficient a, at the percentage of the unfamiliar words
        b (float): Coefficient b, at the mean sentence length
        c (float): Coefficient c, the constant

    Returns:
        float: Value of the grade, nan without words or sentences

    Raises:
        ParameterError: If a count is not an integer or is negative

    Example:
        >>> from ents.readability_stats import calc_spache
        >>> round(calc_spache(5, 100, 10), 2)
        2.68
    """
    return calc_dale_chall(n_unfamiliar_words, n_words, n_sents, a=a, b=b, c=c)


def level_features(source: str | Document) -> dict[str, float]:
    """
    Getting the features of a text that have norms by school stage (LEVEL_NORMS)

    Description:
        Words per sentence, letters per word, the share of the words of three or more
        syllables (the complex words of SMOG), the lexical diversity MTLD and the
        consensus grade, without the numbers, as in the readability formulas. The
        features of a Document are those of its text

    Arguments:
        source (str|Document): Data source - a string or a Document

    Returns:
        dict[str, float]: Features by the keys of LEVEL_NORMS_DESC

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words

    Example:
        >>> from ents.readability_stats import level_features
        >>> features = level_features("The cat sat on the mat. The dog slept in the garden.")
        >>> {stat: round(value, 2) for stat, value in features.items()}
        {'words_per_sent': 6.0, 'letters_per_word': 3.25, 'p_smog_complex_words': 0.0, 'mtld': 13.44, 'consensus_grade': 2.0}
    """
    document = get_document(source.text if is_document(source) else source)
    bs = BasicStats(document, filter_nums=True)
    words = [
        fold_form(word)
        for word in document_words(document)
        if not is_number(word, pattern=bs.number_pattern)
    ]
    return {
        "words_per_sent": bs.n_words / bs.n_sents,
        "letters_per_word": sum(n * count for n, count in bs.c_letters.items()) / bs.n_words,
        "p_smog_complex_words": bs.count_words_by_syllables(SMOG_COMPLEX_SYL_FACTOR) / bs.n_words,
        "mtld": calc_mtld(words),
        "consensus_grade": ReadabilityStats(bs).consensus_grade,
    }


def level_norms(grade: float, *, genre: str = "fiction") -> dict[str, tuple[float, float]] | None:
    """
    Getting the norms of the features of a text for the school stage of a grade

    Description:
        The stage is the one of grade_to_age. The norms are the quartiles q1-q3 of the
        features of level_features in the texts of LEVEL_NORMS of the genre: fiction -
        stories, informational - essays, speeches, documents and popular science

    Arguments:
        grade (float): Grade of the reader
        genre (str): Genre of the norms (fiction, informational)

    Returns:
        dict[str, tuple[float, float]]|None: Usual range of every feature by the keys of
            LEVEL_NORMS_DESC, a copy; None for a stage without norms

    Raises:
        ParameterError: If the grade is not a finite number or the genre is unknown

    Example:
        >>> from ents.readability_stats import level_norms
        >>> level_norms(3)["words_per_sent"], level_norms(7)
        ((8.5, 15.0), None)
        >>> level_norms(7, genre="informational")["consensus_grade"]
        (8.8, 11.5)
    """
    check_number(grade, "grade")
    if not isinstance(genre, str) or genre not in LEVEL_NORMS:
        raise ParameterError(
            f"Unknown genre of the norms: {genre!r}. Available genres: {tuple(LEVEL_NORMS)}"
        )
    year = floor(grade + 0.5)
    for low, high, _, _ in GRADE_AGE_LEVELS:
        if year <= high:
            norms = LEVEL_NORMS[genre].get(low)
            return None if norms is None else dict(norms)
    return None


def describe_level_norm(
    stat: str, value: float, grade: float, *, genre: str = "fiction"
) -> str | None:
    """
    Reading a feature of a text by the norms of a school stage

    Description:
        The value of a feature of level_features against the quartiles of the texts of
        the genre and the stage (level_norms): below the lower one, between them or
        above the upper one, the bands of LEVEL_NORM_BANDS

    Arguments:
        stat (str): Name of a feature of LEVEL_NORMS_DESC
        value (float): Value of the feature
        grade (float): Grade of the reader
        genre (str): Genre of the norms (fiction, informational)

    Returns:
        str|None: Band of the norm; None for a stage without norms or an undefined value

    Raises:
        UnknownStatError: If the feature is not in LEVEL_NORMS_DESC
        ParameterError: If the value is not a number, the grade is not a finite number
            or the genre is unknown

    Example:
        >>> from ents.readability_stats import describe_level_norm
        >>> describe_level_norm("words_per_sent", 6.0, 3)
        'below the norm of the stage'
        >>> describe_level_norm("consensus_grade", 8.0, 10)
        'within the norm of the stage'
        >>> describe_level_norm("consensus_grade", 8.0, 10, genre="informational")
        'below the norm of the stage'
    """
    if not isinstance(stat, str) or stat not in LEVEL_NORMS_DESC:
        raise UnknownStatError(
            MESSAGES["unknown_stat"].format(stat=stat, stats=tuple(LEVEL_NORMS_DESC))
        )
    number: object = value
    if isinstance(number, bool) or not isinstance(number, Real):
        raise ParameterError(f"The value must be a number, not {type(value).__name__}")
    norms = level_norms(grade, genre=genre)
    if norms is None or isnan(value):
        return None
    low, high = norms[stat]
    below, within, above = LEVEL_NORM_BANDS
    return below if value < low else above if value > high else within
