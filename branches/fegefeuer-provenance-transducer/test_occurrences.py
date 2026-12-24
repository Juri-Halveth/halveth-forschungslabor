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

    def test_corrupted_payload_in_transit(self):
        from unittest.mock import patch
        with patch("occurrences.base64.b64decode", return_value=b"changed"):
            with self.assertRaisesRegex(ValueError, "changed blob table"):
                ledger(self.case, self.data)

    def test_permutation(self):
        a=ledger(self.case,self.data)
        self.case["records"].reverse()
        self.assertEqual(a,ledger(self.case,self.data))

    def test_dispute_flags_both_groups_and_preserves_classification(self):
        self.case["records"][1].update(role="reviewer", verdict="supports")
        for relation in ("supports", "disputes"):
            result = ledger(self.case, self.data, [("b", "a", relation)])
            self.assertEqual(len(result["findings"]), 2)
            for f in result["findings"]:
                self.assertEqual(f["latest_observations"], ["supports"])
                self.assertEqual(f["needs_review"], relation == "disputes")
                if relation == "disputes":
                    self.assertEqual(f["relation_review"]["disputes"], [["b", "a"]])
            self.assertEqual(result["metrics"]["decision_changes"], 0)

    def test_transitive_origin_change_with_synthetic_reference(self):
        a, b = self.case["records"]
        b.update(origin="mirror", verdict="supports")
        self.case["records"].extend([
            dict(b, id="c", source="other", origin="copy"),
            dict(b, id="d", source="separate", origin="unrelated"),
        ])
        edges = [("c", "b", "derived_from"), ("b", "a", "derived_from")]
        data = dict(self.data, c=b"excerpt", d=b"elsewhere")
        result = ledger(self.case, data, edges)
        f = result["findings"][0]
        self.assertTrue(f["needs_review"])
        self.assertEqual(f["relation_review"]["origin_conflicts"], ["b", "c"])
        roots = f["relation_review"]["roots"]
        self.assertEqual(roots, {"a": ["a"], "b": ["a"], "c": ["a"]})
        # Ground truth comes from the fixture, independent of the output:
        # a, b and c are versions of a single source. d is a separate control.
        same = [("a", "b"), ("a", "c"), ("b", "c")]
        declared = {r["id"]: r["origin"] for r in self.case["records"]}
        self.assertEqual(sum(declared[x] != declared[y] for x, y in same), 3)
        self.assertEqual(sum(set(roots[x]).isdisjoint(roots[y]) for x, y in same), 0)
        self.assertEqual(f["declared_origins"]["unrelated"], ["d"])
        self.assertEqual(result, ledger(self.case, data, edges[::-1]))

    def test_unknown_root_preserved_across_groups_and_multiple_parents(self):
        a, b = self.case["records"]
        a.update(origin="UNKNOWN", role="original")
        b.update(verdict="supports")
        self.case["records"].append(dict(b, id="c", role="second"))
        result = ledger(self.case, dict(self.data, c=b"more"),
                        [("b", "a", "derived_from"), ("b", "c", "derived_from")])
        groups = {f["role"]: f for f in result["findings"]}
        self.assertTrue(groups["installer"]["needs_review"])
        review = groups["installer"]["relation_review"]
        self.assertEqual(review["roots"]["b"], ["a", "c"])
        self.assertEqual(review["unknown_origins"], ["b"])
        self.assertFalse(groups["second"]["needs_review"])

    def test_equal_declared_origins_with_lineage_are_not_disputes(self):
        self.case["records"][1].update(verdict="supports")
        result = ledger(self.case, self.data, [("b", "a", "derived_from")])
        f = result["findings"][0]
        self.assertFalse(f["needs_review"])
        self.assertEqual(f["relation_review"]["roots"], {"a": ["a"], "b": ["a"]})
        self.assertEqual(f["relation_review"]["origin_conflicts"], [])
        self.assertEqual(result["shared_origin"], ["builder"])

    def test_out_of_scope_or_future_edges_do_not_change_visible_findings(self):
        a, b = self.case["records"]
        b.update(verdict="supports")
        a.update(scope="different", origin="other")
        self.case["records"].append(dict(b, id="c", available="2026-01-02T10:00Z"))
        data = dict(self.data, c=b"future")
        before = ledger(self.case, data)
        self.assertFalse(before["findings"][0]["needs_review"])
        self.assertEqual(before, ledger(self.case, data, [
            ("b", "a", "derived_from"), ("c", "b", "disputes")]))
