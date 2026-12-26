# Contributing to service

1. Read [AGENTS.md](AGENTS.md), [docs/README.md](docs/README.md), and
   [docs/repository-standard.md](docs/repository-standard.md).
2. Create a focused branch from `main`.
3. Keep `service_processor.py`, XML catalog handling, CLI docs, tests, and
   `CHANGELOG.md` in sync. Make catalog edits in XML and regenerate derived
   outputs rather than hand-editing generated files.
4. Run the local checks in [docs/verification.md](docs/verification.md):

   ```bash
   python3 -m unittest discover -s tests -v
   python3 scripts/check_versioning.py
   python3 scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
   python3 scripts/render_manuscript.py --root . --check
   ```

5. Open a pull request with problem, change, and validation evidence. Required
   CI checks must pass; do not bypass gates. Never force-push, move tags, or
   commit machine-local absolute paths or secrets.
