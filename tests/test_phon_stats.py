import random
from collections import Counter
from math import comb, isnan, log2, nan

import pytest
from anyts.constants import PHON_STATS_DESC

from ents import PhonStats, WordsExtractor
from ents.constants import SONORANT_SOUNDS, SOUNDS, VOICED_SOUNDS, VOICELESS_SOUNDS, VOWEL_SOUNDS
from ents.phon_stats import (
    CONSONANT_SOUNDS,
    calc_alliteration,
    calc_assonance,
    calc_consonant_clusters,
    calc_cv_entropy,
    calc_hiatus,
    cv_pattern,
    is_open_syllable,
    syllable_sounds,
    transcribe,
)
from ents.syllables import count_syllables, syllabify
from ents.utils import get_document

text = "Peter Piper picked a peck of pickled peppers"


@pytest.fixture(scope="module")
def ps():
    return PhonStats(text)


def test_init_value_error():
    with pytest.raises(ValueError):
        PhonStats("?! ...")
    with pytest.raises(ValueError):
        PhonStats(text, window_len=1)


@pytest.mark.parametrize("source", [666, ["a", "b"], {"a": "b"}])
def test_init_type_error(source):
    with pytest.raises(TypeError):
        PhonStats(source)


def test_init_extractor(ps):
    extracted = PhonStats(text, words_extractor=WordsExtractor(min_len=4))
    assert extracted.words == tuple(word for word in ps.words if len(word) >= 4)


def test_init_document(ps):
    document = get_document(text)
    assert PhonStats(document).words == ps.words
    assert PhonStats(document).get_stats() == ps.get_stats()


def test_sound_classes():
    """Every sound is in one class"""
    classes = [VOWEL_SOUNDS, SONORANT_SOUNDS, VOICED_SOUNDS, VOICELESS_SOUNDS]
    assert set(SOUNDS.values()) == set().union(*classes)
    assert sum(map(len, classes)) == len(set(SOUNDS.values()))


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("thought", "θ ɔ t"),
        ("box", "b ɑ k s"),
        ("knight", "n aɪ t"),
        ("joyful", "dʒ ɔɪ f ə l"),
        ("singing", "s ɪ ŋ ɪ ŋ"),
        ("measure", "m ɛ ʒ ə r"),
        # The vowel of cut without stress is ə, in a word without stress too
        ("cut", "k ʌ t"),
        ("sofa", "s oʊ f ə"),
        ("the", "ð ə"),
        # The vowel of bird and water is followed by an r
        ("bird", "b ɜ r d"),
        ("water", "w ɔ t ə r"),
        # -s and the possessive after a voiceless consonant, a voiced one and a sibilant
        ("Pratt's", "p r æ t s"),
        ("sofa's", "s oʊ f ə z"),
        ("Bush’s", "b ʊ ʃ ɪ z"),
        ("Bach's", "b ɑ k s"),
        # Titles, abbreviations and the words the dictionary lacks
        ("Dr.", "d ɑ k t ə r"),
        ("FBI", "ɛ f b i aɪ"),
        ("datasheet", "d eɪ t ə ʃ i t"),
        ("gamification", "g ə m ə f ə k eɪ ʃ ə n"),
        ("tilled", "t ɪ l d"),
        # No sounds
        ("hmpf", ""),
        ("2020", ""),
        ("", ""),
    ],
)
def test_transcribe(word, expected):
    assert transcribe(word) == tuple(expected.split())


def test_transcribe_is_case_insensitive():
    assert transcribe("QUEEN") == transcribe("Queen") == transcribe("queen")


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("happy", "hæp i"),
        ("country", "kʌn tri"),
        # The r of er begins a syllable with a stressed vowel and no other
        ("director", "də rɛk tər"),
        ("cover-up", "kʌv ər ʌp"),
        ("diarrhea", "daɪ ə ri ə"),
        ("general", "dʒɛn ər əl"),
        ("narrate", "nɛr eɪt"),
        # A word that is not read by its letters
        ("BMW", "bi ɛm dʌb əl ju"),
        ("hmpf", ""),
    ],
)
def test_syllable_sounds(word, expected):
    assert ["".join(sounds) for sounds in syllable_sounds(word)] == expected.split()
    assert len(syllable_sounds(word)) == count_syllables(word)


