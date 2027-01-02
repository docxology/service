import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import service_processor as sp

NAMESPACE = "https://www.clinamenic.com/schemas/services/v1"

CATALOG_XML = """<Services>
  <Service>
    <Metadata><id>1</id><Name>One</Name><Category>C</Category><Description>D</Description></Metadata>
    <Provider><Name>P</Name></Provider>
    <Offering>
      <Package><id>1.1</id><Name>Pkg</Name><Description>D</Description>
        <Tiers>
          <Tier><id>1.1.1</id><Name>Tier</Name><Description>D</Description>
            <Pricing>
              <BasePrice currency="USD">100</BasePrice>
            </Pricing>
          </Tier>
        </Tiers>
      </Package>
      <Retainer><id>1.2</id><Name>Ret</Name><Description>D</Description>
        <Pricing>
          <RecurringPrice currency="USD" frequency="monthly">50</RecurringPrice>
          <MinimumTerm unit="months">2</MinimumTerm>
        </Pricing>
      </Retainer>
    </Offering>
  </Service>
</Services>
"""


def load_catalog(xml_text):
    with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False, encoding="utf-8") as handle:
        handle.write(xml_text)
        path = handle.name
    try:
        catalog = sp.ServiceCatalog()
        catalog.load_from_xml(path)
        return catalog
    finally:
        os.unlink(path)


def run_cli(xml_path, *args):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "service_processor.py"), *args,
         "--xml", xml_path],
        capture_output=True,
        text=True,
    )


class NamespaceRoundTripTests(unittest.TestCase):
    def test_namespace_less_catalog_stays_unqualified(self):
        catalog = load_catalog(CATALOG_XML)
        self.assertIsNone(catalog.xml_namespace)
        self.assertNotIn("xmlns", catalog.to_xml_string())

    def test_namespaced_catalog_keeps_namespace(self):
        namespaced = CATALOG_XML.replace("<Services>", f'<Services xmlns="{NAMESPACE}">', 1)
        catalog = load_catalog(namespaced)
        self.assertEqual(catalog.xml_namespace, NAMESPACE)
        self.assertIn(f'xmlns="{NAMESPACE}"', catalog.to_xml_string())


class CsvFormulaInjectionTests(unittest.TestCase):
    def test_formula_cells_are_neutralized(self):
        xml = (
            CATALOG_XML.replace("<Name>One</Name>", '<Name>=HYPERLINK("http://evil.example")</Name>', 1)
            .replace("<Description>D</Description>", "<Description>+1+1</Description>", 1)
        )
        catalog = load_catalog(xml)
        with tempfile.TemporaryDirectory() as directory:
            catalog.export_to_csv(directory)
            with open(os.path.join(directory, "services.csv"), newline="", encoding="utf-8") as handle:
                rows = list(csv.reader(handle))
        self.assertEqual(rows[1][1], '\'=HYPERLINK("http://evil.example")')
        self.assertEqual(rows[1][3], "'+1+1")

    def test_ordinary_cells_are_unchanged(self):
        catalog = load_catalog(CATALOG_XML)
        with tempfile.TemporaryDirectory() as directory:
            catalog.export_to_csv(directory)
            with open(os.path.join(directory, "services.csv"), newline="", encoding="utf-8") as handle:
                rows = list(csv.reader(handle))
        self.assertEqual(rows[1], ["1", "One", "C", "D", "", "P"])


class MinimumTermExportTests(unittest.TestCase):
    def test_minimum_term_without_recurring_price_matches_csv(self):
        xml = CATALOG_XML.replace(
            '<RecurringPrice currency="USD" frequency="monthly">50</RecurringPrice>', "", 1
        )
        catalog = load_catalog(xml)
        with tempfile.TemporaryDirectory() as directory:
            json_path = os.path.join(directory, "catalog.json")
            catalog.export_to_json(json_path)
            with open(json_path, encoding="utf-8") as handle:
                retainer = json.load(handle)["services"][0]["retainers"][0]
            catalog.export_to_csv(directory)
            with open(os.path.join(directory, "retainers.csv"), newline="", encoding="utf-8") as handle:
                row = next(csv.DictReader(handle))
        self.assertEqual(retainer["pricing"], {"minimum_term": {"value": 2, "unit": "months"}})
        self.assertEqual(row["Monthly Price"], "")
        self.assertEqual(row["Annual Price"], "")
        self.assertEqual(row["Currency"], "")
        self.assertEqual(row["Min Term"], "2 months")

    def test_zero_minimum_term_is_exported(self):
        catalog = load_catalog(CATALOG_XML.replace(">2</MinimumTerm>", ">0</MinimumTerm>", 1))
        retainer = catalog.to_dict()["services"][0]["retainers"][0]
        self.assertEqual(retainer["pricing"]["minimum_term"]["value"], 0)
        with tempfile.TemporaryDirectory() as directory:
            catalog.export_to_csv(directory)
            with open(os.path.join(directory, "retainers.csv"), newline="", encoding="utf-8") as handle:
                row = next(csv.DictReader(handle))
        self.assertEqual(row["Min Term"], "0 months")

    def test_negative_minimum_term_is_reported(self):
        catalog = load_catalog(CATALOG_XML.replace(">2</MinimumTerm>", ">-1</MinimumTerm>", 1))
        self.assertTrue(any("must be non-negative" in error for error in catalog.parse_errors))


