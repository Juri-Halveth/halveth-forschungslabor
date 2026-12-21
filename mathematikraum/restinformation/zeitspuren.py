"""LUCINETA 19. Offline Python 3.10+. Synthetische Zeitspuren.
Je Paar t2 = (p*t1 + b)/q. Vorab feste positive Taktraten, alle
Verschiebungen mit mindestens acht exakten gemeinsamen Zeitpunkten.
Keine Zeitunschärfe. Ausfälle und Uhren sind unabhängig vom Bitwert.
Nullmodell je unabhängigem Paar: unabhängige faire Bits über die Zeit.
Bei m Treffpunkten hat die Zahl der Unterschiede dann Bin(m,1/2).
Bonferroni über alle anhand der Zeiten zugelassenen Abbildungen aller
Paare eines Blocks. Unter dem Nullmodell ist die Wahrscheinlichkeit
irgendeines falschen Paaralarms pro Block höchstens 5 Prozent.
Kein Beweis einer Herkunft und keine Garantie der korrekten Ausrichtung.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb
from random import Random

RATES = ((1,1),(2,1),(3,1),(3,2),(1,2),(1,3),(2,3))

def candidates(a,b):
    for p,q in RATES:
        offsets = Counter(q*y-p*x for x in a for y in b)
        for h,m in offsets.items():
            if m < 8:
                continue
            errors = sum(a[x]!=b[t//q] for x in a if (t:=p*x+h)%q==0 and t//q in b)
            tail = F(sum(comb(m,i) for i in range(errors+1)),2**m)
            yield tail,F(p,q),F(h,q),m,errors

def scan(records):
    pairs = {i+j:sorted(candidates(records[i], records[j]))
             for i,j in combinations(records,2)}
    n = sum(map(len,pairs.values()))
    out = {}
    for pair,rows in pairs.items():
        hits=[r for r in rows if r[0]*n<=F(1,20)]
        out[pair]=hits
        print(pair,'Tests im Block',n,'auffällig',len(hits),
              'bester Kandidat (Rate, Versatz, Überlappung, Fehler)',
              tuple(map(str,rows[0][1:])) if rows else None,
              'p korrigiert',float(min(1,n*rows[0][0])) if rows else None)
    return out

def record(bits,rate,offset,drop=(),flip=()):
    return {rate*i+offset:int(v)^int(i in flip) for i,v in enumerate(bits) if i not in drop}

def main():
    if not __debug__:
        raise RuntimeError('Ohne -O starten')
    def three(bits):
        return {k:record(bits,1,h) for k,h in zip('ABC',(0,4,7))}
    print('Beispiel aus dem Bericht')
    scan(three('0110100110010110'))
    print('Synthetische Daten, feste Fehler und Lücken')
    rng=Random(170319)
    signal=[rng.randrange(2) for _ in range(96)]
    other=[rng.randrange(2) for _ in range(96)]
    a=record(signal,1,0,range(1,96,13),range(2,96,10))
    b=record(signal,2,4,range(5,96,11),range(8,96,10))
    c=record(signal,3,7,range(3,96,17),range(0,96,10))
    hits=scan(dict(A=a,B=b,C=c))
    for pair,(rate,shift) in dict(AB=(2,4),AC=(3,7),BC=(F(3,2),1)).items():
        assert [row[1:3] for row in hits[pair]]==[(rate,shift)]
    print('Unabhängige Kontrollfolge C')
    alt=scan(dict(A=a,B=b,C=record(other,3,7,range(3,96,17),range(0,96,10))))
    assert not alt['AC'] and not alt['BC'] and alt['AB']
    print('Periodische Folge außerhalb des fairen Zufallsmodells')
    cyc=scan(three('01'*32))
    assert all(len(v)>1 for v in cyc.values())
    print('Zeitversatz 4 aus Uhr+Weg: 4+0 und 1+3')
    assert record(signal,1,4+0)==record(signal,1,1+3)
    print('Kontrollen bestanden. Fehlende Zuordnung bleibt offen.')

if __name__=='__main__':
    main()
