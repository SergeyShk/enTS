import anyts
import anyts.extractors
import pytest

from ents import CharNgramsExtractor, SentsExtractor, WordsExtractor
from ents.constants import STOPWORDS
from ents.extractors import split_paragraphs


@pytest.mark.parametrize(
    "extractor, core",
    [
        (SentsExtractor, anyts.SentsExtractor),
        (WordsExtractor, anyts.WordsExtractor),
        (CharNgramsExtractor, anyts.CharNgramsExtractor),
    ],
)
def test_classes_of_the_core(extractor, core):
    """The hooks are methods of the class, not tokenizers bound to the object"""
    assert issubclass(extractor, core)
    assert extractor().tokenizer is None


def test_hooks():
    assert list(SentsExtractor().sentenize("Dr. Smith came. Did he?")) == [
        "Dr. Smith came.",
        "Did he?",
    ]
    assert list(WordsExtractor().tokenize("I don't know!")) == ["I", "don't", "know", "!"]
    assert WordsExtractor().lemmatize("children") == "child"
    assert list(CharNgramsExtractor().tokenize("Mary's?")) == ["Mary's", "?"]


def test_split_paragraphs_of_the_core():
    assert split_paragraphs is anyts.extractors.split_paragraphs


class TestSentsExtractor:
    @pytest.mark.parametrize(
        "text, expected",
        [
            (
                "Dr. Smith met Mr. Brown. They talked.",
                ("Dr. Smith met Mr. Brown.", "They talked."),
            ),
            ("It is 5 p.m. now.", ("It is 5 p.m. now.",)),
            ("We came at 5 p.m. He left.", ("We came at 5 p.m.", "He left.")),
            ("Apples, pears, etc. Then we left.", ("Apples, pears, etc.", "Then we left.")),
            ("J. K. Rowling wrote it. It sold.", ("J. K. Rowling wrote it.", "It sold.")),
            ("I'm fine... Thanks!", ("I'm fine...", "Thanks!")),
            ("Go now... and then stop.", ("Go now... and then stop.",)),
            ("Is it? she asked.", ("Is it?", "she asked.")),
        ],
    )
    def test_extract(self, text, expected):
        assert SentsExtractor().extract(text) == expected

    @pytest.mark.parametrize(
        "text, expected",
        [
            (
                "What's new\n\nFaster import\nand fewer errors\n\nThanks!",
                ("What's new", "Faster import\nand fewer errors", "Thanks!"),
            ),
            ("Introduction\nThe book is about cats.", ("Introduction", "The book is about cats.")),
            ("Shopping list\n- apples\n- pears", ("Shopping list", "- apples", "- pears")),
        ],
    )
    def test_lines(self, text, expected):
        assert SentsExtractor().extract(text) == expected


class TestWordsExtractor:
    def test_contractions_are_words(self):
        text = "I don’t think Mary's cat can't swim, it’s she's scared."
        assert WordsExtractor().extract(text) == (
            "I",
            "don’t",
            "think",
            "Mary's",
            "cat",
            "can't",
            "swim",
            "it’s",
            "she's",
            "scared",
        )

    @pytest.mark.parametrize(
        "number",
        [
            "+7",
            "1,500.50",
            ".08",
            "3/4",
            "12/03/2020",
            "3:30",
            "1st",
            "22nd",
            "3rd",
            "100th",
            "1990s",
        ],
    )
    def test_filter_nums(self, number):
        assert WordsExtractor(filter_nums=True).extract(f"It was {number} here.") == (
            "It",
            "was",
            "here",
        )

    @pytest.mark.parametrize("word", ["'90s", "’90s", "1990's", "'71", "’72", "'60's"])
    def test_filter_years(self, word):
        assert WordsExtractor.number_pattern.fullmatch(word)

    @pytest.mark.parametrize("word", ["Q3", "3.5x", "1e6", "COVID", "s"])
    def test_words_with_digits(self, word):
        assert not WordsExtractor.number_pattern.fullmatch(word)

    def test_negative_number(self):
        """The segmenter takes the sign apart from the number, and the sign is punctuation"""
        assert WordsExtractor(filter_nums=True).extract("It was -5 here.") == (
            "It",
            "was",
            "here",
        )

    def test_stopwords(self):
        text = "Oh, I don’t think it’s the cat that we've seen somewhere in the past."
        assert WordsExtractor(stopwords=STOPWORDS).extract(text) == (
            "think",
            "cat",
            "seen",
            "past",
        )

    def test_use_lexemes(self):
        """The lemmas come before the lower case and the stop words"""
        text = "The children weren't in London, but they'd seen 3 mice."
        assert WordsExtractor(use_lexemes=True).extract(text) == (
            "the",
            "child",
            "be",
            "in",
            "London",
            "but",
            "they",
            "see",
            "3",
            "mouse",
        )
        extractor = WordsExtractor(
            use_lexemes=True, lowercase=True, filter_nums=True, stopwords=STOPWORDS
        )
        assert extractor.extract(text) == ("child", "london", "see", "mouse")


class TestCharNgramsExtractor:
    def test_within_words(self):
        """The words of the segmenter: a contraction keeps its apostrophe, punctuation is dropped"""
        ce = CharNgramsExtractor(n=3, within_words=True)
        assert ce.extract("Don't stop!") == ("Don", "on'", "n't", "sto", "top")
