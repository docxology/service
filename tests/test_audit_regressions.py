import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
              <Discounts>
                <Discount><Condition>Promo</Condition><Amount currency="USD">10</Amount></Discount>
              </Discounts>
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


class NestedPricingParseTests(unittest.TestCase):
    def test_bad_discount_amount_keeps_service_and_reports_error(self):
        catalog = load_catalog(CATALOG_XML.replace(">10</Amount>", ">abc</Amount>", 1))
        self.assertEqual(len(catalog.services), 1)
        self.assertEqual(len(catalog.parse_errors), 1)
        self.assertIn("Service '1'", catalog.parse_errors[0])
        self.assertIn("Discount amount 'abc'", catalog.parse_errors[0])

    def test_bad_discount_currency_keeps_service_and_reports_error(self):
        catalog = load_catalog(
            CATALOG_XML.replace('<Amount currency="USD">10</Amount>', '<Amount currency="ZZZ">10</Amount>', 1)
        )
        self.assertEqual(len(catalog.services), 1)
        self.assertTrue(any("Discount currency 'ZZZ'" in error for error in catalog.parse_errors))

    def test_bad_minimum_term_keeps_service_and_reports_error(self):
        catalog = load_catalog(CATALOG_XML.replace(">2</MinimumTerm>", ">two</MinimumTerm>", 1))
        self.assertEqual(len(catalog.services), 1)
        self.assertTrue(any("MinimumTerm value 'two'" in error for error in catalog.parse_errors))

    def test_missing_discount_amount_is_not_fabricated(self):
        discount = sp.Discount.from_element(
            ET.fromstring('<Discount><Condition>Promo</Condition></Discount>')
        )
        self.assertIsNone(discount.amount)
        self.assertEqual(len(discount.parse_errors), 1)
        self.assertNotIn("Amount", ET.tostring(discount.to_element(), encoding="unicode"))


class PriceSummaryTests(unittest.TestCase):
    def test_empty_catalog_price_summary_is_strict_json(self):
        empty_xml = CATALOG_XML.replace(
            """<Pricing>
              <BasePrice currency="USD">100</BasePrice>
              <Discounts>
                <Discount><Condition>Promo</Condition><Amount currency="USD">10</Amount></Discount>
              </Discounts>
            </Pricing>""",
            "",
        ).replace(
            """<Pricing>
          <RecurringPrice currency="USD" frequency="monthly">50</RecurringPrice>
          <MinimumTerm unit="months">2</MinimumTerm>
        </Pricing>""",
            "",
        )
        catalog = load_catalog(empty_xml)
        summary = catalog.get_price_summary()
        self.assertIsNone(summary["package_tiers"]["price_range"]["min"])
        self.assertIsNone(summary["package_tiers"]["price_range"]["max"])
        self.assertIsNone(summary["retainers"]["price_range"]["min"])
        self.assertIsNone(summary["retainers"]["price_range"]["max"])
        json.dumps(summary, allow_nan=False)


class MinimumTermTests(unittest.TestCase):
    def test_unitless_minimum_term_survives_round_trip(self):
        pricing = sp.RetainerPricing.from_element(
            ET.fromstring("<Pricing><MinimumTerm>2</MinimumTerm></Pricing>")
        )
        self.assertEqual(pricing.minimum_term_months, 2)
        self.assertEqual(pricing.minimum_term_unit, sp.TermUnit.MONTHS)
        output = ET.tostring(pricing.to_element(), encoding="unicode")
        self.assertIn('<MinimumTerm unit="months">2</MinimumTerm>', output)


if __name__ == "__main__":
    unittest.main()
