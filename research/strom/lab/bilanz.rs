// Endliches Speichermodell. Keine externen Zugriffe, keine Finanzvorgänge.
use std::{
    collections::BTreeMap,
    fs::File,
    io::{self, Write},
};
const QUELLE: &str = include_str!("H-001.txt");
// A,B liegen im Strombereich X, C,D im Strombereich Y.
const PAARE: [u8; 6] = [3, 5, 9, 6, 10, 12];
type Plan = [u8; 8];
fn namen(bits: u8) -> String {
    "ABCD"
        .chars()
        .enumerate()
        .filter(|(i, _)| bits & (1 << i) != 0)
        .map(|(_, c)| c)
        .collect()
}
fn ausgewogen(p: &Plan) -> bool {
    (0..4).all(|i| p.iter().filter(|&&m| m & (1 << i) != 0).count() == 4)
}
fn fehlt(p: &Plan, aus: u8) -> usize {
    p.iter().filter(|&&m| m & !aus == 0).count()
}
fn main() -> io::Result<()> {
    let mut zeilen = QUELLE.lines();
    let mut geld = [0i64; 8];
    for (i, v) in geld.iter_mut().enumerate() {
        let (nr, c) = zeilen.next().unwrap().split_once(' ').unwrap();
        assert_eq!(nr, (i + 1).to_string());
        *v = c.parse().unwrap();
    }
    let summe = geld.iter().sum::<i64>();
    assert_eq!(zeilen.next(), Some("9 ENDE"));
    assert_eq!(zeilen.next().unwrap(), format!("H-001 FERTIG {summe} CENT"));
    assert!(zeilen.next().is_none());
    println!("H-001 | {summe} Cent | 8 Positionen | keine reale Buchung");
    let mut klassen = BTreeMap::new();
    let mut gueltig = 0;
    let mut robust = 0;
    let mut einzel = 0;
    let anzahl = 6usize.pow(8);
    for mut id in 0..anzahl {
        let p: Plan = std::array::from_fn(|_| {
            let m = PAARE[id % 6];
            id /= 6;
            m
        });
        if !ausgewogen(&p) {
            continue;
        }
        gueltig += 1;
        einzel += (0..4).filter(|i| fehlt(&p, 1 << i) == 0).count();
        let paare = PAARE.iter().filter(|&&x| fehlt(&p, x) == 0).count();
        let zonen = [3, 12].iter().filter(|&&x| fehlt(&p, x) == 0).count();
        let max_luecke = PAARE.map(|x| fehlt(&p, x)).into_iter().max().unwrap();
        // Zweite Zählweise. Bei zwei Ausfällen fehlen genau die auf diesem Paar abgelegten Einträge.
        assert_eq!(paare, PAARE.iter().filter(|x| !p.contains(x)).count());
        if zonen == 2 {
            robust += 1;
        }
        *klassen.entry((paare, zonen, max_luecke)).or_insert(0usize) += 1;
    }
    assert_eq!(einzel, 4 * gueltig);
    assert_eq!(robust, 70 * 70); // C(8,4) unabhängige Zuordnungen je Strombereich
    println!("{anzahl} Anordnungen untersucht | {gueltig} ausgewogen");
    println!(
        "{einzel} von {} Einzelverlusten ohne fehlende Position",
        4 * gueltig
    );
    println!("{robust} von {gueltig} halten jeden der beiden Bereichsausfälle aus");
    let mut k = File::create("Klassen.tsv")?;
    writeln!(k,"Verkraftete Paarausfälle von 6\tVerkraftete Bereichsausfälle von 2\tMaximal fehlende Positionen bei Paarausfall\tAnordnungen")?;
    for ((paare, zonen, max), zahl) in klassen {
        writeln!(k, "{paare}\t{zonen}\t{max}\t{zahl}")?;
        println!("Paare {paare}/6 | Bereiche {zonen}/2 | maximal {max} Lücken | {zahl} Pläne");
    }
    let mut log = File::create("Ausfaelle.tsv")?;
    writeln!(log,"Plan\tAusfall\tVerfügbare Kopien\tPositionen\tNur eine Kopie\tFehlende IDs\tSichtbare Teilsumme in Cent\tVollständiger Betrag in Cent")?;
    for (modell, p) in [
        ("lokal", [3, 3, 3, 3, 12, 12, 12, 12]),
        ("gekreuzt", [5, 5, 5, 5, 10, 10, 10, 10]),
        ("gemischt", [5, 5, 9, 9, 6, 6, 10, 10]),
    ] {
        assert!(ausgewogen(&p));
        println!("{modell} | Ablage 1 bis 8 | {}", p.map(namen).join(" "));
        for aus in 0u8..16 {
            let mut luecken = Vec::new();
            let (mut wert, mut kopien, mut einfach) = (0, 0, 0);
            for (i, m) in p.iter().enumerate() {
                let n = (m & !aus).count_ones();
                kopien += n;
                if n == 0 {
                    luecken.push((i + 1).to_string());
                } else {
                    wert += geld[i];
                }
                if n == 1 {
                    einfach += 1;
                }
            }
            assert_eq!(luecken.len(), fehlt(&p, aus));
            let voll = if luecken.is_empty() {
                assert_eq!(wert, summe);
                wert.to_string()
            } else {
                "OFFEN".into()
            };
            writeln!(
                log,
                "{modell}\t{}\t{kopien}\t{}\t{einfach}\t{}\t{wert}\t{voll}",
                namen(aus),
                8 - luecken.len(),
                luecken.join(",")
            )?;
        }
    }
    // Bei Verlust von AB sind in der lokalen Anordnung die IDs 1 bis 4 unlesbar.
    let mut anderes = geld;
    anderes[0] += 1;
    anderes[1] -= 1;
    assert_ne!(geld, anderes);
    assert_eq!(anderes.iter().sum::<i64>(), summe);
    assert_eq!(geld[4..], anderes[4..]);
    println!(
        "Gleicher Betrag und gleiche sichtbare Zeilen 5 bis 8 | {:?} oder {:?} Cent für 1 und 2",
        &geld[..2],
        &anderes[..2]
    );
    // Hypothetische Herkunftsmarken, keine Aussagen über echte Teilnehmer.
    let mut x = geld.map(|v| (v, 'A'));
    x[1].1 = 'B';
    let mut y = x;
    y[0].1 = 'B';
    y[1].1 = 'A';
    assert_ne!(x, y);
    assert_eq!(x.map(|v| v.0), y.map(|v| v.0));
    println!("Gleiche Preise je ID bei verschiedenen modellierten Absendern A/B oder B/A");
    Ok(())
}
