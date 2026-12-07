r"""M4 / M5 backtests, family 1: the scalp fib game (M4-14, M4-24, M4-38, M4-27 / M4-30 / M4-K1, M5-18 / M5-23).

Setup (as drawn on m4-visuals.html): on frame F (15m, 1h, 4h) a pivot low L (5 / 5) and the next pivot high H within 40 candles, no lower low
in between, leg H - L >= 3 ATR(14). The leg may be used only after H is confirmed (5 candles later; no look-ahead). M4's levels, 0 = L,
1 = H: STOP -0.412, SFP -0.112, RELONG 0.212, Scalp TP1 0.722, TP1 0.902, TP2 1.236, TP3 1.618, Market Sell 1.952. Shorts mirror it.
A setup dies before entry when price makes a new extreme beyond H (a new leg) or after 120 candles of F.

Entries (all with the stop at -0.412):
  relong   limit at RELONG 0.212 (M4-14, his first limit)
  relong+sfp half at 0.212, half at SFP -0.112 (M4-14 / M4-24 / M4-38); 1R = the full position stopped from the planned average
  confirm  touch of the relong zone, then the first close back beyond 0.212 on the frame below (15m leg -> 5m, 1h -> 15m, 4h -> 1h),
           entry at that close (M4-27 / M4-30 / M4-K1: reaction, not the first touch)
  golden   limit at the golden pocket (0.64 retracement = 0.36 here) - the alternative M5-18 says is worse than relong

Exits, two plans:
  M4 plan  10 % Scalp TP1, 20 % TP1, 30 % TP2, 20 % TP3, 20 % Market Sell; stop to break-even once TP1 is hit (M4-18, M4-R13, M4-R15)
  our plan 30 % at 1.5R, 30 % 3R, 20 % 5R, 20 % 8R; stop to entry after the first, then to the previous target (v1 "uzak plan")
R systems:
  M4  fee 0.05 % per side inside the risk (size so that the stop incl. fees = 1R; net R = (gross % - 0.10) / (stop % + 0.10)),
      break-even = entry + fees, and his minimum reward filter: the whole plan's net R if every target is hit must be >= 1.5 (M4-R5..R9)
  ours fee 0.11 % round trip taken off R (R = stop distance), stop exactly to entry
Fills and exits on 5m candles: a limit fills at its price; in one candle the stop is checked before any target; a gap through the stop
exits at the open. After the fill a trade lives at most 200 candles of F, then closes at the close.
Success is reported apart from R: "TP1" = M4's TP1 (0.902) reached before the stop; "win" = net R > 0.

  .\venv\Scripts\python.exe -m signals.sources.m4_rules      -> signals/reports/m4.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.sources.m4_visuals import atr, pivots

REPORT = Path(__file__).resolve().parents[1] / "reports" / "m4.md"
LV = {"STOP": -0.412, "SFP": -0.112, "RELONG": 0.212, "GOLDEN": 0.36, "STP1": 0.722, "TP1": 0.902, "TP2": 1.236, "TP3": 1.618, "MS": 1.952}
M4_PLAN = (("STP1", 0.10), ("TP1", 0.20), ("TP2", 0.30), ("TP3", 0.20), ("MS", 0.20))
OUR_PLAN = ((1.5, 0.30), (3.0, 0.30), (5.0, 0.20), (8.0, 0.20))
FRAMES = {"15m": 15, "1h": 60, "4h": 240}
LOWER = {"15m": "5m", "1h": "15m", "4h": "1h"}
FEE_M4, FEE_OURS = 0.05, 0.11          # % per side (M4) / % round trip (ours)
MIN_PLAN_R = 1.5


def setups(F: pd.DataFrame) -> list[dict]:
    """Long and short legs on frame F with the candle from which each may be used."""
    hi, lo, a = F.high.to_numpy(), F.low.to_numpy(), atr(F)
    out = []
    for side in (1, -1):
        p0 = pivots(lo, 5, True) if side == 1 else pivots(hi, 5, False)          # the 0 (low for long)
        p1 = pivots(hi, 5, False) if side == 1 else pivots(lo, 5, True)          # the 1 (reaction high for long)
        ones = np.flatnonzero(p1)
        for i in np.flatnonzero(p0):
            ks = ones[(ones > i) & (ones <= i + 40)]
            if not len(ks):
                continue
            k = ks[0]
            zero, one = (lo[i], hi[k]) if side == 1 else (hi[i], lo[k])
            seg = lo[i:k + 1].min() if side == 1 else hi[i:k + 1].max()
            if (seg < zero if side == 1 else seg > zero) or abs(one - zero) < 3 * a[i]:
                continue
            out.append({"side": side, "zero": zero, "one": one, "k": k, "ready": k + 6, "t0": F.index[i]})
    return out


def level(s: dict, r: float) -> float:
    return s["zero"] + r * (s["one"] - s["zero"])


class Bars:
    """5m arrays and the 5m index of each frame candle's open."""

    def __init__(self, b: pd.DataFrame):
        self.t = b.index
        self.o, self.h, self.l, self.c = (b[x].to_numpy() for x in ("open", "high", "low", "close"))

    def at(self, ts) -> int:
        return int(self.t.searchsorted(ts))


