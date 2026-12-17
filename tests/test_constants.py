from anyts.utils import fold_form

from ents.constants import STOPWORDS


def test_stopwords():
    assert all(fold_form(word) == word for word in STOPWORDS)
    contracted = {word for word in STOPWORDS if "'" in word}
    assert {"don't", "it's", "we'll"} <= contracted
    assert {word.replace("'", "’") for word in contracted} <= STOPWORDS
