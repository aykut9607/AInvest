"""Fear at weekly tops and bottoms (Aykut, 7 Dec 2026).

The question: at weekly bottoms (accumulation zones) was the market fearful, and at weekly tops (distribution zones)
was it calm or greedy? The aim is educational: price tends to move against the crowd's mood, so buying because
"everyone is calm and price keeps rising" (FOMO) is risky. This is not a trading signal.

Data
  S&P 500 + VIX : Yahoo daily since 1990 (signals/news/fetch.py long), VIX high = fear
  BTC + FNG     : Binance BTCUSDT daily since 2017-08 (local archive) and the crypto Fear & Greed index since
                  2018-02 (0 = extreme fear, 100 = extreme greed)
  zones         : signals/news/zones.py on weekly candles (S&P 5 % and 10 % swings, BTC 20 % and 30 %)

Fear score: each week's average gauge ranked against the previous 52 weeks only (what was known then); 100 = the most
fearful week of the past year, 0 = the calmest. Ranking against the past year removes the slow change in levels (VIX
in 2008 vs 2017).

Tests: the zone calendar is shifted circularly in time (all shifts, zone lengths and spacing kept) and the same number
is recomputed; p = share of shifts at least as extreme as the real calendar.

  .\\venv\\Scripts\\python.exe -m signals.news.fear_study
"""

from __future__ import annotations

import csv
import json
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from signals.news.zones import Zone, zones

ROOT = Path(__file__).resolve().parents[2]
NEWS = ROOT / "data" / "news"
LONG = NEWS / "long"
BTC_CSV = ROOT / "data" / "raw" / "binance" / "BTCUSDT" / "1d.csv"
REPORT = ROOT / "signals" / "reports" / "korku-tepe-dip.md"
REPORT_JSON = ROOT / "signals" / "reports" / "korku-tepe-dip.json"
LOOKBACK = 52          # weeks of history a fear score is ranked against
HIGH, LOW = 80, 20     # fear score >= HIGH = fearful week, <= LOW = calm / greedy week
NEAR = 8               # local baseline: ordinary weeks within this many weeks of a zone
RECENT = date(2023, 11, 27)   # start of the news study window ("last 3 years")
HORIZONS = (4, 13, 26)  # forward weeks for the "what happened next" table
BUCKETS = ((0, 20, "0–20 (en sakin / açgözlü)"), (20, 40, "20–40"), (40, 60, "40–60"), (60, 80, "60–80"),
           (80, 101, "80–100 (en korkulu)"))
SETS = {"SPX": {"gauge": "VIX", "high_is_fear": True, "thresholds": (5.0, 10.0)},
        "BTC": {"gauge": "FNG", "high_is_fear": False, "thresholds": (20.0, 30.0)}}


# ---------------------------------------------------------------- data

def build_btc_long() -> None:
    """BTC daily for the fear study: local spot archive, then the news window's perp days after it ends."""
    rows = []
    with BTC_CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({"date": r["open_time"][:10], "open": float(r["open"]), "high": float(r["high"]),
                         "low": float(r["low"]), "close": float(r["close"])})
    last = rows[-1]["date"]
    rows += [r for r in json.loads((NEWS / "BTC.json").read_text(encoding="utf-8")) if r["date"] > last]
    LONG.mkdir(parents=True, exist_ok=True)
    (LONG / "BTC.json").write_text(json.dumps(rows), encoding="utf-8")


def gauge_weekly(name: str) -> pd.Series:
    path = NEWS / "FNG.json" if name == "FNG" else LONG / f"{name}.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    key = "value" if name == "FNG" else "close"
    s = pd.Series({pd.Timestamp(r["date"]): float(r[key]) for r in rows}).sort_index()
    return s.resample("W-SUN").mean().dropna()


def weekly_close(asset: str) -> pd.Series:
    rows = json.loads((LONG / f"{asset}.json").read_text(encoding="utf-8"))
    s = pd.Series({pd.Timestamp(r["date"]): float(r["close"]) for r in rows}).sort_index()
    return s.resample("W-SUN").last().dropna()