def entry_fill(B: Bars, s: dict, F: pd.DataFrame, variant: str, lowers: dict, fname: str) -> dict | None:
    """Where and at what price the entry fills (two fills for relong+sfp), or None."""
    side = s["side"]
    if s["ready"] >= len(F):
        return None
    j0 = B.at(F.index[s["ready"]])
    j_end = B.at(F.index[min(len(F) - 1, s["ready"] + 120)])
    stop = level(s, LV["STOP"])
    seen = F.iloc[s["k"] + 1:s["ready"]]          # before the leg is known, price may already have gone deep: then the game is missed
    deep = level(s, LV["GOLDEN" if variant == "golden" else "RELONG"])
    if len(seen) and ((seen.low.min() <= deep) if side == 1 else (seen.high.max() >= deep)):
        return None
    beyond = lambda j: (B.h[j] > s["one"]) if side == 1 else (B.l[j] < s["one"])          # noqa: E731  new extreme: leg replaced
    reach = lambda j, p: (B.l[j] <= p) if side == 1 else (B.h[j] >= p)          # noqa: E731
    if variant in ("relong", "golden", "relong+sfp"):
        p = level(s, LV["GOLDEN" if variant == "golden" else "RELONG"])
        for j in range(j0, j_end):
            if reach(j, p):
                fills = [(j, p)]
                if variant == "relong+sfp":
                    p2 = level(s, LV["SFP"])
                    fills.append(p2)          # placeholder: the second limit is resolved during management
                return {"j": j, "fills": fills, "stop": stop}
            if beyond(j):
                return None
        return None
    # confirm: touch of the relong zone, then a close of the lower frame back beyond 0.212
    L = lowers[LOWER[fname]]
    p = level(s, LV["RELONG"])
    touched = None
    for j in range(j0, j_end):
        if touched is None:
            if beyond(j):
                return None
            if reach(j, p):
                touched = j
        if touched is not None:
            if reach(j, stop):
                return None
            # the lower frame candle containing 5m bar j closes at the end of that 5m bar?
            ts_close = B.t[j] + pd.Timedelta(minutes=5)
            lk = L["closes"].searchsorted(ts_close)
            if lk < len(L["closes"]) and L["closes"][lk] == ts_close and L["open_t"][lk] >= B.t[touched] - L["step"] + pd.Timedelta(minutes=5):
                cl = L["close"][lk]
                if (cl > p) if side == 1 else (cl < p):
                    return {"j": j + 1, "fills": [(j + 1, float(cl))], "stop": stop, "entered_at_close": True}
    return None


def manage(B: Bars, s: dict, e: dict, plan: str, system: str, life: int) -> dict:
    """Run the trade on 5m candles; returns gross move % per unit of position, R, flags."""
    side = s["side"]
    stop = e["stop"]
    j = e["j"]
    second = None
    if len(e["fills"]) == 2:          # relong+sfp: (j, p1) filled, p2 pending
        (j, p1), p2 = e["fills"]
        fills = [p1]
        second = p2
        planned = (p1 + p2) / 2
        unit = 2
    else:
        (j, p1), = e["fills"]
        fills = [p1]
        planned = p1
        unit = 1
    risk_pct = abs(planned - stop) / planned * 100          # 1R in % of price (full planned position)
    fee_rt = 2 * FEE_M4 if system == "m4" else FEE_OURS
    if plan == "m4":
        targets = [(level(s, LV[n]), w, n) for n, w in M4_PLAN]
    else:
        targets = None          # set from the actual average once known (after the second fill or not)
    left = 1.0
    realized_pct = 0.0          # sum over exits of weight x signed move % (of the filled size)
    tp1_hit = False
    stage = 0
    end = min(len(B.c), j + life)
    k = j
    filled_frac = 1.0 / unit
    while k < end:
        if second is not None and ((B.l[k] <= second) if side == 1 else (B.h[k] >= second)) and stage == 0:
            fills.append(second)
            filled_frac = 1.0
            second = None
        avg = sum(fills) / len(fills)
        if targets is None or (plan == "ours" and stage == 0):
            dist = abs(avg - stop)
            targets = [(avg + side * m * dist, w, f"{m}R") for m, w in OUR_PLAN]
        # stop first
        hit_stop = (B.l[k] <= stop) if side == 1 else (B.h[k] >= stop)
        if hit_stop:
            px = stop if ((B.o[k] > stop) if side == 1 else (B.o[k] < stop)) else B.o[k]
            realized_pct += left * side * (px - avg) / avg * 100
            left = 0.0
            break
        while stage < len(targets) and not (k == j and not e.get("entered_at_close")):          # a limit's fill candle: no target
            tp, w, name = targets[stage]
            if (B.h[k] >= tp) if side == 1 else (B.l[k] <= tp):
                realized_pct += w * side * (tp - avg) / avg * 100
                left -= w
                if name == "TP1":
                    tp1_hit = True
                stage += 1
                second = None          # no more adds once profit is being taken
                be = avg * (1 + side * fee_rt / 100) if system == "m4" else avg
                if plan == "m4":
                    if name == "TP1":
                        stop = be
                else:
                    stop = be if stage == 1 else targets[stage - 2][0]
            else:
                break
        if not tp1_hit and not (k == j and not e.get("entered_at_close")) and ((B.h[k] >= level(s, LV["TP1"])) if side == 1 else (B.l[k] <= level(s, LV["TP1"]))):
            tp1_hit = True
        if left <= 1e-9:
            break
        k += 1
    if left > 1e-9:
        kk = min(k, len(B.c) - 1)
        avg = sum(fills) / len(fills)
        realized_pct += left * side * (B.c[kk] - avg) / avg * 100
    # move % is per filled size; scale to the planned full position
    gross_pct = realized_pct * filled_frac
    fee_pct = fee_rt * filled_frac
    r = (gross_pct - fee_pct) / (risk_pct + fee_rt) if system == "m4" else (gross_pct - fee_pct) / risk_pct
    return {"r": r, "tp1": tp1_hit, "risk_pct": risk_pct, "exit_j": k}


