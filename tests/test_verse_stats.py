import pickle
import unicodedata
from collections import Counter
from math import isnan
from types import SimpleNamespace

import pytest

from ents import VerseStats
from ents.constants import VERSE_MAX_LINE_FEET, VERSE_METERS, VERSE_STATS_DESC, VERSE_STROPHES
from ents.exceptions import ParameterError, SourceError, SourceTypeError
from ents.utils import get_document
from ents.verse_stats import (
    ELISION,
    FREE,
    PATTERN_STRESSED,
    _ending,
    _fit,
    _form,
    _parse_lines,
    _read_word,
    _relabel,
    _rhyme,
    _strophe,
    accentuate,
    detect_meter,
    rhyme_scheme,
    split_stanzas,
)
from ents.visualizers import rhythm_plot

# William Shakespeare, Sonnet 18
SONNET = """Shall I compare thee to a summer's day?
Thou art more lovely and more temperate:
Rough winds do shake the darling buds of May,
And summer's lease hath all too short a date;
Sometime too hot the eye of heaven shines,
And often is his gold complexion dimm'd;
And every fair from fair sometime declines,
By chance or nature's changing course untrimm'd;
But thy eternal summer shall not fade,
Nor lose possession of that fair thou ow'st;
Nor shall death brag thou wander'st in his shade,
When in eternal lines to time thou grow'st:
So long as men can breathe or eyes can see,
So long lives this, and this gives life to thee."""
# Samuel Taylor Coleridge, The Rime of the Ancient Mariner
BALLAD = """Day after day, day after day,
We stuck, nor breath nor motion;
As idle as a painted ship
Upon a painted ocean."""
# Edgar Allan Poe, The Raven
RAVEN = """Once upon a midnight dreary, while I pondered, weak and weary,
Over many a quaint and curious volume of forgotten lore—
While I nodded, nearly napping, suddenly there came a tapping,
As of some one gently rapping, rapping at my chamber door."""
# Clement Clarke Moore, A Visit from St. Nicholas
ANAPEST = """'Twas the night before Christmas, when all through the house
Not a creature was stirring, not even a mouse;
The stockings were hung by the chimney with care,
In hopes that St. Nicholas soon would be there;"""
# Robert Browning, The Lost Leader
DACTYL = """Just for a handful of silver he left us,
Just for a riband to stick in his coat—
Found the one gift of which fortune bereft us,
Lost all the others she lets us devote;"""
# Janet Little, From Snipe, a Favourite Dog, to His Master
AMPHIBRACH = """O best of good masters, your mild disposition
Perhaps may induce you to read my petition:
Believe me in earnest, though acting the poet,
My breast feels the smart, and mine actions do shew it."""
# Edward Lear, A Book of Nonsense
LIMERICK = """There was an Old Man with a beard,
Who said, 'It is just as I feared!
Two Owls and a Hen,
Four Larks and a Wren,
Have all built their nests in my beard!'"""
# Walt Whitman, Song of Myself
FREE_VERSE = """I celebrate myself, and sing myself,
And what I assume you shall assume,
For every atom belonging to me as good belongs to you.

I loafe and invite my soul,
I lean and loafe at my ease observing a spear of summer grass."""
# Percy Bysshe Shelley, Ode to the West Wind
TERZA_RIMA = """Make me thy lyre, even as the forest is:
What if my leaves are falling like its own!
The tumult of thy mighty harmonies

Will take from both a deep, autumnal tone,
Sweet though in sadness. Be thou, Spirit fierce,
My spirit! Be thou me, impetuous one!

Drive my dead thoughts over the universe
Like wither'd leaves to quicken a new birth!
And, by the incantation of this verse,"""
# John Milton, Paradise Lost
BLANK_VERSE = """Of Man's first disobedience, and the fruit
Of that forbidden tree whose mortal taste
Brought death into the World, and all our woe,
With loss of Eden, till one greater Man
Restore us, and regain the blissful Seat,
Sing, Heavenly Muse, that, on the secret top"""
# Alexander Pope, An Essay on Criticism: couplets of different places
COUPLETS = """True wit is nature to advantage dress'd,
What oft was thought, but ne'er so well express'd;
Good nature and good sense must ever join;
To err is human, to forgive, divine.
A little learning is a dangerous thing;
Drink deep, or taste not the Pierian spring."""
# John Dryden, To the Memory of Mr. Oldham: a triplet among the couplets
TRIPLET = """A noble error, and but seldom made,
When poets are by too much force betray'd.
Thy generous fruits, though gather'd ere their prime
Still show'd a quickness; and maturing time
But mellows what we write to the dull sweets of rhyme.
Once more, hail and farewell; farewell thou young,
But ah too short, Marcellus of our tongue;"""
# John Milton: present does not rhyme with spent by the dictionary
PETRARCHAN = """When I consider how my light is spent,
Ere half my days, in this dark world and wide,
And that one Talent which is death to hide
Lodged with me useless, though my Soul more bent
To serve therewith my Maker, and present
My true account, lest he returning chide;
Doth God exact day-labour, light denied?
I fondly ask. But patience, to prevent
That murmur, soon replies, God doth not need
Either man's work or his own gifts; who best
Bear his mild yoke, they serve him best. His state
Is Kingly. Thousands at his bidding speed
And post o'er Land and Ocean without rest:
They also serve who only stand and wait."""
STROPHES = {
    # Thomas Gray, Elegy Written in a Country Churchyard
    "elegiac stanza": """The curfew tolls the knell of parting day,
The lowing herd wind slowly o'er the lea,
The plowman homeward plods his weary way,
And leaves the world to darkness and to me.""",
    # Alfred Tennyson, In Memoriam
    "In Memoriam stanza": """Ring out, wild bells, to the wild sky,
The flying cloud, the frosty light:
The year is dying in the night;
Ring out, wild bells, and let him die.""",
    # Edward FitzGerald, Rubaiyat of Omar Khayyam
    "rubaiyat stanza": """Awake! for Morning in the Bowl of Night
Has flung the Stone that puts the Stars to Flight:
And Lo! the Hunter of the East has caught
The Sultan's Turret in a Noose of Light.""",
    # John Newton, Olney Hymns
    "ballad stanza": """Amazing grace! how sweet the sound,
That saved a wretch like me!
I once was lost, but now am found,
Was blind, but now I see.""",
    # Jane Taylor, The Star
    "quatrain": """Twinkle, twinkle, little star,
How I wonder what you are!
Up above the world so high,
Like a diamond in the sky.""",
    "limerick": LIMERICK,
    # William Wordsworth
    "sestet": """I wandered lonely as a cloud
That floats on high o'er vales and hills,
When all at once I saw a crowd,
A host, of golden daffodils;
Beside the lake, beneath the trees,
Fluttering and dancing in the breeze.""",
    # William Shakespeare, The Rape of Lucrece
    "rhyme royal": """From the besieged Ardea all in post,
Borne by the trustless wings of false desire,
Lust-breathed Tarquin leaves the Roman host,
And to Collatium bears the lightless fire
Which, in pale embers hid, lurks to aspire
And girdle with embracing flames the waist
Of Collatine's fair love, Lucrece the chaste.""",
    # Edmund Spenser, The Faerie Queene
    "Spenserian stanza": """A gentle knight was pricking on the plaine,
Ycladd in mightie armes and silver shielde,
Wherein old dints of deepe woundes did remaine,
The cruell markes of many a bloody fielde;
Yet armes till that time did he never wield:
His angry steede did chide his foming bitt,
As much disdayning to the curbe to yield:
Full jolly knight he seemd, and faire did sitt,
As one for knightly giusts and fierce encounters fitt.""",
}


