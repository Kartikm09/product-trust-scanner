import unittest

from product_trust.scanner import scan_product


class ProductTrustTests(unittest.TestCase):
    def test_flags_ingredient_and_ranks_clean_alternative(self):
        product = {
            "name": "Snack",
            "ingredients": ["oats", "added sugar", "palm oil"],
            "preferences": ["low sugar"],
        }
        alternatives = [
            {"name": "Clean", "ingredients": ["oats", "dates"], "badges": ["low sugar"]},
            {"name": "Flagged", "ingredients": ["added sugar", "palm oil"], "badges": []},
        ]
        scan = scan_product(product, alternatives)
        self.assertLess(scan.score, 85)
        self.assertTrue(scan.flags)
        self.assertEqual(scan.alternatives[0].name, "Clean")
        self.assertIn("not medical", scan.disclaimer.lower())


if __name__ == "__main__":
    unittest.main()

