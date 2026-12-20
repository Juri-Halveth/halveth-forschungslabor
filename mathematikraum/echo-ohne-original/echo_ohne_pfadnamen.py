"""LUCINETA | python -B echo_ohne_pfadnamen.py (3.10+, offline).
A: exakt die 5 Pfade der Vorlage, ohne Labels.
B: erste 4 oder 5 Reflexionen nach dem Direktweg, mit Vielfachheiten.
Je Zug freie Zeitnull, gemeinsames k. Ortswechsel zwischen Impulsen.
Alle Koordinaten relativ zum linken Spiegel. Keine realen Messdaten.

Beweis für drei Aufnahmen bei Verschiebungen 0, delta/2, delta:
Innenlage impliziert max(x+r,2L-x-r) < 2L-|x-r|, da
|L-x-r|+|x-r| < L. Nach den beiden geraden Wegen folgt das
erste Paar um P=2kL verschoben. Also liefert die Sortierung der
ersten vier Reflexionen a,b,c,d die Werte P=c+d-a-b,
U=b-a=|2k(L-x-r)| und V=d-c=|2k(x-r)|.
Bei Verschiebung h wird U(h)^2=(u-2kh)^2, u=2k(L-x-r).
Daher U(0)^2-2U(delta/2)^2+U(delta)^2=2 k^2 delta^2.
Dies bestimmt k>0. Dann folgt u aus der Differenz der Endquadrate,
analog v=2k(x-r) aus V. Einsetzen wie in solve ergibt L,x,r.
Für den Modus selected verrät der fünfte Wert minus P den linken Weg,
also u mit Vorzeichen. Zwei Aufnahmen genügen dann immer.
Der Code prüft am Mittelpunkt durch Vorwärtsvergleich beider Kandidaten.
Gleichzeitige Wege müssen mit Vielfachheiten bekannt sein.
"""
from fractions import Fraction as F
from itertools import product
from collections import Counter

def check(ok):
    if not ok:
        raise RuntimeError("Gegenprobe fehlgeschlagen")

def simulate(model, displacement, origin, mode):
    L,x,r,k=model
    r+=displacement
    if mode=='selected':
        paths=[x+r,2*L-x-r,2*L+x-r,2*L-x+r,2*L+x+r]
    else:
        # Spiegelquellen 2jL +/- x, außer j=0 mit +x (Direktweg)
        paths=sorted(abs(2*j*L+s*x-r) for j in range(-4,5)
                     for s in (-1,1) if (j,s)!=(0,1))[:mode]
    return tuple(origin+k*p for p in paths[::-1])

def features(times,mode):
    a,b,c,d,*rest=sorted(map(F,times))
    P=c+d-a-b # 2*k*L
    if P<=0 or b>=c or len(rest)!=int(mode!=4):
        raise ValueError("Echoanzahl oder Ordnung")
    u,v=b-a,d-c
    if mode=='selected':
        left=rest[0]-P
        if left not in (a,b):
            raise ValueError("links nächster Umlauf fehlt")
        us={a+b-2*left}
    else:
        if mode==5 and rest[0]!=a+P:
            raise ValueError("fünftes Echo passt nicht")
        us={u,-u}
    return P,tuple(product(us,{v,-v}))

def solve(first,second,delta,mode=5):
    if not delta or mode not in ('selected',4,5):
        raise ValueError("Versatz oder Modus")
    P,ab=features(first,mode)
    Q,cd=features(second,mode)
    out=set()
    if P!=Q:
        return out
    for (u,v),(w,z) in product(ab,cd):
        if u-w!=v-z or u==w:
            continue
        k=(u-w)/(2*F(delta))
        if k<=0:
            continue
        L=P/(2*k)
        x=(P-u+v)/(4*k)
        r=(P-u-v)/(4*k)
        if 0<x<L and 0<r<L and 0<r+delta<L:
            out.add((L,x,r,k))
    return out

def relative(times):
    a=sorted(times)
    return tuple(t-a[0] for t in a)

def main():
    delta=F(1,2)
    counts=Counter()
    for L in range(3,11):
        for i,j,k in product(range(1,2*L),range(1,2*L-1),(F(1,3),F(1),F(3))):
            m=(L,F(i,2),F(j,2),k)
            for mode in ('selected',4,5):
                a,b=(simulate(m,h,o,mode) for h,o in [(0,-5),(delta,13)])
                candidates=solve(a,b,delta,mode)
                check(m in candidates)
                check(all(relative(simulate(n,h,0,mode))==relative(t)
                          for n in candidates for h,t in ((0,a),(delta,b))))
                counts[mode,len(candidates)]+=1
                if mode=='selected':
                    check(candidates=={m})
                if mode==4:
                    four=candidates
                if mode==5:
                    check(candidates==four)
                    if len(candidates)>1:
                        check(2*m[1]==L)
                        last=relative(simulate(m,delta/2,8,4))
                        check({n for n in candidates if n[2]+delta/2<n[0]
                               and relative(simulate(n,delta/2,0,4))==last}=={m})
    print(counts)
    m=(7,2,1,F(3))
    a,b=simulate(m,0,11,5),simulate(m,delta,7,5)
    print(sorted(a),sorted(b),solve(a,b,delta))
    check(solve(a,b,delta)=={m})
    bad=list(b); bad[0]+=1
    try:
        check(not solve(a,bad,delta))
    except ValueError:
        pass
    m=(8,4,3,F(1))
    a,b=simulate(m,0,0,5),simulate(m,delta,0,5)
    print("Gegenbeispiel",sorted(a),sorted(b))
    for n in sorted(solve(a,b,delta)):
        print("L,x,r,k:",*n,"dritte Messung relativ:",*relative(simulate(n,delta/2,0,4)))
if __name__=='__main__':
    main()
