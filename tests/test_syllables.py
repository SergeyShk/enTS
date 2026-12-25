import pytest

from ents.exceptions import SourceTypeError
from ents.syllables import (
    STRESS_TYPES,
    _cmudict,
    _key,
    _nuclei,
    _pronounce,
    _rule_stress,
    count_syllables,
    stress_type,
    syllabify,
    word_stress,
    word_stresses,
)

# Word, syllables, stressed syllables, main stress
WORDS = [
    # The first pronunciation of the dictionary
    ("the", 1, [0], 0),
    ("today", 2, [1], 1),
    ("understand", 3, [0, 2], 2),
    ("every", 3, [0], 0),
    ("fire", 2, [0], 0),
    # Several primary stresses: the last one is the main
    ("FBI", 3, [0, 1, 2], 2),
    # No primary stress: the first secondary one is promoted
    ("gasify", 3, [0, 2], 0),
    # Possessives: a syllable more after a sibilant
    ("Stillman's", 2, [0], 0),
    ("Hamas's", 3, [0, 1], 1),
    ("Bush’s", 2, [0], 0),
    ("cache's", 2, [0], 0),
    ("Bach's", 1, [0], 0),
    # Runs of letters, stressed on the last one; letters glued to a digit have no syllables
    ("COVID-19", 2, [0], 0),
    ("xml-based", 4, [0, 1, 2, 3], 3),
    ("post-war", 2, [0, 1], 1),
    ("re-elected", 4, [0, 2], 2),
    ("dec.", 1, [0], 0),
    ("1990s", 0, [], None),
    ("21st", 0, [], None),
    ("'90s", 0, [], None),
    # Diacritics are dropped, ligatures spelled out
    ("Dvořák", 2, [0], 0),
    ("Zurbarán", 3, [0], 0),
    ("Cæsar", 2, [0], 0),
    ("fœtus", 2, [0], 0),
    # Titles in full
    ("Dr.", 2, [0], 0),
    ("Dr", 2, [0], 0),
    ("Lt.", 3, [1], 1),
    # Compounds of two words of the dictionary
    ("datasheet", 3, [0, 2], 0),
    ("hashtags", 2, [0, 1], 0),
    ("handless", 2, [0, 1], 0),
    # Suffixes that are words of the dictionary make no compound
    ("capering", 3, [0], 0),
    ("harbours", 2, [0], 0),
    # A word of the dictionary with -s
    ("intuitions", 4, [0, 2], 2),
    # The spelling rule
    ("gamification", 5, [3], 3),
    ("brexiteer", 3, [2], 2),
    ("jabberwock", 3, [0], 0),
    # Capitals without a vowel letter, no Roman numerals
    ("NHS", 3, [0, 1, 2], 2),
    ("MPs", 2, [0, 1], 1),
    ("NHS’s", 4, [0, 1, 2], 2),
    ("non-WTC", 6, [0, 1, 4, 5], 5),
    ("PhDs", 3, [0, 1, 2], 2),
    ("PS", 2, [0, 1], 1),
    ("XX", 0, [], None),
    # No vowels
    ("hmpf", 0, [], None),
    ("hmm", 0, [], None),
    ("", 0, [], None),
]

