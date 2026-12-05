"""HALVETH Mathematikraum. Der Einstieg ohne Argument öffnet die Konsole."""
import argparse
import json
import os
from pathlib import Path
import shlex
import sqlite3
import sys
import textwrap

from catalogue import ROOT, STATUS, cards, check, journal, norm, read, related, retrieve, subjects

LEGEND = {"bewiesen":"●", "offen":"?", "widerlegt":"×", "konstruktiv":"◆", "bedingt":"~", "unabhaengig":"◇", "ungeprueft":"·"}
COLORS = {"bewiesen":92,"offen":93,"widerlegt":91,"konstruktiv":96,"bedingt":95,"unabhaengig":94,"ungeprueft":90}
GUIDE = """
HALVETH   /   MATHEMATIKRAUM

   Theorie      zeit --status offen     •     zeige riemann
   Werkstatt    werkstatt               •     pruefe labor-hamming
   Raum         gehen                   •     strahl
   Beweise      klassiker 93            •     beweise syllogism
                beweis set syl          •     beweisraum syllogism
                pfad set syl ax-mp      •     grundlagen set syl
   Forschung    frage Wie prüfe ich eine Invariante?
                atlas 68                •     aussicht riemann   •   regler riemann
   Chronik      chronik kepler-packung  •     kohorte    •   neu
   Eingang      eingang DATEI.json      •     historie eigen-meine-idee
   HALVETH      prioritaet 5 1 1        •     prioritaet
   Lernen       merke riemann Meine offene Frage
                anwenden labor-bayes    •     erfahrung Bayes
                journal                 •     studie

Im Lesepult weitere Befehle mit --help ansehen. 'zurueck' beendet es.
"""


def year(n):
    if n is None: return "undatiert"
    return str(n) if n>0 else f"{1-n} v. u. Z."


def label(status):
    val = f"{LEGEND[status]} {status}"
    if sys.stdout.isatty() and "NO_COLOR" not in os.environ:
        return f"\033[{COLORS[status]}m{val}\033[0m"
    return val


def dump(obj):
    print(json.dumps(obj,ensure_ascii=False,indent=2))


def view(row):
    print(f"\n{row['title']}  [{row['id']}]\n{year(row['year'])} · {row['date_note']}")
    print(f"{label(row['status'])}    Fach {row['field']}    Nutzung {row['usage']}    Einsatz {row['deployment']}")
    for text in (row["statement"],row["assessment"]):
        print("\n"+textwrap.fill(text,width=90))
    for src in row["sources"]:
        print(f"  {src['title']}\n    {src['url']}")
    if row.get("check"):
        print("  Nachrechnen mit: pruefe",row["id"])
    if related(row):
        print("  Weiterführende Schubladen:",", ".join(related(row)))
    link=read("data/beweisverweise.json").get(row["id"])
    if link:
        book,formula,relation,note=link
        print(f"  {relation} · beweis {book} {formula}\n  {note}")


def controls(p):
    p.add_argument("--ab",type=int)
    p.add_argument("--bis",type=int)
    p.add_argument("--status",choices=STATUS)
    p.add_argument("--nutzung",choices=("belegt","unbekannt","experimentell"))
    p.add_argument("--einsatz",choices=("belegt","unbekannt","lokal"))
    p.add_argument("--gebiet")


def pages(p,limit=20):
    p.add_argument("--limit",type=int,default=limit)
    p.add_argument("--offset",type=int,default=0)


def parser():
    p=argparse.ArgumentParser(description="Vier Achsen, zwei Zugänge, datierte Quellen.")
    sub=p.add_subparsers(dest="cmd")
    for name in ("zeit","werkstatt","gehen","strahl","frage","wissen"):
        s=sub.add_parser(name)
        controls(s)
        if name in ("frage","wissen"):
            s.add_argument("frage",nargs="+")
        pages(s,5 if name=="frage" else 20)
    for name in ("zeige","pruefe","paket","aussicht","anwenden","regler"):
        sub.add_parser(name).add_argument("id")
    s=sub.add_parser("erfahrung")
    s.add_argument("frage",nargs="*")
    s.add_argument("--limit",type=int,default=10)
    for name in ("atlas","chronik"):
        s=sub.add_parser(name)
        s.add_argument("auswahl",nargs="?")
        s.add_argument("--json",action="store_true")
    sub.add_parser("eingang").add_argument("datei",type=Path)
    sub.add_parser("historie").add_argument("kennung")
    s=sub.add_parser("kohorte")
    s.add_argument("details",nargs=argparse.REMAINDER)
    s=sub.add_parser("klassiker")
    s.add_argument("nummer",nargs="?",type=int)
    s.add_argument("--check",action="store_true")
    s.add_argument("--json",action="store_true")
    s=sub.add_parser("neu")
    s.add_argument("--json",action="store_true")
    s.add_argument("--check",action="store_true")
    s=sub.add_parser("prioritaet")
    s.add_argument("gewichte",nargs="*")
    s.add_argument("--json",action="store_true")
    for name in ("beweise","beweisraum"):
        s=sub.add_parser(name)
        s.add_argument("suche",nargs="*",default=[])
        pages(s,40 if name=="beweisraum" else 12)
    s=sub.add_parser("beweis")
    s.add_argument("buch")
    s.add_argument("label")
    for name in ("pfad","grundlagen"):
        s=sub.add_parser(name)
        s.add_argument("buch")
        s.add_argument("start")
        if name=="pfad": s.add_argument("ziel")
    s=sub.add_parser("fach")
    s.add_argument("suche",nargs="?",default="")
    pages(s,70)
    s=sub.add_parser("merke")
    s.add_argument("id")
    s.add_argument("notiz",nargs="+")
    for cmd in ("journal","studie","buecher","bilanz","hilfe","lernen","selbsttest"):
        sub.add_parser(cmd)
    return p


