"""Verify the Pages projection against the archive before deployment."""
import json
import re
import runpy
import unittest
from itertools import combinations
from pathlib import Path

from build_web import ARCHIVE, COMMIT, ROOT, source_url
from wissen_api import context_for


def load_script(path, prefix):
    text = path.read_text(encoding="utf-8")
    if not text.startswith(prefix) or not text.endswith(";\n"):
        raise ValueError(f"Unerwartetes Datenformat: {path.name}")
    return json.loads(text[len(prefix):-2])


class PublicationTests(unittest.TestCase):
    def test_catalogue_and_source_binding(self):
        catalog = load_script(ROOT / "catalog/catalog.js", "globalThis.MATH_CATALOG=")
        cards = catalog["cards"]
        self.assertEqual(len(cards), 107)
        self.assertEqual(len({card["id"] for card in cards}), len(cards))
        self.assertEqual(catalog["catalogueSha256"], context_for("Hamming", 1)["catalogue"]["sha256"])
        for card in cards:
            self.assertTrue(card["sources"] and card["claim"] and card["assessment"], card["id"])
            for entry in card["sources"]:
                url = entry["url"]
                if url.startswith("../archiv/"):
                    raw = url.removeprefix("../archiv/")
                    self.assertEqual(source_url(raw), url)
                else:
                    self.assertEqual(source_url(url), url)

    def test_all_proof_shards_and_original_lines(self):
        manifest = json.loads((ARCHIVE / "vendor/metamath.json").read_text(encoding="utf-8"))
        parsed = 0
        for filename, bookinfo in manifest["files"].items():
            book = Path(filename).stem
            lines = (ARCHIVE / "vendor" / filename).read_text(encoding="utf-8").splitlines()
            labels = set()
            for n in range(16):
                key = f"{book}/{n:x}"
                prefix = f'globalThis.MATH_PROOFS??={{}};globalThis.MATH_PROOFS["{key}"]='
                shard = load_script(ROOT / "beweise" / (key + ".js"), prefix)
                for label, item in shard.items():
                    self.assertEqual(sum(label.encode()) % 16, n)
                    self.assertEqual(item["id"], book + "/" + label)
                    self.assertNotIn(label, labels)
                    labels.add(label)
                    url = item["sources"][0]["url"]
                    before, fragment = url.split("#")
                    self.assertEqual(before, bookinfo["source"])
                    self.assertIn(COMMIT, before)
                    match = re.fullmatch(r"L(\d+)-L(\d+)", fragment)
                    self.assertIsNotNone(match)
                    first, last = map(int, match.groups())
                    self.assertLessEqual(1, first)
                    self.assertLessEqual(first, last)
                    self.assertLessEqual(last, len(lines))
                    self.assertIn(label, lines[first - 1].split())
                    if book == "set" and label == "syl":
                        self.assertEqual(item["claim"], "|- ( ph -> ch )")
                        self.assertIn("syl.1: |- ( ph -> ps )", item["assumptions"])
                        self.assertIn("syl.2: |- ( ps -> ch )", item["assumptions"])
            self.assertEqual(len(labels), bookinfo["labels"])
            prefix = f'globalThis.MATH_LABELS??={{}};globalThis.MATH_LABELS["{book}"]='
            self.assertEqual(load_script(ROOT / "beweise" / book / "labels.js", prefix), sorted(labels))
            parsed += len(labels)
        self.assertEqual(parsed, 72445)

    def test_source_boundary(self):
        for value in ("../personal/journal", "/personal", "about:blank", "data:text/plain,test",
                      "https://name@example.org/file", "https://example.org/line\nbreak"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                source_url(value)

    def test_scoped_disjoint_variables_and_commented_proof(self):
        vendor = ARCHIVE / "vendor"
        verifier = runpy.run_path(str(vendor / "verifier-mmverify.py"), init_globals={"verbosity": 0})

        def verify_book(book):
            checker = verifier["MM"](None, None)
            with (vendor / (book + ".mm")).open(encoding="utf-8") as source:
                checker.read(verifier["Toks"](source))
            return checker.labels

        def shard_for(book, label):
            key = f"{book}/{sum(label.encode()) % 16:x}"
            prefix = f'globalThis.MATH_PROOFS??={{}};globalThis.MATH_PROOFS["{key}"]='
            return load_script(ROOT / "beweise" / (key + ".js"), prefix)

        hol = verify_book("hol")
        # alval is inside "$d p q x y al $.  $d p q y F $.". Only x and al
        # form a mandatory pair; the later "$d x F $." applies to another theorem.
        self.assertEqual(hol["alval"][1][0], {("al", "x")})
        for label in ("alval", "ax7", "axrep"):
            with self.subTest(label=label):
                assumptions = shard_for("hol", label)[label]["assumptions"]
                actual = {tuple(sorted(pair))
                          for condition in assumptions if condition.startswith("$d ")
                          for pair in combinations(condition.split()[1:], 2)}
                self.assertEqual(actual, hol[label][1][0])

        commented = "lem3.3.8i0e1"
        text = (vendor / "ql.mm").read_text(encoding="utf-8")
        comments = re.findall(r"\$\((?=\s)(.*?)\$\)(?=\s|$)", text, re.S)
        self.assertTrue(any(commented + " $p " in c and "$= ? $." in c for c in comments))
        self.assertNotIn(commented, verify_book("ql"))
        self.assertNotIn(commented, shard_for("ql", commented))


if __name__ == "__main__":
    unittest.main()
