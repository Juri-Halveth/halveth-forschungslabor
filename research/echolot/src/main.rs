//! HALVETH ECHOLOT · East, north, depth in metres. Time in ms.
type Point = [f64; 3];
const PLANE: f64 = 86.25;
const SPEED: f64 = 1.5;
fn travel(a: Point, b: Point) -> f64 {
    a.into_iter()
        .zip(b)
        .map(|(x, y)| (x - y).powi(2))
        .sum::<f64>()
        .sqrt()
        / SPEED
}
fn arrivals(mut source: Point, receiver: Point) -> [f64; 2] {
    let direct = travel(source, receiver);
    source[2] *= -1.;
    [direct, travel(source, receiver)]
}
fn scene() -> ([Point; 2], [Point; 4]) {
    let vertical = PLANE - 45.;
    let radius = |r: f64| (r * r - vertical * vertical).sqrt();
    (
        [[0., 0., 45.], [0., 0., PLANE + vertical]],
        [
            [radius(75.), 0., PLANE],
            [0., radius(120.), PLANE],
            [-radius(150.), 0., PLANE],
            [0., -40., 45.],
        ],
    )
}
// A common clock origin cancels in each difference. C may be picked separately per pair.
fn triangle(a: f64, b: f64, c_bc: f64, c_ac: f64) -> [f64; 4] {
    let (ab, bc, ac) = (b - a, c_bc - b, c_ac - a);
    [ab, bc, ac, ab + bc - ac]
}
fn separable(a: f64, b: f64, error: f64) -> bool {
    assert!(a.is_finite() && b.is_finite() && error.is_finite() && error >= 0.);
    (a - b).abs() > 2. * error
}
fn main() {
    let (sources, receivers) = scene();
    let times = sources.map(|s| receivers.map(|r| arrivals(s, r)));
    println!("source,receiver,direct_ms,surface_ms,lag_ms");
    for (n, rows) in times.iter().enumerate() {
        for (id, [t, r]) in ["A", "B", "C", "D"].into_iter().zip(rows) {
            println!("S{},{id},{t:.6},{r:.6},{:.6}", n + 1, r - t);
        }
    }
    let [[a, _], [b, _], [c, echo], _] = times[0];
    eprintln!("case,AB_ms,BC_ms,AC_ms,residual_ms");
    for (label, x, y) in [
        ("direct", c, c),
        ("mixed", c, echo),
        ("echo_twice", echo, echo),
    ] {
        let [ab, bc, ac, rest] = triangle(a, b, x, y);
        eprintln!("{label},{ab:.3},{bc:.3},{ac:.3},{rest:.3}");
    }
    let features = times.map(|[[a, _], [b, _], [c, r], [d, _]]| [b - a, c - a, r - c, d - a]);
    let mut report = String::from("feature,S1_ms,S2_ms,gap_ms,error_bound_ms,separable\n");
    for (i, key) in ["B-A", "C-A", "C_echo-C", "D-A"].iter().enumerate() {
        let (x, y) = (features[0][i], features[1][i]);
        for err in [1., 20.] {
            report += &format!(
                "{key},{x:.3},{y:.3},{:.3},{err:.1},{}\n",
                (x - y).abs(),
                separable(x, y, err)
            );
        }
    }
    std::fs::write("fragen.csv", report).expect("write fragen.csv in scratch directory");
}
#[cfg(test)]
mod tests {
    use super::*;
    fn near(x: f64, y: f64) {
        assert!((x - y).abs() < 1e-8, "{x} vs {y}")
    }
    #[test]
    fn mirror_pair() {
        let ([p, q], r) = scene();
        for (i, expected) in [50., 80., 100.].into_iter().enumerate() {
            near(travel(p, r[i]), expected);
            near(travel(q, r[i]), expected)
        }
    }
    #[test]
    fn independent_broken_ray() {
        let (s, rs) = scene();
        for p in s {
            for r in rs {
                let f = p[2] / (p[2] + r[2]);
                let bounce = [f * r[0], f * r[1], 0.];
                near(travel(p, bounce) + travel(bounce, r), arrivals(p, r)[1]);
            }
        }
    }
    #[test]
    fn cycle() {
        let ([s, _], [a, b, c, _]) = scene();
        let [t, e] = arrivals(s, c);
        for (x, y, rest) in [(t, t, 0.), (t, e, -30.), (e, e, 0.)] {
            near(triangle(travel(s, a), travel(s, b), x, y)[3], rest);
        }
        near(e, 130.);
    }
    #[test]
    fn change_only_depth() {
        let ([p, q], [_, _, _, mut d]) = scene();
        assert!(separable(travel(p, d), travel(q, d), 1.));
        d[2] = PLANE;
        near(travel(p, d), travel(q, d));
    }
    #[test]
    fn touching_intervals() {
        assert!(!separable(1., 3., 1.));
        assert!(separable(1., 3.01, 1.));
    }
    #[test]
    fn hidden_clock_origin() {
        assert_eq!(triangle(50., 80., 130., 130.), triangle(17., 47., 97., 97.));
    }
    #[test]
    fn echo_discriminates() {
        let ([s, q], [_, _, c, _]) = scene();
        let lag = |p| {
            let [a, b] = arrivals(p, c);
            b - a
        };
        near(lag(s), 30.);
        assert!(separable(lag(s), lag(q), 20.));
        assert!(!separable(lag(s), lag(q), 21.));
    }
}