def plan_r_ok(s: dict, e: dict, plan: str) -> bool:
    """M4-R7: the whole plan's net R if every target is hit, M4's fees, must be >= MIN_PLAN_R."""
    p = e["fills"][0][1] if len(e["fills"]) == 1 else (e["fills"][0][1] + e["fills"][1]) / 2
    risk = abs(p - e["stop"]) / p * 100
    if plan == "m4":
        gross = sum(w * abs(level(s, LV[n]) - p) / p * 100 for n, w in M4_PLAN)
    else:
        gross = sum(w * m * risk for m, w in OUR_PLAN)
    return (gross - 2 * FEE_M4) / (risk + 2 * FEE_M4) >= MIN_PLAN_R


def lower_frames(b: pd.DataFrame) -> dict:
    out = {}
    for name, mins in (("5m", 5), ("15m", 15), ("1h", 60)):
        L = frame(b, name)
        step = pd.Timedelta(minutes=mins)
        out[name] = {"closes": L.index + step, "open_t": L.index, "close": L.close.to_numpy(), "step": step}
    return out


def run(b: pd.DataFrame) -> pd.DataFrame:
    B = Bars(b)
    lowers = lower_frames(b)
    rows = []
    for fname, mins in FRAMES.items():
        F = frame(b, fname)
        life = 200 * mins // 5
        S = setups(F)
        for s in S:
            for variant in ("relong", "relong+sfp", "confirm", "golden"):
                e = entry_fill(B, s, F, variant, lowers, fname)
                if e is None:
                    continue
                p_in = e["fills"][0][1]
                p_rw = abs(p_in - e["stop"]) / abs(level(s, LV["TP1"]) - e["stop"])          # random walk: TP1 before the stop
                for plan in ("m4", "ours"):
                    for system in ("m4", "ours"):
                        res = manage(B, s, e, plan, system, life)
                        rows.append({"frame": fname, "variant": variant, "plan": plan, "system": system,
                                     "side": "long" if s["side"] == 1 else "short", "time": B.t[e["j"]], "r": res["r"],
                                     "tp1": res["tp1"], "p_rw": p_rw, "risk_pct": res["risk_pct"], "plan_ok": plan_r_ok(s, e, plan),
                                     "j": e["j"], "entry": p_in, "stop": e["stop"], "zero": s["zero"], "one": s["one"],
                                     "sd": s["side"], "two_fills": len(e["fills"]) == 2})
    return pd.DataFrame(rows)


def stats(T: pd.DataFrame) -> str:
    if len(T) < 5:
        return f"{len(T)} | — | — | — | —"
    return (f"{len(T)} | %{100 * T.tp1.mean():.0f} (%{100 * T.p_rw.mean():.0f}) | %{100 * (T.r > 0).mean():.0f} | {T.r.mean():+.2f} | "
            f"{T.r.sum():+.0f}")


def report(T: pd.DataFrame) -> str:
    last = T.time.max() - pd.Timedelta(days=365)
    lines = ["# M4 backtest, aile 1: scalp fib oyunu (M4-14 ve çeşitleri)", "",
             "Binance BTCUSDT perp 5m, 27.11.2023–27.11.2026. Tanım dosyanın başında (`signals/sources/m4_rules.py`). "
             "Her bacak bir kurulum, her kurulum en çok bir işlem; kurulumlar birbirinden bağımsız sayıldı (aynı anda açık işlem sınırı yok).",
             "Sütunlar: n · TP1 = M4'ün TP1'i (0,902) stoptan önce; parantezde **rastgele yürüyüş beklentisi** (giriş–stop mesafesi / "
             "TP1–stop mesafesi, her işlemin ortalaması: fiyat yönsüz gezinseydi TP1'in stoptan önce gelme olasılığı) · kazanan = net R > 0 · "
             "ort. R · toplam R. Başarı ve R ayrı.", ""]
    for system, plan, filt, title in (("m4", "m4", True, "M4'ün R sistemi + M4'ün kâr planı (en az 1,5R plan süzgeciyle)"),
                                      ("m4", "m4", False, "M4'ün R sistemi + M4'ün kâr planı (süzgeçsiz)"),
                                      ("ours", "ours", False, "Bizim R sistemimiz + bizim uzak planımız"),
                                      ("ours", "m4", False, "Bizim R sistemimiz + M4'ün kâr planı")):
        lines += [f"## {title}", "", "| dilim | giriş | yön | son 3 yıl: n · TP1 (rastgele) · kazanan · ort. R · toplam R | son 1 yıl: aynı |",
                  "|---|---|---|---|---|"]
        for fname in FRAMES:
            for variant in ("relong", "relong+sfp", "confirm", "golden"):
                for side in ("long", "short"):
                    S = T[(T.system == system) & (T.plan == plan) & (T.frame == fname) & (T.variant == variant) & (T.side == side)]
                    if filt:
                        S = S[S.plan_ok]
                    lines.append(f"| {fname} | {variant} | {side} | {stats(S)} | {stats(S[S.time >= last])} |")
        lines.append("")
    return "\n".join(lines)