def page(rows,args):
    if args.offset<0 or not 1<=args.limit<=1000:
        raise ValueError("Offset >= 0 und Limit zwischen 1 und 1000 erforderlich")
    return rows[args.offset:args.offset+args.limit]


def select(rows,args):
    if args.ab is not None and args.bis is not None and args.ab>args.bis:
        raise ValueError("Zeitintervall ist umgekehrt")
    return [r for r in rows if (args.ab is None or r["year"]>=args.ab)
            and (args.bis is None or r["year"]<=args.bis)
            and (not args.status or r["status"]==args.status)
            and (not args.nutzung or r["usage"]==args.nutzung)
            and (not args.einsatz or r["deployment"]==args.einsatz)
            and (not args.gebiet or norm(args.gebiet) in norm(r["field"]))]


def listrows(rows):
    for r in rows:
        print(f"{year(r['year']):>13}  {label(r['status'])}  {r['title']}  [{r['id']}]")
    if not rows:
        print("Keine passenden Schubladen.")


def runcheck(r):
    result=check(r)
    print({True:"BESTANDEN",False:"ABWEICHUNG",None:"LITERATUR"}[result["ok"]],result["result"])
    print(result["scope"])
    return result["ok"] is not False


def proofrow(obj):
    date=obj["date"]
    return dict(id=obj["book"]+"/"+obj["label"],title=obj["label"],year=int(date[:4]) if date else None,
                date_note=f"Formal eingetragen {date}" if date else "Beitragsdatum unbekannt",
                status="bewiesen",field=obj["book"],usage="unbekannt",deployment="unbekannt",
                statement=obj["statement"],assessment=obj["description"],sources=[dict(title="Gebundene Quelle",url=obj["source_url"])])


