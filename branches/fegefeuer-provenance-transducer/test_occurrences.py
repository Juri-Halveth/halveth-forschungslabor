import unittest
from occurrences import ledger


class Provenance(unittest.TestCase):
    def setUp(self):
        t = "2026-01-01T10:00Z"
        row = dict(id="a", source="web", scope="release", event=t, available=t,
                   role="installer", claim="same", origin="builder", verdict="supports")
        self.case = dict(scope="release", cutoff=t, records=[row,dict(row,id="b",source="git",verdict="disputes")])
        self.data = dict(a=b"version", b=b"version")

    def test_equal_bytes_keep_conflict(self):
        x = ledger(self.case,self.data,[("b","a","disputes")])
        self.assertEqual(len(x["occurrences"]),2)
        self.assertEqual(x["shared_origin"],["builder"])
        self.assertEqual(x["metrics"],dict(raw_bytes=14,unique_bytes=7,payload_saving=0.5,lost_ids=0,decision_changes=0))
        self.assertTrue(x["findings"][0]["needs_review"])

    def test_unknown_origin_and_different_bytes(self):
        self.case["records"][1].update(origin="UNKNOWN",verdict="supports")
        x = ledger(self.case,dict(self.data,b=b"other"))
        self.assertEqual(len(x["blobs"]),2)
        self.assertTrue(x["findings"][0]["needs_review"])

    def test_exclusion_does_not_leak_data_or_links(self):
        self.case["records"][1]["available"]="2026-01-01T11:00Z"
        x=ledger(self.case,self.data,[("b","a","derived_from")])
        self.assertEqual(x["metrics"]["raw_bytes"],7)
        self.assertFalse(x["relations"])
        self.assertFalse(x["findings"][0]["needs_review"])
        self.case["scope"]="other"
        self.assertIsNone(ledger(self.case,self.data)["metrics"]["payload_saving"])

    def test_invalid_edges_or_mapping(self):
        with self.assertRaises(ValueError):ledger(self.case,dict(a=b""))
        for edges in [[("a","c","disputes")],[("b","a","derived_from"),("a","b","derived_from")]]:
            with self.assertRaises(ValueError):ledger(self.case,self.data,edges)

    def test_permutation(self):
        a=ledger(self.case,self.data)
        self.case["records"].reverse()
        self.assertEqual(a,ledger(self.case,self.data))
