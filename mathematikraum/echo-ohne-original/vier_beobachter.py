"""LUCINETA | Dritte Spur. Python 3.10+, offline, keine Abhängigkeiten.
Aufruf: python -B echo_dritte_spur.py
A, B und C sind Orte auf einer Geraden. Laufzeit = Abstand.
Ein gemeinsamer Impuls beginnt ohne Vorlauf. Die Uhren sind synchron.
C ist eine zurückgehaltene Aufzeichnung, keine nachträgliche Messung.
"""
import json
from itertools import product
from math import gcd

def check(ok):
    if not ok:
        raise ValueError("Gegenprobe fehlgeschlagen")

def shape(trace):
    indices = [i for i, v in enumerate(trace) if v]
    if not indices:
        raise ValueError("leere Spur")
    segment = trace[indices[0]:indices[-1]+1]
    g = gcd(*segment)
    return indices[0], tuple(v//g for v in segment)

def source_test():
    pool = [(a,b,c) for a,b,c in product(range(9),repeat=3)
            if a+b==5 and b+c==8]
    check(len(pool)==6 and all(a+2*b+c==13 for a,b,c in pool))
    remaining = [s for s in pool if s[0]+s[2]==7]
    check(remaining==[(2,3,5)] and all(a+c!=8 for a,b,c in pool))
    return remaining

def predict(a,b,site):
    ta,sa=shape(a)
    tb,sb=shape(b)
    if sa!=sb or abs(tb-ta)>=7:
        raise ValueError("Kein eindeutig innerer Ursprung gleicher Form")
    # x in (0,7). tA=e+x, tB=e+7-x. Doppelte Einheiten für Halbwerte.
    x2=7+ta-tb
    e2=ta+tb-7
    return x2,e2,e2+abs(2*site-x2),sa

def main():
    a=(0,0,4,0,6,2,0,8,0,2,0,0,0)
    b=(0,0,0,0,0,6,0,9,3,0,12,0,3,0,0,0)
    x,e,t,s=predict(a,b,3)
    check((x,e,t)==(4,0,2))
    print("Vor dem C-Vergleich:",json.dumps(dict(x=x/2,emission=e/2,C=t/2,form=s)))
    def fits(c):
        k,form=shape(c)
        return 2*k==t and form==s
    c=(0,8,0,12,4,0,16,0,4,0,0,0)
    cases={"gemeinsamer Impuls":c,
           "gleiche Form einen Takt später":(0,)+c,
           "anderer Verlauf":(0,4,0,12,4,0,16,0,8),
           "lokaler Nachbau an C":(0,)+tuple(4*v for v in s)}
    verdict={name:fits(v) for name,v in cases.items()}
    check(list(verdict.values())==[True,False,False,True])
    print("Mit gemeinsamer Quelle vereinbar:",json.dumps(verdict,ensure_ascii=False))
    shifted=predict((0,)+a,(0,)+b,3)
    check(shifted==(x,e+2,t+2,s))
    print("Gemeinsamer Uhrenversatz +1 bleibt konsistent, scheinbare Emission:",shifted[1]/2)
    # Zusätzliches Gerät D gleichzeitig bei 5. Alternativ C bei Wiederholung
    # versetzen und die Ankunft relativ zu B vergleichen.
    _,_,td,_=predict(a,b,5)
    print("Vor dem D-Vergleich: Laufzeitmodell",td/2,"ortsunabhängige Kopie",t/2)
    d=(0,0,0,10,0,15,5,0,20,0,5,0,0,0)
    kd,sd=shape(d)
    check(sd==s and 2*kd==td and td-t==4)
    check(2*shape(c)[0]!=td)
    print("D: Laufzeitmodell passt, zeitgleiche lokale Kopie ausgeschlossen.")
    # Getrennte lokale Quellen können passend verzögert dieselben Daten liefern.
    for trace,delay,gain in zip((a,b,c,d),(2,5,1,3),(2,3,4,5),strict=True):
        check(trace==(0,)*delay+tuple(gain*v for v in s)+(0,)*3)
    print("Vier getrennte, passend getaktete Quellen bleiben vereinbar.")
    print("Zahlenmodell, verbleibende Quelle:",source_test())
    print("Alle Gegenproben bestanden. Synthetisches Modell, keine Herkunftsbestätigung.")
if __name__=="__main__":
    main()
