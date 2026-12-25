"""
The pages include the sections of the pages of anyTS (--8<-- "page:section"), fetched into
docs/core by scripts/core_docs.py, and their signature blocks match the code
"""

import doctest
import importlib
import inspect
import pkgutil
import re
from pathlib import Path

import anyts
import anyts.constants
import pytest

import ents
import ents.constants

ROOT = Path(__file__).parent.parent
DOCS = ROOT / "docs"
CORE = DOCS / "core"
PAGES = sorted(path for path in DOCS.rglob("*.md") if not path.is_relative_to(CORE))
INCLUDE = re.compile(r'^--8<-- "(?P<ref>(?P<page>[\w/.-]+\.md):(?P<name>[\w-]+))"$', re.MULTILINE)
SECTION = re.compile(
    r"^<!-- --8<-- \[start:(?P<name>[\w-]+)\] -->\n(?P<body>.*?)^<!-- --8<-- \[end:(?P=name)\] -->$",
    re.MULTILINE | re.DOTALL,
)


def core_section(page: str, name: str) -> str:
    core_page = CORE / page
    assert core_page.is_file(), f"missing {core_page}: run uv run python scripts/core_docs.py"
    sections = {
        match["name"]: match["body"]
        for match in SECTION.finditer(core_page.read_text(encoding="utf-8"))
    }
    assert name in sections, f"no section {name} in the page {page} of anyTS"
    return sections[name]


@pytest.mark.core_sync
@pytest.mark.parametrize("page", PAGES, ids=[str(page.relative_to(DOCS)) for page in PAGES])
def test_core_sections(page):
    for include in INCLUDE.finditer(page.read_text(encoding="utf-8")):
        core_section(include["page"], include["name"])


# A signature block: ``` {.python .signature} with one call on one line
SIGNATURE = re.compile(r"^``` \{\.python \.signature\}\n(\w+)\((.*)\)\n```$", re.MULTILINE)
MODULES = [
    importlib.import_module(info.name)
    for info in pkgutil.walk_packages(ents.__path__, "ents.")
    if not info.name.endswith("__main__")
]
CORE_MODULES = [
    importlib.import_module(info.name) for info in pkgutil.walk_packages(anyts.__path__, "anyts.")
]
CONSTANTS = [ents.constants, anyts.constants, *MODULES, *CORE_MODULES]
# Pages whose name is not that of their module
PAGE_MODULES = {
    "document": "ents.utils",
    "extractors": "ents.extractors",
    "datasets/eighteenthcenturypoetry": "ents.datasets",
    "datasets/englishliterature": "ents.datasets",
    "datasets/freqdict": "ents.datasets.freq_dict",
    "datasets/onestopenglish": "ents.datasets",
}


def default_text(value: object) -> str:
    """A default as a signature block writes it: a literal, a name or a constant"""
    if value is None or isinstance(value, bool | int | float | str | tuple):
        return repr(value)
    if callable(value) and hasattr(value, "__qualname__"):
        return value.__qualname__
    for module in CONSTANTS:
        for name, constant in vars(module).items():
            if name.isupper() and constant is value:
                return name
    return repr(value)


def signature_text(target: object) -> str:
    """The parameters of a callable as a signature block writes them"""
    parts = []
    keyword_only = False
    for param in inspect.signature(target).parameters.values():
        if param.kind is param.KEYWORD_ONLY and not keyword_only:
            parts.append("*")
            keyword_only = True
        if param.kind is param.VAR_POSITIONAL:
            parts.append(f"*{param.name}")
            keyword_only = True
        elif param.kind is param.VAR_KEYWORD:
            parts.append(f"**{param.name}")
        elif param.default is param.empty:
            parts.append(param.name)
        else:
            parts.append(f"{param.name}={default_text(param.default)}")
    return ", ".join(parts)


def page_target(page: Path, name: str) -> object:
    """The callable of a page: from the module of the page or the only one of the name in enTS"""
    key = page.relative_to(DOCS).with_suffix("").as_posix()
    module_name = PAGE_MODULES.get(key) or PAGE_MODULES.get(key.split("/")[0])
    if module_name is None:
        module_name = "ents." + key.removeprefix("stats/").replace("/", ".")
    try:
        module = importlib.import_module(module_name)
    except ImportError:
        module = None
    if module is not None and name in vars(module):
        return vars(module)[name]
    targets = {id(vars(m)[name]): vars(m)[name] for m in MODULES if name in vars(m)}
    return next(iter(targets.values())) if len(targets) == 1 else None


@pytest.mark.core_sync
def test_signatures_match_the_code():
    found = 0
    for page in PAGES:
        text = INCLUDE.sub(
            lambda match: core_section(match["page"], match["name"]),
            page.read_text(encoding="utf-8"),
        )
        for name, written in SIGNATURE.findall(text):
            target = page_target(page, name)
            where = page.relative_to(DOCS)
            assert target is not None, f"{where}: no {name} in enTS"
            assert written == signature_text(target), (
                f"{where}: {name}({written}) differs from the code"
            )
            found += 1
    assert found


class FloatChecker(doctest.OutputChecker):
    """Long floats compared to ten decimals: their last digits differ between versions of numpy"""

    FLOAT = re.compile(r"-?\d+\.\d{11,}")

    def check_output(self, want: str, got: str, optionflags: int) -> bool:
        def short(text: str) -> str:
            return self.FLOAT.sub(lambda match: f"{float(match[0]):.10f}", text)

        return super().check_output(short(want), short(got), optionflags)


@pytest.mark.usefixtures("default_dictionary", "default_literature")
def test_readme_examples():
    """The examples of the README print what they give"""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    parser = doctest.DocTestParser()
    runner = doctest.DocTestRunner(
        FloatChecker(), optionflags=doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS
    )
    globs: dict = {}
    failures = []
    for block in re.finditer(r"```python\n(.*?)```", text, re.DOTALL):
        line = text.count("\n", 0, block.start(1))
        test = parser.get_doctest(block[1], globs, "README.md", "README.md", line)
        report: list[str] = []
        if runner.run(test, out=report.append, clear_globs=False).failed:
            failures.append("".join(report))
    assert not failures, "\n".join(failures)
