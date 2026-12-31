# ingot-pymongo Changelog

ingot-pymongo is rewritten from scratch starting with 0.10.0; versions
up to 0.9.0 on TestPyPI are the previous implementation.

<!-- towncrier release notes start -->

## [0.23.0] - 2026-12-31
### Changed
- Moved on to ingots 0.43.

## [0.22.0] - 2026-12-26
### Changed
- Moved on to ingots 0.42.

### Fixed
- A start cancelled during the ping closes its client. A user with no password
  fails the start with "A password is required" of PyMongo, not the first query;
  a mechanism that takes none, `MONGODB-X509`, is given none: PyMongo refused it.

### Security
- **Breaking:** a `MONGODB_DEFAULT_HOST` with a user and a password in it,
  `mongodb://app:secret@db.example`, fails the start: the logs told it whole. Give
  them in `MONGODB_DEFAULT_USER` and `MONGODB_DEFAULT_PASSWORD`; a URI without
  them is taken as before.

## [0.21.0] - 2026-12-25
### Added
- Added the bootstrap `ingot-pymongo/project`, a project that works with MongoDB: its settings, logging and MongoDB units, the project, an entry point and a test, flat or as a package.

### Changed
- On ingots 0.41.

## [0.20.0] - 2026-12-24
### Changed
- On ingots 0.40.

## [0.19.0] - 2026-12-05
### Changed
- On ingots 0.39: the anonymous caller `ANONYMOUS`, with no permissions,
  in place of the provider of the callers; the base of the commands
  running an operation in `ingots.defaults.cli`.

## [0.18.0] - 2026-11-27
### Changed
- On ingots 0.38: the command line a domain of the defaults, its runner
  imported from `ingots.defaults.cli`; the configs printed on configuring
  only when `IS_PRINT_CONFIGS` is on, to the standard error.

## [0.17.0] - 2026-11-24
### Changed
- Moved on to ingots 0.37.

## [0.16.0] - 2026-11-20
### Changed
- Moved on to ingots 0.36.

## [0.15.0] - 2026-11-17
### Changed
- Moved on to ingots 0.35.

## [0.14.0] - 2026-11-14
### Changed
- Moved on to ingots 0.34.

## [0.13.0] - 2026-11-10
### Changed
- Moved on to ingots 0.33. The units of the addon that group others are named
  by their kind, as ADR 0014 of the ecosystem says: `MongoDbSettings` is
  `MongoDbSettingsUnit`, `MongoDbLogging` `MongoDbLoggingUnit`,
  `MongoDbClients` `MongoDbClientsUnit`; the clients keep their names, of
  their role.

## [0.12.0] - 2026-11-01
### Changed
- Moved on to ingots 0.32.

## [0.11.0] - 2026-10-26
### Added
- `MongoDbProject` holds `mongodb`, whose `clients.default` is a component holding PyMongo's `AsyncMongoClient` on `MONGODB_DEFAULT_HOST`, `_PORT`, `_USER`, `_PASSWORD` (a secret), `_SERVER_SELECTION_TIMEOUT` and `_IS_PING_ON_START`: awaited, it pings the server, so that a server out of reach fails the start; it gives `client` and `get_database(name)`. Another client extends `BaseMongoDbClient` with configs of its own. The extras of PyMongo are extras of the addon too.

### Changed
- Moved on to ingots 0.31 (`>=0.31.0,<0.32`).
- The classes of the addon take the prefix `MongoDb`: `MongoDbProject` from `ingot_pymongo`, `MongoDbSettings` from `ingot_pymongo.settings`, `MongoDbConfigs` from `ingot_pymongo.settings.configs` and `MongoDbLogging` from `ingot_pymongo.logging`, instead of `Project`, `Settings`, `Configs` and `Logging`.

## [0.10.0] - 2026-10-23
### Added
- Started ingot-pymongo, an addon of Ingots for PyMongo, for `ingots` 0.30.1 and later 0.30 releases. Its skeleton: `Project`, the project of the defaults with the addon's `Settings`, whose `Configs` add `MONGODB_LOGGING_LEVEL`, and `Logging`, which adds the logger `ingot_pymongo` at that level; `python -m ingot_pymongo` runs it on its own. The development automation of the ecosystem comes with it: `make check` (lint, tests on the working tree and on the built wheel for every supported Python, coverage, changelog check), towncrier news fragments, and the `ci` and `release` workflows.
