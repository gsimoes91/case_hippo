import unittest

from hippo.reader import CLAIM_SCHEMA, REVERT_SCHEMA, is_valid

CLAIM = {"id": "c1", "npi": "0123", "ndc": "001", "price": 10.0, "quantity": 8.5, "timestamp": "2024-01-01T10:00:00"}
REVERT = {"id": "r1", "claim_id": "c1", "timestamp": "2024-01-01T10:00:00"}


class IsValidTest(unittest.TestCase):
    def test_valid_events(self):
        self.assertTrue(is_valid(CLAIM, CLAIM_SCHEMA))
        self.assertTrue(is_valid(REVERT, REVERT_SCHEMA))

    def test_invalid_claims(self):
        for field, value in [("quantity", None), ("quantity", 0), ("price", -1), ("npi", 123), ("timestamp", "abc")]:
            self.assertFalse(is_valid({**CLAIM, field: value}, CLAIM_SCHEMA), field)