@pytest.fixture(scope="module")
def sonnet():
    return VerseStats(SONNET)


@pytest.mark.parametrize("source", ["", "?! ...", "1609"])
def test_init_source_error(source):
    with pytest.raises(SourceError):
        VerseStats(source)


@pytest.mark.parametrize("source", [666, ["a", "b"], {"a": "b"}])
def test_init_type_error(source):
    with pytest.raises(SourceTypeError):
        VerseStats(source)


def test_no_english_syllables():
    vs = VerseStats("Привет, мир")
    assert vs.n_lines == vs.n_stanzas == 0
    assert vs.meter is None
    assert vs.n_feet is None
    assert vs.form is None
    assert vs.lines == vs.stanzas == vs.patterns == vs.rhyme_schemes == vs.stress_profile == ()
    assert vs.c_feet == vs.c_clausulas == vs.c_rhymes == {}
    assert isnan(vs.p_rhymed)
    assert isnan(vs.mean_line_len)
    assert vs.accentuate() == ""


def test_sonnet(sonnet):
    assert (sonnet.n_lines, sonnet.n_stanzas) == (14, 1)
    assert (sonnet.meter, sonnet.n_feet, sonnet.c_feet) == ("iambic", 5, {5: 14})
    assert sonnet.rhyme_schemes == ("ABABCDCDEFEFGG",)
    assert sonnet.form == "Shakespearean sonnet"
    assert sonnet.strophes == (None,)
    assert sonnet.c_clausulas == {"masculine": 14}
    assert sonnet.p_rhymed == sonnet.p_masculine == 1
    assert sonnet.mean_line_len == 10
    assert len(sonnet.stress_profile) == 5
    assert sonnet.p_pyrrhics == pytest.approx(1 - sum(sonnet.stress_profile) / 5)
    assert sum(sonnet.c_stressed_vowels.values()) == sum(map(len, sonnet.stresses))


