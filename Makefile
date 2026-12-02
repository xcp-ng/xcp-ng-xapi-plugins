# Makefile to run static code checkers locally

FORMATS =
FORMATS += autopep8
FORMATS += pycodestyle
FORMATS += pydocstyle
FORMATS += pyright
FORMATS += ruff
FORMATS += uv-lock

TESTS =
TESTS += wox

.PHONY: all format test $(FORMATS) $(TESTS)

all: $(FORMATS) $(TESTS)

format: $(FORMATS)

test: $(TESTS)

$(FORMATS) $(TESTS):
	uv run prek -a $@
