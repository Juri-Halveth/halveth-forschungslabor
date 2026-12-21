"""LUCINETA Phase 5 | python -B spiegelversatz.py | Standardbibliothek
Zwei separate Impulse, keine überlappenden Züge. Linker Spiegel und
Quelle ortsfest, rechter Spiegel vor dem zweiten Impuls um delta nach
rechts versetzt. Je drei aufeinanderfolgende Reflexionen, Startphase
unbekannt. Konstantes k = Uhrentakt / Geschwindigkeit in beiden Läufen.
Zeitnullpunkte beliebig. Exakte Zeiten. Kein Test realer Sensordaten.
"""
from fractions import Fraction as F
from itertools import product

def gaps(t):
    p,q,r = map(F,t)
    if not p < q < r:
        raise ValueError("Zeitfolge")
    return q-p,r-q

def solve(first, second, delta):
    a,b = gaps(first),gaps(second)
    delta=F(delta)
    change=sum(b)-sum(a)
    if delta<=0 or change<=0:
        raise ValueError("Positive Verschiebung und Periodenzunahme erforderlich")
    common=set(a)&set(b)
    if len(common)!=1:
        raise ValueError("Kein eindeutig stabiler Abstand")
    g=common.pop()
    k=change/(2*delta)
    return sum(a)/(2*k),g/(2*k),k

def sim(L,x,k,origin,skip):
    # Unabhängige Wegkonstruktion durch Entfaltung, Direktweg entfernen.
    if not 0<x<L or not k>0 or skip not in (0,1):
        raise ValueError("Ungültiges Experiment")
    paths=sorted(abs(2*i*L+x) for i in range(-4,5))
    return tuple(origin+k*p for p in paths[1+skip:4+skip])

def check(ok):
    if not ok:
        raise RuntimeError("Fehlgeschlagene Kontrolle")

def main():
    first=(47,59,89)
    second=sim(8,2,3,7,1)
    result=solve(first,second,1)
    check(result==(7,2,3))
    print("Messungen",first,second,"L,x,k =",*result)
    # Dritter Durchlauf: Spiegel insgesamt zwei Einheiten versetzt.
    L,x,k=result
    expected=sorted((2*k*x,2*k*(L+2-x)))
    print("Vorhersage für L+2:",*expected)
    check(sorted(gaps(sim(9,2,3,-8,0)))==expected)
    count=0
    for length,rate,delta,i,j in product(range(2,22),[F(1,3),1,3,9],
                                        [F(1,2),1,2],(0,1),(0,1)):
        for t in range(1,2*length):
            pos=F(t,2)
            a=sim(length,pos,rate,11,i)
            b=sim(length+delta,pos,rate,-3,j)
            check(solve(a,b,delta)==(length,pos,rate))
            count+=1
    print(count,"exakte Fälle, einschließlich Mittelpunkten und Phasenwechseln.")
    # Drift kann sogar exakt dieselben Messwerte in einem anderen Raum liefern.
    altL,altx=F(7,13),F(5,13)
    for length,rate,skip,obs in [(altL,39,1,first),(altL+1,F(78,5),1,second)]:
        base=sim(length,altx,rate,0,skip)
        check(sim(length,altx,rate,obs[0]-base[0],skip)==obs)
    print("Gegenmodell mit Taktratenwechsel: L=7/13, x=5/13, identische Zeitstempel.")
    for b in (first,(0,13,48)):
        try:
            solve(first,b,1)
        except ValueError:
            continue
        raise RuntimeError("Kontrolle unerwartet angenommen")
    print("Beide Negativkontrollen bestanden.")
if __name__=="__main__":
    main()
