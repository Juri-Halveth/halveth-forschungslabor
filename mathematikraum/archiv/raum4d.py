"""Konsolenansicht eines Katalogs mit stabilen Schubladen-IDs und vier Achsen."""

import hashlib
import math
import os
import shutil
import sys
from collections import defaultdict
from dataclasses import dataclass, field


AXES = "xyzw"
PLANES = ("xy", "xz", "xw", "yz", "yw", "zw")
# Diskrete Statuslagen. Abstand und Farbe sind eine Darstellung, keine Wahrscheinlichkeit.
STATES = {
    "bewiesen": (0.9, "*", "92"),
    "offen": (-0.25, "?", "93"),
    "widerlegt": (-0.9, "x", "91"),
    "bedingt": (0.10, "~", "95"),
    "konstruktiv": (0.55, "+", "96"),
    "unabhaengig": (-0.60, "=", "94"),
    "ungeprueft": (-0.78, ".", "90"),
}
USES = {"belegt": 0.8, "experimentell": 0.0, "unbekannt": -0.8}
DEFAULT_ANGLES = {"xw": 16.0, "yz": -12.0, "zw": 21.0}
PAGE_SIZE = 6


def _safe(value):
    """Keep terminal commands and controls out of catalog text."""
    return "".join(c if c.isprintable() else " " for c in str(value))


def _text(card, key, fallback=""):
    return _safe(card.get(key) if card.get(key) is not None else fallback)


def _year_x(year):
    return 0.9 * (2 / math.pi) * math.atan((year - 1800) / 220)


def _numeric_id(value):
    # 52 bits, exact both in Python and JavaScript. Export rejects collisions.
    return int(hashlib.sha256(value.encode("utf-8")).hexdigest()[:13], 16)


def coordinates(card):
    year = card.get("year")
    if year is not None and type(year) is not int:
        raise ValueError(f"{card.get('id')}: Jahr muss eine ganze Zahl oder unbekannt sein")
    name = _text(card, "field").strip().casefold()
    field_y = 2 * _numeric_id("field:" + name) / (2**52 - 1) - 1
    usage, status = card.get("usage"), card.get("status")
    if usage not in USES or status not in STATES:
        raise ValueError(f"{card.get('id')}: Unbekannte Nutzungs- oder Beweislage")
    return -0.98 if year is None else _year_x(year), field_y, USES[usage], STATES[status][0]


def _rotation(point, angles):
    vector = list(point)
    for plane in PLANES:
        radians = math.radians(angles.get(plane, 0.0))
        i, j = (AXES.index(axis) for axis in plane)
        a, b = vector[i], vector[j]
        vector[i] = math.cos(radians)*a - math.sin(radians)*b
        vector[j] = math.sin(radians)*a + math.cos(radians)*b
    return tuple(vector)


@dataclass
class Camera:
    center: list = field(default_factory=lambda: [0.0]*4)
    angles: dict = field(default_factory=lambda: DEFAULT_ANGLES.copy())
    zoom: float = 1.0
    view: str = "raum"


def projected3(point, camera):
    """Translate, rotate in the fixed order xy,xz,xw,yz,yw,zw, drop component w."""
    relative = (p-c for p, c in zip(point, camera.center))
    return _rotation(relative, camera.angles)[:3]


def _paint(text, color, enabled):
    return f"\x1b[{color}m{text}\x1b[0m" if enabled else text


def _terminal_color():
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb"


def _matches(card, query):
    values = [_text(card, k) for k in ("id", "title", "field", "status", "usage", "deployment")]
    values.extend(_safe(tag) for tag in card.get("tags", []))
    text = " ".join(values).casefold()
    return all(token in text for token in query.casefold().split())


def _slot(u, v, width, height):
    x = round((width-1) * (1+u) / 2)
    y = round((height-1) * (1-v) / 2)
    return (x, y) if 0 <= x < width and 0 <= y < height else None


