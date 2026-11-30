//! Daily time series with pandas-compatible semantics: one slot per calendar day, NaN = missing.
//! Rolling windows are in days (not rows), so gaps in the data never shift the calendar.

pub const NAN: f64 = f64::NAN;

#[derive(Clone, Debug, Default)]
pub struct Daily {
    /// Days since 1970-01-01 (UTC) of `v[0]`.
    pub start: i64,
    pub v: Vec<f64>,
}

/// Unix seconds -> day index (UTC midnight floor, like pandas `normalize()`).
pub fn day_of(ts: f64) -> i64 {
    (ts as i64).div_euclid(86_400)
}

/// Day index -> "YYYY-MM-DD" (Howard Hinnant's civil_from_days).
pub fn ymd(day: i64) -> String {
    let z = day + 719_468;
    let era = if z >= 0 { z } else { z - 146_096 } / 146_097;
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let y = yoe + era * 400 + i64::from(m <= 2);
    format!("{y:04}-{m:02}-{d:02}")
}

impl Daily {
    pub fn is_empty(&self) -> bool {
        self.v.is_empty()
    }

    pub fn end(&self) -> i64 {
        self.start + self.v.len() as i64 - 1
    }

    pub fn get(&self, day: i64) -> f64 {
        if self.is_empty() || day < self.start || day > self.end() {
            NAN
        } else {
            self.v[(day - self.start) as usize]
        }
    }

    /// (day, value) points -> contiguous daily series. Missing days are NaN; on duplicate days the last point wins.
    pub fn from_points(pts: impl IntoIterator<Item = (i64, f64)>) -> Self {
        let mut pts: Vec<(i64, f64)> = pts.into_iter().collect();
        if pts.is_empty() {
            return Self::default();
        }
        pts.sort_by_key(|p| p.0); // stable: keeps input order among duplicates
        let start = pts[0].0;
        let mut v = vec![NAN; (pts[pts.len() - 1].0 - start + 1) as usize];
        for (d, x) in pts {
            v[(d - start) as usize] = x;
        }
        Daily { start, v }
    }

    /// Element-wise op on the union of the two date ranges (pandas index alignment): a missing side is NaN.
    pub fn zip(&self, o: &Daily, f: impl Fn(f64, f64) -> f64) -> Self {
        let (start, end) = match (self.is_empty(), o.is_empty()) {
            (true, true) => return Self::default(),
            (true, false) => (o.start, o.end()),
            (false, true) => (self.start, self.end()),
            (false, false) => (self.start.min(o.start), self.end().max(o.end())),
        };
        Daily { start, v: (start..=end).map(|d| f(self.get(d), o.get(d))).collect() }
    }

    /// Value at day d becomes the value at day d - n; same date range (pandas `shift` on a daily index).
    pub fn shift(&self, n: i64) -> Self {
        Daily { start: self.start, v: (0..self.v.len() as i64).map(|i| self.get(self.start + i - n)).collect() }
    }

    /// Drop leading and trailing NaN (interior gaps stay as NaN days).
    pub fn trim(&self) -> Self {
        let Some(a) = self.v.iter().position(|x| !x.is_nan()) else { return Self::default() };
        let b = self.v.iter().rposition(|x| !x.is_nan()).unwrap();
        Daily { start: self.start + a as i64, v: self.v[a..=b].to_vec() }
    }

    pub fn last_valid(&self) -> Option<(i64, f64)> {
        let i = self.v.iter().rposition(|x| x.is_finite())?;
        Some((self.start + i as i64, self.v[i]))
    }

    /// Sum of finite values over the `days` days ending at `end` (inclusive).
    pub fn window_sum(&self, end: i64, days: i64) -> f64 {
        (end - days + 1..=end).map(|d| self.get(d)).filter(|x| x.is_finite()).sum()
    }