# Words missing from the dictionary read by its words
SOUNDS = [
    # Forms in -s, -ed and -ing
    ("furies", "F Y UH1 R IY0 Z"),
    ("reproaches", "R IY0 P R OW1 CH IH0 Z"),
    ("smites", "S M AY1 T S"),
    ("envied", "EH1 N V IY0 D"),
    ("jewelled", "JH UW1 AH0 L D"),
    ("clasping", "K L AE1 S P IH0 NG"),
    ("singeing", "S IH1 N JH IH0 NG"),
    ("carolling", "K AE1 R AH0 L IH0 NG"),
    ("jingling", "JH IH1 NG G L IH0 NG"),
    # The verb, not the adjective
    ("intimating", "IH1 N T AH0 M EY2 T IH0 NG"),
    ("love'd", "L AH1 V D"),
    ("sted", "S T EH1 D"),
    ("fing", "F IH1 NG"),
    # Old and British spellings
    ("confest", "K AH0 N F EH1 S T"),
    ("controul", "K AH0 N T R OW1 L"),
    ("surprized", "S ER0 P R AY1 Z D"),
    ("majestick", "M AH0 JH EH1 S T IH0 K"),
    ("stript", "S T R IH1 P T"),
    ("unmixt", "AH0 N M IH1 K S T"),
    # Emphasize, not emphasis
    ("emphasised", "EH1 M F AH0 S AY2 Z D"),
    ("unemphasised", "AH0 N EH1 M F AH0 S AY2 Z D"),
    # Adverbs by their adjectives
    ("mystically", "M IH1 S T IH0 K L IY0"),
    ("worthily", "W ER1 DH AH0 L IY0"),
    ("tolerably", "T AA1 L ER0 AH0 B L IY0"),
    ("sublimely", "S AH0 B L AY1 M L IY0"),
    ("fearfully", "F IH1 R F AH0 L IY0"),
    ("entrancingly", "IH0 N T R AE1 N S IH0 NG L IY0"),
    ("designedly", "D EH0 Z IH1 N AH0 D L IY0"),
    ("mark-edly", "M AA2 R K EH1 D L IY0"),
    # Prefixes
    ("entreat", "EH0 N T R IY1 T"),
    ("imploy", "IH0 M P L OY1"),
    ("immodest", "IH0 M AA1 D AH0 S T"),
    ("inhere", "IH0 N HH IY1 R"),
    ("inmost", "IH1 N M OW2 S T"),
    ("imposts", "IH1 M P OW2 S T S"),
    ("indolence", "IH1 N D OW2 L AH0 N S"),
    ("transmute", "T R AE0 N Z M Y UW1 T"),
    ("withholden", "W IH0 DH HH OW1 L D AH0 N"),
    ("unwonted", "AH0 N W OW1 N T IH0 D"),
    # No en- and vies, im- and aged, im- and pre-
    ("envies", "EH1 N V IY0 Z"),
    ("imaged", "IH1 M AH0 JH D"),
    ("imprecation", "IH0 M P R AH0 K EY1 SH AH0 N"),
    # Old endings of a verb
    ("comest", "K AH1 M IH0 S T"),
    ("owest", "OW1 IH0 S T"),
    ("sayest", "S EY1 IH0 S T"),
    ("uniteth", "Y UW0 N AY1 T IH0 TH"),
    ("love'st", "L AH1 V S T"),
    ("liveth", "L IH1 V IH0 TH"),
    ("singeth", "S IH1 NG IH0 TH"),
    ("can'st", "K AE1 N S T"),
    ("hest", "HH EH1 S T"),
    # Titles
    ("Drs.", "D AA1 K T ER0 Z"),
    ("LT", "L UW0 T EH1 N AH0 N T"),
]

# Words of the dictionary counted by the spelling rule alone
RULE_WORDS = [
    ("hope", 1),
    ("makes", 1),
    ("jumped", 1),
    ("wanted", 2),
    ("table", 2),
    ("acre", 2),
    ("cycles", 2),
    ("places", 2),
    ("judges", 2),
    ("unique", 2),
    ("league", 1),
    ("tongue", 1),
    ("lovely", 2),
    ("statement", 2),
    ("hopeful", 2),
    ("loneliness", 3),
    ("loveliest", 3),
    ("happier", 3),
    ("earliest", 3),
    ("lying", 2),
    ("bye", 1),
    ("hyena", 3),
    ("player", 2),
    ("yes", 1),
    ("queen", 1),
    ("nation", 2),
    ("social", 2),
    ("radio", 3),
    ("ocean", 2),
    ("cushion", 2),
    ("actual", 3),
    ("language", 2),
    ("idea", 3),
    ("european", 4),
    ("going", 2),
    ("being", 2),
    ("various", 3),
    ("gracious", 2),
    ("courageous", 3),
    ("video", 3),
    ("theory", 3),
    ("prism", 2),
    ("rhythm", 2),
    ("mcdonald", 3),
]

