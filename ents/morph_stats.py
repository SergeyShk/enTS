from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from math import nan
from typing import TYPE_CHECKING, ClassVar

import anyts.morph_stats
from anyts.document import get_tree
from anyts.morph_stats import MorphWord as MorphWord
from anyts.utils import has_words, safe_divide, unchecked

from .constants import (
    FLAT_LY_ADVERBS,
    MODAL_VERBS,
    MORPHOLOGY_FEATURES,
    MORPHOLOGY_MARKERS_BASE,
    MORPHOLOGY_MARKERS_DESC,
    MORPHOLOGY_STATS_DESC,
)
from .exceptions import SourceError
from .utils import _annotated, _takes_word, get_document

if TYPE_CHECKING:
    from anyseg import Document
    from anyts.document import TreeWord

# Parts of speech of the verb forms: a participle tagged ADJ (a broken cup) stays out
VERBAL_POS = ("VERB", "AUX")


@_takes_word
def is_modal(word: TreeWord) -> bool:
    """
    Checking whether a word of the tree is a modal verb

    Description:
        An AUX with a lemma of MODAL_VERBS, its contracted forms included ('ll,
        'd of would, wo of won't)

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check

    Example:
        >>> from anyts.document import get_tree
        >>> from ents.morph_stats import is_modal
        >>> from ents.utils import parse_document
        >>> document = parse_document("I'd say she can swim, but she won't.")
        >>> [word.form for word in get_tree(document).words if is_modal(word)]
        ["'d", 'can', 'wo']
    """
    return word.upos == "AUX" and word.lemma in MODAL_VERBS


@_takes_word
def is_contracted(word: TreeWord) -> bool:
    """
    Checking whether a verb form of the tree is written in a contraction

    Description:
        A VERB or an AUX whose token holds other words too: a contracted verb
        (it's, we'll), a verb with the contracted not or us (don't, let's) and a
        verb with a reduced word (gonna, wanna); cannot is none

    Arguments:
        word (TreeWord): Word of the tree

    Returns:
        bool: Result of the check

    Example:
        >>> from anyts.document import get_tree
        >>> from ents.morph_stats import is_contracted
        >>> from ents.utils import parse_document
        >>> document = parse_document("It's late, Ann's cat cannot sleep and I don't care.")
        >>> [word.form for word in get_tree(document).words if is_contracted(word)]
        ["'s", 'do']
    """
    if word.upos not in VERBAL_POS:
        return False
    words = word.tree.words
    near = words[max(word.index - 1, 0) : word.index + 2]
    return (
        sum(other.start == word.start for other in near) > 1
        and word.tree.text[word.start : word.end].lower() != "cannot"
    )