def test_syllables(sonnet):
    assert sonnet.syllables[0] == (
        "shall", "i", "com", "pare", "thee", "to", "a", "sum", "mer's", "day",
    )  # fmt: skip
    # every has two syllables in the verse
    assert sonnet.syllables[6][:3] == ("and", f"ev{ELISION}er", "y")
    assert sonnet.patterns[0] == "-+-+---+-+"
    assert sonnet.stresses[0] == (1, 3, 7, 9)
    for syllables, stresses, pattern in zip(
        sonnet.syllables, sonnet.stresses, sonnet.patterns, strict=True
    ):
        assert len(syllables) == len(pattern)
        assert stresses == tuple(i for i, mark in enumerate(pattern) if mark == PATTERN_STRESSED)


@pytest.mark.parametrize(
    ("text", "meter", "n_feet", "patterns"),
    [
        (BALLAD, "iambic", 4, ("++-+++-+", "-+-+-+-", "-+---+-+", "-+-+-+-")),
        (
            ANAPEST, "anapestic", 4,
            ("--+--+--+--+", "--+--+--+--+", "-+--+--+--+", "-+-++--+--+"),
        ),
        (
            DACTYL, "dactylic", 4,
            ("+--++-+--+-", "+--+--+--+", "+--+--+--+-", "++-+--+--+"),
        ),
        (LIMERICK, "anapestic", 3, ("-+-++--+", "-+--+--+", "++--+", "++--+", "-++-+--+")),
        (
            AMPHIBRACH, "amphibrachic", 4,
            ("++-++--++-+-", "-+-++--+--+-", "-+--+--+--+-", "-++-+--+--+-"),
        ),
    ],
)  # fmt: skip
def test_meters(text, meter, n_feet, patterns):
    vs = VerseStats(text)
    assert (vs.meter, vs.n_feet, vs.patterns) == (meter, n_feet, patterns)
    assert detect_meter(text) == meter
    assert meter in VERSE_METERS


def test_raven():
    vs = VerseStats(RAVEN)
    assert (vs.meter, vs.n_feet, vs.c_feet) == ("trochaic", VERSE_MAX_LINE_FEET, {8: 4})
    assert vs.c_clausulas == {"masculine": 2, "feminine": 2}
    assert vs.p_deviations == 0


def test_no_meter():
    """Free verse, the paragraphs of prose and a text too short"""
    vs = VerseStats(FREE_VERSE)
    assert vs.meter is None
    assert vs.n_feet is None
    assert vs.c_feet == {}
    assert vs.stress_profile == ()
    assert isnan(vs.p_deviations)
    assert isnan(vs.p_pyrrhics)
    assert vs.n_stanzas == len(vs.patterns) - 3 == 2
    assert detect_meter(SONNET.replace("\n", " ")) is None
    assert detect_meter("The cat sat down") is None


