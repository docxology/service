# Catalog interfaces

The repository provides a local CLI and an importable
[`service_processor.py`](../../service_processor.py) module. It does not
provide an installed console entry point, HTTP API, or MCP server.
The [worked XML catalog](../../clinamenic_service.xml) supplies a concrete
example of the accepted hierarchy and pricing records.

## Local CLI

Run `python3 service_processor.py` with a subcommand. All subcommands accept
`--xml PATH`, whose default is `clinamenic_service.xml` in the current
directory. The [user guide](../README.md) gives commands, output formats
and verification steps. The document root must be `Services`, with or
without an XML namespace. An empty `<Services/>` is a valid catalog.

| Command | Inputs and effects |
| --- | --- |
| `validate` | Reads the XML and prints structural findings. Use `--check-ids` for ID-format checks. XML loading errors, structural findings, and nested pricing parse errors return a nonzero status. |
| `convert` | Requires `--format json` or `--format csv` and `--output`. JSON takes a file path. CSV takes a directory and writes four related tables. Writes the export and then exits nonzero if the catalog had nested pricing parse errors. |
| `report` | Accepts `--type` with `summary`, `prices` or `full` and an optional JSON `--output`. Reports are printed to stdout. |
| `visualize` | Requires `--type` with `prices`, `categories` or `d3` and an `--output` path. The two chart operations use matplotlib. D3 produces a hierarchy JSON file. Chart generation can report a missing prerequisite instead of producing a file. |
| `crud` | Select `--operation list`, `get` or `delete`. Both `get` and `delete` require `--service-id`. Deletion also requires `--output`. Use a separate destination to retain the input XML. |

### Adding or updating a service

The CLI accepts `crud --operation add` and `crud --operation update`. Both
load the catalog and require `--json-input` and `--output`. Omitting either
option exits with status 1. With both options and a clean catalog, either
operation prints a notice and exits with status 0 without reading the JSON,
changing a service or writing XML. Supplying `--service-id` does not change
this behavior.

For an actual edit, use `catalog.add_service(service)` to append a
`Service` or `catalog.update_service(service_id, replacement)` to replace
the first matching record. An update returns `False` if the ID is absent.
Save the result to a separate path with `catalog.save_to_xml(path)`.

### Retainer minimum terms

`to_dict()` and the JSON export keep `pricing.minimum_term` independently
of `RecurringPrice`. The [worked catalog](../../clinamenic_service.xml)
gives Governance Advisory (retainer `1.4`) a monthly price of USD 1,200
and a two-month minimum. In a temporary copy, remove just its
`RecurringPrice` element and leave `<MinimumTerm unit="months">2</MinimumTerm>`.
The resulting JSON `pricing` object contains only the term.

```json
{"minimum_term": {"value": 2, "unit": "months"}}
```

The corresponding row in `retainers.csv` has `2 months` in `Min Term` and
empty price and currency cells. A recurring amount goes in either
`Monthly Price` or `Annual Price`, according to its billing frequency.
A zero term is preserved. A missing unit
defaults to months. A retainer with neither a term nor a price omits the
`pricing` key.

## Python module

Import `ServiceCatalog` from `service_processor` in an environment where
the repository is on Python's import path. The same module defines the
`Service`, `Metadata`, `Provider`, `Offering`, `Package`, `Tier`, and
`Retainer` records and their nested pricing and example records. The
records' `from_element` and `to_element` methods define modeled XML fields.

| Area | Methods and contracts |
| --- | --- |
| Load and serialize | `load_from_xml(path)` raises `ValueError` for a root other than `Services` and preserves the existing catalog in that case. A successful load replaces the in-memory service list, records nested pricing diagnostics in `parse_errors` with service and field context, and prints a message when it skips a service because of a parsing error. A malformed price text, currency, frequency, range bound, discount amount, discount currency, or minimum term is reported in `parse_errors` without dropping the parent service (the documented `Custom` price sentinel is a warning converted to 0.0). File access and XML parsing failures can raise errors. `to_xml_string` builds XML from the modeled records. `save_to_xml` writes it to a path and can overwrite that path. |
| Inspect and edit records | `get_service_by_id` and `get_service_by_name` return the matching service or `None`; name matching ignores case. `add_service`, `update_service`, and `delete_service` change the in-memory catalog without writing. Update and delete report success as a Boolean. |
| Copies | `clone_service` returns a detached copy, optionally changing ID and name. `merge_services` returns a detached copy of the primary with the secondary's packages and retainers appended. The accepted `merge_strategy` argument does not currently change that behavior. Both return `None` if a required service is absent. |
| Validate | `validate_catalog` and `validate_ids` return lists of messages. Review parser warnings as well as the returned messages. |
| Export and report | `to_dict`, `get_price_summary`, `generate_service_report`, and `prepare_visualization_data` return derived mappings. `export_to_json`, `export_to_csv`, and `export_for_d3` write files. The CSV method returns paths to the generated tables. The `generate_price_chart` and `generate_category_chart` methods return a path string on success, or a diagnostic string for conditions handled by the method. |

The [output guide](../README.md#generate-outputs) describes export omissions.
XML serialization is a modeled projection and may drop comments and
unmodeled fields. Keep the source and compare generated output before
substituting it for the original.
