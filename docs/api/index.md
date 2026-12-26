# API index — service

`service_processor.py` at the repository root is the importable module
(`import service_processor`) and the CLI entry point
(`python3 service_processor.py <command>`). It depends only on the Python
standard library; matplotlib is optional for chart generation.

## Module functions

| Function | Signature | Purpose |
| --- | --- | --- |
| `safe_float` | `safe_float(value, default=0.0) -> float` | Parse a float or warn and return `default`. |
| `safe_enum_convert` | `safe_enum_convert(value, enum_class, default_value)` | Convert a string to an enum member or warn and return the default. |
| `csv_safe_cell` | `csv_safe_cell(value)` | Prefix text starting with `=`, `+`, `-`, `@` with `'` for spreadsheet safety. |
| `parse_price_amount` | `parse_price_amount(raw) -> tuple[float, str | None]` | Strict price parser; preserves the documented `Custom` sentinel as a warning returning `0.0`. |
| `parse_range_bound` | `parse_range_bound(raw, label) -> tuple[float, str | None]` | Strict finite range-bound parser with a labelled error. |
| `parse_currency` | `parse_currency(raw) -> tuple[Currency, str | None]` | Validate `Currency` or report an error and default to USD. |
| `parse_frequency` | `parse_frequency(raw) -> tuple[PriceFrequency, str | None]` | Validate `PriceFrequency` or report an error and default to monthly. |

## Records and enums

| Unit | Role |
| --- | --- |
| `Currency`, `PriceFrequency`, `TermUnit` | Controlled vocabularies for pricing and term units. |
| `Price`, `RecurringPrice`, `RangeFee`, `CustomQuote`, `Discount` | Base, recurring, range, custom, and discount pricing records with `from_element`/`to_element`. |
| `TierPricing`, `RetainerPricing`, `ModulePricing` | Composite pricing containers for tiers, retainers, and add-on modules. |
| `Metadata`, `Provider`, `ExampleWork`, `PreviousWork` | Service metadata, provider, example, and previous-work records. |
| `Tier`, `Package`, `ClientInfo`, `Testimonial`, `AddOnModule`, `Retainer`, `Offering`, `Service` | Catalog hierarchy records; each models XML via `from_element`/`to_element`. |

## `ServiceCatalog`

Dataclass container for a parsed catalog with `services`, `xml_namespace`,
and `parse_errors`.

| Method | Signature | Behaviour |
| --- | --- | --- |
| `load_from_xml` | `(file_path: str)` | Parse XML (namespace-aware), rebuild `services`, collect nested pricing diagnostics in `parse_errors`. |
| `to_xml_string` | `(pretty_print: bool = True) -> str` | Serialize modeled records back to XML. |
| `save_to_xml` | `(file_path: str, pretty_print: bool = True)` | Write serialized XML to a path. |
| `add_service` | `(service: Service)` | Append a service in memory. |
| `get_service_by_id` | `(service_id: str) -> Optional[Service]` | Return matching service or `None`. |
| `get_service_by_name` | `(service_name: str) -> Optional[Service]` | Case-insensitive name lookup. |
| `update_service` | `(service_id: str, updated_service: Service) -> bool` | Replace a service by ID. |
| `delete_service` | `(service_id: str) -> bool` | Remove a service by ID. |
| `clone_service` | `(service_id: str, new_id=None, new_name=None) -> Optional[Service]` | Detached copy with optional new ID/name. |
| `merge_services` | `(primary_id: str, secondary_id: str, merge_strategy: str = 'append') -> Optional[Service]` | Detached copy of primary with secondary packages and retainers appended. |
| `validate_catalog` | `() -> List[str]` | Structural validation messages (missing names, missing/duplicate IDs). |
| `validate_ids` | `() -> List[str]` | ID format and hierarchy checks, including positive service IDs. |
| `to_dict` | `() -> dict` | JSON-serializable catalog projection (services, packages, tiers, retainers). |
| `export_to_json` | `(file_path: str) -> None` | Write JSON projection (rejects non-finite floats). |
| `export_to_csv` | `(directory_path: str) -> dict` | Write `services.csv`, `packages.csv`, `tiers.csv`, `retainers.csv`; returns paths. |
| `get_price_summary` | `() -> dict` | Per-currency base tier and recurring retainer statistics. |
| `generate_service_report` | `() -> dict` | Summary report mapping. |
| `prepare_visualization_data` | `() -> dict` | Service–package–tier hierarchy for D3. |
| `export_for_d3` | `(file_path: str) -> None` | Write D3 hierarchy JSON. |
| `generate_price_chart` | `(output_path: str = 'price_chart.png') -> str` | Matplotlib price chart; returns path or diagnostic string. |
| `generate_category_chart` | `(output_path: str = 'category_chart.png') -> str` | Matplotlib category-count chart; returns path or diagnostic string. |

## CLI

`python3 service_processor.py {validate,convert,report,visualize,crud}`
accepts `--xml PATH` (default `clinamenic_service.xml`). Subcommand contracts
and output details are documented in [../api/README.md](../api/README.md) and
the [user guide](../README.md).
