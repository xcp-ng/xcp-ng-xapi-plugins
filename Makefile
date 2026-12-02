# Makefile to run static code checkers locally

CHECKER =
CHECKER += pycodestyle
CHECKER += pydocstyle

MAIN =
MAIN += wox

.PHONY: all checker main $(CHECKER) $(MAIN)

all: checker main

# Equivalent to the GitHub Actions workflow in .github/workflows/checker.yml
checker: $(CHECKER)

# Equivalent to the GitHub Actions workflow in .github/workflows/main.yml
main: $(MAIN)

pycodestyle:
	rm -rf .venv
	python3 -m venv .venv
	./.venv/bin/pip install pycodestyle
	./.venv/bin/pycodestyle SOURCES tests

pydocstyle:
	rm -rf .venv
	python3 -m venv .venv
	./.venv/bin/pip install pydocstyle
	./.venv/bin/pydocstyle SOURCES tests

wox:
	rm -rf .venv
	python3 -m venv .venv
	./.venv/bin/pip install wox
	./.venv/bin/wox