def fear_score(g: pd.Series, high_is_fear: bool) -> pd.Series:
    """Share of the previous LOOKBACK weeks that were calmer than this week, 0-100."""
    v = g.to_numpy()
    out = np.full(len(v), np.nan)
    for i in range(LOOKBACK, len(v)):
        past = v[i - LOOKBACK:i]
        calmer = (past < v[i]) if high_is_fear else (past > v[i])
        out[i] = calmer.mean() * 100
    return pd.Series(out, index=g.index)


# ---------------------------------------------------------------- statistics

def zone_mask(index: pd.DatetimeIndex, zs: list[Zone]) -> np.ndarray:
    """1 = dip week, 2 = tepe week, 0 = other; index = W-SUN week ends."""
    ends = {d.date(): i for i, d in enumerate(index)}
    m = np.zeros(len(index), dtype=int)
    for z in zs:
        d = z.start + timedelta(days=6)
        while d <= z.end:
            if d in ends:
                m[ends[d]] = 1 if z.kind == "dip" else 2
            d += timedelta(days=7)
    return m


def zone_runs(m: np.ndarray) -> list[tuple[int, int, int]]:
    """(kind, first, last) runs of a mask (for shifted calendars)."""
    runs, i = [], 0
    while i < len(m):
        if m[i]:
            j = i
            while j + 1 < len(m) and m[j + 1] == m[i]:
                j += 1
            runs.append((m[i], i, j))
            i = j + 1
        else:
            i += 1
    return runs


def calendar_stats(score: np.ndarray, m: np.ndarray) -> dict:
    ok = ~np.isnan(score)
    out = {k: float(np.mean(score[ok & (m == c)])) if (ok & (m == c)).any() else math.nan
           for k, c in (("dip", 1), ("tepe", 2), ("dışı", 0))}
    runs = [(k, a, b) for k, a, b in zone_runs(m) if ok[a:b + 1].any()]
    dips = [np.nanmax(score[a:b + 1]) for k, a, b in runs if k == 1]
    tops = [np.nanmin(score[a:b + 1]) for k, a, b in runs if k == 2]
    out["dip_high"] = float(np.mean([x >= HIGH for x in dips])) if dips else math.nan
    out["tepe_low"] = float(np.mean([x <= LOW for x in tops])) if tops else math.nan
    return out


def shift_test(score: np.ndarray, m: np.ndarray) -> dict:
    real = calendar_stats(score, m)
    sh = [calendar_stats(score, np.roll(m, k)) for k in range(1, len(m))]
    n = 1 + len(sh)
    return {"real": real, "shifts": len(sh),
            "p_dip_mean": (1 + sum(s["dip"] - s["dışı"] >= real["dip"] - real["dışı"] for s in sh)) / n,
            "p_tepe_mean": (1 + sum(s["tepe"] - s["dışı"] <= real["tepe"] - real["dışı"] for s in sh)) / n,
            "p_dip_high": (1 + sum(s["dip_high"] >= real["dip_high"] for s in sh)) / n,
            "p_tepe_low": (1 + sum(s["tepe_low"] >= real["tepe_low"] for s in sh)) / n,
            "p_gap": (1 + sum(s["dip"] - s["tepe"] >= real["dip"] - real["tepe"] for s in sh)) / n,
            "base_dip_high": float(np.nanmean([s["dip_high"] for s in sh])),
            "base_tepe_low": float(np.nanmean([s["tepe_low"] for s in sh]))}