TP_RATIOS = (0.722, 0.902, 1.236, 1.618, 1.952)


def level_reactions(F: pd.DataFrame, S: list[dict], ratios_of, horizon: int = 96, rng=None) -> list[dict]:
    """Family 2 (M4-26 / M4-53 / M4-97): each game's levels as support / resistance. For every level of a leg, the first later candle
    of F that trades through it (after the leg is ready); the side it came from = the previous close. Reaction = price goes 1 ATR back
    to that side before a close 1 ATR beyond the level, within `horizon` candles; the touch candle itself is not used (order unknown)."""
    hi, lo, cl, a = F.high.to_numpy(), F.low.to_numpy(), F.close.to_numpy(), atr(F)
    out = []
    for s in S:
        r0 = s["ready"]
        if r0 >= len(F) - 2:
            continue
        for ratio in ratios_of(s, rng):
            x = level(s, ratio)
            m = a[s["k"]]
            hit = np.flatnonzero((lo[r0:] <= x) & (hi[r0:] >= x))
            if not len(hit):
                continue
            t = r0 + hit[0]
            if t < 1 or t + 1 >= len(F):
                continue
            above = cl[t - 1] > x
            res = None
            for j in range(t + 1, min(len(F), t + 1 + horizon)):
                back = (hi[j] >= x + m) if above else (lo[j] <= x - m)
                thru = (cl[j] < x - m) if above else (cl[j] > x + m)
                if thru:
                    res = 0
                    break
                if back:
                    res = 1
                    break
            if res is not None:
                out.append({"ratio": ratio, "react": res, "time": F.index[t], "side": s["side"]})
    return out


def m4_levels(s, rng):
    return TP_RATIOS


def random_levels(s, rng):
    """The control: as many random ratios as M4 has, uniform on [0.6, 2.1], at least 0.03 away from any M4 level."""
    out = []
    while len(out) < len(TP_RATIOS):
        r = float(rng.uniform(0.6, 2.1))
        if min(abs(r - q) for q in TP_RATIOS) >= 0.03:
            out.append(r)
    return out


def eq_to_golden(F: pd.DataFrame, S: list[dict]) -> list[dict]:
    """M4-54: once a candle closes beyond the EQ (0.5) of the pullback, does price reach the golden pocket's far edge (0.65 retracement
    = 0.35 here) before a new extreme beyond the 1? Expected by a random walk from that close: |close - 1| / |golden - 1|."""
    hi, lo, cl = F.high.to_numpy(), F.low.to_numpy(), F.close.to_numpy()
    out = []
    for s in S:
        side, one = s["side"], s["one"]
        eq, gp = level(s, 0.5), level(s, 0.35)
        for t in range(s["ready"], min(len(F), s["ready"] + 120)):
            if (hi[t] > one) if side == 1 else (lo[t] < one):
                break
            if (cl[t] < eq) if side == 1 else (cl[t] > eq):
                exp = abs(cl[t] - one) / abs(gp - one)
                res = None
                for j in range(t + 1, min(len(F), t + 1 + 240)):
                    if (lo[j] <= gp) if side == 1 else (hi[j] >= gp):
                        res = 1
                        break
                    if (hi[j] > one) if side == 1 else (lo[j] < one):
                        res = 0
                        break
                if res is not None:
                    out.append({"hit": res, "exp": min(1.0, exp), "time": F.index[t]})
                break
    return out


