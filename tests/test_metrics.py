import unittest

from hippo.metrics import calculate_metrics, most_prescribed_quantities, top_chains


def claim(chain, unit_price, quantity, is_revert=False):
    return {
        "npi": "1", "ndc": "A", "chain": chain, "quantity": quantity,
        "price": unit_price * quantity, "unit_price": unit_price, "is_revert": is_revert,
    }


CLAIMS = [
    claim("health", 2.0, 10.0),
    claim("doctor", 3.0, 10.0),
    claim("saint", 4.0, 30.0),
    claim("saint", 1.0, 30.0, is_revert=True),
    claim("saint", 1.0, 30.0, is_revert=True),
]


class MetricsTest(unittest.TestCase):
    def test_metrics_without_reverted(self):
        expected = {"npi": "1", "ndc": "A", "fills": 5, "reverted": 2, "avg_price": 3.0, "total_price": 170.0}
        self.assertEqual(calculate_metrics(CLAIMS), [expected])

    def test_metrics_with_reverted(self):
        row = calculate_metrics(CLAIMS, include_reverted=True)[0]
        self.assertEqual(row["avg_price"], 2.2)
        self.assertEqual(row["total_price"], 230.0)

    def test_top_chains(self):
        names = [chain["name"] for chain in top_chains(CLAIMS)[0]["chain"]]
        self.assertEqual(names, ["health", "doctor"])

    def test_most_prescribed_quantities(self):
        self.assertEqual(most_prescribed_quantities(CLAIMS)[0]["most_prescribed_quantity"], [30.0, 10.0])
        self.assertEqual(most_prescribed_quantities(CLAIMS, top_n=1)[0]["most_prescribed_quantity"], [30.0])
