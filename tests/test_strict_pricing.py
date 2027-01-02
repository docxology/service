import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import service_processor as sp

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
        </Pricing>
      </Retainer>
    </Offering>
  </Service>
</Services>
"""


def run_cli(xml_path, *args):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "service_processor.py"), *args, "--xml", xml_path],
        capture_output=True,
        text=True,
    )


class MalformedPriceTests(unittest.TestCase):
    def _write(self, directory, name, text):
        path = os.path.join(directory, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def test_malformed_base_price_text_is_reported_with_context(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "bad.xml", CATALOG_XML.replace(">100</BasePrice>", ">not-a-number</BasePrice>", 1))
            result = run_cli(path, "validate", "--check-ids")
            self.assertEqual(result.returncode, 1)
            self.assertIn("BasePrice: Price value 'not-a-number' is not a valid number", result.stdout)

    def test_invalid_price_currency_is_reported_with_context(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(
                directory,
                "badcur.xml",
                CATALOG_XML.replace('<BasePrice currency="USD">', '<BasePrice currency="ZZZ">', 1),
            )
            result = run_cli(path, "validate", "--check-ids")
            self.assertEqual(result.returncode, 1)
            self.assertIn("BasePrice: Currency 'ZZZ' is not a valid Currency", result.stdout)

    def test_invalid_recurring_frequency_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(
                directory,
                "badfreq.xml",
                CATALOG_XML.replace('frequency="monthly"', 'frequency="weekly"', 1),
            )
            result = run_cli(path, "validate")
            self.assertEqual(result.returncode, 1)
            self.assertIn("Frequency 'weekly' is not a valid PriceFrequency", result.stdout)

    def test_malformed_range_bound_is_reported(self):
        element = sp.ET.fromstring('<RangeFee min="abc" max="10" currency="USD">x</RangeFee>')
        fee = sp.RangeFee.from_element(element)
        self.assertTrue(any("RangeFee minimum 'abc' is not a valid number" in error for error in fee.parse_errors))

    def test_custom_quote_sentinel_stays_a_warning_not_an_error(self):
        catalog = sp.ServiceCatalog()
        catalog.load_from_xml(os.path.join(ROOT, "clinamenic_service.xml"))
        self.assertFalse(any("Custom" in error for error in catalog.parse_errors))


class StructuralFailureExitCodeTests(unittest.TestCase):
    def test_unrelated_xml_fails_validation_and_preserves_export(self):
        with tempfile.TemporaryDirectory() as directory:
            source = os.path.join(directory, "inventory.xml")
            target = os.path.join(directory, "catalog.json")
            original = b'{"services": [{"name": "Existing export"}]}\n'
            with open(source, "w", encoding="utf-8") as handle:
                handle.write("<Inventory><Item>Notebook</Item></Inventory>")
            with open(target, "wb") as handle:
                handle.write(original)

            for args in (("validate", "--check-ids"), ("convert", "--format", "json", "--output", target)):
                with self.subTest(command=args[0]):
                    result = run_cli(source, *args)
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("Expected a <Services> root element, found <Inventory>", result.stdout)

            with open(target, "rb") as handle:
                self.assertEqual(handle.read(), original)

    def test_unrelated_root_preserves_the_loaded_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "catalog.xml")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(CATALOG_XML.replace("<Services>", '<Services xmlns="urn:example:services">', 1))
            catalog = sp.ServiceCatalog()
            catalog.load_from_xml(path)
            services = catalog.services
            parse_errors = catalog.parse_errors
            self.assertEqual(len(services), 1)

            with open(path, "w", encoding="utf-8") as handle:
                handle.write('<Inventory xmlns="urn:example:inventory"/>')
            with self.assertRaisesRegex(ValueError, "found <Inventory>"):
                catalog.load_from_xml(path)

            self.assertIs(catalog.services, services)
            self.assertIs(catalog.parse_errors, parse_errors)
            self.assertEqual(catalog.xml_namespace, "urn:example:services")

    def test_empty_service_catalog_roots_remain_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "empty.xml")
            for namespace in (None, "urn:example:services"):
                with self.subTest(namespace=namespace):
                    xml = "<Services/>" if namespace is None else f'<Services xmlns="{namespace}"/>'
                    with open(path, "w", encoding="utf-8") as handle:
                        handle.write(xml)
                    catalog = sp.ServiceCatalog()
                    catalog.load_from_xml(path)
                    self.assertEqual(catalog.services, [])
                    self.assertEqual(catalog.xml_namespace, namespace)

    def test_duplicate_service_id_fails_validate_check_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            xml = CATALOG_XML.replace(
                "</Services>",
                CATALOG_XML.split("<Service>", 1)[1].split("</Service>", 1)[0].join(["<Service>", "</Service>"]),
            )
            # Simpler: duplicate the single service block.
            block = CATALOG_XML[CATALOG_XML.index("<Service>"):CATALOG_XML.index("</Service>") + len("</Service>")]
            dup = CATALOG_XML.replace("</Services>", block + "\n</Services>", 1)
            path = os.path.join(directory, "dup.xml")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(dup)
            result = run_cli(path, "validate", "--check-ids")
            self.assertEqual(result.returncode, 1)
            self.assertIn("Duplicate service ID found: 1", result.stdout)

    def test_valid_catalog_exits_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "ok.xml")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(CATALOG_XML)
            result = run_cli(path, "validate", "--check-ids")
            self.assertEqual(result.returncode, 0)


class PricePersistenceTests(unittest.TestCase):
    def test_crud_missing_id_fails_without_writing_a_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            source = os.path.join(directory, "catalog.xml")
            prior_output = os.path.join(directory, "out.xml")
            new_output = os.path.join(directory, "new.xml")
            source_bytes = CATALOG_XML.encode("utf-8")
            with open(source, "wb") as handle:
                handle.write(source_bytes)
            with open(prior_output, "wb") as handle:
                handle.write(b"prior output")

            get = run_cli(source, "crud", "--operation", "get", "--service-id", "missing")
            self.assertEqual(get.returncode, 1)
            self.assertIn("Service with ID 'missing' not found.", get.stdout)

            for output in (prior_output, new_output):
                with self.subTest(output=output):
                    delete = run_cli(source, "crud", "--operation", "delete",
                                     "--service-id", "missing", "--output", output)
                    self.assertEqual(delete.returncode, 1)
                    self.assertIn("Service with ID 'missing' not found.", delete.stdout)

            self.assertFalse(os.path.exists(new_output))
            with open(prior_output, "rb") as handle:
                self.assertEqual(handle.read(), b"prior output")
            with open(source, "rb") as handle:
                self.assertEqual(handle.read(), source_bytes)

    def test_delete_with_parse_errors_leaves_input_and_destination_alone(self):
        with tempfile.TemporaryDirectory() as directory:
            source = os.path.join(directory, "catalog.xml")
            separate = os.path.join(directory, "out.xml")
            original = CATALOG_XML.replace(">100<", ">1,500<").encode()
            with open(source, "wb") as f:
                f.write(original)
            with open(separate, "wb") as f:
                f.write(b"prior output")
            for output in (separate, source, separate + ".new"):
                result = run_cli(source, "crud", "--operation", "delete",
                                 "--service-id", "1", "--output", output)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("deleted.", result.stdout)
                self.assertFalse(os.path.exists(separate + ".new"))
                with open(source, "rb") as f:
                    self.assertEqual(f.read(), original)
                with open(separate, "rb") as f:
                    self.assertEqual(f.read(), b"prior output")
            catalog = sp.ServiceCatalog()
            catalog.load_from_xml(source)
            with self.assertRaises(ValueError):
                catalog.save_to_xml(source)
            with open(source, "rb") as f:
                self.assertEqual(f.read(), original)

    def test_delete_keeps_custom_quotes_and_number_spelling_for_remaining_services(self):
        other = CATALOG_XML.split("<Services>")[1].split("</Services>")[0]
        other = other.replace("<id>1</id>", "<id>2</id>")
        for base, recurring in [("Custom", "0050.00"), ("100.000", "Custom")]:
            with self.subTest(base=base), tempfile.TemporaryDirectory() as directory:
                source = os.path.join(directory, "catalog.xml")
                survivor = other.replace(">100<", f">{base}<").replace(">50<", f">{recurring}<")
                with open(source, "w", encoding="utf-8") as f:
                    f.write(CATALOG_XML.replace("</Services>", survivor + "</Services>"))
                result = run_cli(source, "crud", "--operation", "delete",
                                 "--service-id", "1", "--output", source)
                self.assertEqual(result.returncode, 0, result.stderr)
                tree = ET.parse(source)
                self.assertEqual([e.text for e in tree.findall("Service/Metadata/id")], ["2"])
                self.assertEqual(tree.findtext(".//BasePrice"), base)
                self.assertEqual(tree.findtext(".//RecurringPrice"), recurring)

    def test_xml_prices_preserve_source_until_amount_changes(self):
        for factory in (sp.Price, sp.RecurringPrice):
            for text in ("Custom", "  001.00 ", "1,500", "NaN"):
                with self.subTest(factory=factory, text=text):
                    price = factory.from_element(ET.fromstring(f"<Price>{text}</Price>"))
                    self.assertEqual(price.to_element("Price").text, text)
                    price.amount = 92.5
                    self.assertEqual(price.to_element("Price").text, "92.5")


if __name__ == "__main__":
    unittest.main()