def family2(b: pd.DataFrame) -> str:
    rng = np.random.default_rng(7)
    lines = ["## Aile 2: fib seviyeleri destek / direnç mi? (M4-26, M4-53, M4-97, M4-54)", "",
             "Her oyunun (aile 1'deki bacaklar) TP seviyeleri 0,722 / 0,902 / 1,236 / 1,618 / 1,952: bacaktan sonra fiyatın ilk geçtiği mum; "
             "geldiği taraf = önceki kapanış. **Tepki** = 1 ATR geri dönüş, 1 ATR öte kapanıştan önce (96 mum içinde; temas mumu sayılmaz). "
             "**Kontrol:** aynı bacaklarda aynı sayıda rastgele oran [0,6, 2,1] (M4 seviyelerinden ≥ 0,03 uzak).", "",
             "| dilim | dönem | M4 seviyeleri: n · tepki | rastgele seviyeler: n · tepki | 0,902 (TP1) | 1,236 (TP2) | 1,618 (TP3) |",
             "|---|---|---|---|---|---|---|"]
    eq_lines = ["", "**M4-54, EQ geçilirse golden'a gider:** geri çekilmede 0,5'in ötesinde ilk kapanıştan sonra golden'ın uzak kenarı (0,65 geri "
                "çekilme) yeni uçtan önce geldi mi; parantezde rastgele yürüyüş beklentisi.", "",
                "| dilim | son 3 yıl: n · golden'a ulaştı (beklenen) | son 1 yıl: aynı |", "|---|---|---|"]
    for fname in ("15m", "1h", "4h"):
        F = frame(b, fname)
        S = setups(F)
        last = F.index[-1] - pd.Timedelta(days=365)
        R = pd.DataFrame(level_reactions(F, S, m4_levels))
        C = pd.DataFrame(level_reactions(F, S, random_levels, rng=rng))
        for name, cut in (("3 yıl", F.index[0]), ("son 1 yıl", last)):
            r, c = R[R.time >= cut], C[C.time >= cut]
            per = " | ".join(f"%{100 * r[r.ratio == q].react.mean():.0f} ({len(r[r.ratio == q])})" for q in (0.902, 1.236, 1.618))
            lines.append(f"| {fname} | {name} | {len(r)} · %{100 * r.react.mean():.0f} | {len(c)} · %{100 * c.react.mean():.0f} | {per} |")
        E = pd.DataFrame(eq_to_golden(F, S))
        cells = []
        for cut in (F.index[0], last):
            e = E[E.time >= cut]
            cells.append(f"{len(e)} · %{100 * e.hit.mean():.0f} (%{100 * e.exp.mean():.0f})")
        eq_lines.append(f"| {fname} | {cells[0]} | {cells[1]} |")
    return "\n".join(lines + eq_lines) + "\n"


# ---------------------------------------------------------------- family 3: levels and volume

def period_pocs(b: pd.DataFrame, rule: str) -> pd.DataFrame:
    """POC of each day ('D') or week ('W-MON') from 5m candles: typical price in 0.1 % bins (log), volume-weighted; plus the period's open."""
    tp = ((b.high + b.low + b.close) / 3).to_numpy()
    vol = b.volume.to_numpy()
    keys = b.index.floor("D") if rule == "D" else (b.index - pd.to_timedelta(b.index.day_of_week, unit="D")).floor("D")
    rows = []
    for key, idx in pd.Series(np.arange(len(b)), index=keys).groupby(level=0):
        ii = idx.to_numpy()
        if len(ii) < (200 if rule == "D" else 1500):
            continue
        p0 = b.open.iloc[ii[0]]
        bins = np.round(np.log(tp[ii] / p0) / 0.001)
        vb = pd.Series(vol[ii]).groupby(bins).sum()
        rows.append({"start": key, "end": b.index[ii[-1]] + pd.Timedelta(minutes=5), "poc": p0 * np.exp(vb.idxmax() * 0.001), "open": p0})
    return pd.DataFrame(rows)


def touches(H: pd.DataFrame, x: float, start, within_days: int, max_tests: int = 2, move: float = 0.01, horizon: int = 24) -> list[dict]:
    """On 1h candles from `start`: the first `max_tests` touches of level x (a candle trading through it), each with its outcome:
    1 = price went `move` back to the side it came from before a close `move` beyond (within `horizon` candles), 0 = the reverse.
    Also the 'front run': before the first touch, did price come within 0.3 % and turn `move` away without touching?"""
    i0 = int(H.index.searchsorted(start))
    i1 = min(len(H), i0 + within_days * 24)
    hi, lo, cl = H.high.to_numpy(), H.low.to_numpy(), H.close.to_numpy()
    out, t = [], i0
    while len(out) < max_tests:
        hit = np.flatnonzero((lo[t:i1] <= x) & (hi[t:i1] >= x))
        if not len(hit):
            break
        t = t + hit[0]
        if t == 0 or t + 1 >= len(H):
            break
        above = cl[t - 1] > x
        res, j = None, t + 1
        for j in range(t + 1, min(len(H), t + 1 + horizon)):
            if (cl[j] < x * (1 - move)) if above else (cl[j] > x * (1 + move)):
                res = 0
                break
            if (hi[j] >= x * (1 + move)) if above else (lo[j] <= x * (1 - move)):
                res = 1
                break
        if res is None:
            break
        out.append({"test": len(out) + 1, "react": res, "age_h": t - i0, "time": H.index[t]})
        if res == 0:
            break          # broken: no second test of a broken level
        # the next test needs price to have left the level first
        away = np.flatnonzero((lo[j + 1:i1] > x) | (hi[j + 1:i1] < x))
        if not len(away):
            break
        t = j + 1 + away[0]
    return out