class RetainerPriceFrequencyCsvTests(unittest.TestCase):
    def test_recurring_price_uses_its_billing_frequency_column(self):
        for frequency, amount, monthly, annual in [
            ("monthly", "50", "50.0", ""),
            ("annually", "1200", "", "1200.0"),
        ]:
            with self.subTest(frequency=frequency):
                xml = CATALOG_XML.replace(
                    'frequency="monthly">50</RecurringPrice>',
                    f'frequency="{frequency}">{amount}</RecurringPrice>',
                    1,
                )
                catalog = load_catalog(xml)
                with tempfile.TemporaryDirectory() as directory:
                    catalog.export_to_csv(directory)
                    with open(
                        os.path.join(directory, "retainers.csv"), newline="", encoding="utf-8"
                    ) as handle:
                        row = next(csv.DictReader(handle))
                self.assertEqual(row["Monthly Price"], monthly)
                self.assertEqual(row["Annual Price"], annual)
                self.assertEqual(row["Currency"], "USD")
                self.assertEqual(row["Min Term"], "2 months")


class RetainerIdValidationTests(unittest.TestCase):
    def test_malformed_retainer_id_is_reported(self):
        catalog = load_catalog(CATALOG_XML.replace("<id>1.2</id>", "<id>not-an-id</id>", 1))
        errors = catalog.validate_ids()
        self.assertTrue(any("Retainer ID 'not-an-id'" in error for error in errors))

    def test_duplicate_retainer_id_is_reported(self):
        duplicate = """<Retainer><id>1.2</id><Name>Dup</Name><Description>D</Description></Retainer>
      </Offering>"""
        catalog = load_catalog(CATALOG_XML.replace("</Offering>", duplicate, 1))
        errors = catalog.validate_catalog()
        self.assertTrue(any("Duplicate retainer ID found: 1.2" in error for error in errors))

    def test_missing_retainer_id_is_reported(self):
        catalog = load_catalog(CATALOG_XML.replace("<id>1.2</id>", "<id></id>", 1))
        errors = catalog.validate_catalog()
        self.assertTrue(any("Retainer at index 0 is missing an ID" in error for error in errors))

    def test_bundled_catalog_validates_cleanly(self):
        catalog = sp.ServiceCatalog()
        catalog.load_from_xml(os.path.join(ROOT, "clinamenic_service.xml"))
        self.assertEqual(catalog.validate_catalog(), [])
        self.assertEqual(catalog.validate_ids(), [])


class NonFinitePriceTests(unittest.TestCase):
    def test_infinite_base_price_is_reported_with_context(self):
        catalog = load_catalog(CATALOG_XML.replace(">100</BasePrice>", ">inf</BasePrice>", 1))
        self.assertTrue(any(
            "Package '1.1', Tier '1.1.1', BasePrice" in error and "not a finite number" in error
            for error in catalog.parse_errors
        ))
        json.dumps(catalog.to_dict(), allow_nan=False)

    def test_nan_discount_is_reported(self):
        xml = CATALOG_XML.replace(
            "</Pricing>\n          </Tier>",
            "<Discounts><Discount><Condition>Promo</Condition>"
            "<Amount currency=\"USD\">nan</Amount></Discount></Discounts></Pricing>\n          </Tier>",
            1,
        )
        catalog = load_catalog(xml)
        self.assertTrue(any("Discount amount 'nan'" in error for error in catalog.parse_errors))

    def test_convert_json_rejects_non_finite_values(self):
        with tempfile.TemporaryDirectory() as directory:
            xml_path = os.path.join(directory, "inf.xml")
            out_path = os.path.join(directory, "out.json")
            with open(xml_path, "w", encoding="utf-8") as handle:
                handle.write(CATALOG_XML.replace(">100</BasePrice>", ">1e309</BasePrice>", 1))
            result = run_cli(xml_path, "convert", "--format", "json", "--output", out_path)
            self.assertEqual(result.returncode, 1)
            with open(out_path, encoding="utf-8") as handle:
                json.load(handle, parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))


class VisualizeParseErrorTests(unittest.TestCase):
    def test_visualize_rejects_nested_pricing_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            xml_path = os.path.join(directory, "bad.xml")
            out_path = os.path.join(directory, "d3.json")
            with open(xml_path, "w", encoding="utf-8") as handle:
                handle.write(CATALOG_XML.replace(
                    "</Pricing>\n          </Tier>",
                    "<Discounts><Discount><Condition>Promo</Condition>"
                    "<Amount currency=\"USD\">abc</Amount></Discount></Discounts>"
                    "</Pricing>\n          </Tier>",
                    1,
                ))
            result = run_cli(xml_path, "visualize", "--type", "d3", "--output", out_path)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Discount amount 'abc'", result.stdout)

    def test_visualize_valid_catalog_exits_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            xml_path = os.path.join(directory, "valid.xml")
            out_path = os.path.join(directory, "d3.json")
            with open(xml_path, "w", encoding="utf-8") as handle:
                handle.write(CATALOG_XML)
            result = run_cli(xml_path, "visualize", "--type", "d3", "--output", out_path)
            self.assertEqual(result.returncode, 0)
            self.assertTrue(os.path.exists(out_path))


if __name__ == "__main__":
    unittest.main()
