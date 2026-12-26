#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

python3 -m unittest discover -s tests -v
python3 scripts/check_versioning.py
python3 scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
python3 scripts/render_manuscript.py --root . --check
