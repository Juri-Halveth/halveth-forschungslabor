"""Independent finite GF(2) checks, without imports from the evidence capsule."""
import csv
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
from zipfile import ZipFile

V5 = "c3d4829100590f429ea7b36b7db6be61fd6ce8263dbc17e0ef2f3af00b598266"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, label):
    if not condition:
        raise ValueError(label)


def add(table, x):
    while x:
        low = x & -x
        if low not in table:
            table[low] = x
            return
        x ^= table[low]


def rank(rows):
    table = {}
    for value in rows:
        add(table, value)
    return len(table)


def xor(rows):
    v = 0
    for value in rows:
        v ^= value
    return v


def anf(truth):
    # Inverse subset transform in characteristic two.
    values = list(truth)
    for bit in (1, 2, 4, 8, 16, 32, 64):
        for i in range(128):
            if bit & i:
                values[i] ^= values[i ^ bit]
    return sum(a << i for i, a in enumerate(values))


def evaluate(terms):
    require(all(type(t) is int and 0 <= t < 128 for t in terms), "monomial")
    return [sum((x & t) == t for t in terms) % 2 for x in range(128)]


def pool_data(v5):
    raw = Path(v5).read_bytes()
    require(sha(raw) == V5, "V5")
    from io import BytesIO
    with ZipFile(BytesIO(raw)) as archive:
        data = archive.read("HALVETH-Funktionsrekonstruktion-V5/struktur/produktpool.json")
    require(sha(data) == "0b2090861cfd05bc0f371671b531997def72af5c3734c97409bd74629820f6ee", "pool")
    return json.loads(data)


def spaces():
    # Three rows in reduced binary echelon form, pivots fixed first.
    result = []
    for pivots in combinations(range(7), 3):
        slots = [(r, b) for r, p in enumerate(pivots)
                 for b in range(p + 1, 7) if b not in pivots]
        for word in range(1 << len(slots)):
            a = [1 << p for p in pivots]
            for j, (row, bit) in enumerate(slots):
                if word >> j & 1:
                    a[row] |= 1 << bit
            u = [0]
            for v in a:
                u += [n ^ v for n in u]
            result.append(tuple(sorted(u)))
    require(len(set(result)) == len(result) == 11811, "RREF")
    return sorted(result)


