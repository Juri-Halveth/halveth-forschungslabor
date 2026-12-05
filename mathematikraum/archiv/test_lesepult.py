"""Regressionen an den Konsolengrenzen. Persönlicher Zustand lebt nur im temporären Verzeichnis."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from catalogue import ROOT, cards, read
from proof_index import BOOKS, read_db


class ReadingDesk(unittest.TestCase):
    def setUp(self):
        private=tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.testdir=Path(private.name)
        self.env=dict(os.environ,HALVETH_MATH_EINGANG=str(self.testdir/"eingang.sqlite"),
                      HALVETH_MATH_JOURNAL=str(self.testdir/"journal.sqlite"),NO_COLOR="1")

    def cli(self, *args, text=None, valid=True):
        result=subprocess.run([sys.executable,"-X","utf8","-B",str(ROOT/"raum.py"),*args],
                              cwd=self.testdir,env=self.env,input=text or "",capture_output=True,encoding="utf-8",timeout=30)
        self.assertEqual(result.returncode,0 if valid else 2,(result.stdout,result.stderr))
        return result.stdout

    def test_quelle_bis_formales_label(self):
        rows={r["id"]:r for r in cards()}
        with read_db() as db:
            for key,(book,label,relation,scope) in read("data/beweisverweise.json").items():
                self.assertIn(key,rows)
                self.assertIn(book,BOOKS)
                self.assertTrue(relation and scope)
                value=db.execute("SELECT kind FROM entries WHERE book=? AND label=?",(book,label)).fetchone()
                self.assertEqual(value["kind"],"$p")
        proof=json.loads(self.cli("beweis","set","syl"))
        self.assertIn("syl $p",proof["source_text"])
        self.assertIn("ax-mp",[r["label"] for r in json.loads(self.cli("pfad","set","syl","ax-mp"))["pfad"]])
        self.assertFalse(json.loads(self.cli("pfad","set","syl","bezout"))["gefunden"])
        leaves=json.loads(self.cli("grundlagen","set","syl"))["grundlagen"]
        self.assertEqual({r["label"] for r in leaves},{"ax-1","ax-2","ax-mp","wi"})

    def test_raum_in_beiden_ansichten(self):
        self.assertIn("CHRONOSTRAHL",self.cli("strahl"))
        out=self.cli("lernen",text="gehen\nwahl labor-pascal\nw +\nrot xw 30\nzeit\nöffnen\nq\nzurueck\n")
        for expected in ("CHRONOSTRAHL","4D-RAUM","binom","W "): self.assertIn(expected,out)
        self.assertNotIn(chr(27),out)
        self.assertTrue(json.loads(self.cli("atlas","--json"))["subjects_with_cards"]>=63)

    def test_eingang_versionen_und_oeffentlicher_export(self):
        packet=read("eingang-beispiel.json")
        key=packet["id"]
        path=self.testdir/"meine Idee.json"
        def save():
            path.write_text(json.dumps(packet),encoding="utf-8")
        save()
        self.assertIn("ungeprueft",self.cli("lernen",text=f'eingang "{path}"\nzeige {key}\nzurueck\n'))
        self.assertEqual(json.loads(self.cli("eingang",str(path)))["revisions"],1)
        packet["statement"]+=" Zweite Fassung."
        save()
        self.assertEqual(json.loads(self.cli("eingang",str(path)))["revisions"],2)
        self.assertEqual(len(json.loads(self.cli("historie",key))),2)
        self.assertTrue(json.loads(self.cli("paket",key))["statement"].endswith("Zweite Fassung."))
        public=json.loads(self.cli("wissen",key))
        self.assertFalse(any(row["id"]==key for row in public["results"]))
        packet["statement"]="Text mit Steuerzeichen\u001b[0m"
        save()
        self.cli("eingang",str(path),valid=False)
        self.assertEqual(len(json.loads(self.cli("historie",key))),2)
        Path(self.env["HALVETH_MATH_EINGANG"]).write_bytes(b"synthetisch unlesbare private Datenbank")
        self.assertTrue(json.loads(self.cli("wissen","Hamming"))["results"])

    def test_lerntransfer_bleibt_am_aktuellen_code_gebunden(self):
        self.assertEqual(json.loads(self.cli("erfahrung")),[])
        result=json.loads(self.cli("anwenden","labor-lower-bound"))
        self.assertTrue(result["ergebnis"]["ok"])
        work=json.loads(self.cli("erfahrung","Binäre Suche"))
        self.assertTrue(work[0]["versionsgleich"])
        self.assertEqual(work[0]["bindung"],result["bindung"])
        self.assertIn("labor-lower-bound",self.cli("frage","Binäre Suche mit sortierter Liste","--limit","1"))
        self.cli("anwenden","riemann",valid=False)


if __name__=="__main__":
    unittest.main()
