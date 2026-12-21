"""LUCINETA | Phase 13. Python 3.10+, Standardbibliothek, ohne Netz.
Zwei unabhängige faire Bits, Ziel XOR. Pro Knoten zwei Versuche, je
s=3/4 Überleben und m=1/4 Fremdeins per ODER. Nur Gesamtzahl Z der
Nullen an bekannter Tiefe n. Beide Fehler gleich teuer. Fehlend != Null.
Die optimale Quote hat einen Grenzwert, da die nächste Nullenzahl aus
der vorigen ohne Kenntnis der Wurzeln simuliert werden kann.
"""
from fractions import Fraction as F
from math import comb

R = F(32,81)  # Überleben einer Nulllinie ab Wurzel 0
BASE = F(1,2) + R*R/4
MU = F(9,8)

def lower(k=128, d=1380):
    """Ab n >= d. Bei Z=0 tippe gleich. Bei Z>0 tippe verschieden,
    außer mit Wahrscheinlichkeit (1-exp(-Z/MU**n))**k tippe gleich.
    Gegenüber der Existenzregel ist der Gewinn nach Binomialentwicklung
    Summe_j (-1)^j C(k,j) u_n(j)^2 /4, j=1..k. Denn bei Wurzel 1
    ist die Nullenzahl 0, bei 0 hat sie Verteilung N_n. Für zwei Wurzeln
    faktorisiert die signierte Laplace-Differenz zu einem Quadrat.
    u_n(t)=E[1-exp(-t*N_n/MU**n)]. Für N_0=1 und Nachkommen Bin(2,9/16)
    ist E[N_h/MU**h]=1 und das zweite Moment <= 1+(7/16)/(MU-1)=9/2
    (Zuwachs (7/16)*MU**(-h-1) von h nach h+1).
    Also x-9*x*x/4 <= u_h(x) <= x für jedes h, per Taylor-Ungleichung.
    Vom Rest h=n-d aus d-mal f(u)=2qu-q²u² mit q=9/16 anwenden.
    f ist auf [0,1] monoton. Alle Intervalle werden nach außen gerundet.
    """
    scale = 10**(k+50)
    unit = MU**(-d)
    gain = 0
    for j in range(1,k+1):
        x = j*unit
        lo = int(scale*(x-F(9,4)*x*x))
        hi = int(scale*x)+1
        if not 0 <= lo <= hi <= scale:
            raise ValueError("größeres d erforderlich")
        for _ in range(d):
            lo = lo*(288*scale-81*lo)//(256*scale)
            hi = -(-hi*(288*scale-81*hi)//(256*scale))
        c = (-1)**j*comb(k,j)
        gain += c*(lo if c>0 else hi)**2
    return BASE + F(gain,4*scale**2)

def upper(depth, cap=600):
    """Hilfsbeobachter aus Phase 13 sieht die Zahl der Nullknoten in Tiefe
    depth, die bis n eine Null weitergeben. Daraus kann er die Endzahl durch
    unabhängige bedingte Nachkommen simulieren. Bei festem Schnitt konvergiert
    die Markierungswahrscheinlichkeit für n -> unendlich gegen R.
    Bedingt auf Fortbestand hat ein markierter Knoten 2 markierte Kinder
    mit Wahrscheinlichkeit ((9/16)*R)^2/R=1/8, sonst genau 1.
    a,b sind bedingte Zählverteilungen aus 1 bzw. 2 überlebenden Linien.
    Für positive Anzahlen ist die Differenz der gemeinsamen Massen
    (gleich minus verschieden) R²*(b-2a)/4. Die Verbesserung gegenüber
    BASE ist R²/4 * (1-Summe min(b,2a)). Nach unten gerundete a,b und
    Weglassen hoher Anzahlen unterschätzen die Überlappung sicher.
    """
    scale = 10**40
    def advance(v):
        w = [0]*min(2*len(v)-1,cap+1)
        for i,mass in enumerate(v):
            if not mass:
                continue
            coeff = 7**i
            for j in range(min(i,cap-i)+1):
                w[i+j] += (mass*coeff)//(8**i)
                coeff = coeff*(i-j)//(7*(j+1))
        return w
    a,b = [0,scale],[0,0,scale]
    for _ in range(depth):
        a,b = advance(a),advance(b)
    overlap = sum(min(2*x,y) for x,y in zip(a,b))
    return BASE + R**2*F(scale-overlap,4*scale)

def finite(depth, q=F(9,16)):
    """Direkter Vergleich. Koeffizienten von N_n per Faltung."""
    p = [0,F(1)]
    for _ in range(depth):
        branch = [q*x for x in p]
        branch[0] += 1-q
        p = convolve(branch)
    same = convolve(p)
    same[0] += 1
    diff = [2*x for x in p]+[0]*(len(p)-1)
    assert sum(same)==sum(diff)==2
    return sum(map(max,same,diff))/4,[int(x<y) for x,y in zip(same,diff)]

def convolve(p):
    z = [F(0)]*(2*len(p)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(p):
            z[i+j] += x*y
    return z

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("ohne -O starten")
    assert [finite(d,q)[1][z] for d,q,z in
            [(1,F(3,8),2),(1,F(9,16),2),(2,F(9,16),3),(3,F(9,16),3)]] == [0,1,0,1]
    for d in (1,2):
        print("Tiefe",d,float(100*finite(d)[0]),"%")
    lo,hi = lower(),upper(40)
    assert BASE < F(545058,10**6) < lo <= hi < F(545942,10**6) < upper(4)
    print("Nur Anwesenheit",float(100*BASE),"%")
    print("Alte Obergrenze",float(100*upper(4)),"%")
    print("Grenzwert der optimalen Trefferquote bei bekannter Tiefe und Rate")
    print("54.5058 % bis 54.5942 % (nach außen gerundet)")