# Words of the dictionary stressed by the rule alone
RULE_STRESSES = [
    ("engineer", 2),
    ("japanese", 2),
    ("cigarette", 2),
    ("electric", 1),
    ("magnetic", 1),
    ("musician", 1),
    ("possibility", 2),
    ("evaluate", 1),
    ("national", 0),
    ("photograph", 0),
    ("water", 0),
]


@pytest.mark.parametrize(("word", "syllables", "stresses", "main"), WORDS)
def test_words(word, syllables, stresses, main):
    assert count_syllables(word) == syllables
    assert word_stresses(word) == stresses
    assert word_stress(word) == main


@pytest.mark.parametrize(("word", "sounds"), SOUNDS)
def test_sounds(word, sounds):
    assert " ".join(part.phones for part in _pronounce(_key(word))) == sounds


@pytest.mark.parametrize(("word", "syllables"), RULE_WORDS)
def test_rule(word, syllables):
    assert len(_nuclei(word)) == syllables


@pytest.mark.parametrize(("word", "stress"), RULE_STRESSES)
def test_rule_stress(word, stress):
    assert _rule_stress(word, _nuclei(word)) == stress


def test_case_and_apostrophe():
    assert count_syllables("Water") == count_syllables("WATER") == count_syllables("water")
    assert count_syllables("don’t") == count_syllables("don't") == 1


def test_marks_of_typesetting():
    """The soft hyphens and the ligatures of a text of a PDF"""
    assert word_stresses("com\u00admit\u00adtee") == word_stresses("committee")
    assert count_syllables("eﬃcient") == count_syllables("efficient") == 3


def test_stress_type():
    words = ("today", "water", "beautiful", "comfortable")
    assert tuple(stress_type(word) for word in words) == STRESS_TYPES
    assert stress_type("hmpf") is None


def test_dictionary():
    cmudict = _cmudict()
    assert len(cmudict) == 126_052
    # Variants follow the first pronunciation: every(2) has two syllables
    assert cmudict["every"] == "EH1 V ER0 IY0"


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        # The groups of the beginning of a word go to the next syllable
        ("secret", "se cret"),
        ("country", "coun try"),
        ("extra", "ex tra"),
        # A stressed short vowel keeps a consonant, a long one does not
        ("city", "cit y"),
        ("father", "fa ther"),
        ("dreary", "drea ry"),
        # An s before a consonant stays after a vowel
        ("system", "sys tem"),
        ("display", "dis play"),
        ("understand", "un der stand"),
        # Silent letters and the letters of one sound
        ("hopeless", "hope less"),
        ("unknown", "un known"),
        ("rewrite", "re write"),
        ("review", "re view"),
        ("nephew", "neph ew"),
        ("someone", "some one"),
        ("table", "ta ble"),
        ("fire", "fi re"),
        ("nation", "na tion"),
        ("beautiful", "beau ti ful"),
        ("dangerous", "dan ger ous"),
        ("pious", "pi ous"),
        ("director", "di rec tor"),
        ("firearm", "fi re arm"),
        ("graveyard", "grave yard"),
        ("employee", "em ploy ee"),
        ("diarrhea", "di ar rhe a"),
        # The vowel of er and ur belongs to a letter before an r
        ("around", "a round"),
        ("powered", "pow ered"),
        ("vigorous", "vig or ous"),
        ("our", "ou r"),
        # Of a doubled consonant every syllable has a letter
        ("happy", "hap py"),
        ("bottle", "bot tle"),
        ("coffee", "cof fee"),
        ("missouri", "mis sou ri"),
        ("hilltop", "hill top"),
        ("application", "ap pli ca tion"),
        ("address", "ad dress"),
        ("classroom", "class room"),
        # Lower case, without hyphens and digits, with the diacritics and the apostrophes
        ("Well-Known", "well known"),
        ("make-up", "make up"),
        ("state-of-the-art", "state of the art"),
        ("COVID-19", "co vid"),
        ("Dvořák", "dvo řák"),
        ("Cæsar", "cae sar"),
        ("Bush’s", "bush 's"),
        ("sofa's", "so fa's"),
        ("church's", "chur ch's"),
        ("İstanbul's", "is tan bul's"),
        # A word missing from the dictionary
        ("datasheet", "da ta sheet"),
        ("gamification", "ga mi fi ca tion"),
        # The words that are not read by their letters
        ("Dr.", "dr"),
        ("Mr.", "mr"),
        ("Prof.", "prof"),
        ("Gen.'s", "gen.'s"),
        ("BMW", "bmw"),
        ("FBI", "f b i"),
        ("CNN", "c n n"),
        ("NHS", "n h s"),
        ("hmpf", ""),
        ("1990s", ""),
        ("", ""),
    ],
)
def test_syllabify(word, expected):
    assert syllabify(word) == expected.split()