@pytest.mark.parametrize(
    ("word", "expected"),
    [("queue", "CCV"), ("box", "CVCC"), ("strengths", "CCCVCCCC"), ("poet", "CVVC"), ("hmpf", "")],
)
def test_cv_pattern(word, expected):
    assert cv_pattern(word) == expected


@pytest.mark.parametrize(
    ("sounds", "expected"),
    [(["t", "eɪ"], True), (("b", "ə", "l"), False), (["aɪ"], True), ([], False)],
)
def test_is_open_syllable(sounds, expected):
    assert is_open_syllable(sounds) is expected


@pytest.mark.parametrize("function", [transcribe, syllable_sounds, cv_pattern])
def test_word_type(function):
    with pytest.raises(TypeError):
        function(1)


@pytest.mark.parametrize(
    "function",
    [
        is_open_syllable,
        calc_consonant_clusters,
        calc_hiatus,
        calc_cv_entropy,
        calc_alliteration,
        calc_assonance,
    ],
)
def test_words_type(function):
    with pytest.raises(TypeError):
        function("table")


def test_sound_counts(ps):
    # pi.tər paɪ.pər pɪkt ə pɛk ʌv pɪk.əld pɛp.ərz: 12 vowels, 20 consonants
    assert (ps.n_vowels, ps.n_consonants) == (12, 20)
    assert (ps.n_sonorants, ps.n_voiced, ps.n_voiceless) == (4, 3, 13)
    assert ps.p_vowels == pytest.approx(12 / 32)
    assert ps.consonant_vowel_ratio == pytest.approx(20 / 12)
    assert ps.hardness == pytest.approx(13 / 16)
    assert ps.sounds[0] == ("p", "i", "t", "ə", "r")


def test_consonant_clusters(ps):
    # k, n t r; θ, ŋ; k s t r
    assert calc_consonant_clusters(["country", "thing", "extra"]) == {1: 3, 3: 1, 4: 1}
    assert calc_consonant_clusters(["2020"]) == {}
    assert ps.c_clusters == {1: 14, 2: 3}
    assert ps.p_heavy_clusters == 0.0
    assert PhonStats("country thing extra").p_heavy_clusters == pytest.approx(2 / 5)


def test_hiatus(ps):
    assert calc_hiatus(["poet", "radio", "create", "poet"]) == 4
    # A diphthong is one vowel, an r parts two
    assert calc_hiatus(["time", "era", "cause"]) == 0
    assert ps.hiatuses_per_word == 0.0
    assert PhonStats("the poet listens to the radio").hiatuses_per_word == pytest.approx(2 / 6)


def test_junctions():
    # the apple; next street: k s t s t r
    ps = PhonStats("the apple on the next street")
    assert ps.p_junction_hiatus == pytest.approx(1 / 5)
    assert ps.p_junction_clusters == pytest.approx(1 / 5)


def test_cv_entropy(ps):
    assert calc_cv_entropy(["cat", "dog", "tree", "blue"]) == pytest.approx(1.0)
    assert str(calc_cv_entropy(["cat", "dog"])) == "0.0"
    assert isnan(calc_cv_entropy(["2020", "123"]))
    assert ps.cv_entropy == pytest.approx(2.5)
    assert ps.cv_entropy <= log2(len(ps.words))


def test_alliteration():
    # The repetitions of m gather at the start of the text
    clustered = ["map", "mud", "mice", "go", "tell", "four", "she", "be"]
    assert calc_alliteration(clustered, window_len=2) > 1
    # The expected number comes from the text: m in every word repeats in every window
    assert calc_alliteration(["map", "me", "my", "mood"], window_len=2) == 1.0
    # A window longer than the text
    assert isnan(calc_alliteration(["map", "me"], window_len=3))
    # s could repeat but never meets itself in a window
    assert calc_alliteration(["sun", "pie", "how", "city"], window_len=2) == 0.0
    # No consonant is shared by two words
    assert isnan(calc_alliteration(["sun", "pie", "how"], window_len=2))
    # The sounds count, not the letters: city and sun share s, city and cake nothing
    assert calc_alliteration(["city", "sun"], window_len=2) == 1.0
    assert isnan(calc_alliteration(["city", "cake"], window_len=2))


