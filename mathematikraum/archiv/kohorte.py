"""Explore three snapshots of the Erdős problems database. Offline, Python standard library."""

import argparse
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OPEN = frozenset({"open", "verifiable", "falsifiable", "decidable", "not provable", "not disprovable"})
SOLUTIONS = frozenset({"proved", "disproved", "solved"})
INDEPENDENT = "independent"
STATES = OPEN | SOLUTIONS | {INDEPENDENT}
WINDOWS = {"jahr": (0, 2), "erstes": (0, 1), "zweites": (1, 2)}
OUTCOMES = {
    "positive": "proved",
    "negative": "disproved",
    "other_solution": "solved",
    "independent": "independent",
    "still_open": "weiter in einer der sechs offenen Kategorien",
}
EXAMPLE = {
    "number": 81,
    "title": "Kanten chordaler Graphen in Cliquen zerlegen",
    "question": "Gibt es eine Konstante C, sodass jeder chordale Graph auf n Knoten eine Zerlegung seiner Kanten in höchstens n²/6 + Cn Cliquen zulässt?",
    "result": "Okechukwus Preprint gibt die stärkere Schranke n²/6 + n/6 + O(1) an. arXiv datiert Version 1 auf den 15. September 2026. Das Archiv führt im Dezember den Status proved und als redaktionelles Aktualisierungsdatum den 15. Oktober 2026.",
    "article": "https://arxiv.org/abs/2609.20871v1",
    "earlier": "https://www.cambridge.org/core/journals/combinatorics-probability-and-computing/article/abs/clique-partitions-of-chordal-graphs/CEA1F929F2A88B5A4C7C8E23DFD0DD29",
}


def load():
    with (ROOT / "data" / "erdos-staende.json").open(encoding="utf-8") as file:
        return json.load(file)


def source_link(data, i, obs):
    sha = data["snapshots"][i]["commit"]
    return f"{data['repository']}/blob/{sha}/{data['path']}#L{obs['line']}"


def population(records, start, end, allowed):
    counts = Counter()
    members = 0
    for history in records.values():
        if history[start] is None or history[start]["state"] not in allowed:
            continue
        members += 1
        state = history[end]["state"] if history[end] is not None else "fehlend"
        counts[state] += 1
    return {
        "n": members,
        "states": dict(sorted(counts.items())),
        "positive": counts["proved"],
        "negative": counts["disproved"],
        "other_solution": counts["solved"],
        "solutions": sum(counts[label] for label in SOLUTIONS),
        "independent": counts[INDEPENDENT],
        "decisions": sum(counts[label] for label in SOLUTIONS) + counts[INDEPENDENT],
        "still_open": sum(counts[label] for label in OPEN),
        "missing": counts["fehlend"],
    }


def transitions(records, start, end):
    matrix = {}
    added, missing = [], []
    for number, history in records.items():
        before, after = history[start], history[end]
        if before is None:
            if after is not None:
                added.append(int(number))
            continue
        if after is None:
            missing.append(int(number))
            continue
        matrix.setdefault(before["state"], Counter())[after["state"]] += 1
    return {
        "broad": population(records, start, end, OPEN),
        "strict": population(records, start, end, {"open"}),
        "added_ids": sorted(added),
        "missing_ids": sorted(missing),
        "matrix": {source: dict(sorted(row.items())) for source, row in sorted(matrix.items())},
    }


def score(train, test, outcome):
    train_n = train["n"] - train["missing"]
    test_n = test["n"] - test["missing"]
    if not train_n or not test_n:
        return {"outcome": outcome, "defined": False}
    p = train[outcome] / train_n
    observed = test[outcome]
    return {
        "outcome": outcome,
        "defined": True,
        "training_positives": train[outcome],
        "training_n": train_n,
        "p_constant": p,
        "test_positives": observed,
        "test_n": test_n,
        "brier": (observed * (1 - p) ** 2 + (test_n - observed) * p**2) / test_n,
        "always_zero_brier": observed / test_n,
    }


