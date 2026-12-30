# Makefile to run static code checkers locally

FORMATS =
FORMATS += autopep8
FORMATS += py27-checksyntax
FORMATS += py36-checksyntax
FORMATS += pycodestyle
FORMATS += pydocstyle
FORMATS += pyright
FORMATS += ruff
FORMATS += uv-lock

TESTS =
TESTS += py27-pytest
TESTS += py36-pytest
TESTS += py312-pytest

.PHONY: all format test $(FORMATS) $(TESTS)

all: $(FORMATS) $(TESTS)

format: $(FORMATS)

test: $(TESTS)

$(FORMATS) $(TESTS):
	uv run prek -a $@