class Room:
    def __init__(self, cards):
        self.cards = {}
        self.points = {}
        for card in cards:
            key = card["id"]
            if not isinstance(key, str) or not key or key in self.cards or key != _safe(key):
                raise ValueError(f"Unbrauchbare oder doppelte Schubladen-ID: {key!r}")
            self.cards[key] = card
            self.points[key] = coordinates(card)
        self.order = sorted(self.cards, key=lambda key: (self.cards[key].get("year") is None,
                                                          self.cards[key].get("year") or 0, key))
        self.camera = Camera()
        self.query = ""
        self.page = 0
        self.selected = None

    def visible(self):
        return [key for key in self.order if _matches(self.cards[key], self.query)]

    def positions(self, width, height):
        cells = defaultdict(list)
        for key in self.visible():
            point = self.points[key]
            if self.camera.view == "zeit":
                # Status lanes use their own exact discrete spacing in this projection.
                u = point[0] - self.camera.center[0]
                v = point[3] - self.camera.center[3]
            else:
                x, y, z = projected3(point, self.camera)
                u, v = 0.75*x+0.22*z, 0.73*y+0.22*z
            slot = _slot(u*self.camera.zoom, v*self.camera.zoom, width, height)
            if slot is not None:
                cells[slot].append(key)
        return cells

    def focus(self, key):
        self.selected = key
        self.camera.center = list(self.points[key])
        visible = self.visible()
        if key in visible:
            self.page = visible.index(key)//PAGE_SIZE

    def render(self, color=False, width=65, height=13):
        visible = self.visible()
        pages = max(1, (len(visible)+PAGE_SIZE-1)//PAGE_SIZE)
        self.page = min(max(self.page, 0), pages-1)
        camera = self.camera
        cells = self.positions(width, height)
        frame = []
        on_screen = sum(map(len, cells.values()))
        heading = "HALVETH  /  MATHEMATIKARCHIV"
        caption = "4D-RAUM" if camera.view == "raum" else "CHRONOSTRAHL   Jahr / Beweisstand"
        frame += [_paint(heading, "1;96", color), caption,
                  f"{len(visible)} Schubladen im Filter | {on_screen} im Bild | {len(cells)} belegte Zellen"]
        frame.append("   +" + "-"*width + "+")
        for y in range(height):
            line = []
            for x in range(width):
                keys = cells.get((x, y))
                if keys:
                    first = self.cards[keys[0]]["status"]
                    mark, tone = STATES[first][1:]
                    if self.selected in keys:
                        mark, tone = "@", "1;97"
                    elif len(keys) > 1:
                        mark, tone = "#", "1;97"
                    line.append(_paint(mark, tone, color))
                else:
                    line.append(":" if x == width//2 else "." if y == height//2 else " ")
            frame.append(f"{y:2} |" + "".join(line) + "|")
        frame.append("   +" + "-"*width + "+")
        ticks = [" "]*width
        for x in range(0, width-1, 10):
            t = str(x)
            ticks[x:x+len(t)] = t
        frame.append("    " + "".join(ticks).rstrip())
        legend = "  ".join(_paint(symbol+" "+name, tone, color) for name, (_, symbol, tone) in STATES.items())
        frame.extend([legend, "# mehrere IDs   @ Auswahl"])
        frame.append("Ort " + "  ".join(f"{axis.upper()} {value:+.2f}" for axis, value in zip(AXES, camera.center))
                     + f"   Zoom {camera.zoom:.2f}×")
        if camera.view == "raum":
            rotations = ", ".join(f"{k.upper()} {v:g}°" for k, v in camera.angles.items() if v)
            frame.append("Drehung " + (rotations or "0°"))
        listing = visible[self.page*PAGE_SIZE:(self.page+1)*PAGE_SIZE]
        frame.append(f"Schubladen nach Jahr   Seite {self.page+1}/{pages}   Filter {_safe(self.query) or 'alle'}")
        for k, key in enumerate(listing, 1):
            card = self.cards[key]
            symbol = STATES[card["status"]][1]
            year = card.get("year")
            label = "o. J." if year is None else str(year) if year>0 else f"{1-year} v.u.Z."
            frame.append(f"  {k}. {label:>5}  {symbol}  {_text(card, 'title')[:60]}  [{key}]")
        if self.selected:
            line = f"Auswahl {self.selected}"
            if self.selected not in visible:
                line += " (vom Filter ausgeblendet)"
            frame.append(line)
            if self.cards[self.selected].get("date_note"):
                frame.append("Zeitanker " + _text(self.cards[self.selected], "date_note"))
        frame.append("hilfe  |  wahl 1  |  öffnen <ID>  |  zelle X Y  |  weiter  |  q")
        return "\n".join(frame)


HELP = """
RAUM         x +    y -    z +    w -       Kamera je 0,25 Einheiten bewegen
             x +0.5                         relativer Schritt (Dezimalpunkt)
             rot xw 30                      Grad addieren, Ebenen xy xz xw yz yw zw
             zoom 1.4                       absolute Vergrößerung (0.1 bis 16)
             jahr 1650                      Zeitachse auf Jahr zentrieren
             zeit | raum                    Chronostrahl oder 4D-Ansicht
             start                          Kamera, Zoom und Drehwinkel zurücksetzen
SCHUBLADEN   filter begriff [begriff]       in ID, Fach, Titel, Status und Tags suchen
             filter                         Filter leeren, Auswahl bleibt erhalten
             weiter | zurück                chronologische Liste blättern
             zelle 23 5                     alle IDs an Diagrammspalte 23, Zeile 5
             wahl 2 | wahl ID               Schublade auswählen und zentrieren
             öffnen [ID] | check [ID]       Quellenblatt / Rechenprobe der Schublade
             q                              Konsole verlassen
X kodiert das Jahr monoton, um 1800 stärker aufgelöst. Y kodiert Fachnamen über
einen stabilen Hash. Z und W sind feste Kategorien für Nutzung und Beweisstand.
Undatierte Schubladen liegen auf einer eigenen X-Spur (o. J.).
Die Lage eines Fachs und der Abstand zweier Statuswerte haben keine Wertung.
Der Chronostrahl zeigt X und W direkt. Im Raum werden vier Koordinaten gedreht
und auf das Zeichengitter projiziert. IDs bleiben in beiden Ansichten dieselben.
""".strip()


def _number(text):
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("Eine endliche Zahl eingeben.")
    return value


def _resolve(room, arg):
    if not arg:
        if not room.selected:
            raise ValueError("Erst eine Listenposition oder ID auswählen.")
        return room.selected
    if arg in room.cards:
        return arg
    if arg.isdecimal() and 1 <= int(arg) <= PAGE_SIZE:
        items = room.visible()[room.page*PAGE_SIZE:(room.page+1)*PAGE_SIZE]
        index = int(arg)-1
        if index < len(items):
            return items[index]
    raise ValueError("Unbekannte ID oder Listenposition.")


def _size():
    dims = shutil.get_terminal_size((86, 28))
    return max(17, min(95, dims.columns-7)), max(5, min(17, dims.lines-19))


def command(room, line, open_card, run_check, width, height):
    words = line.strip().split()
    if not words:
        return ""
    op = words[0].casefold()
    arg = " ".join(words[1:])
    if op in ("hilfe", "help", "?"):
        return HELP
    if op in ("raum", "zeit"):
        room.camera.view = op
    elif op in ("start", "reset"):
        room.camera = Camera()
    elif op in ("weiter", "zurück", "zurueck"):
        last_page = max(0, (len(room.visible())-1)//PAGE_SIZE)
        room.page = min(last_page, max(0, room.page + (1 if op == "weiter" else -1)))
    elif op == "filter":
        room.query, room.page = arg, 0
    elif op in AXES and len(op) == 1 and len(words) == 2:
        step = 0.25 if arg == "+" else -0.25 if arg == "-" else _number(arg)
        i = AXES.index(op)
        new = room.camera.center[i] + step
        if not math.isfinite(new) or abs(new) > 10:
            raise ValueError("Kamerakoordinaten liegen im Bereich −10 bis +10.")
        room.camera.center[i] = new
    elif op == "rot" and len(words) == 3 and words[1].lower() in PLANES:
        plane = words[1].lower()
        room.camera.angles[plane] = (room.camera.angles.get(plane, 0) + _number(words[2]) % 360) % 360
    elif op == "jahr" and len(words) == 2:
        room.camera.center[0] = _year_x(int(arg))
    elif op == "zoom" and 0.1 <= (scale := _number(arg)) <= 16:
        room.camera.zoom = scale
    elif op == "zelle" and len(words) == 3:
        x, y = map(int, words[1:])
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError(f"Zellkoordinaten müssen in 0..{width-1} × 0..{height-1} liegen.")
        keys = room.positions(width, height).get((x, y), [])
        return "\n".join(f"{key}  {_text(room.cards[key], 'title')}" for key in keys) or "Diese Zelle ist leer."
    elif op in ("wahl", "öffnen", "oeffnen", "open", "check"):
        key = _resolve(room, arg)
        if op == "wahl":
            room.focus(key)
        else:
            room.selected = key
            callback = run_check if op == "check" else open_card
            callback(room.cards[key])
    else:
        raise ValueError("Eingabe nicht erkannt. 'hilfe' zeigt Befehle und Wertebereiche.")
    return ""


def preview(cards, view="raum"):
    width, height = _size()
    room=Room(cards)
    room.camera.view=view
    print(room.render(_terminal_color(), width, height))


def walk(cards, open_card, run_check):
    room = Room(cards)
    if not room.cards:
        print("Das Archiv enthält derzeit keine Schubladen.")
        return
    color = _terminal_color()
    print("Mit x +, y +, z +, w + bewegen. 'rot xw 30' dreht den Raum, 'hilfe' zeigt alle Befehle.")
    while True:
        width, height = _size()
        print(room.render(color, width, height))
        try:
            line = input("archiv> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if line.strip().casefold() in ("q", "ende", "exit", "quit"):
            return
        try:
            message = command(room, line, open_card, run_check, width, height)
        except (ValueError, OverflowError) as exc:
            message = _safe(exc)
        if message:
            print(message)
        op = line.partition(" ")[0].strip().casefold()
        if sys.stdin.isatty() and sys.stdout.isatty() and (message or op in ("öffnen", "oeffnen", "open", "check")):
            try:
                input("Zur Raumansicht mit Enter ")
            except (EOFError, KeyboardInterrupt):
                print()
                return


def corridor_packet(cards):
    """Freeze the default 4D -> 3D view before producing the plugin's four views.

    The floating point values here precede character-cell rounding. The local
    perspective-corridor 0.1.0 validator independently compares all observations
    with its JavaScript implementation (coordinate tolerance 1e-9).
    """
    room = Room(cards)
    if not 1 <= len(room.order) <= 10000:
        raise ValueError("Der Perspektivkorridor erwartet 1 bis 10.000 Punkte.")
    source, bindings = [], []
    views = {name: [] for name in ("eye", "vortex", "corridor", "thrust")}
    assigned = set()
    for key in room.order:
        numeric = _numeric_id("card:"+key)
        if numeric in assigned:
            raise ValueError("Numerische ID-Kollision im Korridorexport.")
        assigned.add(numeric)
        point = room.points[key]
        x, y, z = projected3(point, room.camera)
        source.append(dict(id=numeric, x=x, y=y, z=z, brightness=1.0))
        card = room.cards[key]
        bindings.append(dict(id=numeric, card=key, year=card.get("year"), field=card["field"],
                             usage=card["usage"], status=card["status"], xyzw=list(point)))
        scale = 1.2/(2.6-z)
        # Parameters of the named HALVETH 0.1.0 views.
        projections = {
            "eye": (x, y, z),
            "vortex": (0.82*x+0.57*z, 0.32*x-0.46*z+0.83*y, -0.47*x+0.69*z+0.55*y),
            "corridor": (x*scale, y*scale, z),
            "thrust": (z, y, x),
        }
        for name, (px, py, depth) in projections.items():
            views[name].append(dict(id=numeric, x=px, y=py, depth=depth, brightness=1.0))
    return {
        "contract": "halveth-perspective-corridor/0.1.0",
        "evidenceKind": "USER_SUPPLIED_SIMULATED",
        "archiveProjection": {
            "model": "halveth-math-room/1", "axes": ["year", "field", "usage", "status"],
            "axisModels": {
                "x": "0.9*2/pi*atan((year-1800)/220); missing date: -0.98",
                "y": "2*U/(2^52-1)-1, U=first 52 bits sha256(UTF8('field:'+field.strip().casefold()))",
                "z": USES.copy(), "w": {k: v[0] for k, v in STATES.items()},
            },
            "order": list(PLANES), "degrees": DEFAULT_ANGLES.copy(),
            "operation": "Rotate about origin in ordered planes; retain first three coordinates.",
            "pointIds": "first 52 bits of sha256(UTF8('card:'+catalog_id))",
            "bindings": bindings,
        },
        "source": source, "observations": views,
    }


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Vier Perspektiven eines unveränderten Archivdatenpakets exportieren.")
    parser.add_argument("dataset", type=Path, help="Katalogdatei mit einem JSON-Array von Karten")
    parser.add_argument("output", type=Path, help="Neue, bisher unbenutzte JSON-Datei")
    args = parser.parse_args()
    data = args.dataset.read_bytes()
    packet = corridor_packet(json.loads(data.decode("utf-8-sig")))
    packet["archiveProjection"]["datasetSha256"] = hashlib.sha256(data).hexdigest()
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(packet, out, ensure_ascii=False, indent=2, allow_nan=False)
        out.write("\n")
