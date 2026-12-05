"""Erkunde abweichende persönliche Szenarien, während Karte und Quellenurteil sichtbar bleiben."""
import os
import sys

from aussichten import record_for


def bars(weights,color):
    rows=[]
    for key,symbol,code in (("ja","+","92"),("nein","-","91"),("offen","?","93")):
        p=weights[key]
        bar=symbol*(p//2)+"·"*(p%2)
        if color: bar=f"\033[{code}m{bar}\033[0m"
        rows.append(f"{key:5} {p:3}% |{bar}")
    return "\n".join(rows)


def run(card_id):
    model=record_for(card_id)
    base=model["weights"]
    weights=dict(base)
    active="ja"
    color=sys.stdout.isatty() and "NO_COLOR" not in os.environ
    print(model["question"])
    print(f"Beweisstand {model['evidence']['status']} · Szenario bis {model['deadline_utc']}")
    print("Zuerst erscheinen die subjektiven Archivgewichte. Änderungen hier gelten für die aktuelle Ansicht.")
    while True:
        print(bars(weights,color))
        if not sys.stdin.isatty(): return
        try:
            parts=input(f"Regler {active}  [ja/nein, +/-, Zahl, reset, q] > ").strip().lower().split()
        except (KeyboardInterrupt,EOFError):
            return
        if len(parts)!=1: continue
        value=parts[0]
        if value in ("q","ende","exit"): return
        if value in ("ja","nein"):
            active=value
            continue
        if value=="reset":
            weights=dict(base)
            continue
        if value=="+": new=weights[active]+1
        elif value=="-": new=weights[active]-1
        elif value.isascii() and value.isdigit() and len(value)<=3: new=int(value)
        else:
            print("Eine ganze Prozentzahl zwischen 0 und 100 eingeben.")
            continue
        other=weights["nein" if active=="ja" else "ja"]
        if not 0<=new<=100-other:
            print(f"Mit den vorhandenen Gewichten sind 0 bis {100-other} % möglich.")
            continue
        weights[active]=new
        weights["offen"]=100-other-new