def analyse(data=None):
    if data is None:
        data = load()
    records = data["records"]
    for history in records.values():
        if len(history) != 3 or any(obs and obs["state"] not in STATES for obs in history):
            raise ValueError("Unbekannter Archivstatus oder falsche Zahl von Beobachtungen")
    windows = {key: transitions(records, *idx) for key, idx in WINDOWS.items()}
    train, test = windows["erstes"]["broad"], windows["zweites"]["broad"]
    return {
        "schema": "halveth.erdos-auswertung.v1",
        "snapshots": data["snapshots"],
        "open_family": sorted(OPEN),
        "solution_states": sorted(SOLUTIONS),
        "windows": windows,
        "out_of_time": [score(train, test, outcome) for outcome in ("positive", "solutions", "decisions")],
    }


def rate(k, n):
    return f"{k}/{n} ({100 * k / n:.2f} %)".replace(".", ",") if n else f"{k}/0 (undefiniert)"


def describe(data, number):
    history = data["records"].get(str(number))
    if history is None:
        raise ValueError(f"Unbekannte Erdős-Nummer #{number}")
    print(f"Erdős #{number}  ·  https://www.erdosproblems.com/{number}")
    if number == EXAMPLE["number"]:
        print(EXAMPLE["title"], EXAMPLE["question"], sep="\n")
    for i, obs in enumerate(history):
        date = data["snapshots"][i]["cut_utc"][:10]
        if obs is None:
            print(f"{date}  Im Datenstand nicht verzeichnet.")
            continue
        print(f"{date}  {obs['raw']}  |  Datenbankdatum {obs['updated']}  |  {', '.join(obs['tags'])}")
        print(f"            {source_link(data, i, obs)}")
    if number == EXAMPLE["number"]:
        print(EXAMPLE["result"], EXAMPLE["article"], EXAMPLE["earlier"], sep="\n")


def small_chordal_graphs(n):
    """Scan all undirected labelled simple graphs. Edge partitions are optimized exactly."""
    if not 1 <= n <= 6:
        raise ValueError("Für die Vollzählung gilt 1 ≤ n ≤ 6")
    vertices = range(n)
    edges = list(combinations(vertices, 2))
    bits = {edge: 1 << i for i, edge in enumerate(edges)}
    by_edge = {bit: [] for bit in bits.values()}
    forbidden = []
    for size in range(2, n + 1):
        for subset in combinations(vertices, size):
            clique = sum(bits[edge] for edge in combinations(subset, 2))
            for edge in combinations(subset, 2):
                by_edge[bits[edge]].append(clique)
            if size < 4:
                continue
            # A cycle is considered once up to rotation and reversal.
            for order in permutations(subset[1:]):
                if order[0] > order[-1]:
                    continue
                cycle = (subset[0],) + order
                ring = sum(bits[tuple(sorted(pair))] for pair in zip(cycle, cycle[1:] + cycle[:1]))
                forbidden.append((clique, ring))
    all_graphs = 1 << len(edges)
    minimum = [0] * all_graphs
    counts = Counter({0: 1})
    witnesses = {0: 0}
    for mask in range(1, all_graphs):
        # Every partition covers the least surviving edge with precisely one clique.
        first = mask & -mask
        minimum[mask] = 1 + min(minimum[mask ^ clique] for clique in by_edge[first] if clique & mask == clique)
        if any(mask & induced == ring for induced, ring in forbidden):
            continue
        cost = minimum[mask]
        counts[cost] += 1
        witnesses.setdefault(cost, mask)
    maximum = max(counts)
    witness = witnesses[maximum]
    return {
        "vertices": n,
        "all_graphs": all_graphs,
        "chordal_graphs": sum(counts.values()),
        "histogram": dict(sorted(counts.items())),
        "max_min_cliques": maximum,
        "witness_edges": [edge for edge in edges if witness & bits[edge]],
    }


def show_81_check():
    print("Erdős #81  ·  Exakte endliche Rechnung für alle markierten einfachen Graphen auf 1 bis 6 Knoten")
    print(" n    alle Graphen     chordale Graphen     größte minimale Cliquenzahl")
    for n in range(1, 7):
        entry = small_chordal_graphs(n)
        print(f" {n}     {entry['all_graphs']:>8}             {entry['chordal_graphs']:>8}             {entry['max_min_cliques']:>8}")
    print(f"Extremalbeispiel für n=6, Knoten 0 bis 5, Kanten {entry['witness_edges']}")
    print("Die Vollzählung bestimmt sechs endliche Maxima. Die veröffentlichte Schranke für beliebiges n steht im Preprint.")
    print(EXAMPLE["article"])