@pytest.mark.parametrize(
    ("word", "syllables", "stress"),
    [
        # An apostrophe for a vowel
        ("confin'd", 2, 1),
        ("ally'd", 2, 1),
        ("betray'd", 2, 1),
        ("obey'd", 2, 1),
        ("descry'd", 2, 1),
        ("canopy'd", 3, 0),
        ("lib'ral", 2, 0),
        ("I'le", 1, 0),
        ("more'n", 2, 0),
        ("tow'ry", 2, 0),
        ("pray'r", 1, 0),
        ("wand'red", 2, 0),
        ("reveng'd", 2, 1),
        ("interposed", 3, 2),
        ("masoned", 2, 0),
        ("devilled", 2, 0),
        ("hived", 1, 0),
        ("aped", 1, 0),
        ("agree'd", 2, 1),
        ("hayseed", 2, 0),
        ("ravish'd", 2, 0),
        ("ravished", 2, 0),
        ("toolshed", 2, 0),
        # A form in -ed
        ("affectioned", 3, 1),
        ("portended", 3, 1),
        ("repos'd", 2, 1),
        ("o'erthrown", 2, 1),
        ("o'erwhelm'd", 2, 1),
        ("heav'n", 1, 0),
        ("pow'r", 1, 0),
        ("ev'ry", 2, 0),
        ("untrimm'd", 2, 1),
        ("e'er", 1, 0),
        ("where'er", 2, 1),
        ("whene'er", 2, 1),
        ("whate'er", 2, 1),
        ("whatsoe'er", 3, 2),
        # The e with an accent is read
        ("fixèd", 2, 0),
        ("belovéd", 3, 1),
        ("wantèd", 2, 0),
        # A prefix before a word of the dictionary
        ("untamed", 2, 1),
        ("reworded", 3, 1),
        ("misnamed", 2, 1),
        ("unequalled", 3, 1),
        # A plural before a prefix
        ("mischiefs", 2, 0),
        ("prefaces", 3, 0),
        # The British spelling
        ("organised", 3, 0),
        ("analyse", 3, 0),
        ("civilisation", 5, 3),
        ("favourable", 4, 0),
        ("unravelling", 4, 1),
        ("behavioural", 4, 1),
        ("offences", 3, 1),
        ("ageing", 2, 0),
        # A preposition of two letters after an adverb of a place
        ("whereof", 2, 1),
        # Two vowels, but one after q
        ("vacuity", 4, 1),
        ("obliquity", 4, 1),
    ],
)
def test_spellings(word, syllables, stress):
    assert (count_syllables(word), word_stress(word)) == (syllables, stress)


@pytest.mark.parametrize(
    "function", [count_syllables, syllabify, word_stress, word_stresses, stress_type]
)
def test_word_type(function):
    with pytest.raises(SourceTypeError, match="The word must be a string, not int"):
        function(1)
