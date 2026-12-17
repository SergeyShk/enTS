"""
The pages include the sections of the pages of anyTS (--8<-- "page:section"), fetched into
docs/core by scripts/core_docs.py
"""

import re
from pathlib import Path

import pytest

DOCS = Path(__file__).parent.parent / "docs"
CORE = DOCS / "core"
PAGES = sorted(path for path in DOCS.rglob("*.md") if not path.is_relative_to(CORE))
INCLUDE = re.compile(r'^--8<-- "(?P<page>[\w/.-]+\.md):(?P<name>[\w-]+)"$', re.MULTILINE)
SECTION = re.compile(r"^<!-- --8<-- \[start:(?P<name>[\w-]+)\] -->$", re.MULTILINE)


@pytest.mark.core_sync
@pytest.mark.parametrize("page", PAGES, ids=[str(page.relative_to(DOCS)) for page in PAGES])
def test_core_sections(page):
    for include in INCLUDE.finditer(page.read_text(encoding="utf-8")):
        core_page = CORE / include["page"]
        assert core_page.is_file(), f"missing {core_page}: run uv run python scripts/core_docs.py"
        names = SECTION.findall(core_page.read_text(encoding="utf-8"))
        assert include["name"] in names, f"no section {include['name']} in {include['page']}"
