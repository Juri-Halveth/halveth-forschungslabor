//! One private test directory, one writer, one observer. All prices are test cents.
use std::{
    fs::{self, File, OpenOptions},
    io::{self, BufRead, Write},
    path::Path,
    thread::sleep,
    time::{Duration, Instant},
};
type R<T> = io::Result<T>;
const N: usize = 8;
const END: &str = "9 ENDE";
fn filename(i: usize) -> String {
    format!("teil-{i}")
}
fn valid(line: &str, i: usize) -> R<u64> {
    if i == N + 1 && line == END {
        return Ok(0);
    }
    if let Some((key, value)) = line.split_once(' ') {
        if (1..=N).contains(&i) && key == i.to_string() {
            if let Ok(v) = value.parse::<u64>() {
                if (1..=100000).contains(&v) && v.to_string() == value {
                    return Ok(v);
                }
            }
        }
    }
    Err(io::Error::other("Ungültige Testposition"))
}
fn save(path: &str, value: &str, update: bool) -> R<()> {
    let tmp = format!(".{path}.{}", std::process::id());
    let mut f = OpenOptions::new().create_new(true).write(true).open(&tmp)?;
    writeln!(f, "{value}")?;
    f.sync_all()?;
    if update {
        fs::rename(tmp, path)?
    } else {
        fs::hard_link(&tmp, path)?;
        fs::remove_file(tmp)?
    }
    File::open(".")?.sync_all()
}
fn journal() -> R<Vec<String>> {
    let mut lines = Vec::new();
    for i in 1..=N + 1 {
        let p = filename(i);
        if Path::new(&p).try_exists()? {
            let raw = fs::read_to_string(p)?;
            let v = raw
                .strip_suffix('\n')
                .ok_or(io::Error::other("Unvollständige Zeile"))?;
            if i != lines.len() + 1 {
                return Err(io::Error::other("Lücke"));
            }
            valid(v, i)?;
            lines.push(v.to_string());
        }
    }
    Ok(lines)
}
fn receive() -> R<()> {
    for l in io::stdin().lock().lines() {
        let s = l?;
        if let Some(tick) = s.strip_prefix("PULS ") {
            if tick.len() != 1 || !tick.as_bytes()[0].is_ascii_digit() {
                return Err(io::Error::other("Puls"));
            }
            save("puls", &s, true)?;
            println!("ACK {s}");
        } else {
            let list = journal()?;
            let i = s
                .split_once(' ')
                .and_then(|(n, _)| n.parse::<usize>().ok())
                .unwrap_or(0);
            if valid(&s, i).is_err() || i > list.len() + 1 {
                println!("STOP");
            } else if i <= list.len() {
                println!(
                    "{}",
                    if list[i - 1] == s {
                        "GLEICH"
                    } else {
                        "KONFLIKT"
                    }
                );
            } else {
                save(&filename(i), &s, false)?;
                println!("ACK {s}");
            }
        }
        io::stdout().flush()?;
    }
    Ok(())
}
fn result(list: &[String]) -> R<String> {
    if list.len() != N + 1 || list[N] != END {
        return Err(io::Error::other("Freigabe fehlt"));
    }
    let mut sum = 0;
    for (i, s) in list.iter().enumerate() {
        sum += valid(s, i + 1)?;
    }
    Ok(format!("H-001 FERTIG {sum} CENT"))
}
fn observe() -> R<()> {
    let start = Instant::now();
    let mut last = start;
    let mut state = (0, String::new());
    let mut held = false;
    save("bereit", "OK", false)?;
    while start.elapsed() < Duration::from_secs(50) {
        let list = journal()?;
        let pulse = if Path::new("puls").try_exists()? {
            fs::read_to_string("puls")?
        } else {
            String::new()
        };
        if state.0 != list.len() || state.1 != pulse {
            last = Instant::now();
            state = (list.len(), pulse);
            println!(
                "{} ms | Stand {} | {}",
                start.elapsed().as_millis(),
                state.0,
                state.1.trim_end()
            );
            held = false;
        }
        if !list.is_empty() && last.elapsed() >= Duration::from_millis(1500) && !held {
            let quiet = last.elapsed().as_millis();
            if list.len() == N + 1 {
                let report = result(&list)?;
                save("bericht", &report, false)?;
                println!("FERTIG nach {quiet} ms Ruhe | {report}");
                return Ok(());
            }
            println!("HALT nach {quiet} ms Ruhe | {} Teile", list.len());
            if !Path::new("wartet").try_exists()? {
                save("wartet", &list.len().to_string(), false)?
            }
            held = true;
        }
        sleep(Duration::from_millis(25));
    }
    Err(io::Error::other("Zeitlimit"))
}
fn main() -> R<()> {
    if fs::read_to_string("LABOR")? != "HALVETH-RUECKKEHR-1\n" {
        return Err(io::Error::other("Labor fehlt"));
    }
    match std::env::args().nth(1).as_deref() {
        Some("empfang") => receive(),
        Some("wache") => observe(),
        Some("stand") => {
            let list = journal()?;
            for v in &list {
                println!("{v}")
            }
            if Path::new("bericht").try_exists()? {
                let r = result(&list)?;
                if fs::read_to_string("bericht")? != format!("{r}\n") {
                    return Err(io::Error::other("Bericht weicht ab"));
                }
                println!("{r}");
            }
            Ok(())
        }
        _ => Err(io::Error::other("Modus")),
    }
}
