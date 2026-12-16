# Contributing

Thanks for your interest. Issues and pull requests are welcome, especially data corrections.

## Getting set up

```bash
pip install -e ".[dev]"
python data/fetch.py
```

No API keys are needed.

## Before you open a pull request

```bash
ruff check .
ruff format .
pytest
```

CI runs the same checks. Tests run offline against `data/processed/`.

## Data corrections

If a figure looks wrong, please open an issue with the country, airport or airline, the year, the value you expected and a link to its source. Hand-collected tables live in `data/manual/`, and every row there needs a source.

## Style

- Plain, clear names and short docstrings that explain why, not just what.
- Never present an estimate as a fact. If a number is estimated, modelled or projected, say so where it is used.
