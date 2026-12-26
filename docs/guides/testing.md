# Testing

Tests live under `tests/` and use the standard-library `unittest` runner:

```bash
python3 -m unittest discover -s tests -v
```

| Test file | Focus |
| --- | --- |
| `tests/test_strict_pricing.py` | Strict pricing parser diagnostics and structural validation exit codes |
| `tests/test_round2_remediation.py` | Namespace round-trips, non-finite prices, retainer ID checks, visualize exit codes |
| `tests/test_audit_regressions.py` | Regression coverage for audit findings |

Tests create crafted temporary XML catalogs with `tempfile` and also use the
bundled `clinamenic_service.xml`; no network access or mocking of the
processor is required. `python3 -m pytest -q` also collects the unittest
cases when `pytest` is installed via the `dev` extra.

CI in `.github/workflows/tests.yml` runs the suite on Python 3.12 and 3.13,
then runs the version check and manuscript validation/render steps.
