# Limitations

A parser warning can affect the exports even when the structure passes
validation. The Grants Program package's Design + Management tier contains a
base price with the literal value `Custom`. The numeric parser warns and substitutes zero,
which can then flow into the exports, price statistics, and price chart.
Interpret the amount against the XML before using it as a quote
[@clinamenic-catalog; @service-processor].

A delete stops before changing the catalog or writing a file if the
parser recorded errors. When a delete succeeds, the XML writer preserves
the original text of unchanged base and recurring prices, including
`Custom`. This rule applies to XML. Numeric exports still use the fallback
described above. The writer reconstructs the modeled records, so comments
and unmodeled elements can be lost. Keep the original and review
the diff before adopting the edited copy. The CLI's add and update
operations are placeholders [@service-processor].
