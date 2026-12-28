"""The pages of the documentation match the code"""

import os
import subprocess
import sys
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
EXAMPLES = [page for page in PAGES.pages if "``` python\n" in page.read_text(encoding="utf-8")]
RUN_EXAMPLES = """
import sys
from pathlib import Path

import matplotlib
from anyts.testing import example_errors

matplotlib.use("Agg")
sys.exit("\\n".join(example_errors(Path(sys.argv[1]).read_text(encoding="utf-8"))) or None)
"""


@pytest.mark.core_sync
def test_signatures_match_the_code():
    assert PAGES.signature_errors() == []


@pytest.mark.usefixtures("default_dictionary", "default_literature")
def test_readme_examples():
    assert doctest_errors(ROOT / "README.md", need_datasets=True) == []


@pytest.fixture(scope="session")
def data_dir(tmp_path_factory):
    """Directory where the pages download the datasets, once for all of them"""
    return tmp_path_factory.mktemp("ents_data")


@pytest.mark.network
@pytest.mark.parametrize("page", EXAMPLES, ids=lambda page: str(page.relative_to(PAGES.docs)))
def test_examples(page, data_dir, tmp_path):
    # A page runs in an interpreter of its own, without the modules the tests have imported
    completed = subprocess.run(
        [sys.executable, "-c", RUN_EXAMPLES, str(page)],
        capture_output=True,
        check=False,
        cwd=tmp_path,
        encoding="utf-8",
        env={**os.environ, "ENTS_DATA_DIR": str(data_dir)},
    )
    assert completed.returncode == 0, completed.stderr
