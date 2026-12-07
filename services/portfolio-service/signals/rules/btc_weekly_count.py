r"""BTC weekly-degree Elliott count, 21 Nov 2022 low (15,476 Binance spot) -> 6 Oct 2025 high (126,200), searched, not drawn by eye.

Every 0-1-2-3-4-5 placement over the daily swing points (ATR x 3 zigzag) is tried. Each label must be the extreme of its own
stretch (1 = the highest high between 0 and 2, and so on). Hard rules (E-01 to E-04, E-03 = 3 is not the shortest) are
applied first, then the Fibonacci guidelines (E-10 to E-15) are scored, in both the arithmetic and the log scale (E-G7: one scale
per count, never mixed). The same search runs for the corrective reading: an impulse that ended earlier, with 126,200 as
the B of an expanded flat.

  .\venv\Scripts\python.exe -m signals.rules.btc_weekly_count    -> signals/reports/btc-haftalik-elliott.md + .html
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import pandas as pd

from signals.sources.ev_elliott import candles
from signals.sources.m4_visuals import spot_frame
from signals.structure.pivots import HIGH, LOW
from signals.structure.zigzag import zigzag

REPORTS = Path(__file__).resolve().parents[1] / "reports"
TOL = 0.03
MIN_WEEKS = 6          # weekly degree: every wave lasts at least this many weekly candles (E-G3, one degree per count)


def near(r: float, targets: list[float]) -> tuple[float, float]:
    """(best target, relative distance)."""
    t = min(targets, key=lambda x: abs(r / x - 1))
    return t, abs(r / t - 1)


def in_range(r: float, lo: float, hi: float) -> float:
    return 0.0 if lo * (1 - TOL) <= r <= hi * (1 + TOL) else min(abs(r / lo - 1), abs(r / hi - 1))


def score(p: list[float], t: list[pd.Timestamp], log: bool) -> dict:
    """Guideline checks for an up impulse p[0..5] (prices), one scale."""
    f = (lambda x: math.log(x)) if log else (lambda x: x)
    v = [f(x) for x in p]
    w1, w2, w3, w4, w5 = v[1] - v[0], v[1] - v[2], v[3] - v[2], v[3] - v[4], v[5] - v[4]
    r2, r4, e3, e5_1, e5_3, e5_03 = w2 / w1, w4 / w3, w3 / w1, w5 / w1, w5 / w3, w5 / (v[3] - v[0])
    longest = max((w1, "1"), (w3, "3"), (w5, "5"))[1]
    checks = []
    d2 = in_range(r2, 0.382, 0.618)
    checks.append(("E-10 2 = 0,382–0,618 × 1", r2, "0,382–0,618", d2))
    d4 = in_range(r4, 0.236, 0.382)
    checks.append(("E-12 4 = 0,236–0,382 × 3", r4, "0,236–0,382", d4))
    if longest == "3":
        t3, d3 = near(e3, [1.618, 2.618])
        checks.append(("E-11 3 = 1,618 (2,618) × 1", e3, t3, d3))
        a, da = near(e5_1, [0.618, 1.0])
        b, db = near(e5_3, [0.618])
        checks.append(("E-13 5 = 1 (0,618) × 1 ya da 0,618 × 3", e5_1 if da <= db else e5_3, a if da <= db else b, min(da, db)))
    elif longest == "5":
        t3, d3 = near(w3 / w1, [1.0])
        checks.append(("E-14 5 uzarsa [3] ≈ [1]", w3 / w1, 1.0, d3))
        a, da = near(e5_03, [1.0, 1.618])
        b, db = near(e5_1, [1.618])
        checks.append(("E-14 5 = 1,618 × (0→3) ya da 1,618 × 1", e5_03 if da <= db else e5_1, a if da <= db else b, min(da, db)))
    else:
        t3, d3 = near(w5 / w3, [1.0])
        checks.append(("E-14 1 uzarsa [5] ≈ [3]", w5 / w3, 1.0, d3))
    weeks2, weeks4 = (t[2] - t[1]).days / 7, (t[4] - t[3]).days / 7
    alt = weeks4 >= 1.5 * weeks2 or weeks2 >= 1.5 * weeks4 or (r2 >= 0.5) != (r4 >= 0.5)
    hits = sum(d <= TOL for *_, d in checks)
    return {"checks": checks, "hits": hits, "dist": sum(min(d, 1) for *_, d in checks), "longest": longest,
            "alt": alt, "weeks2": weeks2, "weeks4": weeks4, "r2": r2, "r4": r4}


def hard(p: list[float], log: bool) -> list[str]:
    f = (lambda x: math.log(x)) if log else (lambda x: x)
    v = [f(x) for x in p]
    w1, w3, w5 = v[1] - v[0], v[3] - v[2], v[5] - v[4]
    bad = []
    if v[2] <= v[0]:
        bad.append("E-01")
    if v[3] <= v[1]:
        bad.append("E-02")
    if w3 < w1 and w3 < w5:
        bad.append("E-03")
    if v[4] <= v[1]:
        bad.append("E-04")
    return bad


def search(D: pd.DataFrame, pts, start: pd.Timestamp, end: pd.Timestamp) -> list[dict]:
    """All placements 0 = low at `start`, 5 = high at `end`; each label the extreme of its stretch."""
    hi_c = [s for s in pts if s.kind == HIGH and start < D.index[s.index] < end]
    lo_c = [s for s in pts if s.kind == LOW and start < D.index[s.index] < end]
    i0, i5 = D.index.get_loc(start), D.index.get_loc(end)
    H, L = D.high.to_numpy(), D.low.to_numpy()
    out = []
    for a, b, c, d in itertools.product(hi_c, lo_c, hi_c, lo_c):
        idx = [i0, a.index, b.index, c.index, d.index, i5]
        if idx != sorted(idx) or len(set(idx)) < 6:
            continue
        if H[a.index] < H[i0:b.index + 1].max() or L[b.index] > L[a.index:c.index + 1].min():
            continue
        if H[c.index] < H[b.index:d.index + 1].max() or L[d.index] > L[c.index:i5 + 1].min():
            continue
        p = [L[i0], H[a.index], L[b.index], H[c.index], L[d.index], H[i5]]
        t = [D.index[i] for i in idx]
        if min((t[k + 1] - t[k]).days for k in range(5)) < 7 * MIN_WEEKS:
            continue
        for log in (False, True):
            if hard(p, log):
                continue
            s = score(p, t, log)
            out.append({"p": p, "t": t, "log": log, **s})
    return sorted(out, key=lambda r: (-r["hits"], -int(r["alt"]), r["dist"]))


def fmt(r: dict) -> str:
    labels = " · ".join(f"{k} {x:,.0f} ({d.date()})" for k, x, d in zip("012345", r["p"], r["t"]))
    rows = [f"**{'log' if r['log'] else 'aritmetik'} ölçek** — {labels}", "",
            "| kılavuz | ölçülen | hedef | sapma |", "|---|---|---|---|"]
    rows += [f"| {n} | {x:.3f} | {t} | %{100 * d:.1f} {'✓' if d <= TOL else ''} |" for n, x, t, d in r["checks"]]
    rows += ["", f"En uzun dalga {r['longest']}. Alternasyon (süre/derinlik): 2 = {r['weeks2']:.0f} hafta, 4 = {r['weeks4']:.0f} hafta → "
             f"{'var' if r['alt'] else 'zayıf'}. Kılavuza ±%3 içinde uyan: {r['hits']} / {len(r['checks'])}.", ""]
    return "\n".join(rows)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    D = spot_frame("1d")
    D = D[D.index >= "2022-11-01"]
    pts = zigzag(candles(D), 3.0)
    t0, t5 = D.low.idxmin(), D[D.index <= "2025-12-31"].high.idxmax()
    res = search(D, pts, t0, t5)
    top = [r for r in res if not r["log"]][:4] + [r for r in res if r["log"]][:4]
    lines = ["# BTC haftalık Elliott sayımı: 21.11.2022 dibi → 06.10.2025 tepesi (aranarak)", "",
             " ".join(__doc__.strip().split("\n\n")[1].split()), "",
             f"Veri: Binance BTCUSDT spot günlük. 0 = {D.low.min():,.0f} ({t0.date()}), son = {D.high.max():,.0f} ({t5.date()}). "
             f"Kesin kurallardan geçen yerleşim (iki ölçek ayrı): {len(res)}.", "", "## İtki olarak en uyumlu yerleşimler (önce aritmetik 4, sonra log 4)", ""]
    for r in top:
        lines.append(fmt(r))
    # corrective reading: impulse ends at the highest high before the 74,508 low, then A = 74,508, B = 126,200
    a_low = D[(D.index > "2025-01-01") & (D.index < "2025-06-01")].low.idxmin()
    top5 = D[D.index < a_low].high.idxmax()
    alt_all = search(D, pts, t0, top5)
    alt = [r for r in alt_all if not r["log"]][:2] + [r for r in alt_all if r["log"]][:2]
    A = math.log(D.high[top5] / D.low[a_low]), D.high[top5] - D.low[a_low]
    B = math.log(D.high.max() / D.low[a_low]), D.high.max() - D.low[a_low]
    lines += ["## Düzeltme okuması: itki daha önce bitti, 126.200 genişleyen yassının B'si", "",
              f"5 = {D.high[top5]:,.0f} ({top5.date()}), A = {D.low[a_low]:,.0f} ({a_low.date()}), B = {D.high.max():,.0f}. "
              f"B / A: aritmetik {B[1] / A[1]:.2f}, log {B[0] / A[0]:.2f} (E-42: yassıda B = A'nın %90–138'i).", ""]
    for r in alt:
        lines.append(fmt(r))
    (REPORTS / "btc-haftalik-elliott.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    json.dump({"top": [{**r, "t": [str(x.date()) for x in r["t"]], "checks": [list(c) for c in r["checks"]]} for r in top + alt]},
              open(REPORTS / "btc-haftalik-elliott.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    print("\n".join(lines))
    draw(D)


# --- drawing: the main count (arithmetic) and the alternative (log), weekly candles of our own data -------------------------

MAIN = [  # (label, date, price, "up" for a top / "down" for a bottom, big = main degree)
    ("0", "2022-11-21", 15476, "down", True), ("1", "2023-04-14", 31000, "up", True),
    ("a", "2023-06-15", 24800, "down", False), ("b", "2023-07-13", 31804, "up", False), ("2 (c)", "2023-09-11", 24901, "down", True),
    ("i", "2024-01-11", 48969, "up", False), ("ii", "2024-01-23", 38555, "down", False), ("iii", "2024-03-14", 73777, "up", False),
    ("iv", "2024-08-05", 49000, "down", False), ("3 (v)", "2025-01-20", 109588, "up", True),
    ("a", "2025-02-28", 78259, "down", False), ("b", "2025-03-02", 95000, "up", False), ("4 (c)", "2025-04-07", 74508, "down", True),
    ("i", "2025-05-22", 111980, "up", False), ("ii", "2025-06-22", 98200, "down", False), ("iii", "2025-08-14", 124474, "up", False),
    ("iv", "2025-09-01", 107255, "down", False), ("5 (v)", "2025-10-06", 126200, "up", True),
]
ALT = [("0", "2022-11-21", 15476, "down", True), ("1", "2023-07-13", 31804, "up", True), ("2", "2023-09-11", 24901, "down", True),
       ("3", "2024-03-14", 73777, "up", True), ("4", "2024-08-05", 49000, "down", True), ("i", "2025-01-20", 109588, "up", False),
       ("ii", "2025-04-07", 74508, "down", False), ("iii", "2025-08-14", 124474, "up", False), ("iv", "2025-09-01", 107255, "down", False),
       ("5 (v)", "2025-10-06", 126200, "up", True)]


def weekly(D: pd.DataFrame) -> pd.DataFrame:
    return D.resample("W-MON", label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()


def fib_lines(log: bool, a: float, b: float, ratios: list[float], i0: int, i1: int, css: str, name: str, base: float | None = None):
    """Retracement of the move a -> b (base None) or extension of |b - a| from `base`, in the chosen scale."""
    f, g = (math.log, math.exp) if log else ((lambda x: x), (lambda x: x))
    out = []
    for r in ratios:
        v = g(f(b) - r * (f(b) - f(a))) if base is None else g(f(base) + r * (f(b) - f(a)))
        out.append((i0, v, i1, v, css, f"{name} {r:g} · {v:,.0f}"))
    return out


def draw(D: pd.DataFrame) -> None:
    from signals.rules.chart import CHART_CSS, Overlay, candle_svg
    from signals.rules.elliott_draw import page, section

    Wk = weekly(D)
    cs = candles(Wk)
    at = lambda d: int(Wk.index.searchsorted(pd.Timestamp(d, tz=Wk.index.tz), side="right") - 1)   # noqa: E731
    stop = at("2025-10-27")
    size = (1100, 560)

    def labels(count) -> Overlay:
        o = Overlay()
        pts = [(at(d), p) for _, d, p, _, big in count if big]
        for (i0, p0), (i1, p1) in zip(pts, pts[1:]):
            o.lines.append((i0, p0, i1, p1, "lblue", ""))
        for lab, d, p, where, big in count:
            o.marks.append((at(d), p, lab if big else f"({lab})", where))
        return o

    P = {lab: (at(d), p) for lab, d, p, _, big in MAIN if big}
    o = labels(MAIN)
    o.lines += fib_lines(False, 15476, 31000, [0.382], P["1"][0], P["2 (c)"][0] + 6, "lgray", "2 geri")
    o.lines += fib_lines(False, 24901, 109588, [0.236, 0.382, 0.5], P["3 (v)"][0], P["4 (c)"][0] + 6, "lgray", "4 geri")
    target = fib_lines(False, 24901, 109588, [0.618], P["4 (c)"][0], P["5 (v)"][0] + 3, "lamber", "5 hedefi 0,618 × [3]", base=74508)[0]
    o.lines += [(at("2024-08-26"), target[1], P["5 (v)"][0] + 3, target[3], "lamber", ""),
                (at("2024-08-26"), target[1], at("2024-09-02"), target[3], "lamber", target[5])]
    o.lines += [(at("2025-05-22"), 111980, at("2025-08-14"), 124474, "lamber", ""),
                (at("2025-06-22"), 98200, at("2025-09-01"), 107255, "lamber", "")]
    main_svg = candle_svg(cs[:stop + 1], o, 0, log=False, date="%m.%y", size=size)

    o2 = labels(ALT)
    A = {lab: (at(d), p) for lab, d, p, _, big in ALT if big}
    o2.lines += fib_lines(True, 15476, 31804, [0.382, 0.5, 0.618], A["1"][0], A["2"][0] + 6, "lgray", "2 geri (log)")
    o2.lines += fib_lines(True, 24901, 73777, [0.236, 0.382], A["3"][0], A["4"][0] + 6, "lgray", "4 geri (log)")
    o2.lines += fib_lines(True, 15476, 31804, [1.618], A["2"][0], A["3"][0] + 3, "lamber", "3 = [1] × (log)", base=24901)
    alt_svg = candle_svg(cs[:stop + 1], o2, 0, log=True, date="%m.%y", size=size)

    o3 = labels([c for c in MAIN if c[4]])
    o3.lines += fib_lines(False, 15476, 126200, [0.382, 0.5], P["5 (v)"][0], len(cs) - 1, "lgray", "tümü geri")
    o3.lines += [(P["5 (v)"][0], 57773, len(cs) - 1, 57773, "lgray", ""),
                 (P["5 (v)"][0], 56611, len(cs) - 1, 56611, "lamber", "0,618 aritm. 57.773 · 0,382 log 56.611")]
    low_after = Wk.low[stop:].min()
    o3.marks.append((int(Wk.low[stop:].to_numpy().argmin()) + stop, low_after, f"{low_after:,.0f}", "down"))
    after_svg = candle_svg(cs, o3, 0, log=False, date="%m.%y", size=size)

    def fig(title, svg, note):
        return f'<figure class="card wide"><h3>{title}</h3>{svg}<p class="note">{note}</p></figure>'

    body = section("Ana sayım: 126.200 = 5. dalganın sonu (aritmetik ölçek)", [fig(
        "BTC haftalık · (1)-(2)-(3)-(4)-(5), iç dalgalar parantezde",
        main_svg,
        "1 = 15.476 → 31.000 (içi beşli). 2 = kaçan yassı 31.000 → 24.800 → 31.804 → 24.901, 1'in 0,393'ü (✓ 0,382). "
        "3 = 24.901 → 109.588, uzayan dalga (5,5 × [1]); içi (i) 48.969 (ii) 38.555 (iii) 73.777 (iv) 49.000 (v) 109.588, "
        "kurallar geçiyor ama (iv) (i)'nin tepesini yalnız 31 $ ile geçmiyor. 4 = zigzag 109.588 → 78.259 → 95.000 → 74.508; "
        "3'ün 0,414'ü (0,382'ye yakın, %8 dışarıda), C = 0,65 × A; eski 73.777 tepesinin (iii) hemen üstünde bitti. "
        "5 = 74.508 → 126.200 = 0,610 × [3] (hedef 126.845, sapma %0,5 ✓). Alternasyon: 2 yatay yassı 21 hafta, 4 sert zigzag 11 hafta ✓. "
        "Zayıf nokta: 5'in içi itki değil ((iv) 107.255, (i) 111.980'in alanına giriyor); dalga boyları daralıyor (37,5k > 26,3k > 18,9k) "
        "ama turuncu 1-3 ve 2-4 çizgileri belirgin yakınsamıyor; yani diyagonal kesin değil. "
        "Videonun dönüş uyarısıyla (E-19): haftalık RSI 3'ün tepesinde 68,4, 5'in tepesinde en çok 64,3 → fiyat yeni tepe, RSI düşük tepe "
        "(negatif uyumsuzluk ✓); 3 günlükte 5'in içinde (i) 72,8 → (v) 62,5. Kanal (E-80: 2-4 çizgisi, paraleli 3'ten): 5, kanal üstünün "
        "(131.972) %4,4 altında bitti.")])
    body += section("Alternatif: aynı tepe, log ölçek", [fig(
        "BTC haftalık · log ölçek",
        alt_svg,
        "1 = 31.804, 2 = 24.901 (log 0,34; 0,382'ye %11 uzak), 3 = 73.777 (log 1,51 × [1]; 1,618'e %7 uzak), "
        "4 = 49.000 (log 0,377 ✓), 5 = 49.000 → 126.200 (içinde 109.588 / 74.508). Aritmetik ölçekte bu sayım zayıf: "
        "4, 3'ün 0,51'i ve 5, 3'ten uzun (E-14: 5 uzarsa [1] ≈ [3] olmalı, burada [3] = 3 × [1]). "
        "Alternasyon da zayıf: 2 ve 4'ün ikisi de 21 haftalık yatay düzeltme.")])
    body += section("Sayımdan sonra ne oldu (sayıma dahil değil, kontrol)", [fig(
        "Tepeden sonra: bütün itkinin geri alınması",
        after_svg,
        f"Tamamlanmış bir beşliden sonra beklenen, bütün itkinin düzeltilmesi ve çoğunlukla küçük dereceli 4'ün bölgesine iniş. "
        f"126.200'den {low_after:,.0f}'a inildi: aritmetik {(126200 - low_after) / (126200 - 15476):.3f}, log "
        f"{math.log(126200 / low_after) / math.log(126200 / 15476):.3f} geri alma; 4. dalganın (74.508) ve 3'ün (iv)'ünün (49.000) altına inildi.")])
    # the decline after the top, daily candles: zigzag A-B-C, C in five; targets in both scales
    Dd = D[D.index >= "2025-09-15"]
    dc = candles(Dd)
    ad = lambda d: int(Dd.index.searchsorted(pd.Timestamp(d, tz=Dd.index.tz), side="right") - 1)   # noqa: E731
    dec = [("5 / 0", "2025-10-06", 126200, "up", True), ("(i)", "2025-10-10", 102000, "down", False),
           ("(ii)", "2025-10-27", 116400, "up", False), ("(iii)", "2026-02-06", 60000, "down", False),
           ("(iv)", "2026-05-06", 82850, "up", False), ("A (v)", "2026-07-01", 57800, "down", True),
           ("B", "2026-09-21", 87396, "up", True), ("1", "2026-11-04", 75690, "down", False), ("2", "2026-11-04", 81188, "up", False),
           ("3", "2026-11-21", 55130, "down", False), ("4", "2026-11-23", 64603, "up", False), ("C / 5?", "2026-12-04", 42000, "down", True)]
    o4 = Overlay()
    big = [(ad(d), p) for _, d, p, _, b in dec if b]
    for (i0, p0), (i1, p1) in zip(big, big[1:]):
        o4.lines.append((i0, p0, i1, p1, "lblue", ""))
    for lab, d, p, where, b in dec:
        if lab not in ("1", "2"):
            o4.marks.append((ad(d), p, lab, where))
    i_b = ad("2026-09-21")
    o4.boxes.append((i_b, 39171, len(dc) + 2, 41796, "zgreen"))
    o4.boxes.append((i_b, 34500, len(dc) + 2, 37112, "zred"))
    o4.lines += [(i_b - 60, 41796, i_b - 20, 41796, "lamber", "Z = W (aritm.) 41.796"),
                 (i_b - 60, 45938, i_b - 20, 45938, "lgray", "ilk teyit 45.938"),
                 (i_b - 60, 52762, i_b - 20, 52762, "lgray", "güçlü teyit 52.762")]
    dec_svg = candle_svg(dc, o4, 0, log=True, date="%m.%y", size=size)
    body += section("126.200'den düşüş: dip nerede olabilir (günlük, log ölçek)", [fig(
        "Güncel (5 Ara 2026): C'nin son dalgası 42.000'e (perp 41.690) indi",
        dec_svg,
        "A = 126.200 → 57.800 (içi beşli), B = 87.396 (A'nın 0,433'ü). C, 87.396'dan beşli: 1 = 75.690, 2 = 81.188, 3 = 55.130, "
        "4 = 64.603 → 61.500 arası 10 günlük yatay bölge (2 sert, 4 yatay: alternasyon ✓), 5 = 61.500 → 42.000. "
        "Ölçüler: 5 = 0,614 × (0→3) (✓ 0,618), C = 0,67 × A aritmetik ve 0,95 × A log. Bir önceki tahminin 52,9–57,8k bölgesi tutmadı; "
        "o tabloda bulunan W-X-Y-X-Z okumasındaki 'Z = W aritmetik 41.796' tuttu (perp dibi 41.690, fark %0,3). "
        "Yeşil bölge 39.171–41.796, son dip adayı: Z = W (41.796), (v) = 0,618 × (i) (39.359), C = A log (40.028), "
        "haftalık naked POC (22 Oca 2024 haftası, 39.988), bütün boğanın aritmetik 0,786 geri alması (39.171). "
        "5'in 1 saatlik içi henüz tam beşli görünmüyor (45.938 tepkisi alt 4 olabilir): 42.000 dip değilse bu bölgede bir dip daha beklenir. "
        "Teyit: önce 45.938 (son tepkinin tepesi), sonra 52.762 (5'in içindeki 4) üstünde kapanış. Kırmızı bölge 34.500–37.112, yeşil kırılırsa: "
        "bütün boğanın log 0,618'i (34.500), aylık naked POC Kasım 2023 (37.112), boğadaki 3'ün (ii)'si (38.555). "
        "Ayı alternatifi: 126.200 → 57.800 = 1, 87.396 = 2, şimdi 3. Bu okumada tepki 4 olur, ardından 40k'nın altında 5 gelir.")])
    lead = ("Binance BTCUSDT spot, haftalık mumlar (günlükten). Sayım göz kararı değil: olası bütün yerleşimler arandı, kesin kurallar "
            "(E-01…E-04) önce, sonra Fibonacci kılavuzları ±%3 ile. Arama sonuçları: <code>signals/reports/btc-haftalik-elliott.md</code>. "
            "Mavi = ana derece, parantez = alt derece, gri = Fibonacci geri alma/uzatma, turuncu = hedef ve diyagonal çizgileri. "
            "Not: 126.200'ün tarihi 6 Ekim 2025; dip Binance'te 15.476 (başka borsalarda 15.443).")
    html_out = page("BTC haftalık Elliott sayımı (2022 dibi → 126.200)", body, lead).replace("</style>", CHART_CSS + "</style>")
    (Path(__file__).resolve().parent / "btc-weekly-elliott.html").write_text(html_out, encoding="utf-8")


if __name__ == "__main__":
    main()
