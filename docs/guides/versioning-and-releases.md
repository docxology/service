# Versioning and releases

`service` uses calendar versioning (`YYYY.MM.DD[.N]`). The version must agree in
`pyproject.toml` (`[project].version`), `CITATION.cff` (`version`), and the
newest numbered `CHANGELOG.md` heading.

The planned development version is `2026.12.29`.

`scripts/check_versioning.py` verifies these three locations (and any
`src/<package>/__init__.py` `__version__` when present; this repository keeps
`service_processor.py` at the top level and has no package `__version__`).

Before release:

1. Update the version in `pyproject.toml`, `CITATION.cff`, and
   `docs/manuscript/config.yaml` (`paper.version`).
2. Move `CHANGELOG.md` entries under the new version heading and add
   `docs/releases/v<version>.md` with validation evidence.
3. Run the commands in [../verification.md](../verification.md).
4. Tag only with maintainer authorization. Never move or delete tags or
   minted DOIs.

Keep the release date with the corresponding historical version. Replace the
planned marker and set `date-released` in `CITATION.cff` when the version ships.