def listing(data, args):
    start, end = WINDOWS[args.fenster]
    selected = []
    for number, history in data["records"].items():
        a, b = history[start], history[end]
        if b is None or (args.status and args.status != b["state"]):
            continue
        if args.fach and args.fach.casefold() not in {tag.casefold() for tag in b["tags"]}:
            continue
        if args.neu and a is not None:
            continue
        if args.wechsel and (a is None or a["state"] == b["state"]):
            continue
        selected.append((int(number), a["raw"] if a else "fehlt", b["raw"], b["tags"]))
    selected.sort()
    start_row = (args.seite - 1) * args.anzahl
    if start_row >= len(selected) and args.seite > 1:
        raise ValueError(f"Seite {args.seite} liegt außerhalb der {len(selected)} Treffer")
    print(f"{len(selected)} Treffer   ·   Seite {args.seite}   ·   {args.fenster}   ·   Fach und Status am Ende des Fensters")
    for number, a, b, tags in selected[start_row:start_row + args.anzahl]:
        print(f"#{number:<5} {a:19} → {b:19}  {', '.join(tags)}")


def overview(data, stats, window):
    start, end = WINDOWS[window]
    a, b = (data["snapshots"][i]["cut_utc"][:10] for i in (start, end))
    result = stats["windows"][window]
    print(f"Erdős-Probleme  ·  {a} bis {b}  ·  Stichtage um 00:00 UTC")
    print("Gemessen wird der redaktionelle Datenbankstatus an den beiden Stichtagen.")
    for key, name in (("broad", "Alle sechs offenen Kategorien"), ("strict", "Startstatus exakt open")):
        group = result[key]
        print(f"\n{name}  ·  {group['n']} Start-IDs")
        for outcome, label in (("positive", "Positiv bewiesen"), ("negative", "Widerlegt"), ("other_solution", "Anderweitig gelöst"), ("independent", "ZFC-unabhängig klassifiziert"), ("still_open", "Weiter in einer offenen Kategorie")):
            print(f"  {label:<34} {rate(group[outcome], group['n'])}")
        print(f"  Alle drei Lösungsarten             {rate(group['solutions'], group['n'])}")
        print(f"  Abschluss inkl. ZFC-Unabhängigkeit {rate(group['decisions'], group['n'])}")
        print(f"  Positive unter den Lösungen        {rate(group['positive'], group['solutions'])}")
        if group["missing"]:
            print(f"  Am Ende fehlende IDs               {group['missing']}")
    print(f"\nNeue IDs im Datenbestand {len(result['added_ids'])}   ·   Am Ende fehlende IDs {len(result['missing_ids'])}")
    print("Die Häufigkeiten gelten für diese ausgewählten Archivfragen im genannten Zeitfenster.")
    print('Einzelfall „81“, Forschungs-IDs „liste“, Statusmatrix „matrix“, zeitgetrennter Test „prognose“.')


def print_forecast(stats):
    print("Zeitgetrennter Test einer konstanten Gruppenrate")
    print("Training 05.12.2025–05.06.2026 (182 Tage), Test 05.06.–05.12.2026 (183 Tage).")
    print("Je Intervall bilden die zu Beginn als offen eingeordneten IDs die Grundgesamtheit.")
    labels = {"positive": "positiv bewiesen", "solutions": "drei Lösungsarten", "decisions": "inkl. ZFC-Unabhängigkeit"}
    for row in stats["out_of_time"]:
        print(f"\nEndpunkt {labels[row['outcome']]}")
        print(f"  Trainingsrate {rate(row['training_positives'], row['training_n'])}")
        print(f"  Testrate      {rate(row['test_positives'], row['test_n'])}")
        print(f"  Brier         {row['brier']:.6f}    Immer 0   {row['always_zero_brier']:.6f}")
    print("\nKleinere Brier-Werte sind besser. Die identische Rate für alle IDs unterscheidet keine Einzelprobleme.")
    print("Rückblickend definierter Test. Überlappende IDs und nur ein zeitlicher Testschnitt begrenzen den Vergleich.")


def profile(group):
    observed = group["n"] - group["missing"]
    if observed <= 0 or sum(group[k] for k in OUTCOMES) != observed:
        raise ValueError("Keine vollständige empirische Referenz für die beobachteten Archivzustände")
    return {
        key: {"label": label, "count": group[key], "n": observed, "p": group[key] / observed}
        for key, label in OUTCOMES.items()
    }


