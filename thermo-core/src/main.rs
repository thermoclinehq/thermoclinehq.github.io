//! thermo — Thermocline fast path.
//!
//! Reads the raw files in radar_data/ (written by thermocline_fetch.py), computes every radar metric,
//! its z-score and signals, and writes one JSON (default radar_data/signals.json) for the Python backend.
//!
//! Usage: thermo [--data DIR] [--out FILE] [--spark-days N]

mod load;
mod metrics;
mod series;

use load::{Overview, Res, load_markets, load_overview, load_perp_dexs, load_stable, load_summary};
use metrics::{MetricOut, PARAMS, evaluate};
use serde::Serialize;
use series::{Daily, add_fill, flow_share, stock_share, ymd};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::thread;
use std::time::{Instant, SystemTime, UNIX_EPOCH};

const HL_PERPS: &str = "Hyperliquid Perps";
const MEME_CATS: [&str; 2] = ["Launchpad", "Trading App"];
const DEX_CAT_MIN_SHARE: f64 = 0.005;
const FEE_CATS_TOP: usize = 15;
const CROWDED_MIN_OI: f64 = 5e6;

#[derive(Serialize)]
struct Supply {
    name: String,
    supply: f64,
    d7: f64,
    d30: f64,
    share: f64,
}

#[derive(Serialize)]
struct FlowRow {
    name: String,
    last7: f64,
    last30: f64,
    prev30: f64,
    share30: f64,
    prev_share30: f64,
}

#[derive(Serialize)]
struct MarketOut {
    dex: String,
    name: String,
    oi_usd: f64,
    vol24h: f64,
    funding_apr: f64,
}

#[derive(Serialize)]
struct DexSnap {
    name: String,
    full_name: String,
    markets: usize,
    oi_usd: f64,
    vol24h: f64,
    top: Vec<MarketOut>,
    market_names: Vec<String>,
}

#[derive(Serialize, Default)]
struct Hyperliquid {
    dexes: Vec<DexSnap>,
    crowded: Vec<MarketOut>,
}

#[derive(Serialize)]
struct StableTables {
    total: Supply,
    chains: Vec<Supply>,
}

#[derive(Serialize)]
struct Output {
    generated_at: u64,
    data_end: String,
    params: BTreeMap<&'static str, f64>,
    metrics: Vec<MetricOut>,
    stablecoins: StableTables,
    dex_chains: Vec<FlowRow>,
    dex_categories: Vec<FlowRow>,
    fee_categories: Vec<FlowRow>,
    open_interest: BTreeMap<String, f64>,
    hyperliquid: Hyperliquid,
    warnings: Vec<String>,
    timings_ms: BTreeMap<&'static str, f64>,
}

struct Args {
    data: PathBuf,
    out: PathBuf,
    spark_days: usize,
}

fn args() -> Res<Args> {
    let mut a = std::env::args().skip(1);
    let (mut data, mut out, mut spark_days) = (PathBuf::from("radar_data"), None, 120);
    while let Some(k) = a.next() {
        let mut val = || a.next().ok_or(format!("{k} needs a value"));
        match k.as_str() {
            "--data" => data = PathBuf::from(val()?),
            "--out" => out = Some(PathBuf::from(val()?)),
            "--spark-days" => spark_days = val()?.parse().map_err(|e| format!("--spark-days: {e}"))?,
            "-h" | "--help" => return Err("usage: thermo [--data DIR] [--out FILE] [--spark-days N]".into()),
            _ => return Err(format!("unknown argument {k}")),
        }
    }
    let out = out.unwrap_or_else(|| data.join("signals.json"));
    Ok(Args { data, out, spark_days })
}

/// `*.json` files of a directory as (stem, path), sorted.
fn json_files(dir: &Path) -> Vec<(String, PathBuf)> {
    let mut v: Vec<(String, PathBuf)> = fs::read_dir(dir)
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.extension().is_some_and(|x| x == "json"))
        .filter_map(|p| Some((p.file_stem()?.to_string_lossy().into_owned(), p)))
        .collect();
    v.sort();
    v
}

fn supply_row(name: &str, s: &Daily, total: &Daily) -> Option<Supply> {
    let (end, v) = s.last_valid()?;
    Some(Supply { name: name.into(), supply: v, d7: v - s.get(end - 7), d30: v - s.get(end - 30), share: v / total.get(end) })
}

