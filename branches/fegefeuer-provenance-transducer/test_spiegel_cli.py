import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from spiegel_cli import run, visible


class Restart(unittest.TestCase):
    def test_first_visible_difference(self):
        for i in range(1, 33):
            a, b = [run(name, 0, 0, i)["result"] for name in "AB"]
            self.assertNotEqual(a["model"], b["model"])
            self.assertEqual(visible(a) == visible(b), i <= 30)
            self.assertEqual("Z" in b["nodes"], i >= 31)
            self.assertEqual(b["state"] == "CLOSED_FILTERED_MODEL", i == 32)

    def test_every_cut(self):
        for n in "AB":
            for i in range(1, 33):
                self.assertEqual(
                    run(n, 0, 0, 33 - i, run(n, 0, 0, i)), run(n, 0, 0, 33)
                )

    def test_bad_checkpoint(self):
        for n, t, c in [("A", 0, 0), ("B", 1, 0), ("B", 0, 1)]:
            with self.assertRaises(ValueError):
                run(n, t, c, 1, run("B", 0, 0, 27))
        for key, value in [
            ("nodes", []),
            ("pending", []),
            ("steps", True),
            ("entries_read", 0),
        ]:
            state = run("B", 0, 0, 27)
            state["result"][key] = value
            with self.assertRaises(ValueError):
                run("B", 0, 0, 5, state)

    def test_process_restart(self):
        cli = Path(__file__).with_name("spiegel_cli.py").resolve()
        with tempfile.TemporaryDirectory() as tmp:

            def cmd(*args, ok=True):
                p = subprocess.run(
                    [sys.executable, "-X", "utf8", str(cli), "B", "--json", *args],
                    cwd=tmp,
                    capture_output=True,
                )
                self.assertEqual(p.returncode, 0 if ok else 2, p.stderr)
                if ok:
                    return json.loads(p.stdout)

            file = "Stand 27.json"
            cmd("--save", file)
            cmd("--save", file, ok=False)
            self.assertEqual(
                cmd("--resume", file, "--steps", "5"), cmd("--steps", "32")
            )
            Path(tmp, file).write_text("null")
            cmd("--resume", file, ok=False)