def forward_table(close: pd.Series, score: pd.Series, m: np.ndarray) -> list[dict]:
    """For weeks in each fear bucket: what the price did next (descriptive; overlapping windows, no p)."""
    c = close.reindex(score.index).to_numpy()
    s = score.to_numpy()
    rows = []
    for lo, hi, label in BUCKETS:
        idx = [i for i in range(len(s)) if not math.isnan(s[i]) and lo <= s[i] < hi and i + max(HORIZONS) < len(s)]
        r = {"bucket": label, "weeks": len(idx), "in_top": float(np.mean([m[i] == 2 for i in idx])) if idx else math.nan,
             "in_dip": float(np.mean([m[i] == 1 for i in idx])) if idx else math.nan}
        for h in HORIZONS:
            rets = np.array([c[i + h] / c[i] - 1 for i in idx])
            r[f"med_{h}"] = float(np.median(rets)) if idx else math.nan
            r[f"up_{h}"] = float(np.mean(rets > 0)) if idx else math.nan
        dd = [np.min(c[i + 1:i + 14]) / c[i] - 1 for i in idx]
        r["dd_13"] = float(np.median(dd)) if idx else math.nan
        r["dd10_13"] = float(np.mean([x <= -0.10 for x in dd])) if idx else math.nan
        rows.append(r)
    return rows


def sign_p(k: int, n: int) -> float:
    """One-sided exact sign test: P(X >= k), X ~ Binomial(n, 1/2)."""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n if n else math.nan


def flip_p(d: np.ndarray, rounds: int = 200_000) -> float:
    """One-sided paired randomization test on the mean difference (signs flipped at random)."""
    if len(d) == 0:
        return math.nan
    rng = np.random.default_rng(7)
    signs = rng.choice((-1.0, 1.0), size=(rounds, len(d)))
    sims = (signs * np.abs(d)).mean(axis=1)
    return float((1 + np.sum(sims >= d.mean())) / (1 + rounds))


def local_compare(zs: list[Zone], g: pd.Series, m: np.ndarray, high_is_fear: bool, since: date | None = None,
                  side: str = "both") -> dict:
    """Each zone's mean gauge against its own surroundings: ordinary weeks within NEAR weeks before and after.

    diff is oriented so that a positive value means "more fear in the zone than around it". Dips are expected
    positive, tops negative (calmer). Per kind: share of zones in the expected direction (sign test) and mean
    difference (sign-flip test). The zone mean is used, not its most extreme week, so tops are not pushed to calm.
    side "before" uses only the weeks before the zone (the run-up, known at the time), "after" only the weeks after
    (partly mechanical: a fall after a top lifts fear)."""
    ends = {d.date(): i for i, d in enumerate(g.index)}
    v = g.to_numpy()
    rows = []
    for z in zs:
        if since and z.end < since:
            continue
        pos = []
        d = z.start + timedelta(days=6)
        while d <= z.end:
            if d in ends:
                pos.append(ends[d])
            d += timedelta(days=7)
        if not pos:
            continue
        a, b = min(pos), max(pos)
        lo = max(0, a - NEAR) if side != "after" else b + 1
        hi = min(len(v), b + NEAR + 1) if side != "before" else a
        near = [i for i in range(lo, min(hi, len(v))) if m[i] == 0]
        if len(near) < 3:
            continue
        zone_v, near_v = float(np.mean(v[pos])), float(np.mean(v[near]))
        diff = (zone_v - near_v) if high_is_fear else (near_v - zone_v)
        rows.append({"kind": z.kind, "start": z.start.isoformat(), "end": z.end.isoformat(),
                     "zone": zone_v, "near": near_v, "diff": diff})
    out = {"rows": rows}
    for kind, want in (("dip", 1), ("tepe", -1)):
        d = np.array([r["diff"] * want for r in rows if r["kind"] == kind])
        k = int(np.sum(d > 0))
        out[kind] = {"n": len(d), "expected": k, "share": k / len(d) if len(d) else math.nan,
                     "mean_diff": float(d.mean() * want) if len(d) else math.nan,
                     "median_diff": float(np.median(d) * want) if len(d) else math.nan,
                     "p_sign": sign_p(k, len(d)), "p_flip": flip_p(d)}
    return out


