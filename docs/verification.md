# Verification — service

Run these checks from a clean checkout at the repository root. Use Python
3.11 or newer for the verification tools. The package itself supports Python
3.9 and 3.10, but the version checker uses the standard library's `tomllib`,
which first shipped in Python 3.11.

The manuscript renderer needs PyYAML. Install the locked development environment
with `uv sync --locked --python 3.11 --extra dev` and prefix the commands below
with `uv run --locked --python 3.11 --extra dev`. Alternatively, prepare a Python
3.11+ virtual environment and install `python -m pip install -e ".[dev]"` there.

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_versioning.py
python3 scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
python3 scripts/render_manuscript.py --root . --check
```

`run.sh` executes the same sequence.

| Surface | Verified by | Expected result |
| --- | --- | --- |
| Tests | `python3 -m unittest discover -s tests -v` | 28 tests pass, including strict pricing, round-2 remediation, and audit regressions |
| Versioning | `python3 scripts/check_versioning.py` | `pyproject.toml`, `CITATION.cff`, and `CHANGELOG.md` agree on `2026.12.29` |
| Manuscript sources | `scripts/render_manuscript.py` validation | all sections listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no unresolved placeholders |
| Manuscript render | render then `--check` | deterministic manifest under `output/manuscript/`; sources and outputs match digests |
| Compliance | `check_compliance.py --root .` from `template_docxology_public` | all required checks pass |

The renderer writes `output/manuscript/` (ignored by Git); never commit or
hand-edit rendered outputs. The bundled `clinamenic_service.xml` is read by
tests and CLI examples; the manuscript workflow diagram is checked in under
`docs/manuscript/assets/`.
