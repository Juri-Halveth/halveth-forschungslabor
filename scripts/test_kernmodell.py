import math
from pathlib import Path
import runpy
import unittest

compare = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                 "mathematikraum/restinformation/kernmodell.py"))["compare"]


class Model(unittest.TestCase):
    def test_limit(self):
        self.assertAlmostEqual(compare(0)["critical_impact"], 3*math.sqrt(3))

    def test_external_change(self):
        for a in (0.1,0.25,0.5):
            model=compare(a)
            r=model["photon_radius"]
            self.assertAlmostEqual((r**3+a**3)**2, 3*r**5)
            self.assertLess(model["delta_from_zero_spin_Kerr"],0)
            b=lambda x:x/math.sqrt(1-2*x**2/(x**3+a**3))
            self.assertLess(b(r),min(b(r-0.01),b(r+0.01)))

    def test_domain(self):
        for a in (True,-1,0.6,float("nan")):
            with self.assertRaises(ValueError):
                compare(a)