fn flow_row(name: &str, s: &Daily, den: &Daily, end: i64) -> FlowRow {
    let (l30, p30, d30, dp30) = (s.window_sum(end, 30), s.window_sum(end - 30, 30), den.window_sum(end, 30), den.window_sum(end - 30, 30));
    FlowRow {
        name: name.into(),
        last7: s.window_sum(end, 7),
        last30: l30,
        prev30: p30,
        share30: l30 / d30,
        prev_share30: p30 / dp30,
    }
}

fn run() -> Res<()> {
    let a = args()?;
    let t_all = Instant::now();
    let mut timings = BTreeMap::new();
    let mut warnings = Vec::new();
    let d = &a.data;

    // ---- parse: the four big overviews in parallel, small files alongside ----
    let t = Instant::now();
    type Smalls = (Res<Daily>, Vec<(String, Res<Daily>)>, Vec<(String, Res<Daily>)>);
    let (dexs, fees, oi, opts, smalls): (Res<Overview>, Res<Overview>, Res<Overview>, Res<Overview>, Smalls) = thread::scope(|sc| {
        let h_dexs = sc.spawn(|| load_overview(&d.join("overview_dexs.json"), &[]));
        let h_fees = sc.spawn(|| load_overview(&d.join("overview_fees.json"), &[HL_PERPS]));
        let h_oi = sc.spawn(|| load_overview(&d.join("overview_open-interest.json"), &[HL_PERPS]));
        let h_opts = sc.spawn(|| load_overview(&d.join("overview_options.json"), &[]));
        let h_small = sc.spawn(|| {
            let all = load_stable(&d.join("stablecoincharts_all.json"));
            let st = json_files(&d.join("stable_by_chain")).into_iter().map(|(n, p)| (n, load_stable(&p))).collect();
            let dx = json_files(&d.join("dexs_by_chain"))
                .into_iter()
                .map(|(n, p)| (n, load_summary(&p))) // same shape: {totalDataChart: [[ts, v]]}
                .collect();
            (all, st, dx)
        });
        (h_dexs.join().unwrap(), h_fees.join().unwrap(), h_oi.join().unwrap(), h_opts.join().unwrap(), h_small.join().unwrap())
    });
    let (dexs, fees, oi) = (dexs?, fees?, oi?);
    let (st_all, st_chains, dex_chains) = smalls;
    let st_all = st_all?;
    let opts = opts.map_err(|e| warnings.push(format!("options skipped: {e}"))).ok();
    let mut hip_oi = Daily::default();
    let mut hip_fees = Daily::default();
    let mut hip_oi_by: BTreeMap<String, f64> = BTreeMap::new();
    for (stem, p) in json_files(&d.join("hip3")) {
        match load_summary(&p) {
            Ok(s) if stem.starts_with("oi_") => {
                if let Some((_, v)) = s.last_valid() {
                    hip_oi_by.insert(stem[3..].to_string(), v);
                }
                hip_oi = add_fill(&hip_oi, &s);
            }
            Ok(s) if stem.starts_with("fees_") => hip_fees = add_fill(&hip_fees, &s),
            Ok(_) => {}
            Err(e) => warnings.push(format!("hip3 skipped: {e}")),
        }
    }
    timings.insert("parse", t.elapsed().as_secs_f64() * 1e3);

    // ---- metrics ----
    let t = Instant::now();
    let p = &PARAMS;
    let sd = a.spark_days;
    let mut metrics = Vec::new();
    let mut push = |id: String, group: &'static str, label: String, s: Daily| {
        if let Some(m) = evaluate(id, group, label, &s, p, sd) {
            metrics.push(m);
        }
    };

    let mut stable_rows = Vec::new();
    for (chain, s) in &st_chains {
        match s {
            Ok(s) => {
                push(format!("stable_share:{chain}"), "fuel", format!("{chain} share of stablecoin supply"), stock_share(s, &st_all));
                stable_rows.extend(supply_row(chain, s, &st_all));
            }
            Err(e) => warnings.push(e.clone()),
        }
    }
    stable_rows.sort_by(|a, b| b.supply.total_cmp(&a.supply));

    let dex_tot = &dexs.total_daily;
    let ref_end = dex_tot.last_valid().map(|x| x.0).ok_or("empty DEX total")?;
    let mut chain_rows = Vec::new();
    for (chain, s) in &dex_chains {
        match s {
            Ok(s) => {
                push(format!("dex_share:{chain}"), "chain_volume", format!("{chain} share of DEX volume"), flow_share(s, dex_tot, 7));
                chain_rows.push(flow_row(chain, s, dex_tot, ref_end));
            }
            Err(e) => warnings.push(e.clone()),
        }
    }
    chain_rows.sort_by(|a, b| b.last30.total_cmp(&a.last30));

    let meme = MEME_CATS.iter().filter_map(|c| dexs.by_cat.get(*c)).fold(Daily::default(), |acc, s| add_fill(&acc, s));
    push(
        format!("dexcat_share:{}", MEME_CATS.join("+")),
        "dex_category",
        "Memecoin rails (Launchpad + Trading App) share of DEX volume".into(),
        flow_share(&meme, dex_tot, 7),
    );
    let mut dex_cat_rows: Vec<FlowRow> = dexs.by_cat.iter().map(|(c, s)| flow_row(c, s, dex_tot, ref_end)).collect();
    dex_cat_rows.sort_by(|a, b| b.last30.total_cmp(&a.last30));
    for r in dex_cat_rows.iter().filter(|r| r.share30 >= DEX_CAT_MIN_SHARE) {
        push(format!("dexcat_share:{}", r.name), "dex_category", format!("{} share of DEX volume", r.name), flow_share(&dexs.by_cat[&r.name], dex_tot, 7));
    }

    let fee_end = fees.sum.last_valid().map(|x| x.0).unwrap_or(ref_end);
    let mut fee_rows: Vec<FlowRow> = fees.by_cat.iter().map(|(c, s)| flow_row(c, s, &fees.sum, fee_end)).collect();
    fee_rows.sort_by(|a, b| b.last30.total_cmp(&a.last30));
    fee_rows.truncate(FEE_CATS_TOP);
    for r in &fee_rows {
        push(format!("feecat_share:{}", r.name), "fee_category", format!("{} share of fees", r.name), flow_share(&fees.by_cat[&r.name], &fees.sum, 7));
    }

    if let Some(o) = &opts {
        let venue = dex_tot.zip(&o.total_daily, |a, b| a + b);
        push("options_share".into(), "venue", "Options notional share of (DEX + options) volume".into(), flow_share(&o.total_daily, &venue, 7));
    }

    let hl_oi = oi.kept.get(HL_PERPS).cloned().unwrap_or_default();
    let hl_fees = fees.kept.get(HL_PERPS).cloned().unwrap_or_default();
    // DefiLlama leaves HIP-3 deployers ("Interface") out of the aggregate: both sides exclude HIP-3.
    push(
        "hl_oi_share".into(),
        "hyperliquid",
        "Hyperliquid crypto perps share of on-chain perp open interest (excl. HIP-3)".into(),
        stock_share(&hl_oi, &oi.sum),
    );
    if !hip_fees.is_empty() {
        let zero0 = |x: f64| if x.is_nan() { 0.0 } else { x };
        let (hf, hp) = (hip_fees.zip(&hl_fees, |a, _| zero0(a)), hl_fees.zip(&hip_fees, |a, _| zero0(a)));
        push("hip3_fee_share".into(), "hyperliquid", "HIP-3 (stocks, commodities) share of Hyperliquid fees".into(), flow_share(&hf, &hf.zip(&hp, |a, b| a + b), 7));
    }
    if !hip_oi.is_empty() {
        let hp = hl_oi.zip(&hip_oi, |a, _| if a > 0.0 { a } else { series::NAN });
        let ho = hip_oi.zip(&hl_oi, |a, _| if a.is_nan() { 0.0 } else { a });
        push("hip3_oi_share".into(), "hyperliquid", "HIP-3 share of Hyperliquid open interest".into(), stock_share(&ho, &ho.zip(&hp, |a, b| a + b)));
    }
    timings.insert("metrics", t.elapsed().as_secs_f64() * 1e3);

    // ---- Hyperliquid live snapshot ----
    let t = Instant::now();
    let mut hl = Hyperliquid::default();
    let mut all_markets = Vec::new();
    match load_perp_dexs(&d.join("hl_perpDexs.json")) {
        Ok(list) => {
            let mut names = vec![("main".to_string(), "Hyperliquid crypto".to_string())];
            names.extend(list.into_iter().map(|x| (x.name.clone(), x.full_name.unwrap_or(x.name))));
            for (name, full) in names {
                match load_markets(&d.join("hl_dex").join(format!("{name}.json"))) {
                    Ok(mut ms) => {
                        ms.sort_by(|a, b| b.vol24h.total_cmp(&a.vol24h));
                        let snap = DexSnap {
                            name: name.clone(),
                            full_name: full,
                            markets: ms.len(),
                            oi_usd: ms.iter().map(|m| m.oi_usd).sum(),
                            vol24h: ms.iter().map(|m| m.vol24h).sum(),
                            top: ms.iter().take(5).map(|m| out_market(&name, m)).collect(),
                            market_names: ms.iter().map(|m| m.name.clone()).collect(),
                        };
                        all_markets.extend(ms.iter().filter(|m| m.oi_usd >= CROWDED_MIN_OI).map(|m| out_market(&name, m)));
                        hl.dexes.push(snap);
                    }
                    Err(e) => warnings.push(format!("hl dex {name} skipped: {e}")),
                }
            }
        }
        Err(e) => warnings.push(format!("hyperliquid snapshot skipped: {e}")),
    }
    hl.dexes.sort_by(|a, b| (b.name == "main").cmp(&(a.name == "main")).then(b.oi_usd.total_cmp(&a.oi_usd)));
    all_markets.sort_by(|a, b| b.funding_apr.abs().total_cmp(&a.funding_apr.abs()));
    all_markets.truncate(8);
    hl.crowded = all_markets;
    timings.insert("hyperliquid", t.elapsed().as_secs_f64() * 1e3);

    // ---- tables + output ----
    let mut open_interest = BTreeMap::new();
    let oi_end = oi.sum.last_valid().map(|x| x.0).unwrap_or(ref_end);
    open_interest.insert("onchain_total".into(), oi.sum.get(oi_end));
    open_interest.insert("hyperliquid_perps".into(), hl_oi.get(oi_end));
    for (k, v) in hip_oi_by {
        open_interest.insert(format!("hip3:{k}"), v);
    }
    let params = BTreeMap::from([
        ("lag_days", p.lag as f64),
        ("z_window", p.z_win as f64),
        ("z_min_obs", p.z_min as f64),
        ("z_threshold", p.z_thr),
        ("z_run_days", p.z_run as f64),
        ("active_days", p.active_days as f64),
        ("watch_threshold", p.watch),
    ]);
    let total = supply_row("All chains", &st_all, &st_all).ok_or("empty stablecoin total")?;
    timings.insert("total", t_all.elapsed().as_secs_f64() * 1e3);
    let out = Output {
        generated_at: SystemTime::now().duration_since(UNIX_EPOCH).map(|x| x.as_secs()).unwrap_or(0),
        data_end: ymd(ref_end),
        params,
        metrics,
        stablecoins: StableTables { total, chains: stable_rows },
        dex_chains: chain_rows,
        dex_categories: dex_cat_rows,
        fee_categories: fee_rows,
        open_interest,
        hyperliquid: hl,
        warnings,
        timings_ms: timings,
    };
    let json = serde_json::to_string(&out).map_err(|e| e.to_string())?;
    fs::write(&a.out, json).map_err(|e| format!("{}: {e}", a.out.display()))?;
    eprintln!(
        "thermo: {} metrics, {} signals active, {} warnings -> {} ({:.0} ms)",
        out.metrics.len(),
        out.metrics.iter().filter(|m| m.status == "signal").count(),
        out.warnings.len(),
        a.out.display(),
        out.timings_ms["total"]
    );
    Ok(())
}

fn out_market(dex: &str, m: &load::Market) -> MarketOut {
    MarketOut { dex: dex.into(), name: m.name.clone(), oi_usd: m.oi_usd, vol24h: m.vol24h, funding_apr: m.funding_apr }
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("thermo: error: {e}");
            ExitCode::FAILURE
        }
    }
}
