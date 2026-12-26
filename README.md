# service

A Python toolkit for maintaining a professional services catalog in XML and
generating JSON, CSV, reports, and visualizations from it.

Start with the [user guide](docs/README.md) for setup, catalog configuration,
command examples, and verification. The [technical manuscript](docs/manuscript/README.md)
describes the data model and export boundaries and includes render instructions.

## Testing

The test suite uses the standard-library `unittest` runner and exercises the
processor against crafted temporary catalogs and the bundled
`clinamenic_service.xml`:

```bash
python3 -m unittest discover -s tests -v
```

The full verification sequence — tests, version consistency, and manuscript
render/check — is documented in [docs/verification.md](docs/verification.md) and
wrapped by [run.sh](run.sh). CI runs the same suite on Python 3.12 and 3.13.

Released under the [MIT License](LICENSE). See [CITATION.cff](CITATION.cff)
for software citation metadata.