def repetition_index_by_windows(text, sounds, window_len):
    # A direct count over the windows against the words in random order
    tokens = [{sound for sound in transcribe(word) if sound in sounds} for word in text]
    n_words = len(tokens)
    if n_words < window_len:
        return nan
    n_windows = n_words - window_len + 1
    observed = 0
    for i in range(n_windows):
        counts = Counter(sound for token in tokens[i : i + window_len] for sound in token)
        observed += sum(1 for count in counts.values() if count >= 2)
    expected = 0.0
    for count in Counter(sound for token in tokens for sound in token).values():
        rest = n_words - count
        fewer = comb(rest, window_len) + count * comb(rest, window_len - 1)
        expected += n_windows * (1 - fewer / comb(n_words, window_len))
    return observed / expected if expected else nan


@pytest.mark.parametrize("window_len", [2, 3, 5])
def test_repetition_index_matches_windows(window_len):
    rng = random.Random(0)
    alphabet = "abcdefghijklmnopqrstuvwxyzéï'-1"
    for _ in range(80):
        words = [
            "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 8)))
            for _ in range(rng.randint(0, 30))
        ]
        for sounds, calc in (
            (CONSONANT_SOUNDS, calc_alliteration),
            (VOWEL_SOUNDS, calc_assonance),
        ):
            expected = repetition_index_by_windows(words, sounds, window_len)
            assert calc(words, window_len=window_len) == pytest.approx(expected, nan_ok=True)


def test_assonance(ps):
    # æ gathers in the first three words and ɪ in the next two: 3 windows with a repetition
    # against 5 * (C(3, 2) + C(2, 2)) / C(6, 2) = 4/3 expected
    clustered = ["pan", "map", "sad", "mill", "pit", "go"]
    assert calc_assonance(clustered, window_len=2) == pytest.approx(9 / 4)
    assert isnan(calc_assonance(["pan", "pie", "go"], window_len=2))
    assert ps.assonance == pytest.approx(calc_assonance(ps.words))
    assert PhonStats(text, window_len=5).alliteration != pytest.approx(ps.alliteration)


def test_syllable_stats(ps):
    assert ps.syllables[:3] == (("pe", "ter"), ("pi", "per"), ("picked",))
    assert ps.c_syllable_patterns == {
        "CV": 2, "CVC": 5, "CVCC": 1, "V": 1, "VC": 1, "VCC": 2
    }  # fmt: skip
    assert ps.p_open_syllables == pytest.approx(3 / 12)
    assert ps.mean_syllable_len == pytest.approx(32 / 12)
    # A word without a syllable adds nothing
    assert PhonStats("three 2020").c_syllable_patterns == {"CCV": 1}


def test_syllables_of_random_strings():
    """Any string is divided into as many syllables as count_syllables finds"""
    rng = random.Random(1)
    alphabet = "abcdefghijklmnopqrstuvwxyzaeiouøþßéæİọ\u0300'’-.1ж"
    for _ in range(3000):
        word = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
        word += rng.choice(("", "'s"))
        assert len(syllable_sounds(word)) == count_syllables(word)
        assert len(syllabify(word)) <= count_syllables(word)


def test_get_stats(ps):
    stats = ps.get_stats()
    assert list(stats) == list(PHON_STATS_DESC)
    for key in PHON_STATS_DESC:
        assert stats[key] == pytest.approx(getattr(ps, key), nan_ok=True)


def test_print_stats(capsys, ps):
    ps.print_stats()
    assert capsys.readouterr().out.count("|") == len(PHON_STATS_DESC) + 1


def test_no_sounds():
    """A text without sounds has every share and ratio undefined rather than 0"""
    assert all(isnan(value) for value in PhonStats("123 456 7.89 2024").get_stats().values())
    vowels = PhonStats("a I oh")
    assert vowels.p_vowels == 1.0
    assert isnan(vowels.p_heavy_clusters)
