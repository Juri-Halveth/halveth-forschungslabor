"""Local guardrails. No installed archive, account or running Garden needed."""
import json
from pathlib import Path
import tempfile
import unittest
import sys
import hashlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruefstand as r3
from abgleich import check_output


class FakeGarden:
    load = staticmethod(lambda p: json.loads(p.read_bytes()))
    digest = staticmethod(lambda p: hashlib.sha256(p.read_bytes()).hexdigest())
    key = staticmethod(lambda j: hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest())

    @staticmethod
    def valid(d,j):
        return FakeGarden.load(d/"complete.json")["proof"]==FakeGarden.digest(d/"details.json")


class Controls(unittest.TestCase):
    def test_bad_sections(self):
        ref=["0 7 1 EXCLUDED 10 0","1 8 2 EXCLUDED 10 0"]
        check_output(ref[::-1],ref)
        for records in [ref[1:],ref[:1]*2,[],*[ [ref[0],ref[1].replace('EXCLUDED',v)]
                        for v in ['LIMIT','HIT','ERROR','']]]:
            with self.assertRaises(ValueError):
                check_output(records,ref)

    def test_bad_archive(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.zip"
            p.write_bytes(b"not evidence")
            with self.assertRaises(ValueError):
                r3.unpack(p,p.parent)

    def test_rank(self):
        rank=r3.gegenprobe.rank
        self.assertEqual(rank([0,1,1,1<<63,1<<64,1<<127,(1<<127)^1]),4)

    def test_inventory(self):
        g=FakeGarden()
        jobs=[dict(variant=s) for s in r3.STEPS]
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            self.assertFalse(r3.inspect(g,base,jobs)["full"])
            cycle=g.key([g.key(j) for j in jobs])
            results=[]
            for j in jobs:
                d=base/g.key(j)/"1"
                d.mkdir(parents=True)
                (d/"details.json").write_text("{}")
                (d/"replay.log").write_text("ok")
                receipt=dict(execution="DONE",decision="R3_SECTION_VERIFIED",source=r3.PACK,
                             variant=j["variant"],detail_sha256=g.digest(d/"details.json"),
                             log_sha256=g.digest(d/"replay.log"))
                (d/"result.json").write_text(json.dumps(receipt))
                (d/"complete.json").write_text(json.dumps(dict(proof=g.digest(d/"details.json"))))
                results.append(dict(id=g.key(j),attempt="1",marker=g.digest(d/"complete.json")))
            s=dict(phase="DONE",blocked=[],timeouts=[],done=len(jobs),total=len(jobs),cycle=cycle)
            (base/"status.json").write_text(json.dumps(s))
            (base/"results.json").write_text(json.dumps(dict(jobs=results,cycle=cycle)))
            self.assertTrue(r3.inspect(g,base,jobs)["full"])
            self.assertFalse(r3.inspect(g,base,[*jobs[:-1],dict(variant="different")])["full"])
            for state in ("TIMEOUT","PAUSED","BLOCKED"):
                (base/"status.json").write_text(json.dumps(dict(s,phase=state)))
                self.assertFalse(r3.inspect(g,base,jobs)["full"])
            (base/"status.json").write_text(json.dumps(s))
            (d/"details.json").write_text("tampered")
            self.assertEqual(r3.inspect(g,base,jobs)["phase"],"INVALIDATED")


if __name__=="__main__":
    unittest.main()
