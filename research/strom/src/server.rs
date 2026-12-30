// Fixed synthetic workload only. No user supplied network destinations.
use std::{
    env,
    fs::{self, File, OpenOptions},
    io::{self, BufRead, BufReader, Write},
    net::{TcpListener, TcpStream},
    process::{Child, ChildStdin, ChildStdout, Command, Stdio},
    sync::{mpsc, Arc, Mutex},
    thread,
    time::{Duration, Instant},
};
type R<T> = io::Result<T>;
const RATE: usize = 400;
const SECONDS: usize = 24;
const COUNT: usize = RATE * SECONDS;
const BATCH: usize = 64;
const STOCK: u64 = 5000;
const POST: &str = "POST /bestellung HTTP/1.1";
const OK: &str = "HTTP/1.1 200 OK";
fn micros(t: Instant) -> u64 {
    t.elapsed().as_micros() as u64
}
fn line(reader: &mut impl BufRead) -> R<String> {
    let mut s = String::new();
    if reader.read_line(&mut s)? == 0 {
        return Err(io::Error::from(io::ErrorKind::UnexpectedEof));
    }
    assert!(s.len() < 16384 && s.ends_with('\n'));
    Ok(s.trim_end().to_owned())
}
#[derive(Clone, Copy, Debug, PartialEq)]
struct Order {
    id: usize,
    sku: usize,
    qty: u64,
}
impl Order {
    fn text(self) -> String {
        format!("{} {} {}", self.id, self.sku, self.qty)
    }
    fn parse(s: &str) -> Self {
        let mut f = s.split(' ');
        let o = Self {
            id: f.next().unwrap().parse().unwrap(),
            sku: f.next().unwrap().parse().unwrap(),
            qty: f.next().unwrap().parse().unwrap(),
        };
        assert!(
            o.id > 0 && o.id <= COUNT && o.sku < 64 && (1..=5).contains(&o.qty) && o.text() == s
        );
        o
    }
}
struct Shop {
    left: [u64; 64],
    total: u64,
    history: Vec<(Order, String)>,
}
impl Shop {
    fn empty() -> Self {
        Self {
            left: [STOCK; 64],
            total: 0,
            history: Vec::new(),
        }
    }
    fn apply(&mut self, o: Order) -> R<(String, bool)> {
        if !(1..=COUNT).contains(&o.id) || o.sku >= self.left.len() || !(1..=5).contains(&o.qty) {
            return Err(io::Error::other("invalid order"));
        }
        if let Some((old, response)) = self.history.get(o.id - 1) {
            if old != &o {
                return Err(io::Error::other("ID conflict"));
            }
            return Ok((response.clone(), false));
        }
        if o.id != self.history.len() + 1 {
            return Err(io::Error::other("ID gap"));
        }
        let price = 990 + o.sku as u64 * 25;
        self.left[o.sku] = self.left[o.sku]
            .checked_sub(o.qty)
            .ok_or_else(|| io::Error::other("insufficient stock"))?;
        self.total += o.qty * price;
        let result = format!("{} {} {}", o.id, self.left[o.sku], self.total);
        self.history.push((o, result.clone()));
        Ok((result, true))
    }
    fn snapshot(&self) -> String {
        format!(
            "{} {}\n{}\n",
            self.history.len(),
            self.total,
            self.left.map(|v| v.to_string()).join(" ")
        )
    }
}
// Both machines run the same application. The standby initially stores only input.
fn backend(standby: bool) -> R<()> {
    let mut db = Shop::empty();
    let mut active = !standby;
    let mut saved = 0;
    let mut duplicates = 0;
    let mut file = OpenOptions::new()
        .create_new(true)
        .write(true)
        .open("journal")?;
    File::open(".")?.sync_all()?;
    let mut input = io::stdin().lock();
    let mut out = io::stdout().lock();
    writeln!(out, "READY")?;
    loop {
        out.flush()?;
        let s = line(&mut input)?;
        if s == "TAKE" {
            assert!(!active);
            let t = Instant::now();
            for record in BufReader::new(File::open("journal")?).lines() {
                assert!(db.apply(Order::parse(&record?))?.1);
            }
            assert_eq!(db.history.len(), saved);
            active = true;
            writeln!(out, "RECOVERED {saved} {}", micros(t))?;
        } else if s == "DONE" {
            assert!(active);
            fs::write("bestand", db.snapshot())?;
            writeln!(out, "END {saved} {duplicates}")?;
            out.flush()?;
            break;
        } else if s == "PING" {
            writeln!(out, "ALIVE")?;
        } else {
            let (op, body) = s.split_once('|').unwrap();
            assert_eq!(op, if active { "RUN" } else { "COPY" });
            let mut rows = String::new();
            let mut answers = Vec::new();
            for (i, v) in body.split('|').enumerate() {
                assert!(i < BATCH);
                let o = Order::parse(v);
                if active {
                    let (result, new) = db.apply(o)?;
                    answers.push(result);
                    if !new {
                        duplicates += 1;
                        continue;
                    }
                }
                assert_eq!(o.id, saved + 1);
                saved += 1;
                rows.push_str(v);
                rows.push('\n');
            }
            file.write_all(rows.as_bytes())?;
            file.sync_data()?;
            if active {
                writeln!(out, "OK|{}", answers.join("|"))?
            } else {
                writeln!(out, "SAVED {saved}")?
            }
        }
    }
    Ok(())
}
struct Service {
    child: Arc<Mutex<Child>>,
    tx: ChildStdin,
    rx: BufReader<ChildStdout>,
}
impl Service {
    fn start(cmd: &mut Command) -> R<Self> {
        let mut p = cmd.stdin(Stdio::piped()).stdout(Stdio::piped()).spawn()?;
        let tx = p.stdin.take().unwrap();
        let mut rx = BufReader::new(p.stdout.take().unwrap());
        assert_eq!(line(&mut rx)?, "READY");
        Ok(Self {
            child: Arc::new(Mutex::new(p)),
            tx,
            rx,
        })
    }
    fn call(&mut self, s: &str) -> R<String> {
        writeln!(self.tx, "{s}")?;
        self.tx.flush()?;
        line(&mut self.rx)
    }
}
fn frame(head: &str, s: &str) -> String {
    format!(
        "{head}\r\nHost: localhost\r\nContent-Length: {}\r\n\r\n{s}",
        s.len()
    )
}
fn read_http(r: &mut BufReader<TcpStream>, head: &str) -> R<String> {
    assert_eq!(line(r)?, head);
    assert_eq!(line(r)?, "Host: localhost");
    let n: usize = line(r)?
        .strip_prefix("Content-Length: ")
        .unwrap()
        .parse()
        .unwrap();
    assert!(n <= 80 && line(r)?.is_empty());
    let mut b = vec![0; n];
    io::Read::read_exact(r, &mut b)?;
    Ok(String::from_utf8(b).unwrap())
}
fn order(id: usize) -> Order {
    Order {
        id,
        sku: (id * 17 + 3) % 64,
        qty: 1 + (id * 7 % 5) as u64,
    }
}
fn quant(mut v: Vec<u64>, pct: usize) -> u64 {
    v.sort_unstable();
    v[(v.len() * pct).div_ceil(100) - 1]
}
fn stop(c: &Arc<Mutex<Child>>, t: Instant) -> R<u64> {
    let mut p = c.lock().unwrap();
    p.kill()?;
    let rc = p.wait()?;
    assert_eq!(std::os::unix::process::ExitStatusExt::signal(&rc), Some(9));
    let now = micros(t);
    println!("PRIMARY_EXIT_US={now} SIGNAL=9");
    Ok(now)
}
fn bench(kind: &str, transport: Option<&str>) -> R<()> {
    let here = env::current_exe()?;
    let mut primary = Service::start(Command::new(&here).arg("primary"))?;
    let mut reserve = if let Some(path) = transport {
        Service::start(Command::new("bash").arg("--").arg(fs::canonicalize(path)?))?
    } else {
        fs::create_dir("reserve")?;
        Service::start(Command::new(&here).arg("reserve").current_dir("reserve"))?
    };
    let socket = TcpListener::bind("127.0.0.1:0")?;
    let client = TcpStream::connect(socket.local_addr()?)?;
    let (mut front, addr) = socket.accept()?;
    assert_eq!(addr, client.local_addr()?);
    drop(socket);
    client.set_nodelay(true)?;
    front.set_nodelay(true)?;
    let mut send = client.try_clone()?;
    let mut read = BufReader::new(front.try_clone()?);
    let (queue, requests) = mpsc::channel();
    let ingest = thread::spawn(move || -> R<()> {
        for _ in 1..=COUNT {
            queue.send(read_http(&mut read, POST)?).unwrap()
        }
        Ok(())
    });
    let start = Instant::now();
    let writer = thread::spawn(move || -> R<Vec<u64>> {
        let mut times = Vec::new();
        for id in 1..=COUNT {
            let deadline = Duration::from_micros(((id - 1) * 1_000_000 / RATE) as u64);
            thread::sleep(deadline.saturating_sub(start.elapsed()));
            times.push(micros(start));
            send.write_all(frame(POST, &order(id).text()).as_bytes())?;
        }
        Ok(times)
    });
    let reader = thread::spawn(move || -> R<Vec<u64>> {
        let mut r = BufReader::new(client);
        let mut times = Vec::new();
        let mut left = [STOCK; 64];
        let mut sum = 0;
        for id in 1..=COUNT {
            let answer = read_http(&mut r, OK)?;
            times.push(micros(start));
            let o = order(id);
            left[o.sku] -= o.qty;
            sum += (990 + 25 * o.sku as u64) * o.qty;
            assert_eq!(answer, format!("{id} {} {sum}", left[o.sku]));
        }
        fs::write(
            "soll",
            format!("{COUNT} {sum}\n{}\n", left.map(|v| v.to_string()).join(" ")),
        )?;
        Ok(times)
    });
    let mut timer = if kind == "timer" {
        let handle = primary.child.clone();
        Some(thread::spawn(move || {
            thread::sleep(Duration::from_millis(9731));
            stop(&handle, start)
        }))
    } else {
        None
    };
    let mut crash = 0;
    let mut sw = 0;
    let mut live = false;
    let mut count = 0;
    let mut repeated = 0;
    let mut max_batch = 0;
    while count < COUNT {
        let mut batch = vec![requests.recv().unwrap()];
        let close = Instant::now() + Duration::from_millis(28);
        while batch.len() < BATCH && count + batch.len() < COUNT {
            if let Ok(v) = requests.recv_timeout(close.saturating_duration_since(Instant::now())) {
                batch.push(v)
            } else {
                break;
            }
        }
        max_batch = max_batch.max(batch.len());
        let body = batch.join("|");
        let run = format!("RUN|{body}");
        let mut reply = None;
        if !live {
            if let Ok(ok) = primary.call(&run) {
                assert!(ok.starts_with("OK|"));
                assert_eq!(
                    reserve.call(&format!("COPY|{body}"))?,
                    format!("SAVED {}", count + batch.len())
                );
                if kind == "gap" && count + batch.len() >= 4000 {
                    crash = stop(&primary.child, start)?;
                }
                match primary.call("PING") {
                    Ok(s) => {
                        assert_eq!(s, "ALIVE");
                        reply = Some(ok)
                    }
                    Err(_) => repeated = batch.len(),
                }
            }
            if reply.is_none() {
                let detected = micros(start);
                if let Some(h) = timer.take() {
                    crash = h.join().unwrap()?
                }
                assert!(crash > 0);
                let ack = reserve.call("TAKE")?;
                let parts: Vec<_> = ack.split(' ').collect();
                assert_eq!(parts[0], "RECOVERED");
                assert_eq!(parts[1].parse::<usize>().unwrap(), count + repeated);
                sw = count;
                println!("DETECTED_US={detected} {ack} (rows, replay_us) FIRST_RESERVE_ID={} RETRY={repeated}",count+1);
                live = true;
            }
        }
        let answer = if let Some(v) = reply {
            v
        } else {
            reserve.call(&run)?
        };
        let replies: Vec<_> = answer.strip_prefix("OK|").unwrap().split('|').collect();
        assert_eq!(replies.len(), batch.len());
        let mut response = String::new();
        for v in replies {
            response.push_str(&frame(OK, v))
        }
        front.write_all(response.as_bytes())?;
        count += batch.len();
    }
    assert!(live && sw > 0 && sw < COUNT);
    let finish = reserve.call("DONE")?;
    assert_eq!(finish, format!("END {COUNT} {repeated}"));
    assert!(reserve.child.lock().unwrap().wait()?.success());
    ingest.join().unwrap()?;
    let sent = writer.join().unwrap()?;
    let received = reader.join().unwrap()?;
    let mut csv = File::create("zeiten.csv")?;
    writeln!(csv, "id,send_us,reply_us,backend")?;
    let mut lat = Vec::new();
    for i in 0..COUNT {
        lat.push(received[i] - sent[i]);
        writeln!(
            csv,
            "{},{},{},{}",
            i + 1,
            sent[i],
            received[i],
            if i < sw { "PC" } else { "RESERVE" }
        )?;
    }
    let mut intervals = File::create("sekunden.csv")?;
    writeln!(intervals, "second,sent_total,received_total,outstanding")?;
    let mut high = 0;
    for s in 1..=received[COUNT - 1] / 1_000_000 + 1 {
        let a = sent.partition_point(|t| *t < s * 1_000_000);
        let b = received.partition_point(|t| *t < s * 1_000_000);
        high = high.max(a - b);
        writeln!(intervals, "{s},{a},{b},{}", a - b)?;
    }
    println!("SENT={COUNT} RESPONSES={COUNT} PC={sw} RESERVE={} MAX_BATCH={max_batch} BACKLOG_AT_SECOND_MAX={high}",COUNT-sw);
    println!(
        "LAST_SEND_US={} LAST_REPLY_US={} FAILOVER_REPLY_US={} SWITCH_GAP_US={} MAX_GAP_US={}",
        sent[COUNT - 1],
        received[COUNT - 1],
        received[sw]
            .checked_sub(crash)
            .expect("reply before exit observation"),
        received[sw] - received[sw - 1],
        received.windows(2).map(|p| p[1] - p[0]).max().unwrap()
    );
    println!(
        "LATENCY_US P50={} P95={} P99={} MAX={}",
        quant(lat.clone(), 50),
        quant(lat.clone(), 95),
        quant(lat.clone(), 99),
        quant(lat, 100)
    );
    println!(
        "RESERVE_REPLIES_12_TO_22S={} VERIFIED {finish}",
        received[sw..]
            .iter()
            .filter(|&&us| (12_000_000..22_000_000).contains(&us))
            .count()
    );
    Ok(())
}
fn main() -> R<()> {
    let args: Vec<_> = env::args().skip(1).collect();
    let argv: Vec<_> = args.iter().map(String::as_str).collect();
    match argv.as_slice() {
        ["primary"] => backend(false),
        ["reserve"] => backend(true),
        [mode @ ("gap" | "timer")] => bench(mode, None),
        [mode @ ("gap" | "timer"), "--transport", path] => bench(mode, Some(path)),
        _ => Err(io::Error::other("expected gap or timer [--transport FILE]")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn replay_returns_original_receipt_without_mutation() {
        let mut shop = Shop::empty();
        let mut receipts = vec![];
        for id in 1..=4009 {
            receipts.push(shop.apply(order(id)).unwrap().0);
        }
        let before = shop.snapshot();
        for id in 3996..=4009 {
            assert_eq!(
                shop.apply(order(id)).unwrap(),
                (receipts[id - 1].clone(), false)
            );
        }
        assert_eq!(shop.snapshot(), before);
        assert!(shop.apply(order(4010)).unwrap().1);
    }
    #[test]
    fn conflict_gap_and_invalid_input_preserve_state() {
        let mut shop = Shop::empty();
        shop.apply(order(1)).unwrap();
        let before = shop.snapshot();
        for o in [
            order(0),
            order(3),
            Order { qty: 1, ..order(1) },
            Order {
                sku: 64,
                ..order(2)
            },
            Order { qty: 0, ..order(2) },
        ] {
            assert!(shop.apply(o).is_err());
            assert_eq!(shop.snapshot(), before);
        }
    }
    #[test]
    fn empty_stock_never_commits() {
        let mut shop = Shop::empty();
        shop.left[order(1).sku] = 0;
        let before = shop.snapshot();
        assert!(shop.apply(order(1)).is_err());
        assert_eq!(shop.snapshot(), before);
    }
}
