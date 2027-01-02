# Changelog

All notable changes to `service` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

### Fixed

- Reject unrelated XML before replacing a loaded service catalog or an export.

### Added

- Committed `uv.lock` and switched CI to pinned `astral-sh/setup-uv` with `uv sync --locked` / `uv run --locked`; documented the locked dev/chart setup.

### Changed

- Append `Annual Price` to `retainers.csv`. Annual retainers now put the
  amount in this column and leave `Monthly Price` blank. The first seven
  columns keep their positions. Readers that expect exactly seven fields
  must accept an eighth.

### Security

- Refresh `uv.lock` so the chart dependency graph resolves only Pillow 13.0.0
  (Python 3.11+), gate the `charts` extra to Python 3.11+, and keep a Pillow
  security floor in `[tool.uv]`.

## [2026.12.29] (planned)

### Changed

- Adopt calendar versions for development and preserve earlier release identifiers.

## [0.1.0] - 2026-12-26

### Added

- PEP 621 package metadata in `pyproject.toml` at version `0.1.0`, with a
  `dev` extra (`pytest`, `pyyaml`) and a `charts` extra (`matplotlib`).
- Repository-standard documentation tree: documentation index, guides for
  setup, testing, manuscript rendering, and releases, plus
  `docs/verification.md` and a real `docs/api/index.md` for
  `service_processor.py`.
- Deterministic offline manuscript validation and rendering via
  `scripts/render_manuscript.py` (`--check` verifies the render manifest).
- Version consistency script, changelog, release notes, and citation version.

### Changed

- `docs/manuscript/config.yaml` now declares `paper.version` and the ordered
  list of the existing manuscript sections.
- CI runs the unittest suite, version check, and manuscript validation/render.
