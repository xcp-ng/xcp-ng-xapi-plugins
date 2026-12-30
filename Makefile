# Makefile to run static code checkers locally

# set V to anything but 0 to run prek in verbose mode
V ?= 0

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
TESTS += wox

.PHONY: all format test $(FORMATS) $(TESTS)

all: $(FORMATS) $(TESTS)

format: $(FORMATS)

test: $(TESTS)

$(FORMATS) $(TESTS):
	uv run prek -a $(if $(filter-out 0,$(V)),-v) $@
