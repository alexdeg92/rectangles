PYTHON ?= $(shell for p in python3 python3.14 python3.13 python3.12 python3.11 python3.10; do \
	$$p -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null && echo $$p && break; done)
BIN := .venv/bin
A ?= 0,0 4,4
B ?= 2,2 6,6

.PHONY: e2e test lint format demo run install clean
.DELETE_ON_ERROR:

e2e: install
	$(BIN)/pytest -q

test: e2e

lint: install
	$(BIN)/ruff check rectangles tests
	$(BIN)/black --check rectangles tests
	$(BIN)/mypy rectangles

format: install
	$(BIN)/ruff format rectangles tests
	$(BIN)/black rectangles tests

demo: install
	$(BIN)/python -m rectangles.demo

run: install
	$(BIN)/python -m rectangles "$(A)" "$(B)" --plot

install: $(BIN)/activate

$(BIN)/activate: pyproject.toml
	@test -n "$(PYTHON)" || { echo "Python 3.10 or newer is required: make test PYTHON=/path/to/python3"; exit 1; }
	$(PYTHON) -m venv --clear .venv
	$(BIN)/pip install --quiet --upgrade pip
	$(BIN)/pip install -qq -e ".[dev]"
	@touch $@

clean:
	rm -rf .venv .pytest_cache .ruff_cache .hypothesis .coverage *.egg-info
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
