"""Independent exact scalar Bellman and convex-cell check of the four-feature first-action map."""

import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
from math import lcm
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TABLE = ROOT / "data" / "frageplan-tabelle.json"
NAMES = ("A", "B", "C", "D")
# Independent coordinates alpha, beta; gamma = 1-alpha-beta.
TRIANGLE = [(F(0), F(0)), (F(1), F(0)), (F(0), F(1))]
GLOBAL = "global"


def cross(a, b, point):
    return (b[0]-a[0])*(point[1]-a[1]) - (b[1]-a[1])*(point[0]-a[0])


def between(a, b, p):
    return cross(a, b, p) == 0 and min(a, b) <= p <= max(a, b)


def edges(poly):
    if len(poly) == 2:
        yield tuple(poly)
    if len(poly) > 2:
        yield from zip(poly, poly[1:] + poly[:1])


def canonical(polygon):
    points = list(dict.fromkeys(polygon))
    if len(points) < 3:
        return sorted(points)
    if all(cross(points[0], points[1], p) == 0 for p in points[2:]):
        return [min(points), max(points)]
    return [p for i, p in enumerate(points)
            if cross(points[i-1], p, points[(i+1) % len(points)])]


def interpolate(a, b, ratio):
    return tuple(x + ratio*(y-x) for x, y in zip(a,b))


def clip(poly, distance):
    """Successive exact clipping, preserving segments and singleton faces."""
    if not poly:
        return []
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = distance(a), distance(b)
        if da <= 0:
            out.append(a)
        if da * db < 0:
            out.append(interpolate(a, b, da/(da-db)))
    return canonical(out)


def linear(cost, pt):
    error, individual, rounds = cost
    alpha, beta = pt
    return 4*error*alpha + individual*beta + rounds*(1-alpha-beta)


def cell(cost, rivals):
    poly = TRIANGLE.copy()
    for rival in sorted(rivals):
        diff = tuple(a-b for a,b in zip(cost, rival))
        if any(diff):
            poly = clip(poly, lambda pt: linear(diff, pt))
        if not poly:
            break
    return poly


def contains(poly, pt):
    if len(poly) == 1:
        return poly[0] == pt
    if len(poly) == 2:
        return between(*poly, pt)
    orientation = [cross(a, b, pt) for a,b in edges(poly)]
    return bool(orientation) and (min(orientation) >= 0 or max(orientation) <= 0)


def area_share(poly):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in edges(poly))) if len(poly)>2 else F(0)


def avg(points):
    return tuple(sum(axis)/len(points) for axis in zip(*points))


def partitions(source):
    """Partition explicit Boolean tuples and verify the truth table against its rule."""
    world_bits = list(product(range(2),repeat=4))
    labels = [b if c and d else a for a,b,c,d in world_bits]
    if tuple(source["feature_names"]) != NAMES:
        raise ValueError("Unbekannte Feature-Reihenfolge")
    for bits, target in zip(world_bits, labels):
        world_id = sum(bit * 2**index for index,bit in enumerate(bits))
        if target != source["labels"][world_id]:
            raise ValueError(f"Tabelle und Regel weichen in Welt {world_id} ab")
    subproblems = {}

    def prepare(worlds):
        if worlds in subproblems:
            return
        n = len(worlds)
        ones = sum(labels[w] for w in worlds)
        free = [i for i in range(4) if len({world_bits[w][i] for w in worlds}) == 2]
        choices = []
        for width in range(1,len(free)+1):
            for bundle in combinations(free,width):
                by_answer = {}
                for w in worlds:
                    answer = tuple(world_bits[w][i] for i in bundle)
                    by_answer.setdefault(answer,[]).append(w)
                children = tuple(tuple(rows) for rows in by_answer.values())
                for child in children:
                    prepare(child)
                key = "+".join(NAMES[i] for i in bundle)
                choices.append((key,width*n,n,children))
        subproblems[worlds] = (min(ones,n-ones), choices)

    all_worlds = tuple(range(16))
    prepare(all_worlds)
    return subproblems,all_worlds


