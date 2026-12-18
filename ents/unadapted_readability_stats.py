import anyts.unadapted_readability_stats
from anyts.unadapted_readability_stats import (
    calc_dickes_steiwer as calc_dickes_steiwer,
    calc_fucks as calc_fucks,
    calc_gulpease as calc_gulpease,
    calc_wiener_sachtextformel as calc_wiener_sachtextformel,
)

from .basic_stats import BasicStats
from .constants import UNADAPTED_READABILITY_STATS_DESC


class UnadaptedReadabilityStats(anyts.unadapted_readability_stats.UnadaptedReadabilityStats):
    """
    Class for computing the readability formulas of other languages with their own coefficients

    Description:
        Formulas made for German and Italian, with their published coefficients
        and no calibration for English, over the basic statistics of enTS: their
        values compare English texts with each other and with other tools, but
        give no English grade and do not enter the consensus grade; the formulas
        fitted on English are those of ReadabilityStats

    Example:
        >>> from ents import UnadaptedReadabilityStats
        >>> text = "There are three kinds of lies: lies, damned lies, and statistics"
        >>> urs = UnadaptedReadabilityStats(text)
        >>> round(urs.gulpease, 2), round(urs.fucks, 2)
        (69.91, 13.0)

    Arguments:
        source (str|Document|BasicStats): Data source - a string, a Document
            or a ready BasicStats object
        sents_extractor (SentsExtractor): Sentence extraction tool; not used for ready
            basic statistics
        words_extractor (WordsExtractor): Word extraction tool; not used for ready basic
            statistics
        filter_nums (bool): Leave out the numbers among the words; None - the class
            attribute filter_nums (False), for ready basic statistics - as in them

    Attributes:
        bs (BasicStats): Basic statistics of the text
        wiener_sachtextformel_1 (float): Wiener Sachtextformel 1
        wiener_sachtextformel_2 (float): Wiener Sachtextformel 2
        wiener_sachtextformel_3 (float): Wiener Sachtextformel 3
        wiener_sachtextformel_4 (float): Wiener Sachtextformel 4
        dickes_steiwer (float): Dickes-Steiwer index
        gulpease (float): Gulpease index
        fucks (float): Fucks index
        forcast, linsear_write, powers_sumner_kearl, eflaw, strain_index, elf,
            wheeler_smith (float): The formulas of the core made for English,
            outside get_stats; those of ReadabilityStats leave the numbers out

    Methods:
        describe: Reading of a formula by its scale, None for every formula
        get_stats: Getting the computed formulas
        to_dataframe: Getting the formulas as a table of one row
        by_parts: Getting the formulas of every sentence, line or paragraph
        print_stats: Printing the computed formulas with descriptions

    Raises:
        SourceTypeError: If the source is neither a string, a Document nor a
            BasicStats object, the basic statistics are not those of enTS, or an
            extractor is of another type
        SourceError: If the source has no words or no sentences
        ParameterError: If filter_nums is not a bool or differs from the ready basic
            statistics
    """

    basic_stats_class = BasicStats
    stats_desc = UNADAPTED_READABILITY_STATS_DESC
