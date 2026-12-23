import pytest

from ents.letter_sounds import VOWEL_PHONES, align, load_letter_sounds, read_letters
from ents.syllables import _nuclei, _rule_stress


def read(word):
    nuclei = _nuclei(word)
    return " ".join(read_letters(word, nuclei, _rule_stress(word, nuclei)))


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("gamification", "G AH0 M AH0 F AH0 K EY1 SH AH0 N"),
        ("brexiteer", "B R EH0 K S IH0 T IH1 R"),
        ("mansplaining", "M AE1 N S P L EY0 N IH0 NG"),
        # A doubled consonant is one sound
        ("blogger", "B L AO1 G ER0"),
        ("counselling", "K AW1 N S AH0 L IH0 NG"),
        # An r after ER adds no sound
        ("porosity", "P ER0 OW1 S AH0 T IY0"),
    ],
)
def test_read_letters(word, expected):
    assert read(word) == expected


def test_read_letters_of_another_alphabet():
    """A vowel letter without a rule is AH, a consonant letter has no sound"""
    assert read_letters("bøþ", [1], 0) == ["B", "AH1"]


@pytest.mark.parametrize(
    ("word", "phones", "expected"),
    [
        ("night", "N AY T", ["N", "AY", "", "", "T"]),
        ("box", "B AA K S", ["B", "AA", "K S"]),
        ("table", "T EY B AH L", ["T", "EY", "B", "", "AH L"]),
        ("use", "Y UW Z", ["Y UW", "Z", ""]),
        ("career", "K ER IH R", ["K", "ER", "", "", "IH", "R"]),
    ],
)
def test_align(word, phones, expected):
    letters = align(word, phones.split())
    assert letters == [tuple(sounds.split()) for sounds in expected]


def test_align_fails():
    """Three letters have five vowels: b, m and w are read by their names"""
    assert align("bmw", ["B", "IY", "EH", "M", "D", "AH", "B", "AH", "L", "Y", "UW"]) is None


def test_align_with_nuclei():
    """Every letter that starts a syllable has a vowel, no other has"""
    phones = ["HH", "OW", "P"]
    assert align("hope", phones, nuclei=frozenset({1})) == [("HH",), ("OW",), ("P",), ()]
    assert align("hope", phones, nuclei=frozenset({1, 3})) is None


def test_table():
    costs, rules = load_letter_sounds()
    assert len(costs) == 26
    assert min(costs["b"], key=costs["b"].get) == ("B",)
    # The rule of a letter without neighbours: a letter that starts a syllable has a vowel
    for letter in costs:
        assert not VOWEL_PHONES.intersection(rules.get(f"{letter}-", ()))
