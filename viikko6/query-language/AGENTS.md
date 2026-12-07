# viikko6/query-language

Independent `uv` project (Python 3.14). Run commands from this directory.

## Commands
- Demo: `uv run python src/index.py` (fetches player data from the NHL stats URL).
- Tests: `uv run pytest -q` (tests live in `src/tests/`).

## Layout
- `src/matchers.py` — provided matcher classes; do not reimplement their logic.
- `src/query_builder.py` — fluent `QueryBuilder` used to build matchers.
- `src/query_parser.py` — `parse(query: str)` turns a string query into a matcher.
- `src/statistics.py` — `Statistics.matches(matcher)` applies `matcher.test(player)`.
- `src/tests/` — pytest tests (`*_test.py`); `src/tests/__init__.py` lets tests import `src/` modules directly.
- `QUERY_LANGUAGE.md` — query language syntax and implementation notes (Mermaid diagrams).

## Parser rules
- The parser must build matchers **only** through `QueryBuilder`, never by constructing matcher classes directly.
- Query language: `team = XXX`, `<attribute> >= <number>`, `<attribute> < <number>`, combined with `and`/`or` (`and` binds tighter than `or`).
- `parse("team = NYR and goals >= 10 and goals < 20")`.

## Conventions
- Tests use `unittest.TestCase` style (see other viikko projects).
- Generated files (`__pycache__/`, `.pytest_cache/`, `.venv/`) are gitignored.
