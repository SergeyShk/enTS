"""The pages of the documentation match the code"""

from pathlib import Path

import pytest
from anyts.testing import Pages, doctest_errors

import ents

ROOT = Path(__file__).parent.parent
# Pages whose name is not that of their module
MODULES = {
    "document": "ents.utils",
    "extractors": "ents.extractors",
    "datasets": "ents.datasets",
    "datasets/freqdict": "ents.datasets.freq_dict",
}
PAGES = Pages(ents, ROOT / "docs", modules=MODULES)


@pytest.mark.core_sync
def test_signatures_match_the_code():
    assert PAGES.signature_errors() == []


@pytest.mark.usefixtures("default_dictionary", "default_literature")
def test_readme_examples():
    assert doctest_errors(ROOT / "README.md", need_datasets=True) == []