def make_oracle(subproblems, all_worlds):
    """Evaluate scalar costs directly on explicit partitions of the 16 Boolean worlds."""
    # Child-first ordering from prepare builds every information state exactly once.
    @lru_cache(None)
    def evaluate(point):
        alpha,beta = point
        gamma = 1-alpha-beta
        den = lcm(alpha.denominator,beta.denominator,gamma.denominator)
        coeff = (int(4*alpha*den), int(beta*den), int(gamma*den))
        best = {}
        root_actions = {}
        for worlds,(err,choices) in subproblems.items():
            opts = {"stop": (coeff[0]*err, (err,0,0))}
            for key, queries, rounds, children in choices:
                mistakes = 0
                score = coeff[1]*queries + coeff[2]*rounds
                for child in children:
                    childscore, (e,q,r) = best[child]
                    score += childscore
                    mistakes += e
                    queries += q
                    rounds += r
                opts[key] = (score,(mistakes,queries,rounds))
            best[worlds] = min(opts.values())
            if worlds == all_worlds:
                root_actions = opts
        root_actions[GLOBAL] = best[all_worlds]
        return root_actions
    return evaluate


@lru_cache(None)
def error_sums(a,b):
    """Bits represent attainable counts. Convolution over Boolean OR gives all sums."""
    result=0
    while a:
        bit=a&-a
        result |= b << (bit.bit_length()-1)
        a-=bit
    return result


def reachable_roots(subproblems, all_worlds):
    """Full integer reachability, including dominated predictions and decisions."""
    feasible={}
    by_action={}
    for worlds,(err,choices) in subproblems.items():
        size=len(worlds)
        predictions=(1<<err) | (1<<(size-err))
        total={(0,0):predictions}
        if worlds==all_worlds:
            by_action["stop"]=total.copy()
        for action,q,r,children in choices:
            joined={(q,r):1}
            for child in children:
                updated={}
                for (u,v),left in joined.items():
                    for (s,t),right in feasible[child].items():
                        key=(u+s,v+t)
                        updated[key]=updated.get(key,0) | error_sums(left,right)
                joined=updated
            for key,mask in joined.items():
                total[key]=total.get(key,0) | mask
            if worlds==all_worlds:
                by_action[action]=joined
        feasible[worlds]=total
    return by_action


def frontier(options):
    candidates={((mask&-mask).bit_length()-1,q,r) for (q,r),mask in options.items()}
    return {p for p in candidates if not any(other!=p and all(x<=y for x,y in zip(other,p))
                                              for other in candidates)}


def supports(action, oracle):
    """Recover the lower envelope without constructing Pareto sets or enumerating trees.

    The true value is a minimum of attainable linear forms, hence concave. Within a
    provisional cell one fixed feasible form is an upper bound. Agreement at every
    vertex forces equality everywhere by concavity. Every strict violation adds a
    new attainable form. Finite deterministic trees ensure termination.
    """
    forms = {oracle(avg(TRIANGLE))[action][1]}
    while True:
        extra = set()
        for f in forms:
            for pt in cell(f, forms):
                actual = oracle(pt)[action][1]
                if linear(actual,pt) < linear(f,pt):
                    extra.add(actual)
        if not extra:
            return forms
        forms.update(extra)


def segment_intersection(s, t):
    a,b = s
    c,d = t
    signs = cross(c,d,a),cross(c,d,b)
    if signs[0] == signs[1]:
        return None  # Collinear overlaps already contribute all segment endpoints.
    ratio = signs[0]/(signs[0]-signs[1])
    if 0 <= ratio <= 1:
        point = interpolate(a,b,ratio)
        if between(c,d,point):
            return point
    return None


def witnesses(polygons):
    corners = {v for p in polygons for v in p}
    segments = {tuple(sorted(ab)) for p in polygons for ab in edges(p)}
    mids = {avg(edge) for edge in segments}
    centers = {avg(p) for p in polygons if area_share(p)}
    cuts = {v[0] for v in corners}
    for s,t in combinations(segments,2):
        point = segment_intersection(s,t)
        if point is not None:
            cuts.add(point[0])
    xs = sorted(cuts)
    xs += [(a+b)/2 for a,b in zip(xs,xs[1:])]
    sweep = set()
    for x in xs:
        ys = {F(0),1-x}
        for (u,v),(s,t) in segments:
            if u <= x <= s:
                if u == s:
                    ys.update((v,t))
                else:
                    ys.add(v + (t-v)*(x-u)/(s-u))
        # A reported or independently recovered isolated optimum must also split its
        # vertical slice, even if it is not the endpoint of any segment at all.
        ys.update(y for u,y in corners if u == x)
        ys = sorted(ys)
        ys += [(a+b)/2 for a,b in zip(ys,ys[1:])]
        sweep.update((x,y) for y in ys)
    return corners,mids,centers,sweep


