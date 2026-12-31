# Getting started

`service` is a Python toolkit for maintaining a professional services catalog
in XML and generating JSON, CSV, reports, and visualizations from it. Core
commands use only the Python standard library (Python 3.9+; CI exercises
3.12 and 3.13). Install the optional dependencies when you need PNG charts or
the verification tooling; PNG charts require Python 3.11+ because Pillow 13
does not support older Python versions:

```bash
uv sync --locked --extra dev --extra charts
uv run --locked python3 service_processor.py validate --xml clinamenic_service.xml --check-ids
```

Or use a plain virtual environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev,charts]"
```

The committed `uv.lock` pins the dev/chart dependencies (`pytest`, `pyyaml`,
`matplotlib` and transitive packages) so CI and local runs resolve identically.

## First check

Validate the bundled catalog:

```bash
python3 service_processor.py validate --xml clinamenic_service.xml --check-ids
```

Expect Governance, Knowledge, and Branding to load and both validation
summaries to report success; the parser also warns that the `Custom` base
price on the Grants Program Design + Management tier is converted to `0.0`.

## Local checks

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_versioning.py
python3 scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
python3 scripts/render_manuscript.py --root . --check
```

See [../verification.md](../verification.md) for what each check proves and
[../README.md](../README.md) for the full CLI guide.