def per_zone(zs: list[Zone], g: pd.Series, score: pd.Series) -> list[dict]:
    out = []
    for z in zs:
        sel = (score.index.date >= z.start + timedelta(days=6)) & (score.index.date <= z.end)
        sc, gv = score[sel].dropna(), g.reindex(score.index)[sel].dropna()
        if sc.empty:
            continue
        out.append({"kind": z.kind, "start": z.start.isoformat(), "end": z.end.isoformat(), "weeks": z.weeks,
                    "extreme": z.extreme, "next_move": z.next_move,
                    "score": float(sc.max() if z.kind == "dip" else sc.min()),
                    "gauge": float(gv.max() if (z.kind == "dip") == (g.name == "VIX") else gv.min())})
    return out


def study(asset: str) -> dict:
    cfg = SETS[asset]
    g = gauge_weekly(cfg["gauge"])
    g.name = cfg["gauge"]
    close = weekly_close(asset)
    idx = g.index.intersection(close.index)
    g, close = g[idx], close[idx]
    score = fear_score(g, cfg["high_is_fear"])
    first = score.dropna().index[0].date()
    res = {"asset": asset, "gauge": cfg["gauge"], "first": first.isoformat(), "last": idx[-1].date().isoformat(),
           "weeks": int(score.notna().sum()), "by_threshold": {}}
    for th in cfg["thresholds"]:
        zs = [z for z in zones(asset, LONG, th) if z.end >= first]
        m = zone_mask(idx, zs)
        gl = {k: float(g[(m == c) & score.notna().to_numpy()].mean()) for k, c in (("dip", 1), ("tepe", 2), ("dışı", 0))}
        res["by_threshold"][str(th)] = {
            "zones": {"dip": sum(z.kind == "dip" for z in zs), "tepe": sum(z.kind == "tepe" for z in zs)},
            "test": shift_test(score.to_numpy(), m), "gauge_level": gl,
            "forward": forward_table(close, score, m), "per_zone": per_zone(zs, g, score),
            "local": local_compare(zs, g, m, cfg["high_is_fear"]),
            "local_3y": local_compare(zs, g, m, cfg["high_is_fear"], RECENT),
            "local_before": local_compare(zs, g, m, cfg["high_is_fear"], side="before"),
            "local_after": local_compare(zs, g, m, cfg["high_is_fear"], side="after"),
            "local_3y_before": local_compare(zs, g, m, cfg["high_is_fear"], RECENT, "before")}
    return res


# ---------------------------------------------------------------- report

def pct(v, d=0):
    return "—" if v is None or (isinstance(v, float) and math.isnan(v)) else f"%{v * 100:.{d}f}".replace(".", ",")


def sgn_pct(v, d=1):
    return "—" if v is None or math.isnan(v) else (f"{v * 100:+.{d}f}".replace(".", ",") + "%")


def num(v, d=1):
    return "—" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.{d}f}".replace(".", ",")


def p_text(p):
    return f"{p:.3f}".replace(".", ",") if p >= 0.001 else "< 0,001"


def verdict(p):
    return "anlamlı" if p < 0.05 else ("sınırda" if p < 0.10 else "anlamlı değil")


def thousands(v):
    return f"{v:,.0f}".replace(",", ".")


