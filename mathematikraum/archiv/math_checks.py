"""Reine, deterministische Nachrechnungen. Aufruf über CHECKS[kennung]()."""

from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, gcd, inf, prod


def _record(ok, result, scope):
    return {"ok": bool(ok), "result": result, "scope": scope}


def bezout():
    scope = "Alle 960 geordneten Paare von 0 bis 30 außer (0,0)."
    count = 0
    for a, b in product(range(31), repeat=2):
        if a == b == 0:
            continue
        x, y, u, v, r, s = 1, 0, 0, 1, a, b
        while s:
            if (a*x + b*y, a*u + b*v) != (r, s):
                return _record(False, f"Invariante verletzt bei {a}, {b}", scope)
            q = r // s
            x, u = u, x - q*u
            y, v = v, y - q*v
            r, s = s, r % s
        if a*x + b*y != gcd(a, b) or r != gcd(a, b):
            return _record(False, f"Fehler beim ggT von {a}, {b}", scope)
        count += 1
    return _record(True, f"{count} Bézout-Zertifikate und alle Zwischenschritte stimmen.", scope)


def crt():
    moduli = (3, 5, 7)
    m = prod(moduli)
    # E_i has residue 1 at i and 0 at the other positions.
    coefficients = [(m//p) * pow(m//p, -1, p) for p in moduli]
    residues = list(product(*(range(p) for p in moduli)))
    representatives = [sum(a*b for a, b in zip(row, coefficients)) % m for row in residues]
    decoded = [tuple(x % p for p in moduli) for x in representatives]
    ok = len(set(representatives)) == m and decoded == residues
    return _record(ok, f"{len(set(representatives))} verschiedene Vertreter modulo {m}.",
                   "Vollständiger Rundweg für die Moduln 3, 5 und 7.")


def fermat():
    value = 2**(2**5) + 1
    quotient, remainder = divmod(value, 641)
    return _record(remainder == 0 and 1 < 641 < value and quotient > 1,
                   f"F₅ = {value} = 641 × {quotient}, Rest {remainder}.",
                   "Ein ganzzahliges Gegenbeispiel entscheidet die Allaussage über alle n ≥ 0.")


def pascal():
    row = [1]
    total = 0
    for degree in range(13):
        for a, b in product(range(-3, 4), repeat=2):
            value = sum(c * a**(degree-k) * b**k for k, c in enumerate(row))
            if value != (a+b)**degree:
                return _record(False, f"Abweichung bei a={a}, b={b}, n={degree}.", "Endliche Auswertung.")
            total += 1
        row = [x+y for x, y in zip([0]+row, row+[0])]
    return _record(True, f"{total} Auswertungen mit rekursiv erzeugten Pascal-Koeffizienten stimmen.",
                   "Grade 0 bis 12, ganze Basen −3 bis 3, einschließlich 0⁰=1 im Polynomkontext.")


def burnside():
    n = 8
    orbits, fixed = set(), [0]*n
    for word in product((0, 1), repeat=n):
        rotations = [word[k:] + word[:k] for k in range(n)]
        orbits.add(min(rotations))
        for k, shifted in enumerate(rotations):
            fixed[k] += shifted == word
    count = len(orbits)
    return _record(count*n == sum(fixed), f"{count} Rotationsklassen, Fixpunktzahlen {fixed}.",
                   "Alle 256 binären Wörter der Länge acht unter Rotation, ohne Spiegelung.")


def catalan():
    counts = []
    for pairs in range(8):
        count = 0
        for path in product((1, -1), repeat=2*pairs):
            height = 0
            for step in path:
                height += step
                if height < 0:
                    break
            else:
                count += height == 0
        counts.append(count)
    return _record(all(x == comb(2*n, n)//(n+1) for n, x in enumerate(counts)),
                   f"Gültige Klammerwörter je Paarzahl: {counts}.",
                   "Vollständige Erzeugung für null bis sieben Klammerpaare.")


def cayley():
    count = 0
    for a, b, c, d in product(range(-2, 3), repeat=4):
        trace, det = a+d, a*d-b*c
        m = ((a, b), (c, d))
        for i, j in product(range(2), repeat=2):
            square = sum(m[i][k]*m[k][j] for k in range(2))
            if square - trace*m[i][j] + (det if i == j else 0):
                return _record(False, f"Residuum ungleich null für {m}.", "2×2-Ganzzahlmatrizen.")
        count += 1
    return _record(True, f"Alle vier Einträge von A² − Spur(A)A + det(A)I verschwinden in {count} Fällen.",
                   "Sämtliche 2×2-Matrizen mit Einträgen −2 bis 2.")


def _det(matrix):
    if not matrix:
        return 1
    return sum((-1)**j * x * _det([r[:j]+r[j+1:] for r in matrix[1:]])
               for j, x in enumerate(matrix[0]))


def trees():
    edges = list(combinations(range(4), 2))
    for mask in range(1 << len(edges)):
        graph = [e for k, e in enumerate(edges) if mask & (1 << k)]
        lap = [[0]*4 for _ in range(4)]
        for a, b in graph:
            lap[a][a] += 1
            lap[b][b] += 1
            lap[a][b] -= 1
            lap[b][a] -= 1
        count = 0
        for candidate in combinations(graph, 3):
            seen = {0}
            for _ in range(3):
                for a, b in candidate:
                    if a in seen or b in seen:
                        seen.update((a, b))
            count += len(seen) == 4
        if _det([r[:-1] for r in lap[:-1]]) != count:
            return _record(False, f"Baumzahl weicht ab für {graph}.", "Vier markierte Knoten.")
    return _record(True, "64 Kofaktoren stimmen mit vollständig aufgezählten Spannbäumen überein.",
                   "Alle einfachen ungerichteten Graphen mit vier markierten Knoten, auch unzusammenhängende.")


def paths():
    edges = list(permutations(range(3), 2))
    count = 0
    for ratings in product((inf, 1, 3), repeat=6):
        weights = dict(zip(edges, ratings))
        for source in range(3):
            dist = [inf]*3
            dist[source] = 0
            pending = set(range(3))
            while pending:
                u = min(pending, key=lambda x: (dist[x], x))
                pending.remove(u)
                for v in pending:
                    dist[v] = min(dist[v], dist[u]+weights[u, v])
            for v in range(3):
                if source == v:
                    expected = 0
                else:
                    mid = 3-source-v
                    expected = min(weights[source, v], weights[source, mid]+weights[mid, v])
                if dist[v] != expected:
                    return _record(False, f"Fehlende Distanz von {source} nach {v}.", "Drei Knoten.")
                count += 1
    return _record(True, f"{count} Distanzen stimmen mit dem Minimum über einfache Wege überein.",
                   "729 gerichtete Graphen mit drei Knoten, Kanten fehlen oder wiegen 1 bzw. 3.")


def lagrange():
    xs = (-2, 0, 1, 3)
    p = lambda x: 2*x**3-x+4
    def reconstructed(z):
        return sum(p(x) * prod(Q(z-y, x-y) for y in xs if y != x) for x in xs)
    zs = [Q(k, 2) for k in range(-10, 11)]
    return _record(all(reconstructed(z) == p(z) for z in zs),
                   f"21 rationale Auswertungen, Rekonstruktion bei 3/2 ergibt {reconstructed(Q(3, 2))}.",
                   "Vier verschiedene ganzzahlige Stützstellen eines festgelegten kubischen Polynoms.")


def simpson():
    a, b = Q(-2), Q(3)
    def rule(n):
        return (b-a)/6 * (a**n + 4*((a+b)/2)**n + b**n)
    exact = [(b**(n+1)-a**(n+1))/(n+1) for n in range(5)]
    residuals = [rule(n)-v for n, v in enumerate(exact)]
    return _record(all(x == 0 for x in residuals[:4]) and residuals[4] != 0,
                   f"Residuen für Grad 0,1,2,3 alle null, für Grad 4 genau {residuals[4]}.",
                   "Ein Intervall [−2,3], exakte rationale Arithmetik. Linearität überträgt den Basistest auf alle Kubiken dieses Intervalls.")


def bayes():
    outcomes = list(product(range(1, 7), repeat=2))
    a = {x for x in outcomes if x[0] == 6}
    b = {x for x in outcomes if sum(x) >= 9}
    both = len(a & b)
    direct = Q(both, len(b))
    reconstructed = Q(both, len(a))*Q(len(a), 36)/Q(len(b), 36)
    return _record(direct == reconstructed == Q(2, 5),
                   f"{both} von {len(b)} Ergebnissen mit Summe ≥9 haben zuerst eine Sechs. P(A|B) = {direct}.",
                   "Zwei unabhängige faire Würfel, alle 36 gleichwahrscheinlichen geordneten Ausgänge.")


def markov():
    transition = ((Q(2, 3), Q(1, 3)), (Q(1, 2), Q(1, 2)))
    stationary = (Q(3, 5), Q(2, 5))
    def step(state):
        return tuple(sum(state[i]*transition[i][j] for i in range(2)) for j in range(2))
    state = (Q(1), Q(0))
    ok = step(stationary) == stationary
    for _ in range(12):
        after = step(state)
        ok &= sum(after) == 1 and after[0]-stationary[0] == (state[0]-stationary[0])/6
        state = after
    return _record(ok, f"Stationäres Maß (3/5, 2/5). Abstand der ersten Komponente nach 12 Schritten: {state[0]-stationary[0]}.",
                   "Eine rationale Übergangsmatrix, ein Startzustand und zwölf Übergänge.")


def hamming():
    def syndrome(word):
        s = 0
        for k in range(7):
            if word & (1<<k):
                s ^= k+1
        return s
    code = [w for w in range(128) if syndrome(w) == 0]
    received_words = set()
    for w in code:
        for error in (0, *(1<<k for k in range(7))):
            received = w ^ error
            s = syndrome(received)
            corrected = received ^ ((1<<(s-1)) if s else 0)
            if corrected != w:
                return _record(False, f"Fehlkorrektur für Wort {w} und Fehler {error}.", "Binärer (7,4)-Code.")
            received_words.add(received)
    return _record(len(code) == 16 and len(received_words) == 128,
                   f"{len(code)} Codewörter, {len(received_words)} unterschiedliche Empfangswörter korrekt zugeordnet.",
                   "Alle Codewörter mit null oder genau einem Bitfehler. Zwei Bitfehler liegen außerhalb des Modells.")


def lower_bound():
    tested = 0
    for n in range(7):
        for values in combinations_with_replacement(range(-1, 3), n):
            for target in range(-2, 4):
                lo, hi = 0, len(values)
                while lo < hi:
                    mid = (lo+hi)//2
                    if values[mid] < target:
                        lo = mid+1
                    else:
                        hi = mid
                    if not (all(v < target for v in values[:lo]) and all(v >= target for v in values[hi:])):
                        return _record(False, f"Partition verletzt bei {values}, Ziel {target}.", "Sortierte Folgen.")
                if lo != sum(v < target for v in values):
                    return _record(False, f"Falscher Einfügeindex bei {values}.", "Sortierte Folgen.")
                tested += 1
    return _record(True, f"{tested} Aufrufe stimmen mit der linearen Referenz überein.",
                   "Alle sortierten Folgen der Länge 0 bis 6 über vier Werten, je sechs Zielwerte. Jede Zwischengrenze wurde geprüft.")


def mobius():
    def mu(n):
        p, sign = 2, 1
        while p*p <= n:
            if n % p == 0:
                n //= p
                if n % p == 0:
                    return 0
                sign = -sign
            p += 1
        return -sign if n > 1 else sign
    f = lambda n: n*n-3*n+1
    divisors = {n: [d for d in range(1, n+1) if n%d == 0] for n in range(1, 121)}
    aggregate = {n: sum(f(d) for d in ds) for n, ds in divisors.items()}
    inverse = {n: sum(mu(d)*aggregate[n//d] for d in ds) for n, ds in divisors.items()}
    return _record(all(inverse[n] == f(n) for n in divisors),
                   f"120 rekonstruierte Werte, letzter Wert f(120)={inverse[120]}.",
                   "Teilersummen von f(n)=n²−3n+1 für n=1 bis 120.")


def inclusion():
    subsets = [{k for k in range(3) if mask & (1<<k)} for mask in range(8)]
    triples = 0
    for a, b, c in product(subsets, repeat=3):
        formula = len(a)+len(b)+len(c)-len(a&b)-len(a&c)-len(b&c)+len(a&b&c)
        if formula != len(a|b|c):
            return _record(False, "Abweichung der Vereinigungsgröße.", "Drei Teilmengen.")
        triples += 1
    return _record(True, f"{triples} geordnete Tripel mit allen möglichen Überschneidungen.",
                   "Sämtliche Tripel von Teilmengen einer dreielementigen Grundmenge.")


def goldbach():
    limit = 2000
    prime = [True]*(limit+1)
    prime[0] = prime[1] = False
    for divisor in range(2, 45):
        if prime[divisor]:
            for multiple in range(divisor**2, limit+1, divisor):
                prime[multiple] = False
    checked = 0
    for n in range(4, limit+1, 2):
        witness = next((p for p in range(2, n//2+1) if prime[p] and prime[n-p]), None)
        if witness is None:
            return _record(False, f"Kein Paar im Sieb für {n}.", "Erst eine unabhängige Primzahlprüfung könnte einen Widerspruch absichern.")
        checked += 1
    return _record(True, f"Für {checked} gerade Zahlen fand das Sieb je zwei Primzahlsummanden.",
                   "Alle geraden Zahlen von 4 bis 2000 einschließlich. Größere Zahlen und der Zeitpunkt eines Beweises bleiben offen.")


def collatz():
    max_steps, winner = 0, 1
    for start in range(1, 10001):
        n, steps = start, 0
        while n != 1 and steps < 1000:
            n = n//2 if n % 2 == 0 else 3*n+1
            steps += 1
        if n != 1:
            return _record(False, f"Schrittbudget bei Start {start} erschöpft.", "Budgetende entscheidet die Vermutung nicht.")
        if steps > max_steps:
            max_steps, winner = steps, start
    return _record(True, f"10.000 Startwerte erreichen 1. Höchste Schrittzahl {max_steps}, erster zugehöriger Startwert {winner}.",
                   "Ganzzahlen 1 bis 10.000, maximal 1.000 Übergänge je Startwert. Die Vermutung betrifft unbegrenzt viele Startwerte.")


def simplex():
    # Every boundary tetrahedron is obtained by omitting one of the five vertices.
    facets = list(combinations(range(5), 4))
    counts = [len({face for facet in facets for face in combinations(facet, k)}) for k in range(1, 5)]
    alternating = sum((-1)**i*x for i, x in enumerate(counts))
    return _record(counts == [5, 10, 10, 5] and alternating == 0,
                   f"Randflächen je Dimension: {counts}, Euler-Charakteristik {alternating}.",
                   "Rand eines kombinatorischen 4-Simplex mit fünf Ecken. Sein Rand hat Dimension drei.")


def anteile():
    bound=2**256-1
    amounts=(0,1,9999,10000,10001,bound//2,bound-1,bound)
    weights=(0,1,4999,5000,5001,9999,10000)
    for total,bps in product(amounts,weights):
        q,r=divmod(total,10000)
        share=q*bps+(r*bps)//10000
        if not (share==total*bps//10000 and 0<=share<=total and max(q*bps,r*bps)<=bound):
            return _record(False,f"Abweichung bei T={total} und b={bps}.","Python-Modell der Ganzzahlarithmetik.")
    return _record(True,f"{len(amounts)*len(weights)} Paare einschließlich des größten uint256-Werts.",
                   "Schnelle Python-Modellprüfung. Der gesonderte Beleg der Karte stammt aus der lokalen EVM.")


CHECKS = {f.__name__: f for f in (
    bezout, crt, fermat, pascal, burnside, catalan, cayley, trees, paths,
    lagrange, simpson, bayes, markov, hamming, lower_bound, mobius, inclusion, simplex,
    goldbach, collatz, anteile,
)}
