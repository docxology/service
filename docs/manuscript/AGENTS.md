# Service catalog manuscript

Use the [manuscript README](README.md) for the pinned Template checkout and
the PDF render and validation commands. The numbered Markdown sections
are the manuscript source. Keep citation keys in sync with
[`references.bib`](references.bib) and render settings in
[`config.yaml`](config.yaml) and [`preamble.md`](preamble.md).

Check catalog and export claims against the
[processor](../../service_processor.py), the
[worked catalog](../../clinamenic_service.xml), and the
[user guide](../README.md). Verify examples using temporary outputs and read
the CLI warnings alongside the exit status. Edit the
[Graphviz source](assets/catalog-workflow.dot) when the workflow figure
changes and regenerate its [PNG](assets/catalog-workflow.png) before
rendering. Stage generated artifacts under `output/` in the service checkout.