class MorphStats(anyts.morph_stats.MorphStats):
    """
    Class for computing the morphological statistics of a text

    Description:
        Extends the MorphStats of the anyTS core with the English layer: a
        string gets the analyses of enMorph in the context of its sentences,
        with the words of a contraction and of a possessive apart (don't - do +
        n't, Mary's - Mary + 's); a Document must carry the lemmas next to the
        parts of speech; get_markers gives the markers of English computed from
        the features. The statistics are the parts of speech and the features of
        MORPHOLOGY_FEATURES in the tags of Universal Dependencies (NOUN, VERB;
        Ind, Imp; Pres, Past), and tags holds the whole annotation of every
        word. Punctuation marks and symbols are not words

    References:
        https://universaldependencies.org/u/feat/
        https://github.com/SergeyShk/enMorph

    Example:
        >>> from ents import MorphStats
        >>> text = "The cat sleeps on the windowsill while the children play"
        >>> ms = MorphStats(text)
        >>> ms.get_stats("pos", filter_none=True)
        {'pos': {'DET': 3, 'NOUN': 3, 'VERB': 2, 'ADP': 1, 'SCONJ': 1}}
        >>> ms.tags[2]
        'Mood=Ind|Number=Sing|Person=3|Tense=Pres|VerbForm=Fin'

    Arguments:
        source (str|Document): Data source (a string or a Document)

    Attributes:
        words (tuple[str]): Tuple of extracted words
        lemmas (tuple[str]): Tuple of lemmas of the words
        tags (tuple[str]): Tuple of feature strings in the CoNLL-U format
        pos (tuple[str|None]): Tuple of the parts of speech
        case (tuple[str|None]): Tuple of the values of case
        definite (tuple[str|None]): Tuple of the values of definiteness
        degree (tuple[str|None]): Tuple of the values of degree
        gender (tuple[str|None]): Tuple of the values of gender
        mood (tuple[str|None]): Tuple of the values of mood
        num_type (tuple[str|None]): Tuple of the values of the numeral type
        number (tuple[str|None]): Tuple of the values of number
        person (tuple[str|None]): Tuple of the values of person
        polarity (tuple[str|None]): Tuple of the values of polarity
        poss (tuple[str|None]): Tuple of the values of the possessive
        pron_type (tuple[str|None]): Tuple of the values of the pronoun type
        reflex (tuple[str|None]): Tuple of the values of the reflexive
        tense (tuple[str|None]): Tuple of the values of tense
        verb_form (tuple[str|None]): Tuple of the values of the verb form
        voice (tuple[str|None]): Tuple of the values of voice

    Methods:
        analyze: Words of a source with their features, a string parsed
        describe: Reading of a statistic by its scale, None for every statistic
        get_stats: Getting the computed morphological statistics of the text
        to_dataframe: Getting the statistics as a table of one row
        by_parts: Getting the statistics of every sentence, line or paragraph
        get_markers: Getting the markers of English computed from the features
        explain_text: Parsing the text by the morphological statistics
        print_stats: Printing the computed morphological statistics with descriptions
        print_markers: Printing the computed markers of English with descriptions

    Raises:
        SourceTypeError: If the source is neither a string nor a Document
        SourceError: If the source has no words, no annotation of the parts of
            speech or no lemmas
    """

    feature_names = MORPHOLOGY_FEATURES
    stats_desc: ClassVar[Mapping[str, str]] = {
        stat: str(desc["name"]) for stat, desc in MORPHOLOGY_STATS_DESC.items()
    }
    markers_desc = MORPHOLOGY_MARKERS_DESC

    def __init__(self, source: str | Document):
        super().__init__(source)
        # analyze can be called again on the object; the markers read the words of the source
        self.lemmas, self._modal, self._contracted = self._found

    def parse(self, source: str | Document) -> Document:
        """
        Getting the document of a source

        Description:
            A string is segmented by anySeg and analyzed by enMorph in the
            context of its sentences; a Document goes to get_document

        Arguments:
            source (str|Document): Data source

        Returns:
            Document: Document of anySeg

        Raises:
            SourceTypeError: If the source is neither a string nor a Document
        """
        return _annotated(source) if isinstance(source, str) else get_document(source)

    def analyze(self, source: str | Document) -> list[MorphWord]:
        """
        Getting the words of a source with their features

        Description:
            The words of the core; the document must carry the lemmas too, which
            the markers read

        Arguments:
            source (str|Document): Data source

        Returns:
            list[MorphWord]: Words with their features

        Raises:
            SourceTypeError: If the source is neither a string nor a Document
            SourceError: If the words have no parts of speech or no lemmas
        """
        document = self.document_of(source)
        # A source without words: the core raises no_words, whatever its annotation
        words = list(super().analyze(document))
        if not words:
            return []
        if not any(document.column("lemma")):
            raise SourceError(self.messages["no_lemmas"])
        found = [word for word in get_tree(document).words if has_words(word.form)]
        self._found = (
            tuple(word.lemma or "" for word in found),
            tuple(_is_modal(word) for word in found),
            tuple(_is_contracted(word) for word in found),
        )
        return words

    def get_markers(self) -> dict[str, float]:
        """
        Getting the markers of English computed from the features

        Description:
            Every marker is a share of its own base: the indicative, the
            imperative and the modal verbs (is_modal) among the finite forms; the
            non-finite forms, the passive participles, the forms of be and the
            contracted forms (is_contracted) among the verb forms (VERB and AUX,
            so participles tagged ADJ stay out); the adverbs in -ly, but those of
            FLAT_LY_ADVERBS, among the adverbs. A marker whose base is empty is
            nan

        Returns:
            dict[str, float]: Dictionary of the markers in the order of
                MORPHOLOGY_MARKERS_DESC

        Example:
            >>> from ents import MorphStats
            >>> ms = MorphStats("The cat sleeps, but it can wake up")
            >>> ms.get_markers()["p_modal"]
            0.5
        """
        verbs = [i for i, form in enumerate(self.verb_form) if form and self.pos[i] in VERBAL_POS]
        finite = [i for i in verbs if self.verb_form[i] == "Fin"]
        adverbs = [
            word.lower() for word, pos in zip(self.words, self.pos, strict=True) if pos == "ADV"
        ]
        moods = Counter(self.mood[i] for i in finite)
        forms = Counter(self.verb_form[i] for i in verbs)
        counts = {
            "p_indicative": moods["Ind"],
            "p_imperative": moods["Imp"],
            "p_modal": sum(self._modal[i] for i in finite),
            "p_infinitive": forms["Inf"],
            "p_gerund": forms["Ger"],
            "p_participle": forms["Part"],
            "p_passive_participles": sum(
                self.verb_form[i] == "Part" and self.voice[i] == "Pass" for i in verbs
            ),
            "p_be": sum(self.lemmas[i] == "be" for i in verbs),
            "p_contracted": sum(self._contracted[i] for i in verbs),
            "p_ly_adverbs": sum(
                adverb.endswith("ly") and adverb not in FLAT_LY_ADVERBS for adverb in adverbs
            ),
        }
        bases = {
            "finite_forms": len(finite),
            "verb_forms": len(verbs),
            "adverbs": len(adverbs),
        }
        return {
            marker: safe_divide(counts[marker], bases[base], default=nan)
            for marker, base in MORPHOLOGY_MARKERS_BASE.items()
        }


# The functions of the module without the check of the word, for the words of its trees
_is_modal = unchecked(is_modal)
_is_contracted = unchecked(is_contracted)