    /// Running (count, sum, sum of squares) of finite values over a trailing window of `win` days. O(n).
    fn window_moments(&self, win: usize) -> Vec<(usize, f64, f64)> {
        let mut out = Vec::with_capacity(self.v.len());
        let (mut n, mut s, mut q) = (0usize, 0.0f64, 0.0f64);
        for i in 0..self.v.len() {
            let x = self.v[i];
            if x.is_finite() {
                n += 1;
                s += x;
                q += x * x;
            }
            if i >= win {
                let y = self.v[i - win];
                if y.is_finite() {
                    n -= 1;
                    s -= y;
                    q -= y * y;
                }
            }
            if n == 0 {
                (s, q) = (0.0, 0.0); // stop float drift from carrying across empty stretches
            }
            out.push((n, s, q));
        }
        out
    }

    pub fn rolling_sum(&self, win: usize, minp: usize) -> Self {
        let minp = minp.max(1);
        let v = self.window_moments(win).into_iter().map(|(n, s, _)| if n >= minp { s } else { NAN }).collect();
        Daily { start: self.start, v }
    }

    pub fn rolling_mean(&self, win: usize, minp: usize) -> Self {
        let minp = minp.max(1);
        let v = self.window_moments(win).into_iter().map(|(n, s, _)| if n >= minp { s / n as f64 } else { NAN }).collect();
        Daily { start: self.start, v }
    }

    /// Rolling mean and sample std (ddof = 1), like pandas `rolling(win, min_periods=minp)`.
    pub fn rolling_mean_std(&self, win: usize, minp: usize) -> (Self, Self) {
        let minp = minp.max(1);
        let (mut mu, mut sd) = (Vec::with_capacity(self.v.len()), Vec::with_capacity(self.v.len()));
        for (n, s, q) in self.window_moments(win) {
            if n < minp {
                mu.push(NAN);
                sd.push(NAN);
                continue;
            }
            let nf = n as f64;
            mu.push(s / nf);
            sd.push(if n >= 2 { ((q - s * s / nf) / (nf - 1.0)).max(0.0).sqrt() } else { NAN });
        }
        (Daily { start: self.start, v: mu }, Daily { start: self.start, v: sd })
    }
}

/// Share of a flow (volume, fees): rolling sums over `win` days, then ratio. Denominator 0 -> missing.
pub fn flow_share(num: &Daily, den: &Daily, win: usize) -> Daily {
    let mp = (win / 2).max(1);
    let n = num.rolling_sum(win, mp);
    let d = den.rolling_sum(win, mp);
    n.zip(&d, |a, b| if b == 0.0 { NAN } else { a / b }).trim()
}

/// Share of a stock (supply, open interest): daily ratio, then 7-day mean.
pub fn stock_share(num: &Daily, den: &Daily) -> Daily {
    num.zip(den, |a, b| if b == 0.0 { NAN } else { a / b }).rolling_mean(7, 3).trim()
}

/// Sum where at least one side has data (pandas `add(fill_value=0)`).
pub fn add_fill(a: &Daily, b: &Daily) -> Daily {
    a.zip(b, |x, y| match (x.is_nan(), y.is_nan()) {
        (true, true) => NAN,
        (true, false) => y,
        (false, true) => x,
        (false, false) => x + y,
    })
}

/// z-score of the `lag`-day change against the previous `win` days of changes (excludes today).
pub fn zscore(m: &Daily, lag: i64, win: usize, minp: usize) -> Daily {
    let delta = m.zip(&m.shift(lag), |a, b| a - b);
    let (mu, sd) = delta.shift(1).rolling_mean_std(win, minp);
    let v = (0..delta.v.len())
        .map(|i| {
            let z = (delta.v[i] - mu.v[i]) / sd.v[i];
            if z.is_finite() { z } else { NAN }
        })
        .collect();
    Daily { start: delta.start, v }
}

/// Days on which `pred(z)` has held for exactly `run` consecutive days (a signal fires once per streak).
pub fn run_signals(z: &Daily, pred: impl Fn(f64) -> bool, run: usize) -> Vec<i64> {
    let mut out = Vec::new();
    let mut r = 0;
    for (i, &x) in z.v.iter().enumerate() {
        if pred(x) {
            r += 1;
            if r == run {
                out.push(z.start + i as i64);
            }
        } else {
            r = 0;
        }
    }
    out
}

