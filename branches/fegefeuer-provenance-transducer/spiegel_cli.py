"""Spiegel 0.4: synthetic experiments and restart by deterministic replay."""

import argparse
import json
from pathlib import Path

from spiegel import Edge, Search, grant, prepare


def fixture(name):
    if name == "grant":
        return (*grant(), "M1")
    if name not in ("A", "B"):
        raise ValueError("Unbekanntes Modell")
    nodes = [str(i) for i in range(30)]
    edges = [Edge("0", i, "star") for i in nodes[1:]]
    if name == "B":
        nodes.append("Z")
        edges.append(Edge("29", "Z", "extra"))
    return nodes, edges, "0"


def visible(result):
    # The full model digest would distinguish the inputs before the first step.
    return {k: v for k, v in result.items() if k != "model"}


def run(name, at, cutoff, budget, prior=None):
    nodes, edges, seed = fixture(name)
    idx = prepare(nodes, edges, at=at, cutoff=cutoff)
    search = Search(idx, seed)

    def record(result):
        return dict(
            version="spiegel-0.4",
            fixture=name,
            at=at,
            cutoff=cutoff,
            seed=seed,
            result=result,
        )

    if prior is not None:
        steps = prior["result"]["steps"]
        if type(steps) != int or not 1 <= steps <= len(nodes) + 2 * len(edges):
            raise ValueError("Ungültige Schrittzahl")
        expected = record(search.advance(steps))
        if json.dumps(expected, sort_keys=True) != json.dumps(prior, sort_keys=True):
            raise ValueError("Stand passt nicht zum Modell oder zum wiederholten Lauf")
    return record(search.advance(budget))


def main():
    parser = argparse.ArgumentParser(
        description="Spiegel 0.4 · synthetische Graphen prüfen"
    )
    parser.add_argument("model", choices=["A", "B", "grant", "vergleich"])
    parser.add_argument(
        "--steps", type=int, default=27, help="zusätzliche Arbeitsschritte"
    )
    parser.add_argument("--at", type=int, default=0, help="Gültigkeitszeit")
    parser.add_argument("--cutoff", type=int, default=0, help="Wissensstand")
    parser.add_argument("--resume", type=Path, help="gespeicherten Stand nachspielen")
    parser.add_argument("--save", type=Path, help="neue JSON-Datei anlegen")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.model == "vergleich" and (args.save or args.resume):
            parser.error("Speichern und Fortsetzen benötigen ein einzelnes Modell")
        prior = None
        if args.resume:
            with args.resume.open("rb") as f:
                raw = f.read(65537)
            if len(raw) > 65536:
                raise ValueError("Datei zu groß")
            prior = json.loads(raw)
            if type(prior) != dict:
                raise ValueError("Kein gespeicherter Stand")

        def step(name):
            return run(name, args.at, args.cutoff, args.steps, prior)

        if args.model == "vergleich":
            a, b = (visible(step(n)["result"]) for n in ("A", "B"))
            report = dict(A=a, B=b, same_view=a == b)
            if not args.json:
                for n, r in zip("AB", (a, b)):
                    print(
                        f"{n} · {len(r['nodes'])} gefunden · {len(r['pending'])} offen · {r['state']}"
                    )
                print("Gleiche Suchansicht" if a == b else "Verschiedene Suchansichten")
                return
        else:
            report = step(args.model)
            if args.save:
                with args.save.open("x", encoding="utf-8") as f:
                    json.dump(report, f, indent=2)
            if not args.json:
                r = report["result"]
                print(
                    f"{args.model} · Schritt {r['steps']} · {len(r['nodes'])} gefunden · {len(r['pending'])} offen · {r['state']}"
                )
                print("Knoten", *r["nodes"])
                return
        print(json.dumps(report, indent=2))
    except (ValueError, TypeError, KeyError, OSError, RecursionError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