def test_deviations():
    """An inverted foot is one deviation, its two gaps are not two"""
    regular = "The cat has seen the bird, the dog has seen the cat"
    assert VerseStats(f"{regular}\n{regular}").p_deviations == 0
    inverted = "The cat has seen the bird, under the table went"
    assert VerseStats(f"{regular}\n{inverted}").p_deviations == pytest.approx(1 / 12)
    assert VerseStats(f"{regular}\nCats have seen the bird, the dog has seen the cat").c_feet == {
        6: 2
    }


def test_consensus_of_feet():
    """A line that may have four feet or five takes the number of its poem"""
    line = "Thou art more lovely and more delicate"
    assert VerseStats(f"{SONNET}\n{line}").c_feet == {5: 15}


@pytest.mark.parametrize(
    ("word", "kinds", "n_joins"),
    [
        ("the", 1, 0),
        ("th'", 0, 0),
        ("heaven", 2, 1),
        ("glorious", 3, 1),
        ("general", 3, 1),
        ("power", 2, 1),
        # The full form of the dictionary, read as the short one too
        ("temperate", 3, 2),
        ("beloved", 3, 1),
        ("window", 2, 0),
        ("being", 2, 1),
    ],
)
def test_read_word(word, kinds, n_joins):
    reading = _read_word(word)
    assert (len(reading.kinds), len(reading.joins)) == (kinds, n_joins)
    assert len(reading.written) == len(reading.sounds) == kinds


def test_elision_between_words():
    """many a, th' expense; not across a pause"""
    line = _parse_lines("The markes of many a field, to me, a slave of th' expense")[0]
    assert line.joins == [4]
    assert line.pauses == {0, 7, 9}
    assert len(line.kinds) == 14


@pytest.mark.parametrize(
    ("first", "second", "kind"),
    [
        ("day", "may", "perfect"),
        ("water", "daughter", "perfect"),
        ("heav'n", "leaven", "perfect"),
        # The same letters
        ("love", "prove", "imperfect"),
        ("youth", "mouth", "imperfect"),
        ("quay", "day", "imperfect"),
        # Near vowels before the same sounds
        ("heaven", "given", "imperfect"),
        # Near consonants
        ("breath", "beneath", "imperfect"),
        ("this", "is", "imperfect"),
        ("eye", "symmetry", "imperfect"),
        ("day", "night", None),
        ("cat", "dog", None),
        ("imbue", "me", None),
    ],
)
def test_rhyme(first, second, kind):
    endings = [
        _ending(line, _fit(line, "iambic")) for line in _parse_lines(f"The {first}\nThe {second}")
    ]
    assert _rhyme(*endings) == _rhyme(*endings[::-1]) == kind


def test_rhyme_schemes():
    assert rhyme_scheme(BALLAD) == "-A-A"
    assert rhyme_scheme(f"{BALLAD}\n\n{STROPHES['ballad stanza']}") == "-A-A BCBC"
    assert rhyme_scheme(TERZA_RIMA) == "ABA BCB C-C"
    assert VerseStats(BLANK_VERSE).p_rhymed == 0


def test_imperfect_rhyme_with_a_later_line():
    vs = VerseStats("I walk with thee in love\nI never will it prove\nThe stars are high above")
    assert vs.rhyme_schemes == ("AAA",)
    assert vs.c_rhymes == {"perfect": 2, "imperfect": 1}


def test_scheme_letters():
    """The letters of closed groups are taken again after Z"""
    words = (
        "day may|night light|sea me|go so|cat hat|dog log|sun fun|car far|ring sing|bed red|"
        "book look|house mouse|rain pain|stone bone|fire desire|moon soon|deep sleep|ship lip|"
        "game name|wine line|hope rope|cake lake|bell fell|bird word|boy joy|land sand|wood good"
    )
    lines = [f"I see the {word}" for pair in words.split("|") for word in pair.split()]
    scheme = VerseStats("\n".join(lines)).rhyme_schemes[0]
    assert len(set(scheme)) == 26
    assert scheme.startswith("AABBCC")
    assert scheme.endswith("ZZAA")