def verify(root, pool):
    base = root / "basis"
    inst = json.loads((base / "input.json").read_bytes())
    graph = json.loads((base / "WEGE.json").read_bytes())
    reported = json.loads((base / "NACHWEIS.json").read_bytes())
    require(pool["f"] == graph["f"] and pool["goals"] == graph["goals"], "goals or factors")
    masks = [i for i in range(128) if i.bit_count() <= 2]
    true_cols = []
    for terms in pool["f"]:
        tab = evaluate(terms)
        for mask in masks:
            true_cols.append([v if x & mask == mask else 0 for x, v in enumerate(tab)])
    targets = [evaluate(t) for t in pool["goals"]]
    cols = list(map(anf, true_cols))
    goals = list(map(anf, targets))
    require(cols == inst["A"] and len(cols) == 290 and rank(cols) == 119, "A")
    require(len(goals) == rank(goals) == 7, "B")
    truth = [sum(v << i for i, v in enumerate(t)) for t in true_cols]
    rhs = [sum(v << i for i, v in enumerate(t)) for t in targets]
    root_plan = bytes(pool["plans"][5])
    require(root_plan.hex() == graph["start"], "start")
    states = [root_plan]
    deltas, directions, tensor = {}, {}, {}
    tags = [{} for _ in range(128)]
    stages, census, starts, bit_cost, frequency = {}, Counter(), {}, [], []
    for j in range(len(graph["edges"]) + 1):
        if j:
            parent, mask, hx = graph["edges"][j - 1]
            require(type(parent) is int and 0 <= parent < j and type(mask) is int
                    and 1 <= mask <= 127, "parent or mask")
            h = int(hx, 16)
            require(0 < h < 1 << 290 and format(h, "x") == hx, "direction")
            src = states[parent]
            row_ids = [i for i in range(290) if h >> i & 1]
            changed = [cols[i] for i in row_ids]
            require(xor(changed) == 0 and rank(changed) == len(changed)-1, "circuit")
            child = bytearray(src)
            for i in row_ids:
                child[i] ^= mask
            diff = int.from_bytes(child, "little") ^ int.from_bytes(src, "little")
            require(diff == mask * sum(1 << (8*i) for i in row_ids), "rank-one edge")
            states.append(bytes(child))
            add(directions, h)
            add(tags[mask], h)
            add(tensor, diff)
        p = states[j]
        active = [i for i, v in enumerate(p) if v]
        k = len(active)
        require(len(p) == 290 and max(p) < 128 and k <= 79, "shape/budget")
        require(rank(cols[i] for i in active) == k, "independent support")
        for bit in range(7):
            ix = [i for i in active if p[i] >> bit & 1]
            require(xor(cols[i] for i in ix) == goals[bit], "ANF equation")
            require(xor(truth[i] for i in ix) == rhs[bit], "Boolean equation")
        census[k] += 1
        bit_cost.append((k, sum(v.bit_count() for v in p)))
        add(deltas, int.from_bytes(p, "little") ^ int.from_bytes(root_plan, "little"))
        if k == 77:
            starts[str(j)] = list(p)
            frequency.append(max(Counter(p[i] for i in active).values()))
        if j+1 in (16505,19248,19251,19264,19403,19424):
            ranks = [rank(h for v, group in enumerate(tags)
                          if (v & w).bit_count() & 1 for h in group.values())
                     for w in range(1,128)]
            require(ranks == reported["rank_per_mask"][str(j+1)], "projection ranks")
            require(len(tensor) == len(deltas) == reported["stages"][len(stages)]["rank"], "affine rank")
            stages[j+1] = dict(affine=len(deltas), ranks=ranks)
    require(len(states) == len(set(states)) == 19424, "state uniqueness")
    require(census == {77:25,78:781,79:18618} and min(bit_cost)==(77,201), "cost")
    require(len(directions)==171 and len(deltas)==1128, "observed ranks")
    require(starts==inst["plans"], "start assignments")
    with (root/"STARTPLAENE.csv").open(encoding="utf-8-sig",newline="") as stream:
        require([r["Plan"] for r in csv.DictReader(stream,delimiter=";")] == list(starts), "CSV identities")
    sparse = json.loads((base/"PROJEKTIONEN.json").read_bytes())["basis"]
    # Independence in the quotient by the seven copies of row(A).
    dual = {}
    for x in range(128):
        row = sum(((c >> x) & 1) << (8*i) for i,c in enumerate(cols))
        for bit in range(7):
            add(dual, row << bit)
    require(len(dual)==7*119, "constraints")
    for mask, indexes, target in sparse:
        form = sum(mask << (8*i) for i in indexes)
        require(((int.from_bytes(root_plan, "little") & form).bit_count() & 1)==target
                and all((v & form).bit_count()%2==0 for v in deltas.values()), "affine form")
        add(dual, form)
    require(len(sparse)==69 and len(dual)==7*119+69, "sparse rank")
    all_u = spaces()
    cases = []
    for j, p in starts.items():
        counts = Counter(p)
        for u in all_u:
            f = sum(counts[v] for v in u[1:])
            if f >= 14:
                cases.append([int(j), f, list(u)])
    require(cases == inst["cases"] and len(cases)==705, "mask partition")
    return dict(columns=290, targets=7, rank_A=119, rank_B=7, kernel=171, direction_rank=len(directions),
                total_delta_space=1197, observed_affine=len(deltas), conditional_dual=69,
                distinct=len(states), edges=len(states)-1, hist=dict(census), best=min(bit_cost),
                max_mask_frequency=max(frequency), stages=stages, combinations=len(starts)*len(all_u),
                eligible=len(cases), plan_order_sha256=sha(b"".join(states)),
                goals_sha256=sha(b"".join(g.to_bytes(16,"little") for g in goals)),
                starts={j:sha(bytes(p)) for j,p in starts.items()})


if __name__=="__main__":
    import sys
    print(json.dumps(verify(Path(sys.argv[1]),pool_data(sys.argv[2])),sort_keys=True))
