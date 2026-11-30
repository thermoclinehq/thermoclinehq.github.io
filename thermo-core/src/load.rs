//! Loaders for the raw files written by thermocline_fetch.py.
//! The big DefiLlama overviews (20-35 MB) are parsed with borrowed protocol names and aggregated
//! straight into per-category daily sums, without building a protocol x day matrix.

use crate::series::{Daily, NAN, day_of};
use serde::Deserialize;
use serde::de::{self, Deserializer, MapAccess, Visitor};
use std::borrow::Cow;
use std::collections::{BTreeMap, HashMap};
use std::fmt;
use std::fs;
use std::marker::PhantomData;
use std::path::Path;

pub type Res<T> = Result<T, String>;

fn read(path: &Path) -> Res<String> {
    fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))
}

fn parse<'a, T: Deserialize<'a>>(path: &Path, text: &'a str) -> Res<T> {
    serde_json::from_str(text).map_err(|e| format!("{}: {e}", path.display()))
}

fn chart(points: &[(f64, Option<f64>)]) -> Daily {
    Daily::from_points(points.iter().map(|&(t, v)| (day_of(t), v.unwrap_or(NAN))))
}

// ---------- borrowed map {protocol name: value} ----------

struct Key<'a>(Cow<'a, str>);

impl<'de: 'a, 'a> Deserialize<'de> for Key<'a> {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        struct V<'a>(PhantomData<&'a ()>);
        impl<'de: 'a, 'a> Visitor<'de> for V<'a> {
            type Value = Key<'a>;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
                f.write_str("a string")
            }
            fn visit_borrowed_str<E: de::Error>(self, s: &'de str) -> Result<Key<'a>, E> {
                Ok(Key(Cow::Borrowed(s)))
            }
            fn visit_str<E: de::Error>(self, s: &str) -> Result<Key<'a>, E> {
                Ok(Key(Cow::Owned(s.to_owned()))) // names with escape sequences
            }
        }
        d.deserialize_str(V(PhantomData))
    }
}

struct Pairs<'a>(Vec<(Cow<'a, str>, f64)>);

impl<'de: 'a, 'a> Deserialize<'de> for Pairs<'a> {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        struct V<'a>(PhantomData<&'a ()>);
        impl<'de: 'a, 'a> Visitor<'de> for V<'a> {
            type Value = Pairs<'a>;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
                f.write_str("a map of protocol name -> number")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut m: A) -> Result<Pairs<'a>, A::Error> {
                let mut v = Vec::with_capacity(m.size_hint().unwrap_or(256));
                while let Some((k, x)) = m.next_entry::<Key<'a>, Option<f64>>()? {
                    v.push((k.0, x.unwrap_or(NAN)));
                }
                Ok(Pairs(v))
            }
        }
        d.deserialize_map(V(PhantomData))
    }
}

// ---------- overviews ----------

#[derive(Deserialize)]
struct Proto {
    #[serde(default)]
    name: String,
    #[serde(default)]
    category: Option<String>,
}

#[derive(Deserialize)]
struct RawOverview<'a> {
    #[serde(rename = "totalDataChart", default)]
    total: Vec<(f64, Option<f64>)>,
    #[serde(rename = "totalDataChartBreakdown", default, borrow)]
    breakdown: Vec<(f64, Pairs<'a>)>,
    #[serde(default)]
    protocols: Vec<Proto>,
}

pub struct Overview {
    /// `totalDataChart` as published by DefiLlama.
    pub total_daily: Daily,
    /// Per-category daily sums over the breakdown range (absent protocol/day = 0, like pandas `fillna(0)`).
    pub by_cat: BTreeMap<String, Daily>,
    /// Sum of every protocol in the breakdown.
    pub sum: Daily,
    /// Single protocols requested by name.
    pub kept: HashMap<String, Daily>,
}