def test_scheme_letters_of_a_stanza():
    """Two rhymes of a stanza have two letters after Z too"""
    words = (
        "day light sea|so hat dog|sun car sing|red book house|soon deep ship|wine cake bell|"
        "bird joy land|game rope moss|cup sick page|mud beach fact"
    )
    stanzas = [
        "\n".join(f"I see the {(a, b, c)[index]}" for index in (0, 1, 0, 1, 1, 2, 1, 2, 2))
        for a, b, c in (stanza.split() for stanza in words.split("|"))
    ]
    schemes = VerseStats("\n\n".join(stanzas)).rhyme_schemes
    assert [len(set(scheme)) for scheme in schemes] == [3] * 10


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("betray'd", "maid"),
        ("pow'r", "hour"),
        ("fire", "lyre"),
        ("cares", "pray'rs"),
        ("cold", "soul'd"),
    ],
)
def test_rhyme_of_other_spellings(first, second):
    vs = VerseStats(f"I see the {first}\nI see the {second}")
    assert vs.c_rhymes == {"perfect": 2}


@pytest.mark.parametrize(("strophe", "text"), list(STROPHES.items()))
def test_strophes(strophe, text):
    vs = VerseStats(text)
    assert vs.strophes == (strophe,)
    assert vs.form == strophe


def test_strophe_schemes():
    """A scheme is written in the letters of a stanza, of as many lines as the feet"""
    for name, (meter, feet, schemes) in VERSE_STROPHES.items():
        assert meter is None or meter in VERSE_METERS, name
        for scheme in schemes:
            assert (
                _relabel([None if letter == "-" else ord(letter) for letter in scheme]) == scheme
            )
            assert not isinstance(feet, tuple) or len(feet) == len(scheme), name


@pytest.mark.parametrize(
    ("scheme", "strophe"),
    [
        ("abab-bcc", "ottava rima"),
        ("ababa-cc", "ottava rima"),
        ("ababa---", None),
        ("ababbabb", None),
        # The octave of two quatrains is named by all its rhymes only
        ("ababcdcd", "octave"),
        ("abab-c-c", None),
        # A quatrain without a rhyme is another one
        ("a--a", "quatrain"),
        ("aa--", None),
    ],
)
def test_strophe_with_a_missed_rhyme(scheme, strophe):
    groups = [None if letter == "-" else ord(letter) for letter in scheme]
    assert _strophe("iambic", (5,) * len(scheme), groups) == strophe


@pytest.mark.parametrize(
    ("scheme", "c_feet", "strophe", "form"),
    [
        # Couplets with a rhyme missed, up to a fifth of the lines
        ("aabbccddeeffgghhii--", {5: 20}, None, "heroic couplets"),
        ("aabbccdd--", {5: 10}, None, "heroic couplets"),
        ("aabbcc--dd--", {5: 12}, None, None),
        # Triplets are not couplets, two couplets of one rhyme are
        ("aabbcccddd", {5: 10}, None, None),
        ("aaaabbbbcc", {5: 10}, None, "heroic couplets"),
        ("aaabbb", {5: 6}, "tercet", "tercet"),
        ("aabbaccddc", {5: 10}, "quintain", "quintain"),
        # Lines of different lengths
        ("aabbccddee", {4: 4, 5: 6}, None, None),
        ("----------", {3: 5, 5: 5}, None, None),
        ("aa--------", {5: 10}, None, "blank verse"),
        ("aa--b--b--", {5: 10}, None, None),
        ("abab-d-defefgg", {5: 14}, None, "Shakespearean sonnet"),
        ("abab-d-def-fgg", {5: 14}, None, None),
        # The sestet has no rhyme of the octave
        ("abbaabbaacdacd", {5: 14}, None, None),
    ],
)
def test_form_by_the_scheme(scheme, c_feet, strophe, form):
    groups = [None if letter == "-" else ord(letter) for letter in scheme]
    verse = SimpleNamespace(
        n_lines=len(scheme),
        meter="iambic",
        c_feet=c_feet,
        strophes=(strophe,),
        p_rhymed=1 - scheme.count("-") / len(scheme),
    )
    assert _form(verse, groups) == form


