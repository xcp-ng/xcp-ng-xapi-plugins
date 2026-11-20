# Makefile to run static code checkers locally

CHECKER =
CHECKER += autopep8
CHECKER += flake8
CHECKER += py27compat
CHECKER += pycodestyle
CHECKER += pydocstyle
CHECKER += pyright
CHECKER += ruff

BUILD =
BUILD += strip-compat

MAIN =
MAIN += wox

.PHONY: all build checker main $(BUILD) $(CHECKER) $(MAIN)

all: build checker main

# Equivalent to the GitHub Actions workflow in .github/workflows/build.yaml
build: $(BUILD)

# Equivalent to the GitHub Actions workflow in .github/workflows/checker.yml
checker: $(CHECKER)

# Equivalent to the GitHub Actions workflow in .github/workflows/main.yml
main: $(MAIN)

autopep8:
	uv run --group checker autopep8 -r --diff --max-line-length 120 SOURCES tests

flake8:
	uv run --group checker flake8 SOURCES tests

py27compat:
	sh ./scripts/py27compat.sh SOURCES tests

pycodestyle:
	uv run --group checker pycodestyle SOURCES tests

pydocstyle:
	uv run --group checker pydocstyle SOURCES tests

pyright:
	uv run --group checker pyright

ruff:
	uv run --group checker ruff check

strip-compat:
	uv run --python 3.12 --group build scripts/check_stripped_compat.sh all

wox:
	rm -rf .venv
	python3 -m venv .venv
	./.venv/bin/pip install wox
	./.venv/bin/wox