def report(report_map, source):
    subproblems,worlds=partitions(source)
    oracle = make_oracle(subproblems,worlds)
    reachable=reachable_roots(subproblems,worlds)
    global_forms = supports(GLOBAL,oracle)
    all_costs={}
    for action_points in reachable.values():
        for key,mask in action_points.items():
            all_costs[key]=all_costs.get(key,0) | mask
    expected_front=frontier(all_costs)
    if expected_front != {tuple(pt) for pt in report_map["front"]}:
        raise ValueError("Abweichende globale Pareto-Front")
    names = sorted(set(oracle(TRIANGLE[0])) - {GLOBAL})
    actual = {}
    form_counts = {}
    for name in names:
        forms = supports(name,oracle)
        form_counts[name] = len(forms)
        actual[name] = [p for f in sorted(forms) if (p := cell(f,global_forms))]
    claims = {}
    claimed_areas = {}
    dims = Counter()
    units = []
    for row in report_map["erste_knoten"]:
        name=row["erster_knoten"]
        if name in claims:
            raise ValueError("Doppelter Aktionsname")
        claims[name] = []
        claimed_areas[name] = F(row["flaechenanteil"])
        for item in row["teile"]:
            poly=[]
            for vertex in item["ecken"]:
                a,b,c = map(F,vertex)
                if min(a,b,c)<0 or a+b+c!=1:
                    raise ValueError(f"Unzulässige baryzentrische Ecke bei {name}")
                poly.append((a,b))
            poly=canonical(poly)
            area=area_share(poly)
            dim=2 if area else len(poly)-1
            if dim != item["dimension"] or area != F(item["flaechenanteil"]):
                raise ValueError(f"Inkonsistentes Teilgebiet bei {name}")
            dims[dim] += 1
            claims[name].append(poly)
            units.append((name,tuple(item["EQR"]),poly))
    if set(names) != set(claims):
        raise ValueError("Abweichende Menge erster Aktionen")
    areas={}
    for name in names:
        # Distinct affine forms of the same action can coincide only along a line.
        areas[name]=sum((area_share(p) for p in actual[name]),F(0))
        if areas[name] != claimed_areas[name]:
            raise ValueError(f"Flächenwiderspruch {name}: {areas[name]} / {claimed_areas[name]}")
    expected_checks={"stop":F(143,225),"A":F(7547,33600),"B":F(0)}
    if any(areas[key] != value for key,value in expected_checks.items()):
        raise ValueError("Abweichender hervorgehobener Flächenwert")
    if {pt for poly in actual["B"] for pt in poly} != {(F(1),F(0))}:
        raise ValueError("D allein ist nicht exakt auf die reine Fehlergewichtung beschränkt")
    all_polys=[TRIANGLE] + [p for model in (actual,claims) for ps in model.values() for p in ps]
    corners,mids,centers,sweep=witnesses(all_polys)
    lattice={(F(a,48),F(b,48)) for a in range(49) for b in range(49-a)}
    points=sorted(corners|mids|centers|sweep|lattice)
    ties=Counter()
    zero = 0
    for pt in points:
        actions=oracle(pt)
        best=actions[GLOBAL][0]
        expected={name for name in names if actions[name][0]==best}
        for model in (claims,actual):
            covered={name for name,ps in model.items() if any(contains(p,pt) for p in ps)}
            if covered != expected:
                raise ValueError(f"Aktionsdifferenz bei {pt}: {sorted(covered ^ expected)}")
        ties[len(expected)]+=1
        zero+=int(0 in (*pt,1-sum(pt)))
    # Check that every E/Q/R triple is attainable under its particular first action.
    for name, cost, poly in units:
        e,q,r=cost
        if e < 0 or not (reachable[name].get((q,r),0) >> e) & 1:
            raise ValueError(f"Unerreichbares Kostentripel bei {name}: {cost}")
        for pt in set(poly+[avg(poly)]):
            actual_cost=oracle(pt)[GLOBAL][1]
            if linear(cost,pt) != linear(actual_cost,pt):
                raise ValueError(f"Falsches Kostenzeugnis {name} bei {pt}")
    reported_shapes={(name,cost):set(poly) for name,cost,poly in units}
    independent_shapes={}
    for name in names:
        for cost in frontier(reachable[name]):
            poly=cell(cost,global_forms)
            if poly:
                independent_shapes[name,cost]=set(poly)
    if independent_shapes != reported_shapes or len(units)!=len(reported_shapes):
        raise ValueError("Abweichender kostenbezogener Pareto-Teilbereich oder redundantes Tripel")
    return {
        "schema":"halveth.erstfrage-kontrolle.v1",
        "status":"PASSED",
        "relative_input":"data/frageplan-tabelle.json",
        "input_sha256":hashlib.sha256(TABLE.read_bytes()).hexdigest(),
        "candidate_sha256":hashlib.sha256((ROOT/"erste_frage.py").read_bytes()).hexdigest(),
        "checker_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "model":"16 gleichgewichtete Welten. Zielwert aus B falls C und D, sonst A. Deterministische Bündelfragen ohne Wiederholungen.",
        "method":"Skalarer Bellman-Operator auf Weltpartitionen. Exakte Hüllenverfeinerung durch Eckzeugen. Rationale Polygon-Clips und vertikaler Arrangement-Vergleich. Separate ganzzahlige Erreichbarkeit aller E/Q/R-Tripel ohne Pareto-Pruning.",
        "covered":"Alle ersten Aktionen im abgeschlossenen Gewichts-Dreieck einschließlich Gleichständen, Punkten und Strecken. Zusätzliche Gegenprobe auf rationalem Raster.",
        "falsifier":"Ein zulässiger Gewichtsvektor mit abweichender Menge optimaler erster Aktionen, abweichendem Gebiet oder ungleichem exakten Anteil löst einen Fehler aus.",
        "global_supporting_forms":len(global_forms),
        "global_nondominated_cost_triples":len(expected_front),
        "reachable_root_labeled_cost_triples":sum(mask.bit_count() for options in reachable.values() for mask in options.values()),
        "reported_root_labeled_cost_triples_checked":len(units),
        "conditional_forms":form_counts,
        "area_fractions":{name:str(areas[name]) for name in names},
        "draft_only_weights":["1","0","0"],
        "reported_piece_dimension_counts":dict(sorted(dims.items())),
        "witness_counts":{"vertices":len(corners),"edge_midpoints":len(mids),"face_centers":len(centers),
                          "vertical_decomposition":len(sweep),"grid_denominator_48":len(lattice),
                          "distinct_total":len(points),"zero_weight":zero},
        "number_optimal_actions_by_witness":dict(sorted(ties.items())),
        "scope":"Endliches deklariertes Tabellenmodell. Flächen sind relative geometrische Maße, keine empirischen Häufigkeiten. Verschiedene Aktionen können gleichzeitig optimal sein.",
    }


