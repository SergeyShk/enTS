import re
from functools import lru_cache

import anyts.datasets.freq_dict
from anyts.datasets.freq_dict import Entry as Entry
from anyts.utils import check_word

from ..constants import DEFAULT_DATA_DIR, USER_AGENT
from ..utils import _ENGLISH, _OWN_LEMMA, _first_word, _fold, _verb_lemmas, lemmatize

NAME = "freq_dict"
VERSION = 1
META = {
    "url": "https://storage.googleapis.com/books/ngrams/books/datasetsv3.html",
    "description": "Frequency dictionary of English lemmas by Google Books Ngram",
    "author": "Shkarin S.S.",
    "license": "CC BY 3.0",
    "citation": (
        "Google Books Ngram Viewer, version 20200217, American English 1-grams "
        "(Michel J.-B. et al. Quantitative analysis of culture using millions "
        "of digitized books. Science 331 (6014), 2011)"
    ),
}
ARCHIVE = f"{NAME}_v{VERSION}.tar.xz"
# Archive commit: a new archive in master does not break released versions
COMMIT = "331a0c037bc68784a4dfb8b00dddedce4b7fa02b"
DOWNLOAD_URL = f"https://github.com/SergeyShk/enTS/raw/{COMMIT}/ents/datasets/data/{ARCHIVE}"
ARCHIVE_SHA256 = "ca1177790c551ed37abba1561ae4e6e6bb27c7bbe449e0e3f6b326783f04f8f4"
FILENAME = "freq_dict.tsv"
CORPUS_SIZE = 414_664_252_877
POS_TAGS = (
    "NOUN",
    "PROPN",
    "VERB",
    "ADJ",
    "ADV",
    "PRON",
    "DET",
    "ADP",
    "CONJ",
    "PART",
    "NUM",
    "INTJ",
)
# Forms the dictionary and CORPUS_SIZE count: words of letters, also with an apostrophe ('s,
# o'clock), and letters with periods between them (u.s, ph.d); lemma_key cuts the last period
_LETTER = "[a-zß-öø-ž]"
WORD_PATTERN = re.compile(rf"'?{_LETTER}+(?:'{_LETTER}+)*|(?:{_LETTER}{{1,2}}\.)+{_LETTER}{{1,2}}")
_POSSESSIVE = re.compile(r"(?<=.)'s$|(?<=s)'$")
# Roman numerals, which enMorph would inflect in lower case (iii - iius)
ROMAN_NUMERAL = re.compile(r"m{0,3}(?:c[md]|d?c{0,3})(?:x[cl]|l?x{0,3})(?:i[xv]|v?i{0,3})")
# The lemmas of enMorph that are one lemma of the dictionary: the possessive her is not told
# from the her of she
_SAME_LEMMA = {"her": "she", "hers": "she"}
DEFAULT_DATASET_DIR = DEFAULT_DATA_DIR.joinpath("dicts")


def lemma_key(word: str, *, pos: str = "") -> str:
    """
    Key of a word in the frequency dictionary

    Description:
        The word goes to lower case and then to its lemma by lemmatize with the
        part of speech, so a capitalized word at the start of a sentence finds
        its lemma; a proper noun and a Roman numeral keep their form in lower
        case. The ending of the possessive is cut (Adams's - adams). A verb and
        an auxiliary take the first analysis of either (is - be), as Google Books
        tags both as verbs, but a participle that is mostly an adjective is
        counted as one and keeps its form (pleased). The possessive her and hers
        are counted under she. The last period of an abbreviation is cut (Mr. -
        mr, U.S. - u.s), but an initial (J.) keeps it. The dictionary is built
        with this function and the parts of speech of Google Books

    Arguments:
        word (str): Word form in any case
        pos (str): Part of speech of UD, PROPN for a proper noun; without it the first
            analysis of enMorph

    Returns:
        str: Key of the dictionary

    Raises:
        SourceTypeError: If the word is not a string

    Example:
        >>> from ents.datasets.freq_dict import lemma_key
        >>> lemma_key("Mice"), lemma_key("was"), lemma_key("n't"), lemma_key("Mr.")
        ('mouse', 'be', 'not', 'mr')
        >>> lemma_key("leaves"), lemma_key("leaves", pos="NOUN")
        ('leave', 'leaf')
        >>> lemma_key("Adams"), lemma_key("Adams", pos="PROPN")
        ('adam', 'adams')
    """
    check_word(word)
    form = _POSSESSIVE.sub("", _fold(word))
    if (
        pos == "PROPN"
        or form in _OWN_LEMMA
        or ROMAN_NUMERAL.fullmatch(form)
        or (pos == "VERB" and _is_participial_adjective(form))
    ):
        key = form
    elif pos in ("VERB", "AUX") and (verb := _verb_lemma(form)):
        key = verb.lower()
    else:
        key = lemmatize(form, pos=pos).lower()
    return _SAME_LEMMA.get(key) or _without_period(key)