/// First day of each episode: signals closer than `gap` days belong to the same episode.
pub fn episodes(days: &[i64], gap: i64) -> Vec<i64> {
    let mut out: Vec<i64> = Vec::new();
    let mut last = i64::MIN / 2;
    for &d in days {
        if d - last > gap {
            out.push(d);
        }
        last = d;
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn s(start: i64, v: &[f64]) -> Daily {
        Daily { start, v: v.to_vec() }
    }

    fn close(a: f64, b: f64) -> bool {
        (a.is_nan() && b.is_nan()) || (a - b).abs() < 1e-12
    }

    #[test]
    fn dates() {
        assert_eq!(ymd(0), "1970-01-01");
        assert_eq!(ymd(day_of(1_795_996_800.0)), "2026-11-30");
        assert_eq!(ymd(day_of(951_782_400.0)), "2000-02-29");
    }

    #[test]
    fn from_points_fills_gaps_and_last_wins() {
        let d = Daily::from_points([(12, 3.0), (10, 1.0), (12, 4.0)]);
        assert_eq!(d.start, 10);
        assert!(close(d.v[0], 1.0) && d.v[1].is_nan() && close(d.v[2], 4.0));
    }

    #[test]
    fn zip_aligns_on_union() {
        let z = s(0, &[1.0, 2.0]).zip(&s(1, &[10.0, 20.0]), |a, b| a + b);
        assert_eq!(z.start, 0);
        assert!(z.v[0].is_nan() && close(z.v[1], 12.0) && z.v[2].is_nan());
    }

    #[test]
    fn rolling_skips_nan_and_respects_min_periods() {
        let x = s(0, &[1.0, NAN, 3.0, 4.0]);
        let r = x.rolling_sum(3, 2);
        assert!(r.v[0].is_nan() && r.v[1].is_nan() && close(r.v[2], 4.0) && close(r.v[3], 7.0));
        let (mu, sd) = s(0, &[2.0, 4.0, 4.0, 4.0, 5.0]).rolling_mean_std(5, 2);
        assert!(close(mu.v[4], 3.8));
        assert!(close(sd.v[4], 1.2f64.sqrt())); // sample variance of [2,4,4,4,5] = 4.8 / 4
    }

    #[test]
    fn shift_is_by_days() {
        let x = s(5, &[1.0, 2.0, 3.0]).shift(1);
        assert!(x.v[0].is_nan() && close(x.v[1], 1.0) && close(x.v[2], 2.0));
    }

    #[test]
    fn zscore_and_signals() {
        // Flat-ish noise, then a jump: the 1-day change on the jump day stands far outside history.
        let mut v: Vec<f64> = (0..100).map(|i| if i % 2 == 0 { 1.0 } else { 1.1 }).collect();
        v.extend([5.0, 9.0, 13.0, 17.0]);
        let z = zscore(&s(0, &v), 1, 50, 10);
        assert!(z.v[..100].iter().all(|x| x.is_nan() || x.abs() < 2.0));
        assert!(z.v[100] > 2.0 && z.v[101] > 2.0 && z.v[102] > 2.0);
        assert_eq!(run_signals(&z, |x| x >= 2.0, 3), vec![102]);
    }

    #[test]
    fn episodes_group_by_gap() {
        assert_eq!(episodes(&[1, 5, 40, 41, 100], 30), vec![1, 40, 100]);
    }

    #[test]
    fn shares() {
        let num = s(0, &[1.0, 1.0, 1.0, 1.0]);
        let den = s(0, &[2.0, 0.0, 4.0, 4.0]);
        let f = flow_share(&num, &den, 2);
        assert!(close(f.v[0], 0.5) && close(f.v[1], 1.0) && close(f.v[2], 0.5) && close(f.v[3], 0.25));
        let k = stock_share(&num, &den);
        assert_eq!(k.start, 3); // needs 3 valid days, and day 1 is missing (den 0)
        assert!(close(k.v[0], (0.5 + 0.25 + 0.25) / 3.0));
    }
}
