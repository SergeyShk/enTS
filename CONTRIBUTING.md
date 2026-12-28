# Contributing

Bug reports, ideas and pull requests are welcome.

## Reporting a bug or proposing an idea

Open an [issue](https://github.com/SergeyShk/enTS/issues/new/choose) using a template. A bug report needs a minimal code example with the text that reproduces it, the expected and actual behaviour, and the versions of enTS and its dependencies (`ents --version`), Python and the OS. A proposal needs the statistic or tool you want and the source (paper, library) it relies on: the library follows published definitions, not formulas of its own.

## Development environment

The project uses [uv](https://docs.astral.sh/uv/) for dependencies and [ruff](https://docs.astral.sh/ruff/) for linting and formatting. Python 3.11 or newer is required.

```bash
git clone https://github.com/SergeyShk/enTS.git
cd enTS

make deps                   # create the environment and install all dependencies
uv run pre-commit install   # hooks: linters on commit, tests on push
```

The full list of commands is in `make help`.

## Checks

Before submitting a pull request, these must pass:

```bash
make lint        # ruff check --fix, ruff format (code and Python in Markdown), mypy
make test        # pytest: tests and docstring examples (doctest), without the network
make docs-build  # mkdocs build --strict, if the documentation changed
make test-examples  # the examples of the pages, if they or the numbers changed; needs Graphviz
```

CI runs the same on Python 3.11-3.15 and the free-threaded 3.14t and 3.15t (Linux) and on Windows and macOS for one Python version.

## What a pull request is expected to contain

- **One topic per pull request.** Unrelated changes go separately.
- **Tests.** New code is covered by tests in `tests/` (mirroring the package), coverage stays at 100%. A test that downloads data is marked `network`; CI runs these in a job of their own. The values of new metrics are checked against an example computed by hand or against a reference implementation (textstat, py-readability-metrics, textacy, LexicalRichness and the like).
- **Documentation.** Every module has a page in `docs/`. Examples in docstrings and documentation show the actual output. The pages of the parts that come from [anyTS](https://github.com/SergeyShk/anyTS) include its text (`--8<-- "page:section"`), which `make docs-core` fetches into `docs/core` at the version of `uv.lock`; `make docs-serve ANYTS_DIR=../anyTS`, like the other targets that need the pages, takes them from a local clone of anyTS to preview its unreleased changes.
- **Sources.** A new statistic cites the source of its formula in the docstring and on the documentation page; the implementation is checked against it, and differences from other libraries are stated explicitly.
- **Compatibility.** What a version promises is in [Compatibility](https://sergeyshk.github.io/enTS/installation/#compatibility): a change that breaks the API for users waits for a major version, and a change of the numbers of a statistic comes with an explanation in the pull request description, for the release notes. A public parameter with a default is keyword-only (`tests/test_api.py`).
- **Style.** Code is formatted with ruff (`make format`), types are checked with mypy, docstrings are in the project format (`Description`, `Arguments`, `Returns`, `Raises`, `Example`). Comments do not repeat what the code already says.
- **Commits.** Messages in English, imperative mood: "Add ...", "Fix ...", "Remove ...".

The pull request description answers two questions: what was done and why. If it closes an issue, mention its number.

## Repository layout

- `ents/` - the package.
- `tests/` - tests mirroring the package; `tests/test_docs.py` checks the signatures of the pages and runs their examples.
- `docs/` - MkDocs (Material) documentation, `mkdocs.yml` - its navigation.
- `scripts/` - the download of the anyTS pages of the documentation, the builds of the datasets and resources, the check of the scansion, the figure of the pipeline, the comparison with other libraries, the comparison of the outputs of the notebooks with the committed ones.
- `demo/` - the Gradio demo for Hugging Face Spaces (`make demo` runs it locally).
- `examples/` - notebooks with examples; their dependencies are a group of their own (`uv sync --group examples`), after a change the notebooks run with `make notebooks`, and the outputs stay in the files.
- `.github/workflows/` - CI (`ci.yml`), publishing (`publish.yml`), documentation (`docs.yml`), the demo (`demo.yml`, on a release and by hand), the notebooks (`examples.yml`, every week and by hand; it fails when an output has changed).

The version lives in `pyproject.toml`; releases are made through GitHub Releases, changes are described in the release notes, there is no separate CHANGELOG file.
