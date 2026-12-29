# Verification — service

Run these checks from a clean checkout at the repository root. Commands use
only the standard library except the manuscript renderer, which requires
`pyyaml` (install the locked dev environment with `uv sync --locked --extra dev`
and prefix commands with `uv run --locked`, or install with `python3 -m pip install -e ".[dev]"`).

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