def multiclass_holdout(training, testing):
    probabilities = profile(training)
    test = profile(testing)
    brier_by_class = {}
    baseline_by_class = {}
    for key in OUTCOMES:
        p = probabilities[key]["p"]
        event_rate = test[key]["p"]
        brier_by_class[key] = event_rate * (1 - p)**2 + (1 - event_rate) * p**2
        baseline_by_class[key] = 1 - event_rate if key == "still_open" else event_rate
    return {
        "training": probabilities,
        "test": test,
        "brier_by_class": brier_by_class,
        "always_open_brier_by_class": baseline_by_class,
        "multiclass_brier": sum(brier_by_class.values()),
        "always_open_multiclass_brier": sum(baseline_by_class.values()),
        "convention": "Mittlere Summe der fünf quadrierten Abweichungen zur One-Hot-Klasse, Bereich 0 bis 2.",
    }


def forecast(data=None, number=None):
    """Return one or all assignments to the frozen, shared six-month reference distribution."""
    data = load() if data is None else data
    stats = analyse(data)
    train = stats["windows"]["erstes"]["broad"]
    test = stats["windows"]["zweites"]["broad"]
    eligible = {int(key): history[2] for key, history in data["records"].items()
                if history[2] and history[2]["state"] in OPEN}
    if number is not None and number not in eligible:
        if str(number) not in data["records"]:
            raise ValueError(f"Unbekannte Erdős-Nummer #{number}")
        raise ValueError(f"#{number} gehört am 05.12.2026 nicht zur offenen Startgruppe")
    assignments = sorted(eligible) if number is None else [number]
    model = {
        "schema": "halveth.erdos-referenz.v1",
        "as_of": data["snapshots"][2]["cut_utc"],
        "target_cut_utc": "2027-06-05T00:00:00Z",
        "target": "Informeller Status in derselben Community-Datenbank am Zielstichtag, falls die ID dort noch vorhanden ist.",
        "reference_method": "Für jede aktuell offene ID gilt dieselbe beobachtete Fünfklassenverteilung des unmittelbar zurückliegenden Halbjahres.",
        "conditions": "Eine unveränderte Klassifikation und ein vergleichbarer künftiger Aktualisierungsprozess werden vorausgesetzt. Fehlende IDs wären am Zielstichtag separat auszuweisen.",
        "scope": "Die Zahlen schätzen Archiv-Etiketten. Sie messen weder mathematische Wahrheit noch Beweisbarkeit oder individuelle Schwierigkeit.",
        "uncertainty": "Eine Testperiode, zeitlich überlappende IDs und redaktionelle Änderungen. ZFC-Unabhängigkeit trat im Trainingshalbjahr für den Rücktest 0-mal und im nächsten Halbjahr 1-mal auf. Keine empirisch abgesicherte Einzel- oder Fachkalibrierung.",
        "training_window_utc": [data["snapshots"][i]["cut_utc"] for i in (1, 2)],
        "source_commits": [snap["commit"] for snap in data["snapshots"]],
        "open_family": sorted(OPEN),
        "eligible_ids": len(eligible),
        "current_open_counts": dict(sorted(Counter(obs["state"] for obs in eligible.values()).items())),
        "profile": profile(test),
        "holdout_training_window_utc": [data["snapshots"][i]["cut_utc"] for i in (0, 1)],
        "holdout_test_window_utc": [data["snapshots"][i]["cut_utc"] for i in (1, 2)],
        "holdout": multiclass_holdout(train, test),
        "profile_applies_to_ids": assignments,
    }
    if number is not None:
        obs = eligible[number]
        model["id_observation"] = {
            "number": number, "raw": obs["raw"], "state": obs["state"],
            "tags": obs["tags"], "source": source_link(data, 2, obs),
        }
    return model


