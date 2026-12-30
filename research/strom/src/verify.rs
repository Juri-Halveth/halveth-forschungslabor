// Independent replay of the archived timing observations. No network or clocks.
fn check(name: &str, csv: &str, log: &str, expected_window: usize) {
    let metric = |key: &str| -> u64 {
        let prefix = format!("{key}=");
        log.split_whitespace()
            .find_map(|s| s.strip_prefix(&prefix))
            .unwrap()
            .parse()
            .unwrap()
    };
    let mut lines = csv.lines();
    assert_eq!(lines.next(), Some("id,send_us,reply_us,backend"));
    let mut sends = 0;
    let mut replies = Vec::new();
    let mut latency = Vec::new();
    let mut primary = 0;
    let mut window = 0;
    for (i, row) in lines.enumerate() {
        let [id, send, reply, backend]: [&str; 4] =
            row.split(',').collect::<Vec<_>>().try_into().unwrap();
        assert_eq!(id.parse::<usize>().unwrap(), i + 1);
        let s = send.parse::<u64>().unwrap();
        let r = reply.parse::<u64>().unwrap();
        assert!(s >= sends && r >= s && r >= *replies.last().unwrap_or(&0));
        match backend {
            "PC" if i == primary => primary += 1,
            "RESERVE" => window += usize::from((12_000_000..22_000_000).contains(&r)),
            _ => panic!("unexpected backend at {id}"),
        }
        sends = s;
        replies.push(r);
        latency.push(r - s);
    }
    assert_eq!(replies.len(), 9600);
    assert!((1..9600).contains(&primary));
    let recovered = log
        .split_whitespace()
        .skip_while(|s| *s != "RECOVERED")
        .nth(1)
        .unwrap()
        .parse::<usize>()
        .unwrap();
    assert_eq!(recovered, primary + metric("RETRY") as usize);
    assert_eq!(window, expected_window);
    let switch = replies[primary] - replies[primary - 1];
    let max_gap = replies.windows(2).map(|p| p[1] - p[0]).max().unwrap();
    latency.sort_unstable();
    for (key, value) in [
        ("SIGNAL", 9),
        ("SENT", 9600),
        ("RESPONSES", 9600),
        ("PC", primary as u64),
        ("RESERVE", (9600 - primary) as u64),
        ("FIRST_PI_ID", (primary + 1) as u64),
        ("SWITCH_GAP_US", switch),
        ("LAST_SEND_US", sends),
        ("LAST_REPLY_US", replies[9599]),
        (
            "FAILOVER_REPLY_US",
            replies[primary] - metric("PRIMARY_EXIT_US"),
        ),
        ("MAX_GAP_US", max_gap),
        ("P50", latency[4799]),
        ("P95", latency[9119]),
        ("P99", latency[9503]),
        ("MAX", latency[9599]),
    ] {
        assert_eq!(value, metric(key), "{name} {key}");
    }
    println!("{name}: PC {primary} | reserve {} | retries {} | switch {switch} us | p99 {} us | [12,22) s {window}",9600-primary,recovered-primary,latency[9503]);
}
fn main() {
    check(
        "gap",
        include_str!("../evidence/gap.csv"),
        include_str!("../evidence/gap.txt"),
        3994,
    );
    check(
        "timer",
        include_str!("../evidence/timer.csv"),
        include_str!("../evidence/timer.txt"),
        4005,
    );
}