def front_run(H: pd.DataFrame, x: float, start, within_days: int, near: float = 0.003, move: float = 0.01) -> int | None:
    """1 = price came within `near` of x and then moved `move` away before touching it (front run), 0 = it touched; None = never near."""
    i0 = int(H.index.searchsorted(start))
    i1 = min(len(H), i0 + within_days * 24)
    hi, lo = H.high.to_numpy(), H.low.to_numpy()
    for t in range(i0, i1):
        if lo[t] <= x <= hi[t]:
            return 0
        if abs(lo[t] - x) / x <= near and lo[t] > x:          # came down near it from above
            for j in range(t + 1, i1):
                if lo[j] <= x:
                    return 0
                if hi[j] >= x * (1 + move):
                    return 1
            return None
        if abs(hi[t] - x) / x <= near and hi[t] < x:
            for j in range(t + 1, i1):
                if hi[j] >= x:
                    return 0
                if lo[j] <= x * (1 - move):
                    return 1
            return None
    return None


def npoc_tests(b: pd.DataFrame, H: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for rule, days in (("D", 30), ("W-MON", 60)):
        P = period_pocs(b, rule)
        for _, p in P.iterrows():
            for kind in ("poc", "open"):
                x = p[kind]
                for tt in touches(H, x, p["end"], days):
                    rows.append({"period": "gün" if rule == "D" else "hafta", "kind": kind, **tt})
                fr = front_run(H, x, p["end"], days)
                if fr is not None:
                    rows.append({"period": "gün" if rule == "D" else "hafta", "kind": kind, "test": 0, "react": fr, "age_h": 0,
                                 "time": p["end"]})
    T = pd.DataFrame(rows)
    # M4-124: a daily nPOC within 0.3 % of a weekly POC of the previous weeks
    return T


def wick_fill(H: pd.DataFrame, min_wick: float = 0.005, days: int = 7) -> pd.DataFrame:
    """M4-63 / M4-73: a 1h wick >= 0.5 % beyond the body; filled = price trades back to its tip within `days`. Control: a level at the same
    distance from the close on the other side (the tip mirrored through the close), so both start equally far from price."""
    o, h, l, c = (H[x].to_numpy() for x in ("open", "high", "low", "close"))
    top, bot = np.maximum(o, c), np.minimum(o, c)
    rows = []
    n = len(H)
    for i in range(n - 1):
        for kind, w, tip, ctl in (("alt", (bot[i] - l[i]) / bot[i], l[i], c[i] + (c[i] - l[i])),          # control: mirrored through the close
                                  ("üst", (h[i] - top[i]) / top[i], h[i], c[i] - (h[i] - c[i]))):
            if w < min_wick:
                continue
            seg = slice(i + 1, min(n, i + 1 + days * 24))
            if kind == "alt":
                f, fc = (l[seg] <= tip).any(), (h[seg] >= ctl).any()
            else:
                f, fc = (h[seg] >= tip).any(), (l[seg] <= ctl).any()
            rows.append({"kind": kind, "w": w, "fill": f, "ctl": fc, "time": H.index[i]})
    return pd.DataFrame(rows)


def level_tests(H: pd.DataFrame) -> pd.DataFrame:
    """M4-84 / M4-85 / M4-102 / M4-109 / M5-08: 1h pivot lows (5 / 5) as support, pivot highs as resistance. A test = a candle that
    trades through the level and closes back on its side; a break = a close 0.2 % beyond. For the n-th test: hold = price moves 1 ATR away
    before a close 0.2 % beyond, within 48 candles. Levels live 30 days."""
    hi, lo, cl, a = H.high.to_numpy(), H.low.to_numpy(), H.close.to_numpy(), atr(H)
    rows = []
    for side, piv, arr in ((1, pivots(lo, 5, True), lo), (-1, pivots(hi, 5, False), hi)):
        for i in np.flatnonzero(piv):
            x, m = arr[i], a[i]
            t, n_test, end = i + 6, 0, min(len(H), i + 6 + 30 * 24)
            while t < end:
                touch = (lo[t] <= x) if side == 1 else (hi[t] >= x)
                if not touch:
                    t += 1
                    continue
                if (cl[t] < x * 0.998) if side == 1 else (cl[t] > x * 1.002):
                    break          # broken on the touch candle
                n_test += 1
                res = None
                for j in range(t + 1, min(len(H), t + 49)):
                    if (cl[j] < x * 0.998) if side == 1 else (cl[j] > x * 1.002):
                        res = 0
                        break
                    if (hi[j] >= x + m) if side == 1 else (lo[j] <= x - m):
                        res = 1
                        break
                if res is None:
                    break
                brk = x * (0.998 if side == 1 else 1.002)
                tgt = x + side * m
                p_rw = min(1.0, max(0.0, abs(cl[t] - brk) / abs(tgt - brk)))          # from the close: target before the break level
                # the same outcome with the break counted by touch too (target and break both by touch: fair against p_rw)
                hold_t = np.nan
                for q in range(t + 1, min(len(H), t + 49)):
                    if (lo[q] <= brk) if side == 1 else (hi[q] >= brk):
                        hold_t = 0.0          # a candle reaching both counts as the break (stop first)
                        break
                    if (hi[q] >= tgt) if side == 1 else (lo[q] <= tgt):
                        hold_t = 1.0
                        break
                rows.append({"side": side, "test": n_test, "hold": res, "hold_t": hold_t, "time": H.index[t], "p": p_rw,
                             "against": bool((cl[t] < H.open.iloc[t]) if side == 1 else (cl[t] > H.open.iloc[t]))})          # red at support
                if res == 0:
                    break
                t = j + 1
    return pd.DataFrame(rows)


def breakouts(H: pd.DataFrame, H4: pd.DataFrame, H12: pd.DataFrame) -> pd.DataFrame:
    """M4-121 / M4-66 / M5-91 / M4-58: a 1h pivot high (5 / 5) broken by a 1h close. Variants of the entry: the 1h breakout close; the first
    4h close above; the first 12h close above; the 1h close only when its volume >= 2x the 20-candle mean; the retest (M5-91: price comes
    back to the level and the next 1h close is above it). Trade: stop = level - 0.5 ATR(1h), target = entry + 2 x (entry - stop);
    success = target before stop (on 1h candles, stop first), with the random-walk expectation 1/3."""
    hi, lo, cl, vol = (H[x].to_numpy() for x in ("high", "low", "close", "volume"))
    op, bv = H.open.to_numpy(), H.buy_volume.to_numpy()
    a = atr(H)
    vmean = pd.Series(vol).rolling(20).mean().shift(1).to_numpy()
    c4 = H4.close
    c12 = H12.close
    rows = []
    piv = pivots(hi, 5, False)
    for side in (1, -1):
        arr = hi if side == 1 else lo
        pv = piv if side == 1 else pivots(lo, 5, True)
        for i in np.flatnonzero(pv):
            x, m = arr[i], a[i]
            end = min(len(H), i + 6 + 30 * 24)
            k = next((t for t in range(i + 6, end) if ((cl[t] > x) if side == 1 else (cl[t] < x))), None)
            if k is None:
                continue
            stop_px = x - side * 0.5 * m
            entries = {"1h kapanış": k}
            if vol[k] >= 2 * vmean[k]:
                entries["1h hacimli"] = k
            for name, C in (("4h kapanış", c4), ("12h kapanış", c12)):
                ts = H.index[k]
                after = C[C.index + (C.index[1] - C.index[0]) > ts]          # frame candles closing after the 1h breakout candle
                for t_open, v in after.items():
                    t_close = t_open + (C.index[1] - C.index[0])
                    j = int(H.index.searchsorted(t_close)) - 1          # last 1h candle inside it
                    if j >= len(H):
                        break
                    if (lo[k:j + 1].min() < stop_px) if side == 1 else (hi[k:j + 1].max() > stop_px):
                        break          # stopped before the confirmation
                    if (v > x) if side == 1 else (v < x):
                        entries[name] = j
                        break
                    if t_close - ts > pd.Timedelta(days=3):
                        break
            for t in range(k + 1, min(end, k + 49)):          # retest: back to the level, then a close beyond it
                if (lo[t] < stop_px) if side == 1 else (hi[t] > stop_px):
                    break
                if ((lo[t] <= x) if side == 1 else (hi[t] >= x)) and ((cl[t] > x) if side == 1 else (cl[t] < x)):
                    entries["yeniden test"] = t
                    break
            info = {"bid": int(i) * side, "buy_share": float(bv[k] / vol[k]) if vol[k] > 0 else np.nan,
                    "body_atr": float(abs(cl[k] - op[k]) / m) if m > 0 else np.nan,
                    "pre_vol": float(vol[max(0, k - 20):k].mean() / vol[max(0, k - 120):max(1, k - 20)].mean()) if k > 120 else np.nan,
                    "retested": "yeniden test" in entries}
            for name, e in entries.items():
                px = cl[e]
                if (px - stop_px) * side <= 0:
                    continue
                tgt = px + side * 2 * abs(px - stop_px)
                res = None
                for j in range(e + 1, min(len(H), e + 241)):
                    if (lo[j] <= stop_px) if side == 1 else (hi[j] >= stop_px):
                        res = 0
                        break
                    if (hi[j] >= tgt) if side == 1 else (lo[j] <= tgt):
                        res = 1
                        break
                if res is not None:
                    rows.append({"side": side, "entry": name, "win": res, "time": H.index[e],
                                 "r": (2 * res - (1 - res)) - 0.11 / (100 * abs(px - stop_px) / px), **info})
    return pd.DataFrame(rows)


def family3(b: pd.DataFrame) -> str:
    H = frame(b, "1h")
    last = H.index[-1] - pd.Timedelta(days=365)
    out = ["## Aile 3: seviyeler ve hacim (nPOC, front run, fitil, test sayısı, kırılım onayı)", ""]
    N = npoc_tests(b, H)
    out += ["**nPOC (M5-96, M4-72, M5-76) ve front run (M4-139):** günlük / haftalık POC (5m, %0,1 kova), dönem bitince test edilmemiş; "
            "1h mumlarla ilk ve ikinci temas: %1 geri tepki mi, %1 öte kapanış mı (24 saat). **Kontrol:** aynı dönemin açılış fiyatı, aynı kurallar. "
            "Front run: fiyat seviyeye %0,3 yaklaşıp değmeden %1 uzaklaştı mı (değdiyse 0).", "",
            "| dönem | ölçü | 3 yıl: POC · açılış (kontrol) | son 1 yıl: POC · açılış |", "|---|---|---|---|"]
    for per in ("gün", "hafta"):
        for test, label in ((1, "1. temasta tepki"), (2, "2. temasta tepki"), (0, "front run")):
            cells = []
            for cut in (H.index[0], last):
                X = N[(N.period == per) & (N.test == test) & (N.time >= cut)]
                p, o = X[X.kind == "poc"], X[X.kind == "open"]
                cells.append(f"%{100 * p.react.mean():.0f} ({len(p)}) · %{100 * o.react.mean():.0f} ({len(o)})")
            out.append(f"| {per} | {label} | {cells[0]} | {cells[1]} |")
    X = N[(N.period == "gün") & (N.test == 1) & (N.kind == "poc")]
    ages = " · ".join(f"{lab}: %{100 * X[(X.age_h >= lo_) & (X.age_h < hi_)].react.mean():.0f} ({len(X[(X.age_h >= lo_) & (X.age_h < hi_)])})"
                      for lab, lo_, hi_ in (("< 1 gün", 0, 24), ("1–3 gün", 24, 72), ("3–10 gün", 72, 240), ("≥ 10 gün", 240, 10 ** 6)))
    out += ["", f"Günlük nPOC'un yaşına göre ilk temasta tepki (M4-72, 3 yıl): {ages}.", ""]
    W = wick_fill(H)
    out += ["**Fitil doldurma (M4-63, M4-73):** 1h mumda gövdenin ötesinde ≥ %0,5 fitil; 7 gün içinde fiyat fitilin ucuna yeniden değdi mi. "
            "**Kontrol:** gövdenin öbür yanında aynı uzaklıktaki seviye (fitil olmayan taraf).", "",
            "| fitil | 3 yıl: n · ucu yeniden test · kontrol | son 1 yıl: aynı |", "|---|---|---|"]
    for kind in ("alt", "üst"):
        cells = []
        for cut in (H.index[0], last):
            X = W[(W.kind == kind) & (W.time >= cut)]
            cells.append(f"{len(X)} · %{100 * X.fill.mean():.0f} · %{100 * X.ctl.mean():.0f}")
        out.append(f"| {kind} | {cells[0]} | {cells[1]} |")
    L = level_tests(H)
    out += ["", "**Test sayısı (M4-84, M4-85, M4-102, M4-109, M5-08 / M4-74):** 1h pivot dip (destek) ve tepe (direnç), 30 gün; test = seviyeyi "
            "geçip kendi tarafında kapanan mum; tutma = 1 ATR uzaklaşma, %0,2 öte kapanıştan önce (48 mum).", "",
            "| test | 3 yıl: destek · direnç | son 1 yıl: destek · direnç |", "|---|---|---|"]
    for t in (1, 2, 3, 4):
        cells = []
        for cut in (H.index[0], last):
            X = L[((L.test == t) if t < 4 else (L.test >= 4)) & (L.time >= cut)]
            s_, r_ = X[X.side == 1], X[X.side == -1]
            cells.append(f"%{100 * s_.hold.mean():.0f} ({len(s_)}) · %{100 * r_.hold.mean():.0f} ({len(r_)})")
        out.append(f"| {t if t < 4 else '4+'} | {cells[0]} | {cells[1]} |")
    K = breakouts(H, frame(b, "4h"), frame(b, "12h"))
    out += ["", "**Kırılım onayı (M4-121, M4-66, M5-91, M4-58):** 1h pivot tepe / dip kapanışla kırılınca giriş çeşitleri; stop = seviye − 0,5 ATR, "
            "hedef 2R; **rastgele yürüyüş beklentisi 1/3 (%33)**; R'den %0,11 komisyon düşülür.", "",
            "| giriş | yön | 3 yıl: n · hedef önce · ort. R | son 1 yıl: aynı |", "|---|---|---|---|"]
    for name in ("1h kapanış", "1h hacimli", "4h kapanış", "12h kapanış", "yeniden test"):
        for side in (1, -1):
            cells = []
            for cut in (H.index[0], last):
                X = K[(K.entry == name) & (K.side == side) & (K.time >= cut)]
                cells.append(f"{len(X)} · %{100 * X.win.mean():.0f} · {X.r.mean():+.2f}" if len(X) else "—")
            out.append(f"| {name} | {'yukarı (long)' if side == 1 else 'aşağı (short)'} | {cells[0]} | {cells[1]} |")
    return "\n".join(out) + "\n"


def main() -> None:
    b = load_5m("BTCBN")
    T = run(b)
    T.to_pickle(REPORT.with_suffix(".pkl"))
    REPORT.write_text(report(T) + "\n" + family2(b) + "\n" + family3(b), encoding="utf-8")
    print(REPORT, len(T))


if __name__ == "__main__":
    main()
