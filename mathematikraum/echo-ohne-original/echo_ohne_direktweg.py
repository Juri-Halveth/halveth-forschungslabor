"""LUCINETA Phase 4 | python -B echo_ohne_direktweg.py
Idealisiertes 1D-Modell mit Reflektoren bei 0 und L. Empfänger A bei 0
misst ohne den Strahl zu stoppen. Ein Impuls breitet sich in beide
Richtungen aus. Der Direktweg fehlt. Exakt aufgelöste Ankunftszeiten.
Keine Dateien, kein Netzwerk. Standardbibliothek, Python 3.10+.
"""
from fractions import Fraction as F
from itertools import product

def check(ok):
    if not ok:
        raise ValueError("Gegenprobe fehlgeschlagen")

def simulate(x, L, rate, offset, emission, speed):
    # Spiegelbilder der Quelle auf der entfalteten Geraden
    paths = sorted(abs(2*k*L+x) for k in range(-4,5))
    return tuple(rate*(emission+F(d,speed))+offset for d in paths[1:6])

def locate(times, L=7):
    # Eingabe beginnt bei der ersten Reflexion, kein fehlendes Zwischenecho.
    p,q,r = map(F,times)
    if not (p<q<r and L>0):
        raise ValueError("Reihenfolge oder Länge ungültig")
    return L*(q-p)/(r-p), q+(r-p)

def main():
    ticks=simulate(2,7,3,11,0,1)
    x,next_tick=locate(ticks[:3])
    print("Erste drei Echos",ticks[:3],"Ort",x,"Prognose",next_tick)
    check(x==2 and next_tick==ticks[3])
    print("Viertes Echo",ticks[3],"passt. Verspätung +1 verworfen:",next_tick!=ticks[3]+1)
    count=0
    for i,rate,offset,e,v in product(range(1,70),[F(1,3),1,3,9],[-8,0,11],[-3,0,9],[1,2,7]):
        x=F(i,10)
        t=simulate(x,7,rate,offset,e,v)
        check(locate(t[:3])==(x,t[3]))
        check(locate(t[1:4])==(7-x,t[4]))
        count+=1
    print(count,"exakte Fälle geprüft, jeweils auch um ein Echo versetzt.")
    # Die Folge ab Echo 2 passt exakt zu einer anderen Quelle ab Echo 1.
    other=simulate(5,7,3,11,7,1)
    check(ticks[1:]==other[:4])
    print("Gleiche vier Zeitstempel bei x=2 ab Echo 2 und x=5 ab Echo 1:",other[:4])
    # Phase 3: Wegänderungen proportional zur Emissionszeit bleiben unsichtbar.
    def ratio(t):
        return F(t[1]-t[0],t[2]-t[1])
    check(ratio([0,4,10])==ratio([0,6,15])==F(2,3))
    check(ratio([0,4,11])==F(4,7))
    print("Phase 3: 2/3 trotz variabler Zusatzwege 0,2,5. Kontrolle 0,0,1 ergibt 4/7.")
if __name__=="__main__":
    main()
