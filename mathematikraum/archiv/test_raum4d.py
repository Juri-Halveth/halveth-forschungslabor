import io
import math
import unittest
from unittest.mock import patch

import raum4d as r


def card(key, year=2020):
    return dict(id=key, year=year, title=key, field="Logik", usage="unbekannt", status="offen")


class RoomTests(unittest.TestCase):
    def test_projection_preserves_identity_through_collision_and_filter(self):
        inputs = [card("a"), card("b"), card("older", -300)]
        room = r.Room(inputs)
        slot = next(s for s, ids in room.positions(63, 13).items() if "a" in ids)
        seen = r.command(room, f"zelle {slot[0]} {slot[1]}", None, None, 63, 13)
        self.assertIn("a  a", seen)
        self.assertIn("b  b", seen)
        packet = r.corridor_packet(inputs)
        filtered = r.corridor_packet([inputs[1]])
        keep = filtered["source"][0]
        self.assertIn(keep, packet["source"])
        for name, view in filtered["observations"].items():
            self.assertIn(view[0], packet["observations"][name])
        room.focus("a")
        r.command(room, "filter older", None, None, 63, 13)
        self.assertEqual(room.selected, "a")
        self.assertIn("ausgeblendet", room.render())

    def test_w_translation_and_plane_orientation(self):
        room = r.Room([card("a")])
        cam = room.camera
        cam.angles = {"xw": 90}
        point = (1, 2, 3, 4)
        self.assertAlmostEqual(r.projected3(point, cam)[0], -4)
        r.command(room, "w +1", None, None, 60, 12)
        self.assertEqual(cam.center, [0, 0, 0, 1])
        self.assertAlmostEqual(r.projected3(point, cam)[0], -3)
        rotated = r._rotation(point, {p: 13 for p in r.PLANES})
        self.assertAlmostEqual(math.hypot(*rotated), math.hypot(*point))
        with self.assertRaises(ValueError):
            r.command(room, "x nan", None, None, 60, 12)

    def test_pages_callbacks_and_date_unknown(self):
        inputs = [card(f"c{k}") for k in range(8)] + [card("unknown", None)]
        room = r.Room(inputs)
        self.assertEqual(room.order[-1], "unknown")
        self.assertLess(room.points["unknown"][0], r.coordinates(card("old", -10000))[0])
        opened, checked = [], []
        for line in ["weiter", "wahl 2", "öffnen", "check"]:
            r.command(room, line, opened.append, checked.append, 61, 11)
        self.assertEqual(opened, checked)
        self.assertEqual(opened[0]["id"], "c7")
        self.assertIn("o. J.", room.render(color=False))
        self.assertNotIn("\x1b", room.render(color=False))

    def test_transcript_input_without_tty(self):
        with patch("sys.stdin", io.StringIO("zeit\nwahl 1\nöffnen\nq\n")), patch("sys.stdout", new_callable=io.StringIO) as out:
            r.walk([card("from-pipe")], lambda entry: print("KARTE", entry["id"]), lambda entry: None)
            self.assertIn("CHRONOSTRAHL", out.getvalue())
            self.assertIn("KARTE from-pipe", out.getvalue())
            self.assertNotIn("\x1b", out.getvalue())


if __name__ == "__main__":
    unittest.main()