pub fn load_overview(path: &Path, keep: &[&str]) -> Res<Overview> {
    let text = read(path)?;
    let raw: RawOverview = parse(path, &text)?;

    let total_daily = chart(&raw.total);

    // name -> (category index, kept index)
    let mut cats: Vec<String> = vec!["?".into()];
    let mut cat_ix: HashMap<&str, usize> = HashMap::from([("?", 0)]);
    let mut of_name: HashMap<&str, (usize, Option<usize>)> = HashMap::with_capacity(raw.protocols.len());
    for p in &raw.protocols {
        let c = p.category.as_deref().unwrap_or("?");
        let ci = *cat_ix.entry(c).or_insert_with(|| {
            cats.push(c.to_string());
            cats.len() - 1
        });
        of_name.insert(p.name.as_str(), (ci, keep.iter().position(|k| *k == p.name)));
    }

    let mut by_cat = BTreeMap::new();
    let mut kept = HashMap::new();
    let mut sum = Daily::default();
    if !raw.breakdown.is_empty() {
        let days: Vec<i64> = raw.breakdown.iter().map(|(t, _)| day_of(*t)).collect();
        let start = *days.iter().min().unwrap();
        let n = (*days.iter().max().unwrap() - start + 1) as usize;
        let mut row_of_day = vec![None; n]; // duplicate days: last row wins (pandas dict semantics)
        for (r, d) in days.iter().enumerate() {
            row_of_day[(d - start) as usize] = Some(r);
        }
        let mut mat = vec![vec![0.0; n]; cats.len()];
        let mut tot = vec![0.0; n];
        let mut kv = vec![vec![0.0; n]; keep.len()];
        for (i, row) in row_of_day.iter().enumerate() {
            let Some(r) = row else { continue };
            for (name, x) in &raw.breakdown[*r].1.0 {
                if !x.is_finite() {
                    continue;
                }
                let (ci, ki) = of_name.get(name.as_ref()).copied().unwrap_or((0, None));
                mat[ci][i] += x;
                tot[i] += x;
                if let Some(k) = ki {
                    kv[k][i] += x;
                } else if let Some(k) = keep.iter().position(|k| *k == name) {
                    kv[k][i] += x; // kept protocol missing from the `protocols` list
                }
            }
        }
        for (c, v) in cats.into_iter().zip(mat) {
            if v.iter().any(|x| *x != 0.0) {
                by_cat.insert(c, Daily { start, v });
            }
        }
        for (k, v) in keep.iter().zip(kv) {
            kept.insert(k.to_string(), Daily { start, v });
        }
        sum = Daily { start, v: tot };
    }
    Ok(Overview { total_daily, by_cat, sum, kept })
}

// ---------- stablecoins ----------

#[derive(Deserialize)]
#[serde(untagged)]
enum StrOrNum {
    S(String),
    N(f64),
}

#[derive(Deserialize)]
struct StableRow {
    date: StrOrNum,
    #[serde(rename = "totalCirculatingUSD", default)]
    circ: Option<HashMap<String, Option<f64>>>,
}

/// Stablecoin supply in USD (all pegs summed) per day.
pub fn load_stable(path: &Path) -> Res<Daily> {
    let text = read(path)?;
    let rows: Vec<StableRow> = parse(path, &text)?;
    let mut pts = Vec::with_capacity(rows.len());
    for r in rows {
        let ts = match r.date {
            StrOrNum::N(x) => x,
            StrOrNum::S(s) => s.parse::<f64>().map_err(|e| format!("{}: bad date {s}: {e}", path.display()))?,
        };
        let usd: f64 = r.circ.unwrap_or_default().values().flatten().sum();
        pts.push((day_of(ts), usd));
    }
    Ok(Daily::from_points(pts))
}

// ---------- single-protocol summaries (HIP-3 deployers) ----------

#[derive(Deserialize)]
struct Summary {
    #[serde(rename = "totalDataChart", default)]
    total: Vec<(f64, Option<f64>)>,
}

pub fn load_summary(path: &Path) -> Res<Daily> {
    let text = read(path)?;
    let s: Summary = parse(path, &text)?;
    Ok(chart(&s.total))
}

// ---------- Hyperliquid live snapshot ----------

#[derive(Deserialize)]
pub struct PerpDex {
    pub name: String,
    #[serde(rename = "fullName", default)]
    pub full_name: Option<String>,
}

#[derive(Deserialize)]
struct Asset {
    name: String,
    #[serde(rename = "isDelisted", default)]
    delisted: Option<bool>,
}

#[derive(Deserialize)]
struct Meta {
    universe: Vec<Asset>,
}

#[derive(Deserialize)]
struct Ctx {
    #[serde(rename = "openInterest", default)]
    oi: Option<String>,
    #[serde(rename = "markPx", default)]
    mark: Option<String>,
    #[serde(rename = "dayNtlVlm", default)]
    vol: Option<String>,
    #[serde(default)]
    funding: Option<String>,
}

pub struct Market {
    pub name: String,
    pub oi_usd: f64,
    pub vol24h: f64,
    /// Hourly funding rate annualised (x 24 x 365).
    pub funding_apr: f64,
}

pub fn load_perp_dexs(path: &Path) -> Res<Vec<PerpDex>> {
    let text = read(path)?;
    let v: Vec<Option<PerpDex>> = parse(path, &text)?;
    Ok(v.into_iter().flatten().collect())
}

fn num(s: &Option<String>) -> f64 {
    s.as_deref().and_then(|x| x.parse().ok()).unwrap_or(0.0)
}

/// Active (not delisted) markets of one perp dex from a `metaAndAssetCtxs` response.
pub fn load_markets(path: &Path) -> Res<Vec<Market>> {
    let text = read(path)?;
    let (meta, ctxs): (Meta, Vec<Ctx>) = parse(path, &text)?;
    Ok(meta
        .universe
        .into_iter()
        .zip(ctxs)
        .filter(|(a, _)| !a.delisted.unwrap_or(false))
        .map(|(a, c)| Market {
            name: a.name,
            oi_usd: num(&c.oi) * num(&c.mark),
            vol24h: num(&c.vol),
            funding_apr: num(&c.funding) * 24.0 * 365.0,
        })
        .collect())
}