@lru_cache(maxsize=131072)
def _verb_lemma(form: str) -> str | None:
    """The first lemma of a form, or of the first word of a contraction, as a verb or an
    auxiliary"""
    first, lemma = _first_word(form)
    return lemma or next(iter(_verb_lemmas(first)), None)


@lru_cache(maxsize=131072)
def _is_participial_adjective(form: str) -> bool:
    """Whether a participle, a verb for Google, is more often an adjective in UD by enMorph
    (pleased, concerned)"""
    if not form.endswith(("ed", "en", "ing")):
        return False
    analyses = _ENGLISH.analyzer.analyze(form)
    return sum(item.prob for item in analyses if item.pos == "ADJ") > 0.5 and not any(
        item.pos == "VERB" and item.lemma == form for item in analyses
    )


def _without_period(word: str) -> str:
    """A word without its last period (mr., u.s.), but for an initial (j.)"""
    return word[:-1] if len(word) > 2 and word.endswith(".") else word


class FreqDict(anyts.datasets.freq_dict.FreqDict):
    """
    Frequency dictionary of English lemmas by Google Books Ngram

    Description:
        90,359 lemmas (108,718 rows of a lemma and a part of speech) of the
        American books of Google Books Ngram of 1980-2019, 415 billion words, with
        the frequency per million words, the range (the number of years out of
        40 in which the lemma occurs), Juilland's D over the years and the
        number of books. The forms are lower-cased and lemmatized by enMorph
        with their part of speech, so a word is looked up by its lemma_key; a
        noun form written with a capital letter in 90% of its occurrences is a
        proper noun (PROPN), as Google tags none, but for some usual nouns and
        acronyms (university, TV), and a participle that Universal Dependencies mostly
        take for an adjective is one (pleased). The rows below 0.1 ipm or
        found in fewer than 5 years are left out. The dictionary is derived
        from Google Books Ngram under CC BY 3.0 and is distributed under the
        same licence. For a lookup the parts of speech of a lemma are merged:
        the frequencies are summed, the range, the dispersion and the number of
        books are the greatest ones

    References:
        https://storage.googleapis.com/books/ngrams/books/datasetsv3.html
        https://doi.org/10.1126/science.1199644

    Example:
    Downloading and the information about the dictionary:
        >>> from ents.datasets import FreqDict
        >>> fd = FreqDict()
        >>> fd.download()  # doctest: +SKIP
        >>> fd.info["license"]
        'CC BY 3.0'

    Looking up a lemma:
        >>> fd.lookup("cat")
        Entry(lemma='cat', pos=('NOUN',), ipm=46.59, range=40, dispersion=97, docs=1318315)
        >>> fd.ipm("dog"), fd.ipm("color"), fd.ipm("colour")
        (80.81, 155.16, 12.3)

    Iterating over the dictionary:
        >>> for record in fd.get_records(pos="NOUN", limit=2):
        ...     print(record)
        {'lemma': 'state', 'pos': 'NOUN', 'ipm': 1770.88, 'range': 40, 'dispersion': 96, 'docs': 3818560}
        {'lemma': 'time', 'pos': 'NOUN', 'ipm': 1709.62, 'range': 40, 'dispersion': 99, 'docs': 4328701}

    Arguments:
        data_dir (str|Path): Directory of the dictionary

    Attributes:
        entries (Mapping[str, Entry]): Entries by lemma, the parts of speech merged
        min_ipm (float): Minimum frequency in the dictionary
        word_ipm (Mapping[str, float]): Frequencies by the key a word form reaches
            without a part of speech - the reference of keyness

    Methods:
        check_data: Checking that the file of the dictionary is in place
        download: Downloading the dictionary from the network
        lookup: Getting the entry of a lemma
        ipm: Getting the frequency of a lemma
        get_texts: Getting the lemmas of the dictionary
        get_records: Getting the records of the dictionary

    Raises:
        SourceTypeError: If the directory of the data is not a string or a Path
        DatasetNotFoundError: If the dictionary is read before it is downloaded
    """

    name = NAME
    meta = META
    url = DOWNLOAD_URL
    archive = ARCHIVE
    checksum = ARCHIVE_SHA256
    filename = FILENAME
    default_dir = DEFAULT_DATASET_DIR
    command = f"ents download {NAME}"
    user_agent = USER_AGENT
    pos_tags = POS_TAGS

    @classmethod
    def word_key(cls, lemma: str, pos: str, /) -> str:
        """The key of lemma_key for a proper noun, the lemma otherwise"""
        return lemma_key(lemma) if pos == "PROPN" else lemma