def test_forms():
    assert VerseStats(TRIPLET).form == "heroic couplets"
    petrarchan = VerseStats(PETRARCHAN)
    # Present rhymes with spent by the stress of the meter
    assert petrarchan.rhyme_schemes == ("ABBAABBACDECDE",)
    assert petrarchan.form == "Petrarchan sonnet"
    assert VerseStats(BLANK_VERSE).form == "blank verse"
    assert VerseStats(COUPLETS).form == "heroic couplets"
    assert VerseStats(TERZA_RIMA).form == "terza rima"
    assert VerseStats(f"{BALLAD}\n\n{SONNET[:178]}").form is None
    # Fourteen lines without the rhymes of a sonnet
    assert VerseStats("\n".join(sorted(SONNET.split("\n")))).form is None


def test_free_stress():
    """A word whose stress is not certain takes the stress of the meter"""
    vs = VerseStats("The present day is here to stay,\nAnd we present it on the way.")
    assert nfc(vs.accentuate()) == (
        "The présent dáy is hére to stáy,\nAnd wé presént it on the wáy."
    )
    # It is no evidence against a meter
    vs = VerseStats(
        "Little Miss Muffet\nSat on a tuffet,\nEating her curds and whey;\n"
        "There came a big spider,\nWho sat down beside her\n"
        "And frightened Miss Muffet away."
    )
    assert vs.meter == "dactylic"


@pytest.mark.parametrize(
    ("word", "is_free"),
    [
        ("present", True),
        ("present's", True),
        # Missing from the dictionary and from its words
        ("tuffet", True),
        ("scorning", False),
        ("water", False),
        # Another pronunciation of another number of syllables
        ("dossier", False),
        # A weak word
        ("into", False),
    ],
)
def test_words_of_free_stress(word, is_free):
    assert (FREE in _read_word(word).kinds) is is_free


def test_elision_in_the_inverted_foot():
    vs = VerseStats(
        "Mary had a little lamb,\nIts fleece was white as snow,\n"
        "And everywhere that Mary went\nThe lamb was sure to go."
    )
    assert (vs.c_feet, vs.form) == ({3: 2, 4: 2}, "ballad stanza")


def test_stanzas():
    vs = VerseStats(f"I\n\n{BALLAD}\n\n* * *\n\nII.\n\n{BALLAD}")
    assert vs.n_stanzas == 2
    assert vs.stanzas == (tuple(BALLAD.split("\n")),) * 2
    assert vs.strophes == ("ballad stanza",) * 2
    assert split_stanzas("Th'\n\nThe end") == [["The end"]]
    assert split_stanzas(f"{BALLAD}\n\n***\n\nThe end") == [BALLAD.split("\n"), ["The end"]]


def nfc(text):
    return unicodedata.normalize("NFC", text)


def test_accentuate():
    assert nfc(VerseStats(BALLAD).accentuate()).split("\n") == [
        "Dáy áfter dáy, dáy áfter dáy,",
        "We stúck, nor bréath nor mótion;",
        "As ídle as a páinted shíp",
        "Upón a páinted ócean.",
    ]
    assert nfc(VerseStats(f"The queen.\n\n{BALLAD}").accentuate()).startswith("The quéen.\n\nDáy")


def test_diacritics():
    """The letters with their accents apart are read as one"""
    line = "The cædar and the fixèd star"
    for text in (line, unicodedata.normalize("NFD", line)):
        vs = VerseStats(text)
        assert vs.lines == (line,)
        assert vs.syllables == (("the", "cae", "dar", "and", "the", "fix", "èd", "star"),)
        assert nfc(vs.accentuate()) == "The cǽdar and the fíxèd stár"


def test_accentuate_diacritics():
    """The mark is on the stressed vowel under its own diacritic, an acute is not doubled"""
    assert nfc(accentuate("A naïve fiancée, a fête; Phœbus, café")) == nfc(
        "A nai\u0308\u0301ve fiáncée, a fê\u0301te; Phœ\u0301bus, café"
    )