def print_reference(model):
    ids = model["profile_applies_to_ids"]
    who = f"Erdős #{ids[0]}" if len(ids) == 1 else f"Alle {len(ids)} offenen Erdős-IDs"
    print(f"{who}  ·  Archivschätzung zum 05.06.2027, 00:00 UTC")
    if "id_observation" in model:
        obs = model["id_observation"]
        print(f"Startstand {obs['raw']}   |   {', '.join(obs['tags'])}")
    print(model["reference_method"])
    for key, item in model["profile"].items():
        print(f"  {item['label']:<43} {rate(item['count'], item['n'])}")
    check = model["holdout"]
    print(f"Fünfklassen-Brier im zeitlich späteren Halbjahr {check['multiclass_brier']:.6f}.")
    print(f"Vergleich bei Prognose „immer weiter offen“ {check['always_open_multiclass_brier']:.6f}. Kleinere Werte sind besser.")
    print(model["scope"])
    print("Ein beobachteter Zeitvergleich trägt keine nachgewiesene Kalibrierung pro Problem oder Fach.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Erdős-Kohorte offline erkunden")
    parser.add_argument("ansicht", nargs="?", default="bericht", help="bericht | liste | Nummer | matrix | prognose | schaetzung [ID] | pruefe-81 | faecher | quellen")
    parser.add_argument("nummer", nargs="?", type=int, help="Offene Forschungs-ID für schaetzung")
    parser.add_argument("--fenster", choices=WINDOWS, default="jahr")
    parser.add_argument("--json", action="store_true", help="Maschinenlesbarer Gesamtbericht oder Modellzuordnung")
    parser.add_argument("--fach", help="Exaktes Quellen-Schlagwort, siehe faecher")
    parser.add_argument("--status", choices=sorted(STATES), help="Informeller Status am Endstichtag")
    how = parser.add_mutually_exclusive_group()
    how.add_argument("--wechsel", action="store_true", help="Nur Statuswechsel zwischen vorhandenen IDs")
    how.add_argument("--neu", action="store_true", help="Nur zum Endstichtag hinzugekommene IDs")
    parser.add_argument("--seite", type=int, default=1)
    parser.add_argument("--anzahl", type=int, default=20)
    args = parser.parse_args(argv)
    if args.seite < 1 or args.anzahl < 1:
        parser.error("Seite und Anzahl müssen positiv sein")
    if args.json and args.ansicht not in {"bericht", "schaetzung"}:
        parser.error("--json gehört zu bericht oder schaetzung")
    if args.nummer is not None and args.ansicht != "schaetzung":
        parser.error("Die zweite Positionsangabe gehört zu schaetzung")
    if args.ansicht != "liste" and (args.fach or args.status or args.wechsel or args.neu or args.seite != 1 or args.anzahl != 20):
        parser.error("Filter und Seiten gehören zur Ansicht liste")
    data = load()
    try:
        if args.ansicht.isascii() and args.ansicht.isdigit():
            describe(data, int(args.ansicht))
        elif args.ansicht == "liste":
            listing(data, args)
        elif args.ansicht == "pruefe-81":
            show_81_check()
        elif args.ansicht == "schaetzung":
            model = forecast(data, args.nummer)
            if args.json:
                print(json.dumps(model, ensure_ascii=False, indent=2))
            else:
                print_reference(model)
        elif args.ansicht == "faecher":
            i = WINDOWS[args.fenster][1]
            tags = Counter(tag for history in data["records"].values() if history[i] for tag in set(history[i]["tags"]))
            for tag, count in sorted(tags.items()):
                print(f"{count:>4}   {tag}")
        elif args.ansicht == "quellen":
            print(data["credit"], data["license"], sep="  ·  ")
            for snap in data["snapshots"]:
                print(snap["cut_utc"], f"{data['repository']}/blob/{snap['commit']}/{data['path']}", snap["sha256"], sep="\n")
        elif args.ansicht in {"bericht", "matrix", "prognose"}:
            stats = analyse(data)
            if args.json:
                print(json.dumps(stats, ensure_ascii=False, indent=2))
            elif args.ansicht == "matrix":
                print("Informeller Startstatus → Endstatus, mit allen an beiden Tagen vorhandenen IDs.")
                for state, counts in stats["windows"][args.fenster]["matrix"].items():
                    print(f"{state:<16}  " + "   ".join(f"{key} {count}" for key, count in counts.items()))
            elif args.ansicht == "prognose":
                print_forecast(stats)
            else:
                overview(data, stats, args.fenster)
        else:
            parser.error("Erwartet werden eine numerische ID oder eine der genannten Ansichten")
    except ValueError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
