import copy
import json
from pathlib import Path
import unittest
from tests.loader import models

class ParserTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads((Path(__file__).parent / "fixtures/products.json").read_text())
    def test_twelve_variants_and_three_groups(self):
        rates = models.parse_products(self.payload)
        self.assertEqual(len(rates),12)
        self.assertEqual([sum(r.group==g for r in rates.values()) for g in ("FIXED","SARON","VARIABLE")],[9,2,1])
    def test_fixed_rate_not_scaled(self):
        self.assertEqual(models.parse_products(self.payload)["fixed_24"].rate,1.69)
    def test_saron_rate_not_daily_rate(self):
        r=models.parse_products(self.payload)["saronflex_36"]
        self.assertEqual(r.rate,1.1)
        self.assertEqual(r.attributes["dailyRate"],-0.036822)
        self.assertTrue(r.attributes["indicative"])
    def test_variable_without_duration(self):
        r=models.parse_products(self.payload)["variable_open"]
        self.assertIsNone(r.duration_months)
        self.assertEqual(r.rate,3)
    def test_missing_rate(self):
        del self.payload[0]["variants"][0]["rate"]
        self.assertIsNone(models.parse_products(self.payload)["fixed_24"].rate)
    def test_null_rate(self):
        self.payload[0]["variants"][0]["rate"]=None
        self.assertIsNone(models.parse_products(self.payload)["fixed_24"].rate)
    def test_unpublished(self):
        for flag in ("ratesPublished","isRatePublished"):
            p=copy.deepcopy(self.payload);p[0][flag]=False
            self.assertIsNone(models.parse_products(p)["fixed_24"].rate)
    def test_zero_is_real_rate(self):
        self.payload[0]["variants"][0]["rate"]=0
        self.assertEqual(models.parse_products(self.payload)["fixed_24"].rate,0)
    def test_negative_not_clamped(self):
        self.payload[0]["variants"][0]["rate"]=-0.1
        self.assertEqual(models.parse_products(self.payload)["fixed_24"].rate,-0.1)
    def test_invalid_numbers(self):
        for bad in (True,"1.69",float("nan"),float("inf"),[],{}):
            self.payload[0]["variants"][0]["rate"]=bad
            with self.subTest(bad=bad),self.assertRaises(models.ApiDataError):models.parse_products(self.payload)
    def test_duplicate_variant(self):
        self.payload[0]["variants"].append(copy.deepcopy(self.payload[0]["variants"][0]))
        with self.assertRaises(models.ApiDataError):models.parse_products(self.payload)
    def test_duplicate_product(self):
        self.payload.append(copy.deepcopy(self.payload[2]))
        with self.assertRaises(models.ApiDataError):models.parse_products(self.payload)
    def test_invalid_duration(self):
        for m in (None,0,-1,True,"24",24.5):
            self.payload[0]["variants"][0]["durationInMonths"]=m
            with self.subTest(m=m),self.assertRaises(models.ApiDataError):models.parse_products(self.payload)
    def test_invalid_envelope(self):
        for bad in ({"products":self.payload},None,"error",[None]):
            with self.subTest(bad=bad),self.assertRaises(models.ApiDataError):models.parse_products(bad)
    def test_invalid_variants(self):
        self.payload[0]["variants"]={}
        with self.assertRaises(models.ApiDataError):models.parse_products(self.payload)
    def test_unknown_types_ignored(self):
        self.payload.append({"type":"OTHER","variants":[]})
        self.assertEqual(len(models.parse_products(self.payload)),12)
    def test_saron_alias(self):
        self.payload[1]["type"]="SARON"
        self.assertEqual(models.parse_products(self.payload)["saron_36"].group,"SARON")
    def test_stable_identity(self):
        keys=set(models.parse_products(self.payload));self.payload.reverse()
        self.payload[0]["variants"][0]["rate"]=3.4
        self.assertEqual(set(models.parse_products(self.payload)),keys)
    def test_empty_snapshot(self):
        self.assertEqual(models.parse_products([]),{})
    def test_new_duration(self):
        self.payload[0]["variants"].append({"durationInMonths":132,"rate":2.1})
        self.assertIn("fixed_132",models.parse_products(self.payload))
    def test_publication_bool(self):
        self.payload[0]["ratesPublished"]="false"
        with self.assertRaises(models.ApiDataError):models.parse_products(self.payload)
