"""Negative controls with the same external input pins as the replay."""

import json
from io import BytesIO
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

from pruefen import V5, SUPPLEMENT, join, pinned


archive = addendum = None


@unittest.skipUnless(
    __name__ == "__main__", "Pass both pinned ZIPs on the command line"
)
class ReplayTests(unittest.TestCase):
    def setUp(self):
        with ZipFile(BytesIO(pinned(archive, V5, 64 << 20))) as z:
            self.bridge = json.loads(
                z.read("HALVETH-Funktionsrekonstruktion-V5/run/result.json")
            )["reverse"]["bridge"]
        with ZipFile(BytesIO(pinned(addendum, SUPPLEMENT, 1 << 20))) as z:
            self.receipt = json.loads(z.read("HALVETH-79-NACHTRAG/ERGEBNIS.json"))

    def test_exact(self):
        result = join(self.receipt, self.bridge)
        self.assertEqual(result["shortest_predecessors"], 3)
        self.assertEqual(result["shortest_paths"], 9)

    def test_parent(self):
        self.receipt["runs"][0]["states"][1]["parent"] = 1
        with self.assertRaisesRegex(ValueError, "edge"):
            join(self.receipt, self.bridge)

    def test_mask(self):
        state = self.receipt["runs"][0]["states"][0]
        state["mask"] = "ff" + state["mask"][2:]
        with self.assertRaises(ValueError):
            join(self.receipt, self.bridge)

    def test_cost(self):
        self.receipt["runs"][0]["states"][0]["cost"][0] -= 1
        with self.assertRaisesRegex(ValueError, "cost"):
            join(self.receipt, self.bridge)

    def test_duplicate_path(self):
        certs = self.bridge["certificates"]
        certs[1] = certs[0]
        with self.assertRaisesRegex(ValueError, "shortest paths"):
            join(self.receipt, self.bridge)

    def test_wrong_archive(self):
        with self.assertRaises(ValueError):
            pinned(addendum, V5, 64 << 20)


if __name__ == "__main__":
    archive, addendum = map(Path, sys.argv[1:3])
    unittest.main(argv=[sys.argv[0]])
