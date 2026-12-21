"""LUCINETA 17 | python -B mathematikraum/restinformation/urspruenge.py
Exakte synthetische Probe, Python 3.10+. Drei Empfänger A,B,C. Buchstaben
in einer Partition bezeichnen dieselbe (0) oder andere (1,2) Signalquellen.
Pro Quelle und Runde ein unabhängiges faires Bit, Kopien fehlerfrei.
Die Partition ist fest. Herkunftsvermerke sind gesonderte Eingaben.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product

PARTS = ("000","001","010","011","012")

def check(ok):
    if not ok:
        raise ValueError("Gegenprobe fehlgeschlagen")

def law(part):
    k = len(set(part))
    counts = Counter(tuple(bits[int(i)] for i in part)
                     for bits in product((0,1), repeat=k))
    return {y:F(n,2**k) for y,n in counts.items()}

def compatible(rows):
    return [p for p in PARTS if all(y in law(p) for y in rows)]

def intervene(part, port):
    # Idealer Eingriff direkt am zugehörigen Sender, alle anderen still.
    return tuple(int(i==part[port]) for i in part)

def trace(bits, carrier, start, unit):
    # Deklarierte, verlustfreie Pulsdauern, keine realen Sensoren.
    return [(carrier,start+i*5*unit,unit*(1+2*x)) for i,x in enumerate(bits)]

def read(record, unit):
    decode = {unit:0,3*unit:1}
    return tuple(decode[length] for _,_,length in record)

def origins(node, parents, own, stack=()):
    # Nur explizit dokumentierte Verweise zählen. Fehlende Einträge
    # und Zyklen markieren Unsicherheit. Eigene Ausgaben sind keine
    # zusätzliche externe Bestätigung.
    if node in stack or node not in parents:
        return set(), True, False
    if node in own:
        return set(), False, True
    if not parents[node]:
        return {node}, False, False
    roots, unknown, echo = set(), False, False
    for p in parents[node]:
        r,u,e = origins(p,parents,own,stack+(node,))
        roots.update(r)
        unknown |= u
        echo |= e
    return roots,unknown,echo

def main():
    bits = (0,1,1,0,1,0,0,1)
    # 1. Spiegel und 2. drei unabhängige Quellen mit möglicher Koinzidenz.
    rows = [(x,x,x) for x in bits]
    check(compatible(rows)==list(PARTS))
    check(compatible([(0,0,1),(0,1,0)])==["012"])
    likelihoods = {}
    for p in PARTS:
        prob = F(1)
        for y in rows:
            prob *= law(p).get(y,0)
        likelihoods[p] = prob
    check(likelihoods["000"]/likelihoods["012"]==65536)
    print("Gleiche Folge, kompatible Partitionen:",compatible(rows))
    print("Wahrscheinlichkeit genau dieser Daten je Modell:",likelihoods)
    # 3. Drei Sender, zwei freie Eingaben. Paarweise unabhängig,
    # gemeinsam abhängig, denn C ist vollständig durch A und B bestimmt.
    dependent = [(a,b,a^b) for a,b in product((0,1),repeat=2)]
    for i,j in ((0,1),(0,2),(1,2)):
        check(len({(v[i],v[j]) for v in dependent})==4)
    check(len(set(dependent))==4 and len(law("012"))==8)
    # 4. Verzögerung und 5. Trägerwechsel.
    x = trace(bits,"Licht",0,2)
    y = trace(bits,"Licht",7,2)
    z = trace(bits,"Ton",5,3)
    check(all(b[1]-a[1]==7 for a,b in zip(x,y,strict=True)))
    check(read(x,2)==read(y,2)==read(z,3)==bits)
    check(read(trace((1,)+bits[1:],"Ton",5,3),3)!=bits)
    # 6. Selbstempfang und mehrfach zitierte Primärquelle.
    graph={"Q":(), "A":("Q",),"B":("A",),"C":("Q",),
           "out":("A",),"return":("out",),"fusion":("A","B","C","return"),
           "loop":("loop",)}
    check(origins("fusion",graph,{"out"})==({"Q"},False,True))
    for node in ("loop","unbekannt"):
        check(origins(node,graph,{"out"})==(set(),True,False))
    # 7. Gleiche vollständige Verteilung bei einer zentralen Quelle und
    # drei getrennten Sendern, die alle dasselbe externe Taktsignal kopieren.
    driven = Counter((c,c,c) for c in (0,1))
    check({y:F(n,2) for y,n in driven.items()}==law("000"))
    # Zusatzversuch: vorab definierte getrennte Sender-Eingriffe.
    for i in range(3):
        check(len({intervene(p,i) for p in PARTS})==4)
    signatures = {p:tuple(intervene(p,i) for i in (0,1)) for p in PARTS}
    check(len(set(signatures.values()))==5)
    print("Kontrollierte Markierungen A und B:", signatures)
    print("Sieben Gegenproben und Eingriffstest bestanden.")

if __name__=="__main__":
    main()