def report(results: list[dict]) -> str:
    name = {"SPX": "S&P 500", "BTC": "Bitcoin"}
    gauge = {"VIX": "VIX (yüksek = korku)", "FNG": "Kripto Korku-Açgözlülük endeksi (0 = aşırı korku, 100 = aşırı açgözlülük)"}
    L = ["# Fiyatın tepe ve diplerinde piyasanın korkusu: VIX ve Kripto Korku-Açgözlülük endeksi", "",
         f"*Kod: `signals/news/fear_study.py` · S&P 500 + VIX {results[0]['first'][:4]}–{results[0]['last'][:4]}, "
         f"BTC + Korku-Açgözlülük {results[1]['first'][:4]}–{results[1]['last'][:4]}*", "",
         "> **Bu bir alım-satım sinyali değildir.** Amaç, fiyatın haftalık tepe ve diplerinde piyasanın ruh halini "
         "göstermek ve kullanıcıyı korku ya da FOMO (kaçırma korkusu) ile karar vermeye karşı uyarmaktır. Soru: dipler "
         "korkunun en yüksek olduğu haftalarda, tepeler piyasanın en rahat olduğu haftalarda mı oluşuyor?", "",
         "## Özet", "",
         f"Korku puanı: haftanın korku değeri, önceki {LOOKBACK} haftaya göre sıralandı (100 = son bir yılın en korkulu "
         "haftası, 0 = en sakini). \"Rastgele\" = aynı bölgeler zamanda kaydırılınca beklenen.", "",
         "| Piyasa, salınım | Bölge (dip / tepe) | Dipte korku zirvesi (puan ≥ 80) | rastgele | p | Tepede en sakin "
         "(puan ≤ 20) | rastgele | p | Ort. korku puanı dip / tepe / diğer | Ort. gösterge dip / tepe / diğer |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        for th, b in r["by_threshold"].items():
            t, rr, gl = b["test"], b["test"]["real"], b["gauge_level"]
            L.append(f"| {name[r['asset']]} %{float(th):.0f} | {b['zones']['dip']} / {b['zones']['tepe']} | "
                     f"**{pct(rr['dip_high'])}** | {pct(t['base_dip_high'])} | {p_text(t['p_dip_high'])} | "
                     f"{pct(rr['tepe_low'])} | {pct(t['base_tepe_low'])} | {p_text(t['p_tepe_low'])} | "
                     f"{num(rr['dip'], 0)} / {num(rr['tepe'], 0)} / {num(rr['dışı'], 0)} | "
                     f"{r['gauge']} {num(gl['dip'])} / {num(gl['tepe'])} / {num(gl['dışı'])} |")
    spx, btc = results[0]["by_threshold"], results[1]["by_threshold"]
    s10, s5 = spx["10.0"], spx["5.0"]
    b20, b30 = btc["20.0"], btc["30.0"]
    fs, fb = s5["forward"], b20["forward"]
    L += ["", "**Ne gösteriyor:**", "",
          f"1. **Dipler korkuda oluşuyor (güçlü, anlamlı).** S&P 500'ün büyük düzeltmelerinde (%10) diplerin "
          f"{pct(s10['test']['real']['dip_high'])}'ü, son bir yılın en korkulu %20'lik haftalarına denk geldi; rastgele "
          f"beklenen {pct(s10['test']['base_dip_high'])} (p {p_text(s10['test']['p_dip_high'])}). Dip haftalarında "
          f"ortalama VIX {num(s10['gauge_level']['dip'])}, diğer haftalarda {num(s10['gauge_level']['dışı'])}. BTC'de "
          f"%30'luk diplerin {pct(b30['test']['real']['dip_high'])}'ı (rastgele {pct(b30['test']['base_dip_high'])}, p "
          f"{p_text(b30['test']['p_dip_high'])}); dipte Korku-Açgözlülük ortalaması {num(b30['gauge_level']['dip'])}.",
          f"2. **Fiyat ve korku ters yönde.** Tepe haftalarında korku, dip haftalarına göre çok düşük: S&P'de VIX tepede "
          f"{num(s10['gauge_level']['tepe'])}, dipte {num(s10['gauge_level']['dip'])}; BTC'de endeks tepede "
          f"{num(b30['gauge_level']['tepe'])} (açgözlülüğe yakın), dipte {num(b30['gauge_level']['dip'])} (korku). "
          f"Dip ile tepe arasındaki korku puanı farkı anlamlı (p: S&P {p_text(s10['test']['p_gap'])}, BTC "
          f"{p_text(b30['test']['p_gap'])}).",
          f"3. **Tepeler kendi çevresinden biraz daha sakin, ama uç bir sakinlik yok.** Her tepe kendi önceki "
          f"{NEAR} haftasıyla karşılaştırılınca S&P'de tepelerin {pct(s5['local_before']['tepe']['share'])}'inde VIX "
          f"daha düşük (p {p_text(s5['local_before']['tepe']['p_sign'])}), ama fark küçük: medyan "
          f"{num(s5['local_before']['tepe']['median_diff'])} VIX puanı. BTC'de tepelerin "
          f"{pct(b20['local_before']['tepe']['share'])}'ı öncesinden daha açgözlü (medyan "
          f"{num(b20['local_before']['tepe']['median_diff'])} puan, p {p_text(b20['local_before']['tepe']['p_sign'])}). "
          f"Son bir yıla göre \"en sakin %20\"ye düşen tepe payı ise rastgeleden yüksek değil (S&P "
          f"{pct(s10['test']['real']['tepe_low'])}, rastgele {pct(s10['test']['base_tepe_low'])}). Yani tepede piyasa "
          f"öncesine göre biraz rahatlıyor ama göstergeyi uç bir sakinliğe götürmüyor; korku göstergesi tepeyi "
          f"önceden yüksek sesle haber vermiyor.",
          f"4. **Sakin dönemde almak tek başına kötü değil.** S&P'de en sakin haftalardan sonra 26 haftalık medyan "
          f"getiri {sgn_pct(fs[0]['med_26'])}, en korkulu haftalardan sonra {sgn_pct(fs[-1]['med_26'])}; BTC'de sırasıyla "
          f"{sgn_pct(fb[0]['med_26'])} ve {sgn_pct(fb[-1]['med_26'])} (yükseliş trendi sürüyor). Fakat en sakin "
          f"haftaların S&P'de {pct(fs[0]['in_top'])}'i, BTC'de {pct(fb[0]['in_top'])}'u bir tepe bölgesinin içindeydi; "
          f"en korkulu haftalarda bu pay {pct(fs[-1]['in_top'])} / {pct(fb[-1]['in_top'])}.", "",
          "**Kullanıcı için ders:**", "",
          "- **Korkunun zirvesinde panikle satmayın.** Dipler tarihsel olarak tam da herkesin en çok korktuğu "
          "haftalarda oluştu.",
          "- **Herkes rahat ve iyimserken bunu güvence sanmayın (FOMO).** Tepeler, korku göstergesinin hiçbir uyarı "
          "vermediği sakin haftalarda oluşuyor. Fiyat hızla yükseldiği için \"kaçırıyorum\" diye plansız alım yapmak, "
          "tepe bölgesinde alım yapma riskini taşır; alım kararı korkuya ya da coşkuya değil plana ve risk sınırına "
          "dayanmalı.",
          "- **Korku endeksi tek başına zamanlama aracı değildir.** Korku zirvelerinin bir kısmı daha büyük düşüşün "
          "ortasındaydı (aşağıdaki \"13 hafta içinde ≥%10 düşüş\" sütunu), sakinlik de tek başına \"sat\" demek değildir.", "",
          "## Her bölge kendi çevresiyle", "",
          f"Soru: bir tepe (dip) haftasında korku, **aynı dönemin** komşu haftalarından düşük (yüksek) mü? Her bölgenin "
          f"ortalama gösterge değeri, önceki ve/veya sonraki {NEAR} sıradan haftanın ortalamasıyla karşılaştırıldı. "
          "\"Beklenen yönde\" = dipte daha korkulu, tepede daha sakin. p (işaret): bölgelerin beklenen yönde olma payı "
          "yazı-tura olsaydı bu kadar yüksek çıkma olasılığı. p (fark): ortalama farkın işaretler rastgele çevrilince bu "
          "kadar büyük çıkma olasılığı. **Öncesi** o gün bilinen haftalardır; **sonrası** kısmen mekaniktir (tepeden "
          "sonra düşüş korkuyu artırır, dipten sonra yükseliş azaltır).", "",
          "| Piyasa, salınım | Dönem | Karşılaştırma | Bölge | Sayı | Beklenen yönde | Ortalama fark | Medyan fark | "
          "p (işaret) | p (fark) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        unit = "VIX puanı" if r["gauge"] == "VIX" else "endeks puanı"
        for th, b in r["by_threshold"].items():
            for key, period, side in (("local", "hepsi", "önce + sonra"), ("local_before", "hepsi", "yalnız önce"),
                                      ("local_after", "hepsi", "yalnız sonra"), ("local_3y", "son 3 yıl", "önce + sonra"),
                                      ("local_3y_before", "son 3 yıl", "yalnız önce")):
                for kind, lab in (("dip", "Dip"), ("tepe", "Tepe")):
                    x = b[key][kind]
                    if not x["n"]:
                        continue
                    L.append(f"| {name[r['asset']]} %{float(th):.0f} | {period} | {side} | {lab} | {x['n']} | "
                             f"{pct(x['share'])} | {num(x['mean_diff'])} | {num(x['median_diff'])} | "
                             f"{p_text(x['p_sign'])} | {p_text(x['p_flip'])} |")
    L += ["", "Fark = bölge − çevre, gösterge biriminde (VIX puanı; BTC için Korku-Açgözlülük puanı, işareti korku "
          "yönüne çevrildi: eksi = daha sakin / açgözlü). Son 3 yıl = 27.11.2023'ten sonra biten bölgeler (haber "
          "çalışmasıyla aynı dönem); sayı az olduğu için p'ler zayıf.", "",
          "## Yöntem", "",
          "- **Tepe ve dip bölgeleri.** Haftalık mumlarda yüzdelik zigzag ile dönüş noktaları bulundu. Bölge tek bir mum "
          "değil: dönüş haftasının çevresinde kapanışın uca bir medyan haftalık aralık kadar yakın kaldığı ardışık "
          "haftalar (tepede dağıtım, dipte birikim). İki eşikle bakıldı: S&P 500 %5 (her düzeltme) ve %10 (büyük "
          "düzeltmeler), BTC %20 ve %30.",
          f"- **Korku puanı.** Her haftanın ortalama korku değeri, yalnız **önceki {LOOKBACK} haftayla** karşılaştırıldı: "
          "100 = son bir yılın en korkulu haftası, 0 = en sakin haftası. Böylece o gün bilinen bilgiyle ölçülür ve "
          "VIX'in yıllar içindeki seviye farkı (2008 ile 2017) karşılaştırmayı bozmaz.",
          f"- **Dip ölçüsü:** bölgedeki en korkulu hafta ≥ {HIGH} mü? **Tepe ölçüsü:** bölgedeki en sakin hafta ≤ {LOW} mü?",
          "- **Anlamlılık.** Bütün bölge takvimi zamanda haftalarca kaydırılıp (dairesel, bütün kaydırmalar) aynı oranlar "
          "yeniden hesaplandı. \"Rastgele beklenen\" bu kaydırmaların ortalaması; p, kaydırmaların kaçta birinin gerçek "
          "takvim kadar uç sonuç verdiği.",
          "- **Sonrası tablosu.** Haftalar korku puanına göre beşe ayrıldı; her grupta fiyatın sonraki 4 / 13 / 26 "
          "haftası. Pencereler üst üste bindiği için bu tablo betimleyicidir, p verilmez.", ""]
    for r in results:
        L += [f"## {name[r['asset']]} ({gauge[r['gauge']]})", "",
              f"Veri: {r['first']} – {r['last']}, {r['weeks']} hafta (ilk {LOOKBACK} hafta korku puanı için kullanıldı).", ""]
        for th, b in r["by_threshold"].items():
            t, rr, gl = b["test"], b["test"]["real"], b["gauge_level"]
            L += [f"### %{float(th):.0f} salınımlar ({b['zones']['dip']} dip, {b['zones']['tepe']} tepe bölgesi)", "",
                  "| Ölçü | Gerçek | Rastgele beklenen | p |", "|---|---|---|---|",
                  f"| Dipte korku puanı ≥ {HIGH} olan bölge payı | {pct(rr['dip_high'])} | {pct(t['base_dip_high'])} | "
                  f"{p_text(t['p_dip_high'])} |",
                  f"| Tepede korku puanı ≤ {LOW} olan bölge payı | {pct(rr['tepe_low'])} | {pct(t['base_tepe_low'])} | "
                  f"{p_text(t['p_tepe_low'])} |",
                  f"| Ortalama korku puanı, dip haftaları (diğer: {num(rr['dışı'], 0)}) | {num(rr['dip'], 0)} | — | "
                  f"{p_text(t['p_dip_mean'])} |",
                  f"| Ortalama korku puanı, tepe haftaları | {num(rr['tepe'], 0)} | — | {p_text(t['p_tepe_mean'])} |",
                  f"| Ortalama {r['gauge']} (dip / tepe / diğer) | {num(gl['dip'])} / {num(gl['tepe'])} / "
                  f"{num(gl['dışı'])} | — | — |", "",
                  "**Korkuya göre sonrası** (o haftanın kapanışında alım yapılsaydı):", "",
                  "| Korku puanı | Hafta | Tepe bölgesinde | Dip bölgesinde | 4 hf medyan | 13 hf medyan | 26 hf medyan | "
                  "26 hf sonra yukarıda | 13 hf içinde medyan en derin düşüş | 13 hf içinde ≥%10 düşüş |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
            for f in b["forward"]:
                L.append(f"| {f['bucket']} | {f['weeks']} | {pct(f['in_top'])} | {pct(f['in_dip'])} | {sgn_pct(f['med_4'])} | "
                         f"{sgn_pct(f['med_13'])} | {sgn_pct(f['med_26'])} | {pct(f['up_26'])} | {sgn_pct(f['dd_13'])} | "
                         f"{pct(f['dd10_13'])} |")
            L.append("")
        th = str(SETS[r["asset"]]["thresholds"][-1])
        L += [f"### Bölge bölge (%{float(th):.0f} salınımlar)", "",
              f"| Bölge | Tarih | Uç fiyat | Sonraki hareket | {r['gauge']} (en uç) | Korku puanı |", "|---|---|---|---|---|---|"]
        for z in r["by_threshold"][th]["per_zone"]:
            L.append(f"| {'Dip' if z['kind'] == 'dip' else 'Tepe'} | {z['start']} – {z['end']} | {thousands(z['extreme'])} | "
                     f"{sgn_pct(None if z['next_move'] is None else z['next_move'] / 100)} | {num(z['gauge'])} | "
                     f"{num(z['score'], 0)} |")
        L.append("")
    L += ["## Sınırlar", "",
          "- **Bölgeler geriye bakarak çizildi.** Bir haftanın tepe ya da dip olduğu ancak sonraki düşüş/yükselişle "
          "belli olur. Korku puanı ise yalnız geçmiş veriyle hesaplandı; yani \"dipte korku yüksekti\" o gün bilinebilirdi, "
          "\"burası dip\" bilinemezdi.",
          "- **Korku zirvesi her zaman dip değildir.** Korku puanı yüksek haftaların bir kısmı daha büyük düşüşün "
          "ortasındaydı (2008, 2020 Mart başı, 2022). Sonrası tablosundaki \"13 hafta içinde ≥%10 düşüş\" sütunu bunu gösterir.",
          "- **BTC verisi kısa.** Kripto Korku-Açgözlülük endeksi 2018'den beri var; bölge sayısı az, sonuç S&P'ye göre "
          "daha belirsiz.",
          "- **VIX bir S&P 500 opsiyon ölçüsüdür;** kripto için kendi endeksi kullanıldı. İkisi aynı şeyi ölçmez.", ""]
    return "\n".join(L)


def main() -> None:
    build_btc_long()
    results = [study(a) for a in ("SPX", "BTC")]
    REPORT.write_text(report(results), encoding="utf-8")
    REPORT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    for r in results:
        for th, b in r["by_threshold"].items():
            t = b["test"]
            print(r["asset"], th, b["zones"], {k: round(v, 3) for k, v in t["real"].items()},
                  "base", round(t["base_dip_high"], 3), round(t["base_tepe_low"], 3),
                  "p", round(t["p_dip_high"], 4), round(t["p_tepe_low"], 4), round(t["p_dip_mean"], 4), round(t["p_tepe_mean"], 4))


if __name__ == "__main__":
    main()
