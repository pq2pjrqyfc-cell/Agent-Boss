import unittest
from tests import helpers  # noqa: F401  (sætter sys.path)
from moneymaker.money import Economics, order_economics, product_score, score_decision, vat_part


class TestMoney(unittest.TestCase):
    def test_thresholds_exact(self):  # D05/P05: 40 DKK og 35 % er inklusive grænser
        self.assertTrue(Economics(11429, 7429).ok() is False)  # 4000 bidrag, 34,99 %
        self.assertTrue(Economics(11400, 7400).ok() is True)   # 4000 bidrag, 35,08 %
        self.assertFalse(Economics(10000, 6001).ok())           # bidrag 3999

    def test_no_float_and_negative(self):
        with self.assertRaises(ValueError):
            order_economics(10000, 2000, -1, 0, 0, 0)
        self.assertFalse(Economics(0, 0).ok())
        self.assertFalse(Economics(15000, -100).ok())

    def test_vat_part(self):
        self.assertEqual(vat_part(12500, 2500), 2500)
        self.assertEqual(vat_part(19900, 2500), 3980)

    def test_fee_increase_makes_unprofitable(self):  # P05 negativ test
        self.assertTrue(order_economics(19900, 3980, 2500, 3900, 500, 500).ok())
        self.assertFalse(order_economics(19900, 3980, 2500, 3900, 4000, 500).ok())

    def test_product_score(self):
        full = dict.fromkeys(["demand", "contribution", "competition", "supplier", "delivery", "quality", "automation", "return_risk", "upsell"], 1)
        self.assertEqual(product_score(full), 100)
        self.assertEqual(score_decision(90), "launch")
        self.assertEqual(score_decision(89), "investigate")
        self.assertEqual(score_decision(70), "observe")
        self.assertEqual(score_decision(69), "reject")
        with self.assertRaises(ValueError):
            product_score({"demand": 1})


if __name__ == "__main__":
    unittest.main()
