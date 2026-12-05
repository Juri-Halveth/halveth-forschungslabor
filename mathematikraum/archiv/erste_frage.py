"""Exakte Gewichtsregionen für das erste Bündel der gebundenen HALVETH-Tabelle."""
from fractions import Fraction as F
from itertools import combinations, product
import json

from catalogue import read
from functools import lru_cache


def pareto(points):
    kept=[]
    for p in sorted(set(points)):
        if not any(all(a<=b for a,b in zip(q,p)) for q in kept):
            kept.append(p)
    return kept


@lru_cache(maxsize=256)
def cost_frontier(labels):
    if len(labels) == 1:
        return [(0, 0, 0)]
    features = [str(i) for i in range(len(labels).bit_length() - 1)]
    options = root_options(labels, features)
    return pareto(cost for branch in options.values() for cost in branch)


def root_options(labels, features):
    """Der erste Knoten ist fest. In den verbleibenden Teilbäumen sind alle Bündel zulässig."""
    worlds=len(labels)
    result={"stop":[(min(sum(labels),worlds-sum(labels)),0,0)]}
    for width in range(1,len(features)+1):
        for ask in combinations(range(len(features)),width):
            free=[i for i in range(len(features)) if i not in ask]
            merged=[(0,width*worlds,worlds)]
            for answer in product((0,1),repeat=width):
                fixed=sum(bit<<i for bit,i in zip(answer,ask))
                child=[labels[fixed+sum(((k>>j)&1)<<i for j,i in enumerate(free))] for k in range(1<<len(free))]
                if free:
                    costs=cost_frontier(tuple(child))
                else:
                    costs=[(0,0,0)]
                merged=pareto(tuple(x+y for x,y in zip(a,b)) for a in merged for b in costs)
            result["+".join(features[i] for i in ask)]=merged
    return result


def polygon(candidate, whole, n):
    # x=beta, y=gamma, alpha=1-x-y. Jede Bedingung hat die Form ax+by<=c.
    planes={(-1,0,0),(0,-1,0),(1,1,1)}
    for rival in whole:
        e,q,r=[a-b for a,b in zip(candidate,rival)]
        planes.add((q-n*e,r-n*e,-n*e))
    vertices=set()
    for (a,b,c),(d,e,f) in combinations(planes,2):
        det=a*e-b*d
        if det:
            x,y=F(c*e-b*f,det),F(a*f-c*d,det)
            if all(p*x+q*y<=r for p,q,r in planes):
                vertices.add((x,y))
    if len(vertices)<3:
        return sorted(vertices)
    def cross(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def half(order):
        hull=[]
        for v in order:
            while len(hull)>=2 and cross(hull[-2],hull[-1],v)<=0: hull.pop()
            hull.append(v)
        return hull
    sorted_vertices=sorted(vertices)
    return half(sorted_vertices)[:-1]+half(reversed(sorted_vertices))[:-1]


def analyse():
    source=read("data/frageplan-tabelle.json")
    labels,names=source["labels"],source["feature_names"]
    options=root_options(labels,names)
    all_costs=pareto(p for costs in options.values() for p in costs)
    regions={p:polygon(p,all_costs,len(names)) for p in {p for costs in options.values() for p in costs}}
    rows=[]
    for key,costs in options.items():
        pieces=[]
        for cost in costs:
            poly=regions[cost]
            if not poly: continue
            area=abs(sum(x*v-u*y for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1])))
            pieces.append({"EQR":cost,"dimension":2 if area else len(poly)-1,"flaechenanteil":str(area),
                           "ecken":[[str(1-x-y),str(x),str(y)] for x,y in poly]})
        rows.append({"erster_knoten":key,"teile":pieces,
                     "flaechenanteil":str(sum((F(p["flaechenanteil"]) for p in pieces),F()))})
    return {"schema":"halveth.math.root-regions.v1","modell":source["target_rule"],"welten":len(labels),
            "gewichte":["alpha","beta","gamma"],"score":"4*alpha*E + beta*Q + gamma*R",
            "geltung":"Gleiche Gewichte für 16 Welten. Die Anteile sind geometrische Flächen relativ zum Gewichts-Dreieck.",
            "front":all_costs,"erste_knoten":rows}


def main(argv=None):
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gewichte",nargs="*",help="Optional drei nichtnegative rationale Zahlen: Fehler Fragen Runden")
    parser.add_argument("--json",action="store_true")
    args=parser.parse_args(argv)
    report=analyse()
    if args.gewichte:
        if len(args.gewichte)!=3:
            parser.error("Drei Gewichte angeben, zum Beispiel 5 1 1.")
        try:
            a,b,c=map(F,args.gewichte)
        except (ValueError,ZeroDivisionError):
            parser.error("Ganze Zahlen, Brüche oder Dezimalwerte mit Punkt angeben.")
        if min(a,b,c)<0 or not a+b+c: parser.error("Nichtnegative Gewichte mit positiver Summe erforderlich.")
        def score(p):
            return 4*a*p[0]+b*p[1]+c*p[2]
        best=min(map(score,report["front"]))
        options={row["erster_knoten"]:[v["EQR"] for v in row["teile"] if score(v["EQR"])==best]
                 for row in report["erste_knoten"]}
        total=a+b+c
        chosen={"normalisiert":list(map(str,(a/total,b/total,c/total))),"minimaler_normierter_score":str(best/(64*total)),
                "erste_aktionen":{k:v for k,v in options.items() if v},
                "tripel":"Repräsentative nichtdominierte Kostentripel je erster Aktion. Bei Nullgewichten kann eine Aktion weitere gleichwertige Realisierungen haben."}
        print(json.dumps(chosen,ensure_ascii=False,indent=2))
        return
    if args.json:
        print(json.dumps(report,ensure_ascii=False,indent=2))
        return
    print("Erste Aktion                 Fläche im Prioritätsdreieck        höchste Dimension")
    for node in report["erste_knoten"]:
        dim=max((v["dimension"] for v in node["teile"]),default="leer")
        print(f"{node['erster_knoten']:48} {node['flaechenanteil']:12}  {dim}")
    print("Dimension 0 = einzelner Gewichtspunkt, 1 = Strecke, 2 = Gebiet mit inneren Punkten.")
    print(report["geltung"])


if __name__=="__main__":
    main()
