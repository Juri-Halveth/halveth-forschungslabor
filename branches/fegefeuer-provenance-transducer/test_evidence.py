import unittest
from evidence import review, unique


class Evidence(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="a", scope="M1", claim="paid", role="team", origin="ledger",
                        source="index1", event="2025-01-01T10:00Z",
                        available="2025-01-01T10:00Z", verdict="supports")

    def check_rows(self, **changes):
        return review(dict(scope="M1", cutoff="2025-01-01T11:00Z",
                           records=[dict(self.row, **dict({"id": "b"}, **changes)), self.row]))

    def test_same_event_two_views(self):
        f = self.check_rows(source="index2")["findings"][0]
        self.assertEqual(f["declared_origins"], {"ledger": ["a", "b"]})

    def test_roles(self):
        self.assertEqual(len(self.check_rows(role="reviewer")["findings"]), 2)

    def test_history(self):
        f = self.check_rows(event="2025-01-01T11:00Z", available="2025-01-01T12:00+01:00",
                            verdict="disputes")["findings"][0]
        self.assertTrue(f["needs_review"])
        self.assertEqual(f["latest_observations"], ["disputes"])
        self.assertEqual([x["id"] for x in f["history"]], ["a", "b"])

    def test_tie(self):
        f = self.check_rows(verdict="disputes")["findings"][0]
        self.assertEqual(f["latest_observations"], ["disputes", "supports"])

    def test_exclusion(self):
        self.assertEqual(self.check_rows(scope="M2")["excluded"], {"b": "other scope"})
        self.assertEqual(self.check_rows(available="2025-01-01T11:01Z")["excluded"],
                         {"b": "after cutoff"})

    def test_unknown(self):
        self.assertTrue(self.check_rows(origin="UNKNOWN")["findings"][0]["needs_review"])

    def test_invalid(self):
        for args in [dict(id="a"), dict(event="2025-01-01"), dict(verdict="ok"),
                     dict(event="2025-01-02T10:00Z")]:
            with self.assertRaises(ValueError):
                self.check_rows(**args)
        with self.assertRaises(ValueError):
            unique([("a", 1), ("a", 2)])