@pytest.mark.parametrize(
    ("line", "syllables", "pattern"),
    [
        ("Th'expense of spirit in a waste", "ex pense of spi rit in a waste", "-+-+---+"),
        ("'T is there 's a light I 'm sure", "is there a light i sure", "-+-+-+"),
        ("‘Twas on a night in all our woe", "'twas on a night in all our woe", "---+-+-+"),
        ("And wheresoe'er thy footsteps turn", "and where so e'er thy foot steps turn", None),
    ],
)
def test_elided_words(line, syllables, pattern):
    vs = VerseStats(f"{line}\n{line}")
    assert vs.syllables[0] == tuple(syllables.split())
    assert pattern is None or vs.patterns[0] == pattern


def test_line_breaks():
    """The lines are divided by every line break, as the stanzas are"""
    assert VerseStats("The cat sat down\vThe dog ran up\r\nThe sun\u2028The moon").n_lines == 4


def test_terza_rima_has_a_new_rhyme_in_a_tercet():
    for words in ("day may say way lay play stay", "day light may night say sight way bright"):
        assert VerseStats("\n".join(f"I see the {w}" for w in words.split())).form != "terza rima"


def test_accentuate_words():
    """The stresses of the dictionary, the words without a stress in the verse unmarked"""
    assert nfc(accentuate("The queen of Mr. Smith’s beautiful country — и мир")) == (
        "The quéen of Mr. Smíth’s béautiful cóuntry — и мир"
    )


def test_accentuate_the_letter_of_the_vowel():
    """Not the y of yes, nor the u of quick, guess, build and suite"""
    words = "Yéars, yóu, beyónd, rhýthm, squád, guéss, guý, buíld, persuáde, súit, árgue, imbúe"
    assert nfc(accentuate(words.translate(str.maketrans("éóýáíú", "eoyaiu")))) == words


def test_accentuate_weak_words():
    """A longer function word is stressed on an ictus only"""
    vs = VerseStats(
        "The stockings were hung by the chimney with care\n'Twas the night before Christmas"
    )
    assert nfc(vs.accentuate()).split("\n")[1] == "'Twas the níght before Chrístmas"


@pytest.mark.parametrize("function", [accentuate, split_stanzas, detect_meter, rhyme_scheme])
def test_text_functions_check_the_text(function):
    with pytest.raises(SourceTypeError):
        function(["The cat"])


def test_get_stats(sonnet):
    stats = sonnet.get_stats()
    assert list(stats) == list(VERSE_STATS_DESC)
    assert stats["meter"] == "iambic"
    assert all(sonnet.describe(stat) is None for stat in stats)
    assert sonnet.to_dataframe().shape == (1, len(stats))


def test_print_stats(capsys, sonnet):
    sonnet.print_stats()
    out = capsys.readouterr().out
    assert all(description in out for description in VERSE_STATS_DESC.values())


def test_document_source():
    vs = VerseStats(get_document(BALLAD))
    assert vs.get_stats() == VerseStats(BALLAD).get_stats()
    assert vs.lines == VerseStats(BALLAD).lines


def test_pickle(sonnet):
    copy = pickle.loads(pickle.dumps(sonnet))
    assert copy.get_stats() == sonnet.get_stats()
    assert copy.accentuate() == sonnet.accentuate()


def test_by_parts():
    """The stanzas are the paragraphs of a document"""
    parts = VerseStats.by_parts(f"{BALLAD}\n\n{LIMERICK}", kind="paragraphs")
    assert list(parts["n_lines"]) == [4, 5]
    assert list(parts["meter"]) == ["iambic", "anapestic"]
    with pytest.raises(ParameterError):
        VerseStats.by_parts(BALLAD, kind="sentences")


def test_rhythm_plot(sonnet):
    pytest.importorskip("matplotlib")
    ax = rhythm_plot(sonnet.patterns, PATTERN_STRESSED)
    grid = ax.get_images()[0].get_array()
    assert grid.shape == (14, 10)
    assert Counter(grid.ravel().tolist())[1.0] == sum(map(len, sonnet.stresses))
