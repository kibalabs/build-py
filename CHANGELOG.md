# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) with some additions:
- For all changes include one of [PATCH | MINOR | MAJOR] with the scope of the change being made.

## [Unreleased]

### Added

### Changed
- [PATCH] Fixed ty's `missing-direct-dependency` never running: it needs ty's uv integration (`project-manager.project = "uv"`), which `type-check` now turns on

### Removed

## [0.2.0] - 2026-12-10

### Added
- [MINOR] Added `publish-dev`, which publishes a dev version (`X.Y.(Z+1).devN`, where N is the commits since the `vX.Y.Z` tag) with `uv build` and `uv publish`, and skips when the current version isn't tagged yet (a version bump waiting for its release) or when the tag is the current commit
- [MAJOR] Changed version script to use new library
- [MAJOR] Moved all config into pyproject.toml
- [MINOR] Added ruff linting (with --new flag)
- [MINOR] Added pytest running with test-check
- [MINOR] Remove pylint completely
- [MAJOR] Switch type checking to ty by default
- [MINOR] `type-check` enables the ty rules that match the strict mypy settings build-py used before (`dynamic-function-decorator-return`, `missing-type-argument`, `redundant-cast`, `unsound-return`, `unused-ignore-comment`, `unused-type-ignore-comment`) plus `unsound-assignment` and `unsound-yield`, which stop `Any` from untyped code leaking into assignments and `yield`s, unless `--config-file-path` is given
- [MINOR] `lint-check` bans `typing.Any` and `typing_extensions.Any` (`TID251`) everywhere: annotations, generics and casts. mypy's `disallow_any_explicit` covered this and ty does not. `ANN401` stays ignored because `TID251` covers it
- [MINOR] `type-check` also enables `missing-override-decorator` (every override needs `@override`, so ty reports overrides that stop overriding) and `blanket-ignore-comment` (`# ty: ignore` must name its rules)
- [MINOR] `type-check` reports ty warnings (for example `unused-awaitable`, `deprecated`, `possibly-missing-submodule`) as errors, so the CI annotations fail on them like a local run already did
- [MINOR] `type-check` enables ty's `missing-direct-dependency`: importing a package that the project only gets through another package is an error, so it has to be declared directly
- [MINOR] `lint-check` enables `B904` (`raise` inside `except` without `from`, which loses the original traceback), `UP006` and `UP007` (`list[...]` and `X | None` instead of `List[...]` and `Optional[...]`)

### Changed
- [MAJOR] Updated ty to 1.0
- [PATCH] Fixed version script appending a second dev part with bump-my-version 1.6.7
- [PATCH] Fixed `version` and `publish-dev` rewriting other values in pyproject.toml that contain the current version (for example the 0.1.1 inside a `kiba-build==0.1.11.dev23` pin): only the `version = "..."` line changes
- [PATCH] Fixed `test-check` reporting success when test files fail to import: collection errors are now reported as errors
- [MINOR] `lint-check`, `type-check`, `security-check` and `test-check` exit with code 1 when they print a report with any error or warning (what the report already calls "Failed"), so `make` chains stop on them. With `--output-file` they still exit 0 and leave the status to whatever reads the annotations
- [PATCH] Declared `click` and `typing-extensions`, which build-py imports but only had through other packages
- [PATCH] Replaced `simple-chalk` (no release since 2018) with `click.style` for coloured output

### Removed
- [MAJOR] Removed mypy: `type-check --mypy` and the bundled `[tool.mypy]`/`[tool.pydantic-mypy]` config are gone, `type-check` only runs ty
- [MAJOR] Removed the unused `asyncclick` dependency. Projects whose scripts import `asyncclick` must now declare it themselves

## [0.1.10] - 2024-08-22

### Changed
- [MAJOR] Changed all commands to accept multiple paths and removed --directory input
- [MINOR] Updated dependencies

## [0.1.9] - 2023-08-22

### Changed
- [MINOR] Updated dependencies

## [0.1.8] - 2023-02-16

### Changed
- [MINOR] Update mypy to 1.0.0
- [PATCH] Fix for github annotations

## [0.1.7] - 2022-11-15

### Changed
- [MINOR] Update mypy config to avoid crash

## [0.1.6] - 2022-11-08

### Added
- [MINOR] Added bandit security checking

### Changed
- [MINOR] Improved parsing mypy results
- [MINOR] Allowed passing in custom config files for mypy and pylint

## [0.1.5] - 2022-07-19

### Changed
- [MINOR] Updated pylint to allow longer names

## [0.1.4] - 2022-01-26

### Added
- [MINOR] Added versioning command
- [MINOR] Added deploying pre-release on push to main

## [0.1.3] - 2021-08-18

### Changed
- [MINOR] Updated pylint config for binascii

## [0.1.2] - 2021-06-09

### Added
- [MINOR] Added deployment to pypi
- [MINOR] Added static files to setup.py

## [0.1.1] - 2021-05-18

### Added
- [MINOR] Added executable scripts

## [0.1.0] - 2021-05-17

### Added
- [MAJOR] Initial Commit