def negative_controls(candidate,source):
    results=[]
    for kind in ("Gebietsfläche geändert","Reinen Eckgleichstand entfernt","Unerreichbares Kostentripel bei gleichem Eckscore"):
        changed=deepcopy(candidate)
        rows={row["erster_knoten"]:row for row in changed["erste_knoten"]}
        if kind=="Gebietsfläche geändert":
            rows["stop"]["flaechenanteil"]="144/225"
        elif kind=="Reinen Eckgleichstand entfernt":
            rows["B"]["teile"]=[]
        else:
            piece=rows["B"]["teile"][0]
            e,q,r=piece["EQR"]
            piece["EQR"]=(e,999,r)
        try:
            report(changed,source)
        except ValueError as exc:
            results.append({"injection":kind,"rejected":True,"reason":str(exc)})
        else:
            raise AssertionError(f"Negativkontrolle wurde akzeptiert: {kind}")
    return results


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    args=parser.parse_args(argv)
    # The candidate is imported only here; the independent oracle has no planner dependency.
    from erste_frage import analyse
    candidate=analyse()
    source=json.loads(TABLE.read_text(encoding="utf-8"))
    result=report(candidate,source)
    result["negative_controls"]=negative_controls(candidate,source)
    text=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.out:
        args.out.write_text(text,encoding="utf-8",newline="\n")
    else:
        print(text,end="")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
