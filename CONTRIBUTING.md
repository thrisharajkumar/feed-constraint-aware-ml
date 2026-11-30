# Contributing

Thanks for your interest in FEED. Issues and pull requests are welcome, especially on data collection, food-safety rules for other regions, and learned routing.

## Set up

```bash
git clone https://github.com/thrisharajkumar/feed-constraint-aware-ml.git
cd feed-constraint-aware-ml
python -m venv .venv && source .venv/bin/activate
pip install -e ".[all]"
pre-commit install
```

## Before opening a pull request

```bash
make lint        # ruff check + format check
make test        # fast tests
make test-all    # includes paper-regression tests
make docs-build  # mkdocs build --strict
```

## Ground rules

- **Never weaken the safety gate silently.** Any change that can allow more donations needs a test showing why it is still safe.
- **Do not change the paper's numbers by accident.** `tests/test_provenance.py` and `tests/test_paper_results.py` must stay green; if a change is intentional, say so in the pull request.
- Keep assumptions in `SimConfig`, not as constants scattered in code.
- Do not commit real photos, locations or personal data. Pilot data stays out of this repository.
- Code style: ruff (line length 100), type hints, Google-style docstrings.
