"""News at 1d tops and bottoms (Aykut, 6 Dec 2026).

Question: when BTC / S&P 500 made a daily bottom, was the news mostly negative and fear high; at a daily top, was it mostly
positive? If so, the news crowd is on the wrong side at turns (contrarian).

Inputs (all local, git-ignored, data/news/):
  messages.json  one news channel, 14 Aug - 6 Dec 2026: {id, d (unix), t}
  labels.txt     hand labels "id+tags" / "id-tags"; tags c = crypto, m = US stocks / macro, p = price report
                 ("BTC fell below X", liquidations). Unclear or unrelated news has no label and is not used.
  BTC.json, SPX.json, VIX.json, FNG.json  from signals.news.fetch

Price-report news (p) only describes the move that made the pivot, so it is tautological at a pivot; every figure is
given with p and without p. Identical texts are counted once (the bot repeats itself).

  .\\venv\\Scripts\\python.exe -m signals.news.study
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from signals.divergence.swings import zigzag_confirmed

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "news"
REPORT = ROOT / "signals" / "reports" / "haber-tepe-dip.md"
REPORT_JSON = ROOT / "signals" / "reports" / "haber-tepe-dip.json"
NY = ZoneInfo("America/New_York")
MIN_MESSAGES = 3      # fewer messages in a day = bot outage (weekends have 4-6), not a quiet day
WINDOW = (-2, 0)      # news from 2 days before the pivot day through the pivot day (all known by its close)
HORIZONS = (3, 5, 10)
DRAWS = 20000
RNG = np.random.default_rng(7)


# ---------------------------------------------------------------- loading

def load_labels() -> dict[int, tuple[int, str]]:
    out = {}
    for tok in (DATA / "labels.txt").read_text(encoding="utf-8").split():
        m = re.fullmatch(r"(\d+)([+-])([cmp]+)", tok)
        if not m:
            raise ValueError(f"bad label {tok!r}")
        out[int(m.group(1))] = (1 if m.group(2) == "+" else -1, m.group(3))
    return out


def load_prices(name: str) -> tuple[list[date], np.ndarray, np.ndarray, np.ndarray]:
    rows = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
    days = [date.fromisoformat(r["date"]) for r in rows]
    return (days, np.array([r["high"] for r in rows]), np.array([r["low"] for r in rows]),
            np.array([r["close"] for r in rows]))


def norm(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def btc_day(ts: int) -> date:
    return datetime.fromtimestamp(ts, timezone.utc).date()


def spx_day(ts: int, sessions: list[date]) -> date | None:
    """News after the 16:00 New York close belongs to the next session; weekends roll forward."""
    t = datetime.fromtimestamp(ts, NY)
    d = t.date() + (timedelta(days=1) if t.hour >= 16 else timedelta())
    for s in sessions:
        if s >= d:
            return s
    return None


# ---------------------------------------------------------------- daily counts

def daily(messages, labels, asset: str, sessions: list[date]):
    """Per day: total messages (coverage) and +/- counts, with and without price reports."""
    seen, total = set(), defaultdict(int)
    pos, neg, pos_np, neg_np = (defaultdict(int) for _ in range(4))
    for m in sorted(messages, key=lambda m: m["id"]):
        day = btc_day(m["d"]) if asset == "BTC" else spx_day(m["d"], sessions)
        if day is None:
            continue
        total[day] += 1
        key = norm(m["t"])
        if key in seen:
            continue
        seen.add(key)
        lab = labels.get(m["id"])
        if not lab:
            continue
        sign, tags = lab
        if asset == "SPX" and "m" not in tags:
            continue
        (pos if sign > 0 else neg)[day] += 1
        if "p" not in tags:
            (pos_np if sign > 0 else neg_np)[day] += 1
    return total, (pos, neg), (pos_np, neg_np)


def window_counts(days: list[date], i: int, counts) -> tuple[int, int]:
    pos, neg = counts
    lo, hi = WINDOW
    ds = [days[j] for j in range(max(0, i + lo), min(len(days), i + hi + 1))]
    # BTC trades every day; for SPX the sessions are the index, so "2 days before" = 2 sessions before
    return sum(pos[d] for d in ds), sum(neg[d] for d in ds)


def net(p: int, n: int) -> float | None:
    return None if p + n == 0 else (p - n) / (p + n)


# ---------------------------------------------------------------- study per asset

def study(asset: str, thresholds: list[float], messages, labels, fear: dict[date, float], fear_name: str) -> dict:
    days, high, low, close = load_prices(asset)
    total, with_p, no_p = daily(messages, labels, asset, days)
    first, last = btc_day(min(m["d"] for m in messages)), btc_day(max(m["d"] for m in messages))
    # a day counts only if the bot was running on every day of its window
    covered = [i for i, d in enumerate(days) if first + timedelta(days=2) <= d <= last
               and all(total.get(days[j], 0) >= MIN_MESSAGES for j in range(i + WINDOW[0], i + 1))]
    covered_set = set(covered)

    def nets(idx: list[int], counts) -> list[float]:
        out = []
        for i in idx:
            v = net(*window_counts(days, i, counts))
            if v is not None:
                out.append(v)
        return out

    base = {k: nets(covered, c) for k, c in (("all", with_p), ("no_p", no_p))}
    res = {"asset": asset, "covered_days": len(covered), "days": len(days), "first": str(days[covered[0]]),
           "last": str(days[covered[-1]]), "thresholds": {}}
    res["baseline"] = {k: float(np.mean(v)) for k, v in base.items()}
    res["baseline_fear"] = float(np.mean([fear[days[i]] for i in covered if days[i] in fear]))

    for th in thresholds:
        pts = zigzag_confirmed(high, low, th)
        rows = []
        for k, (i, kind, _conf) in enumerate(pts):
            in_window = i in covered_set
            nxt = pts[k + 1][0] if k + 1 < len(pts) else None
            move = None
            if nxt is not None:
                a = high[i] if kind == 1 else low[i]
                b = low[nxt] if kind == 1 else high[nxt]
                move = (b / a - 1) * 100
            p, n = window_counts(days, i, with_p)
            p2, n2 = window_counts(days, i, no_p)
            rows.append({"date": str(days[i]), "kind": "tepe" if kind == 1 else "dip",
                         "price": float(high[i] if kind == 1 else low[i]), "in_window": in_window,
                         "pos": p, "neg": n, "net": net(p, n), "pos_np": p2, "neg_np": n2, "net_np": net(p2, n2),
                         "fear": fear.get(days[i]), "next_move": move, "next_date": str(days[nxt]) if nxt else None})
        used = [r for r in rows if r["in_window"]]
        summary = {}
        for kind in ("dip", "tepe"):
            sel = [r for r in used if r["kind"] == kind]
            s = {"n": len(sel)}
            for key, counts, b in (("net", with_p, base["all"]), ("net_np", no_p, base["no_p"])):
                vals = [r[key] for r in sel if r[key] is not None]
                s[key] = float(np.mean(vals)) if vals else None
                s[key + "_p"] = perm_p(vals, b, low_is_extreme=(kind == "dip")) if vals else None
            fv = [r["fear"] for r in sel if r["fear"] is not None]
            fbase = [fear[days[i]] for i in covered if days[i] in fear]
            s["fear"] = float(np.mean(fv)) if fv else None
            # fear gauges point opposite ways: FNG low = fear, VIX high = fear
            fear_low = fear_name == "FNG"
            s["fear_p"] = perm_p(fv, fbase, low_is_extreme=(kind == "dip") == fear_low) if fv else None
            summary[kind] = s
        res["thresholds"][str(th)] = {"pivots": rows, "summary": summary}

    res["forward"] = forward(days, close, covered, with_p, no_p, fear, fear_name)
    return res


def perm_p(vals: list[float], base: list[float], low_is_extreme: bool) -> float:
    """Share of random same-size day sets (drawn from all covered days) whose mean is at least as extreme."""
    obs, b = float(np.mean(vals)), np.array(base)
    draws = RNG.choice(b, size=(DRAWS, len(vals)), replace=True).mean(axis=1)
    return float(np.mean(draws <= obs) if low_is_extreme else np.mean(draws >= obs))


def forward(days, close, covered, with_p, no_p, fear, fear_name) -> dict:
    """Every covered day: news net of the last 3 days vs the return of the next h days.
    Contrarian = negative correlation (bad news -> price up later)."""
    out = {}
    for key, counts in (("all", with_p), ("no_p", no_p)):
        for h in HORIZONS:
            xs, ys = [], []
            for i in covered:
                if i + h >= len(close):
                    continue
                v = net(*window_counts(days, i, counts))
                if v is None:
                    continue
                xs.append(v)
                ys.append((close[i + h] / close[i] - 1) * 100)
            xs, ys = np.array(xs), np.array(ys)
            r = float(np.corrcoef(xs, ys)[0, 1])
            q = np.quantile(xs, [0.2, 0.8])
            low_q, high_q = ys[xs <= q[0]], ys[xs >= q[1]]
            # day-level returns overlap, so the shuffle keeps the return series and moves the news in blocks of h
            null = []
            for _ in range(2000):
                shift = RNG.integers(h, len(xs) - h)
                null.append(np.corrcoef(np.roll(xs, shift), ys)[0, 1])
            out[f"{key}_{h}"] = {"n": len(xs), "corr": r, "p_contrarian": float(np.mean(np.array(null) <= r)),
                                 "worst_news_ret": float(low_q.mean()), "best_news_ret": float(high_q.mean()),
                                 "all_ret": float(ys.mean())}
    for h in HORIZONS:
        xs, ys = [], []
        for i in covered:
            if i + h < len(close) and days[i] in fear:
                xs.append(fear[days[i]])
                ys.append((close[i + h] / close[i] - 1) * 100)
        xs, ys = np.array(xs), np.array(ys)
        q = np.quantile(xs, [0.2, 0.8])
        scared = ys[xs <= q[0]] if fear_name == "FNG" else ys[xs >= q[1]]
        calm = ys[xs >= q[1]] if fear_name == "FNG" else ys[xs <= q[0]]
        out[f"fear_{h}"] = {"n": len(xs), "corr": float(np.corrcoef(xs, ys)[0, 1]), "scared_ret": float(scared.mean()),
                            "calm_ret": float(calm.mean()), "all_ret": float(ys.mean())}
    return out


# ---------------------------------------------------------------- report

def fmt(v, d=2, pct=False):
    if v is None:
        return "-"
    return f"{v:+.{d}f}" if not pct else f"{v:+.1f}%"


def report(results: list[dict], coverage: dict) -> str:
    L = ["# Haberler 1d tepe ve diplerde ters mi? (BTC, S&P 500)", "",
         "*6 Aralık 2026. Kod: `signals/news/study.py`; veri `data/news/` (git dışı). Haber metni repoya kopyalanmadı.*", "",
         "## Yöntem", "",
         "- **Haberler:** tek haber kanalı, 14 Ağu – 6 Ara 2026, 2.561 mesaj. Her mesaj elle etiketlendi: **+** olumlu, "
         "**−** olumsuz; belirsiz ve ilgisiz olanlar (listeleme, dedikodu, yapay zekâ sohbeti) etiketsiz bırakıldı ve kullanılmadı.",
         "- **Etiket türleri:** `c` kripto, `m` ABD hisse/makro, `p` fiyat haberi (\"BTC 50.000'in altına düştü\", tasfiyeler). "
         "BTC için c + m, S&P için yalnız m sayıldı.",
         "- **Fiyat haberi totolojik:** dipte \"düştü\" haberi zaten hareketin kendisi. Bu yüzden her sonuç **p dahil** ve **p hariç** verildi; "
         "asıl kanıt p hariç olandır.",
         "- **Aynı metin bir kez sayıldı** (bot tekrarları). Botun kapalı olduğu günler (günde < 3 mesaj: 26 Eyl – 1 Eki, 18–25 Eki civarı) "
         "ve öncesindeki 2 gün dışarıda.",
         f"- **Pencere:** tepe/dip günü ve önceki 2 gün (S&P'de 2 seans; 16:00 NY sonrası haber ertesi seansa). "
         "Haber skoru = (olumlu − olumsuz) / (olumlu + olumsuz), −1 … +1.",
         "- **Tepe/dip:** yüzde zigzag, 1d. BTC %10 (Aykut'un 1d eşiği) ve %8; S&P %3 (oynaklığa göre: günlük aralık medyanı BTC %2,74, S&P %0,86).",
         "- **Korku:** BTC için Kripto Fear & Greed (0 = aşırı korku), S&P için VIX (yüksek = korku).",
         f"- **Kontrol:** aynı sayıda rastgele gün (kapsanan günlerden, {DRAWS:,} çekiliş). p = rastgele günlerin en az bu kadar uç çıkma oranı.",
         "- **Sonra ne oldu:** her gün için son 3 günün haber skoru ile sonraki 3/5/10 günün getirisi. "
         "Ters (contrarian) ise korelasyon eksi olmalı. Kontrol: haber serisini kaydırarak (blok) 2.000 deneme.", "",
         "## Sonuç (6 Ara çalıştırması; veri değişirse yeniden okunmalı)", "",
         "1. **BTC tepe/diplerinde haber ve korku ters taraftaydı, ama örnek çok küçük.** %10 zigzagda 2 dip + 2 tepe: dipte haber skoru "
         "−0,49 (bütün günler −0,02; p 0,03), tepede +0,53 (p 0,01). Fiyat haberleri çıkarılınca fark zayıflıyor: dip −0,20 (p 0,18), "
         "tepe +0,32 (p 0,07). Diplerde Fear & Greed ortalaması 10,5 (bütün günler 45; p 0,02). Tepelerde açgözlülük yok (40,5): "
         "23 Kas tepesi düşüş içindeki bir tepki, korku 11'deydi. %8 zigzagda (4 dip, 4 tepe) aynı yön, daha zayıf.",
         "2. **S&P'de haber ayırt etmiyor, korku ediyor.** Bu kanalda ABD haberleri hemen her gün olumsuz (ortalama −0,48); tepe ve diplerde "
         "farklı değil. Diplerde VIX 27,5, bütün günler 18,4 (p < 0,001). Tepelerde VIX düşük değil (20,1).",
         "3. **Sinyal olarak (\"kötü haber → al\") tutmadı.** Her gün için haber skoru sonraki getiriyle BTC'de **artı** ilişkili "
         "(5 günde +0,15…+0,20): bu 4 ayda kötü haberden sonra fiyat daha da düştü (BTC 87 bin → 41 bin düşüş trendi). "
         "BTC'de en korkulu %20 günden sonraki 10 gün −%11, en sakinlerden sonra ≈ 0. S&P'de yüksek VIX'ten sonra 5 gün +%1,2 (hafif ters), 10 günde kayboluyor.",
         "4. **Ne kanıtlandı, ne kanıtlanmadı:** gerçekleşmiş bir dipte haberin olumsuz ve korkunun yüksek olduğu (geriye bakınca) "
         "BTC'de görülüyor, S&P'de yalnız korku için. O anda \"dip bu\" demeye yetmiyor: 91 günün 8'inde haber ≤ −0,3 ve "
         "Fear & Greed ≤ 15 birlikteydi; 2'si dibin kendisi, 4'ü dibin bir gün öncesi/sonrası, 14–15 Kas ise erkendi "
         "(15 Kas kapanışı 65.310 $, dip 21 Kas'ta 55.127 $, %16 daha aşağıda). Ters hareketin ispatı için en az 1–2 yıllık "
         "etiketli haber ve trendi farklı dönemler gerekir.",
         "5. **Sınırlar:** 4 ay, BTC'de 4–8, S&P'de 7 tepe/dip; tek kanal; etiketler tek kişinin (Claude) elle verdiği; "
         "bot kesintileri; dönem büyük ölçüde tek yönlü (BTC düşüş).", ""]
    for res in results:
        a = res["asset"]
        L += [f"## {a}", "",
              f"Kapsanan gün: {res['covered_days']} ({res['first']} – {res['last']}). "
              f"Bütün günlerin ortalama haber skoru: p dahil {fmt(res['baseline']['all'])}, p hariç {fmt(res['baseline']['no_p'])}; "
              f"ortalama korku {res['baseline_fear']:.1f}.", ""]
        for th, block in res["thresholds"].items():
            L += [f"### Zigzag %{th}", "",
                  "| Tarih | Tür | Fiyat | + / − | Skor | + / − (p hariç) | Skor (p hariç) | Korku | Sonraki hareket |",
                  "|---|---|---|---|---|---|---|---|---|"]
            for r in block["pivots"]:
                if not r["in_window"]:
                    if r["date"] >= res["first"] or (r["next_date"] and r["next_date"] >= res["first"]):
                        L.append(f"| {r['date']} | {r['kind']} | {r['price']:,.0f} | kapsam dışı | | | | | {fmt(r['next_move'], pct=True)} |")
                    continue
                fear = "-" if r["fear"] is None else f"{r['fear']:.0f}" if a == "BTC" else f"{r['fear']:.1f}"
                L.append(f"| {r['date']} | {r['kind']} | {r['price']:,.0f} | {r['pos']} / {r['neg']} | {fmt(r['net'])} | "
                         f"{r['pos_np']} / {r['neg_np']} | {fmt(r['net_np'])} | {fear} | {fmt(r['next_move'], pct=True)} |")
            L += ["", "| | n | Skor (p dahil) | p | Skor (p hariç) | p | Korku | p |", "|---|---|---|---|---|---|---|---|"]
            for kind in ("dip", "tepe"):
                s = block["summary"][kind]
                L.append(f"| {kind} | {s['n']} | {fmt(s['net'])} | {fmt(s['net_p'], 3) if s['net_p'] is not None else '-'} | "
                         f"{fmt(s['net_np'])} | {fmt(s['net_np_p'], 3) if s['net_np_p'] is not None else '-'} | "
                         f"{'-' if s['fear'] is None else round(s['fear'], 1)} | "
                         f"{fmt(s['fear_p'], 3) if s['fear_p'] is not None else '-'} |")
            L.append("")
        f = res["forward"]
        L += ["### Haberden sonra fiyat (her gün)", "",
              "| Ufuk | Haber | n | Korelasyon | p (ters) | En kötü %20 haber → getiri | En iyi %20 haber → getiri | Bütün günler |",
              "|---|---|---|---|---|---|---|---|"]
        for h in HORIZONS:
            for key, name in (("all", "p dahil"), ("no_p", "p hariç")):
                x = f[f"{key}_{h}"]
                L.append(f"| {h} gün | {name} | {x['n']} | {x['corr']:+.2f} | {x['p_contrarian']:.3f} | "
                         f"{x['worst_news_ret']:+.2f}% | {x['best_news_ret']:+.2f}% | {x['all_ret']:+.2f}% |")
        L += ["", "| Ufuk | n | Korku–getiri korelasyonu | En korkulu %20 → getiri | En sakin %20 → getiri | Bütün günler |",
              "|---|---|---|---|---|---|"]
        for h in HORIZONS:
            x = f[f"fear_{h}"]
            L.append(f"| {h} gün | {x['n']} | {x['corr']:+.2f} | {x['scared_ret']:+.2f}% | {x['calm_ret']:+.2f}% | {x['all_ret']:+.2f}% |")
        L.append("")
    L += ["## Kapsam", "", "Günlük mesaj sayısı (UTC), bot kesintileri:", "",
          ", ".join(f"{d}: {n}" for d, n in coverage.items() if n < MIN_MESSAGES) or "-", ""]
    return "\n".join(L)


def main() -> None:
    messages = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))
    labels = load_labels()
    fng = {date.fromisoformat(r["date"]): float(r["value"]) for r in json.loads((DATA / "FNG.json").read_text(encoding="utf-8"))}
    vix = {date.fromisoformat(r["date"]): float(r["close"]) for r in json.loads((DATA / "VIX.json").read_text(encoding="utf-8"))}
    results = [study("BTC", [10, 8], messages, labels, fng, "FNG"),
               study("SPX", [3], messages, labels, vix, "VIX")]
    per_day = defaultdict(int)
    for m in messages:
        per_day[btc_day(m["d"])] += 1
    d0, d1 = min(per_day), max(per_day)
    coverage = {}
    d = d0
    while d <= d1:
        coverage[str(d)] = per_day.get(d, 0)
        d += timedelta(days=1)
    REPORT.write_text(report(results, coverage), encoding="utf-8")
    REPORT_JSON.write_text(json.dumps({"labels": len(labels), "results": results}, indent=1, default=str), encoding="utf-8")
    print(f"labels {len(labels)}  ->  {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
