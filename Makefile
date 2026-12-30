.PHONY: help uv deps lock lint ruff format mypy test test-cov test-examples clean clean-build clean-pyc clean-test build publish publish-test docs-core docs-build docs-serve docs-deploy notebooks demo demo-login demo-upload
.DEFAULT_GOAL := help
APP_PATH := ents
TESTS_PATH := tests
DEMO_PATH := demo
EXAMPLES_PATH := examples
SCRIPTS_PATH := scripts
# The ruff-format pre-commit hook formats the Python of Markdown code blocks as well
MARKDOWN_FILES := $(shell git ls-files '*.md')
HF_SPACE := SergeyShk/enTS

help: ## Show the list of commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "%-20s %s\n", $$1, $$2}'

uv: ## Check that uv is installed
	@which uv >/dev/null 2>&1 || { \
		echo "uv is not installed. Run 'curl -LsSf https://astral.sh/uv/install.sh | sh' or 'brew install uv'"; \
		exit 1; \
	}

deps: uv ## Install dependencies
ifeq ($(MODE), ci)
	uv sync --locked --all-groups
else
	uv sync --all-groups
endif

lock: uv ## Upgrade the lock file to the latest dependency versions
	uv lock --upgrade

lint: ruff mypy ## Run all code checks

ruff: deps ## Check and format the code with ruff
ifeq ($(MODE), ci)
	uv run ruff check $(APP_PATH) $(TESTS_PATH) $(DEMO_PATH) $(EXAMPLES_PATH) $(SCRIPTS_PATH) conftest.py
	uv run ruff format $(APP_PATH) $(TESTS_PATH) $(DEMO_PATH) $(EXAMPLES_PATH) $(SCRIPTS_PATH) conftest.py $(MARKDOWN_FILES) --check
else
	uv run ruff check $(APP_PATH) $(TESTS_PATH) $(DEMO_PATH) $(EXAMPLES_PATH) $(SCRIPTS_PATH) conftest.py --fix
	uv run ruff format $(APP_PATH) $(TESTS_PATH) $(DEMO_PATH) $(EXAMPLES_PATH) $(SCRIPTS_PATH) conftest.py $(MARKDOWN_FILES)
endif

format: deps ## Format the code
	uv run ruff format $(APP_PATH) $(TESTS_PATH) $(DEMO_PATH) $(EXAMPLES_PATH) $(SCRIPTS_PATH) conftest.py $(MARKDOWN_FILES)

mypy: deps ## Check types with mypy
	uv run mypy

test: docs-core ## Run the tests
	uv run pytest -m "not network and not examples"

test-cov: docs-core ## Run the tests with a coverage threshold
	uv run pytest -m "not network and not examples" --cov $(APP_PATH)

test-examples: deps ## Run the examples of the docs against their results
	uv run pytest -m examples

clean: clean-build clean-pyc clean-test ## Remove all artifacts
	rm -f .coverage coverage.xml

clean-build: ## Remove build artifacts
	rm -fr build/ dist/ .eggs/ target/
	find . -name '*.egg-info' -exec rm -fr {} +
	find . -name '*.egg' -exec rm -f {} +

clean-pyc: ## Remove bytecode artifacts
	find . -name '*.pyc' -delete
	find . -name '*.pyo' -delete
	find . -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true

clean-test: ## Remove test and lint caches
	rm -fr .pytest_cache .mypy_cache .ruff_cache

build: clean uv ## Build the distribution
	uv build
	ls -l dist

publish: build ## Publish a release to PyPI
	uv publish

publish-test: build ## Publish a release to TestPyPI
	uv publish --index testpypi

docs-core: deps ## Fetch the pages of anyTS that the documentation includes; ANYTS_DIR=../anyTS takes a local clone
	uv run python scripts/core_docs.py $(ANYTS_DIR)

docs-build: docs-core ## Build the documentation
	rm -fr site/
	uv run mkdocs build --strict

docs-serve: docs-core ## Serve the documentation locally
	uv run mkdocs serve

docs-deploy: docs-core ## Deploy the documentation
	uv run mkdocs gh-deploy --strict

notebooks: uv ## Run the notebooks of examples/ and write their output into the files
	uv sync --group examples
	uv run pytest --nbmake --overwrite $(EXAMPLES_PATH) -p no:cacheprovider
	uv run nbstripout --keep-output --keep-count --extra-keys metadata.language_info.version $(EXAMPLES_PATH)/*.ipynb

demo: deps ## Run the demo locally
	uv run --with "gradio>=6.33,<7" python $(DEMO_PATH)/app.py

demo-login: uv ## Log in to Hugging Face to upload the demo
	uvx --from huggingface_hub hf auth login

demo-upload: uv ## Upload the demo to its Space on Hugging Face
	uvx --from huggingface_hub hf upload $(HF_SPACE) $(DEMO_PATH) . --repo-type space --delete "__pycache__/*" --exclude "__pycache__/*"
