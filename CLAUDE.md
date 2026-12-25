# CLAUDE.md

Guidance for Claude Code in this repository. Keep it under 200 lines and do not
repeat what README, `docs/` or the ADRs say: link to them.

## What this is

`ingot-pymongo`: an addon of [Ingots](https://github.com/ak-ingots/ingots)
for PyMongo. A connection wrapper, not an SDK: PyMongo is given as it is.
A library (ADR 0003), Python >= 3.14, part of the
[ak-ingots](https://github.com/ak-ingots) ecosystem; the meta repository
`ingots-libs` holds the ecosystem-wide decisions in `docs/adr/`.

## Layout

- `project.py`: `MongoDbProject`, with `MongoDbSettingsUnit` (`settings/`,
  the configs `MONGODB_*` in `settings/configs.py`) and `MongoDbLoggingUnit`
  (`logging/`, the logger `ingot_pymongo`).
- `mongodb/`: the MongoDB unit; `clients/` the clients, `BaseMongoDbClient`,
  a component holding PyMongo's `AsyncMongoClient`, with hooks for its
  configs; `DefaultMongoDbClient` on `MONGODB_DEFAULT_*`.
- `py_bootstrap/`, the domain `ingot-pymongo` of ak-py-bootstrap (entry
  point `py_bootstrap`): `project/` (`ingot-pymongo/project`, including
  `ingots/project` and owning its files that differ: `project.py`,
  `settings.py`, `logging.py`, `mongodb.py`); the templates are plain, and
  no tool of the checks reads them (`*.tmpl`). The domain test is
  `tests/py_bootstrap/`.
- `tests/test_readme.py` runs the README for consumers; `make integration`
  runs `tests/test_server.py` against the MongoDB of `docker-compose.yml`,
  in `make check` too: it needs Docker. `python -m ingot_pymongo` runs the
  addon on its own (prefix `INGOT`).

## Commands

Everything goes through `make` (run `make` alone for the target list); uv
provides the environments and interpreters.

```bash
make check        # what CI runs: lint, test, coverage, wheel-test, integration, cl-check
make lint         # black --check, isort --check, flake8, mypy --strict
make test         # unittest on the working tree
make coverage     # the same under coverage; fails below 99%
make wheel-test   # unittest on the built wheel, PYTHONS="3.14 3.15"
make integration  # tests.test_server against MongoDB in Docker
make format       # isort, black
```

One test: `uv run python -m unittest tests.test_canary.CanaryTestCase`.

## Rules

The rules of every package, the commits, GitHub, the releases, the code
and the comments, are in the `CLAUDE.md` of the meta repository
(`ingots-libs`, next to this one) and in its `docs/adr/`. Of this package:

- Versions start at 0.10.0: the name holds older releases, up to 0.9.0 on
  TestPyPI, and a version is published only once.
- The supported interpreters are listed in three places with nothing linking
  them: `PYTHONS` in the Makefile, the classifiers and the `wheel` matrix in
  `.github/workflows/ci.yml`. Change them together.
- A unit lives in the `__init__.py` of its package, as in `ingots.defaults`,
  and a class takes the prefix `MongoDb`, so that an application imports it
  under its own name.

## Design

The settings it extends are documented in `ingots`:
`docs/defaults/settings.md` and `docs/defaults/addon.md`.
The design of the addon is `docs/design/pymongo/` of the meta repository.
