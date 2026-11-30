//! Metric evaluation: latest value, 30-day change, z-score, signals and status for one share series.

use crate::series::{Daily, episodes, run_signals, ymd, zscore};
use serde::Serialize;

/// Signal rules — must match backtest_protocol.md / thermocline_backtest.py.
pub struct Params {
    pub lag: i64,
    pub z_win: usize,
    pub z_min: usize,
    pub z_thr: f64,
    pub z_run: usize,
    pub episode_gap: i64,
    /// A signal counts as "active" if it fired within this many days of the series end.
    pub active_days: i64,
    pub watch: f64,
}

pub const PARAMS: Params = Params {
    lag: 30,
    z_win: 180,
    z_min: 60,
    z_thr: 2.0,
    z_run: 3,
    episode_gap: 30,
    active_days: 7,
    watch: 1.5,
};

#[derive(Serialize)]
pub struct MetricOut {
    pub id: String,
    pub group: &'static str,
    pub label: String,
    pub start: String,
    pub end: String,
    pub value: f64,
    pub delta30: f64,
    pub z: f64,
    /// "signal" | "cooling" | "watch_up" | "watch_down" | "quiet"
    pub status: &'static str,
    pub last_signal: Option<String>,
    pub last_cooling: Option<String>,
    /// Every day an upward signal fired (z >= thr for `run` days); `episodes` = first day of each episode.
    pub signals: Vec<String>,
    pub cooling: Vec<String>,
    pub episodes: Vec<String>,
    pub spark_start: String,
    pub spark: Vec<f64>,
    pub spark_z: Vec<f64>,
}

/// A signal is live if it fired within `active_days`, or if z has stayed past the threshold every day since it fired.
fn live(fired: &[i64], z: &Daily, end: i64, active_days: i64, pred: impl Fn(f64) -> bool) -> bool {
    fired.last().is_some_and(|&d| end - d <= active_days || (d..=end).all(|x| pred(z.get(x))))
}

pub fn evaluate(id: String, group: &'static str, label: String, s: &Daily, p: &Params, spark_days: usize) -> Option<MetricOut> {
    let s = s.trim();
    let (end, value) = s.last_valid()?;
    let z = zscore(&s, p.lag, p.z_win, p.z_min);
    let up = run_signals(&z, |x| x >= p.z_thr, p.z_run);
    let down = run_signals(&z, |x| x <= -p.z_thr, p.z_run);
    let zl = z.get(end);
    let status = if live(&up, &z, end, p.active_days, |x| x >= p.z_thr) {
        "signal"
    } else if live(&down, &z, end, p.active_days, |x| x <= -p.z_thr) {
        "cooling"
    } else if zl >= p.watch {
        "watch_up"
    } else if zl <= -p.watch {
        "watch_down"
    } else {
        "quiet"
    };
    let sp_start = (end - spark_days as i64 + 1).max(s.start);
    let dates = |v: &[i64]| v.iter().map(|d| ymd(*d)).collect::<Vec<_>>();
    Some(MetricOut {
        id,
        group,
        label,
        start: ymd(s.start),
        end: ymd(end),
        value,
        delta30: value - s.get(end - p.lag),
        z: zl,
        status,
        last_signal: up.last().map(|d| ymd(*d)),
        last_cooling: down.last().map(|d| ymd(*d)),
        signals: dates(&up),
        cooling: dates(&down),
        episodes: dates(&episodes(&up, p.episode_gap)),
        spark_start: ymd(sp_start),
        spark: (sp_start..=end).map(|d| s.get(d)).collect(),
        spark_z: (sp_start..=end).map(|d| z.get(d)).collect(),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn signal_stays_live_while_streak_holds() {
        let z = Daily { start: 0, v: vec![0.0, 2.5, 2.5, 2.5, 2.4, 2.6, 2.1, 1.0] };
        let up = |x: f64| x >= 2.0;
        // fired on day 3; through day 6 z never dropped below 2 -> live even with active_days = 1
        assert!(live(&[3], &z, 6, 1, up));
        // day 7 breaks the streak and is more than 1 day after firing
        assert!(!live(&[3], &z, 7, 1, up));
        // but still live under the recency rule
        assert!(live(&[3], &z, 7, 7, up));
        assert!(!live(&[], &z, 7, 7, up));
    }
}
