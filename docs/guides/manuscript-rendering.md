# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — paper metadata (`paper.title`, `paper.version`, `authors`,
  `files`, `publication`)
- `references.bib` — bibliography
- ordered sections: `00_abstract.md`, `01_catalog_model.md`,
  `02_export_workflow.md`, `03_verifying_outputs.md`, `04_limitations.md`,
  `99_references.md`
- `preamble.md` and `assets/` — rendering preamble and the checked-in
  Graphviz workflow diagram (`catalog-workflow.dot` / `.png`)

## Offline validate, render, and check

The standard renderer validates that every listed section exists, is
non-empty, and has no unresolved placeholders, then writes Markdown and HTML
plus a deterministic SHA-256 manifest under `output/manuscript/`:

```bash
python3 -m pip install pyyaml   # if not already installed
python3 scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
python3 scripts/render_manuscript.py --root . --check
```

`output/manuscript/` is ignored by Git and never hand-edited.

## Full template PDF workflow

The repository also retains the pinned `docxology/template` pipeline
instructions in [../manuscript/README.md](../manuscript/README.md). That
path clones the template at commit `87704fe`, stages
`docs/manuscript/assets/catalog-workflow.png` into `output/figures/`, and
renders/validates the PDF with Pandoc and XeLaTeX.
