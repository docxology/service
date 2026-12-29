# AGENTS.md — Catalog interfaces

Follow the [documentation guide](../AGENTS.md). Check method names, parser
options, file effects and result shapes against
[`service_processor.py`](../../service_processor.py).

- Exercise `crud --operation add` and `crud --operation update` with and
  without `--json-input` and `--output`. Both require those options. With
  them, each prints a notice and can exit successfully without reading
  JSON, modifying the catalog or writing XML. Check the output path.
- Test actual edits with `ServiceCatalog.add_service` and `update_service`.
  Use `save_to_xml` with a disposable destination to verify persistence.
- Compare JSON and CSV for a retainer with only a minimum term. Check
  that the term survives and the export does not invent a recurring price.

Use the [worked XML catalog](../../clinamenic_service.xml) and temporary
copies for variations. Read diagnostics alongside exit status and preserve
the authored XML.