def execute(args, rows):
    by_id={r["id"]:r for r in rows}
    cmd=args.cmd
    if cmd in ("atlas","chronik"):
        if cmd=="atlas":
            from fachatlas import main as detail
        else:
            from chronik import main as detail
        return detail(([args.auswahl] if args.auswahl else [])+(["--json"] if args.json else [])) or 0
    if cmd=="kohorte":
        from kohorte import main as cohort
        return cohort(args.details) or 0
    if cmd=="klassiker":
        from klassiker import main as classics
        parts=[] if args.nummer is None else [str(args.nummer)]
        if args.check: parts.append("--check")
        if args.json: parts.append("--json")
        return classics(parts) or 0
    if cmd=="neu":
        from neuigkeiten import main as news
        return news((["--check"] if args.check else [])+(["--json"] if args.json else [])) or 0
    if cmd=="prioritaet":
        from erste_frage import main as roots
        return roots(args.gewichte+(["--json"] if args.json else [])) or 0
    if cmd in ("eingang","historie"):
        from eingang import add,entries
        dump(add(args.datei) if cmd=="eingang" else entries(args.kennung))
        return 0
    if hasattr(args,"id") and args.id not in by_id:
        raise ValueError("Unbekannte Schublade: "+args.id)
    if cmd in ("gehen","strahl","frage","wissen","zeit","werkstatt"):
        selected=select(rows,args)
        if cmd=="werkstatt":
            selected=[r for r in selected if r.get("check")]
        if cmd in ("gehen","strahl"):
            from raum4d import walk, preview
            if not selected:
                print("Keine Punkte für diesen Ausschnitt.")
            elif cmd=="strahl":
                preview(selected,view="zeit")
            else:
                walk(selected,view,runcheck)
        elif cmd in ("frage","wissen"):
            if cmd=="wissen":
                selected=[r for r in selected if r["book"]!="eingang"]
            hits=page(retrieve(selected," ".join(args.frage)),args)
            if cmd=="wissen":
                dump({"format":"halveth.math.retrieval.v1","query":" ".join(args.frage),"results":hits})
            else:
                for r in hits:
                    print(f"\n{r['title']} · {label(r['status'])} [{r['id']}]\n{r['statement']}\n{r['sources'][0]['url']}")
                if not hits:
                    print("Keine passende Quelle im lokalen Kartenbestand.")
        else:
            print(f"{len(selected)} Pakete · sortiert nach dem datierten Ereignis")
            listrows(page(selected,args))
    elif cmd=="zeige":
        view(by_id[args.id])
    elif cmd=="paket":
        dump(by_id[args.id])
    elif cmd=="pruefe":
        return 0 if runcheck(by_id[args.id]) else 1
    elif cmd=="anwenden":
        from lernstand import apply
        outcome=apply(by_id[args.id])
        dump(outcome)
        return int(not outcome["ergebnis"]["ok"])
    elif cmd=="erfahrung":
        from lernstand import experience
        dump(experience(rows," ".join(args.frage),args.limit))
    elif cmd=="aussicht":
        notes=read("data/assessments.json")
        if args.id in notes:
            from aussichten import render_for
            print(render_for(args.id))
        else:
            print("Status der Karte:",label(by_id[args.id]["status"]))
    elif cmd=="regler":
        from regler import run
        run(args.id)
    elif cmd=="fach":
        found=subjects(args.suche)
        print(f"MSC2020 · {len(found)} Treffer")
        for r in page(found,args):
            print(r["code"],r["text"])
    elif cmd in ("merke","journal"):
        path=Path(os.environ.get("HALVETH_MATH_JOURNAL",str(ROOT/"personal"/"lernen.sqlite")))
        if cmd=="merke":
            journal(path,args.id," ".join(args.notiz))
            print("Lernnotiz gespeichert:",args.id)
        else:
            dump(journal(path))
    elif cmd in ("pfad","grundlagen"):
        from beweisweg import walk
        dump(walk(args.buch,args.start,getattr(args,"ziel",None)))
    elif cmd in ("beweise","beweis","beweisraum","buecher","bilanz"):
        import proof_index
        if cmd in ("buecher","bilanz"):
            counts=proof_index.stats()
            dump({"lehrkarten":len(rows),"werkstatt":sum(bool(r.get("check")) for r in rows),
                  "msc_hauptgebiete":len(subjects()),"formal_geprueft_pro_buch":counts,
                  "zaehleinheit":"Beweislabel innerhalb eines Buches. Mehrfache Formalisierungen möglich."})
        elif cmd=="beweis":
            obj=proof_index.show(args.buch,args.label)
            if not obj:
                raise ValueError("Unbekanntes Beweislabel")
            dump(obj)
        else:
            if args.limit<1 or args.limit>1000 or args.offset<0:
                raise ValueError("Ungültiger Seitenausschnitt")
            found=proof_index.search(" ".join(args.suche),limit=args.limit,offset=args.offset)
            if cmd=="beweisraum":
                from raum4d import walk
                points=[proofrow(o) for o in found]
                print(f"{len(points)} Beweislabel im Ausschnitt.")
                if points:
                    walk(points,view,lambda r: execute(argparse.Namespace(cmd="beweis",buch=r['field'],label=r['title']),rows))
            else:
                for o in found:
                    print(o["date"] or "undatiert",o["book"],o["label"],o["description"][:90])
                if not found: print("Keine Beweislabel gefunden.")
    elif cmd=="studie":
        dump(read("evidence/erste-frage-kontrolle.json"))
    elif cmd=="selbsttest":
        results=[runcheck(r) for r in rows if r.get("check")]
        print(f"{sum(results)} von {len(results)} lokalen Nachrechnungen bestanden.")
        return int(not all(results))
    elif cmd in (None,"lernen","hilfe"):
        print(GUIDE)
    return 0


def main(argv=None):
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8","utf8"):
        sys.stdout.reconfigure(encoding="utf-8")
    p=parser()
    args=p.parse_args(argv)
    from eingang import drawers
    def library():
        return sorted(cards()+drawers(),key=lambda r:(r["year"],r["id"]))
    rows=cards() if args.cmd=="wissen" else library()
    if args.cmd!="lernen" and (args.cmd is not None or not sys.stdin.isatty()):
        return execute(args,rows)
    from raum4d import preview
    preview(rows)
    print(GUIDE)
    while True:
        try:
            line=input("archiv > ").strip()
            if line in ("zurueck","ende","exit","quit"): return 0
            if line:
                parts=shlex.split(line,posix=False)
                parts=[s[1:-1] if len(s)>=2 and s[0]==s[-1] and s[0] in ('"',"'") else s for s in parts]
                options=p.parse_args(parts)
                execute(options,rows)
                if options.cmd=="eingang": rows=library()
        except (ValueError,KeyError,OSError,sqlite3.Error,SystemExit) as exc:
            if not isinstance(exc,SystemExit): print(str(exc))
        except (EOFError,KeyboardInterrupt): return 0


if __name__=="__main__":
    try:
        raise SystemExit(main())
    except (ValueError,OSError,sqlite3.Error) as exc:
        print(str(exc),file=sys.stderr)
        raise SystemExit(2)
