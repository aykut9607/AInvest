r"""The last kaynak rules (signals/rules/another_source/M1.md, M2.md, M3.md).

1. M1-20 "take profit at the VWAP before the weekend": does price come back to Friday's (UTC) closing VWAP during Saturday–Sunday, and
   how big is the weekend move.
2. M1-07b "a second reaction weaker than the first = the support is weakening, the next target is the liquidity below": period levels
   (m1_levels) with 3+ touches; reaction size = the largest favourable move (%) after the touch before the next one (24 h max). Weaker
   second reaction (r2 < r1) vs stronger: does the third touch still hold (a reaction entry) and succeed (+1 % before -1 %)?
3. M1-09 two-tier support: 4h uptrend (last two confirmed 4h swing lows and highs rising, ATR zigzag 5 %). Tier 1 = the latest swing low
   ("son yükselen dip likiditesi"), tier 2 = the one before ("en dip likidite"). A 15m touch with a close back above within 30 min ->
   long, +1 % before -1 %. Tier 2 counted only after tier 1 broke (a 15m close 0.3 % under it).
4. M2-16 weekend session VWAP scalps: rejections at the day's own VWAP (a 15m bar touching it, previous and own close on the same side),
   +1 % before -1 %: Saturday–Sunday vs weekdays.
5. M3-01 continuation fractal, second definition: 4h uptrend as in 3; on 1h, a swing low ABOVE the latest 4h swing low (a fake dip that
   keeps the structure) is swept (1h low under it, close back above) -> long at that 1h close; stop the sweep's low - 0.2 % (at least
   0.8 % away); target the highest 1h high since that dip (the range top). Win = target before stop; R on a win = reward / risk.
6. M3-13 "box confirmations": M2's golden + 0.786 setups (4h legs >= 8.7 %), counted by how many other levels sit within 1 ATR(15m) of the
   golden entry when it fills (the rule tree's shared levels, as in m1_monday_filters).

  .\venv\Scripts\python.exe -m signals.sources.m_extra2     -> signals/reports/m-ek2.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.perp_frames import frame, load_5m
from signals.divergence.swings import TURN, zigzag_confirmed
from signals.sources.m1_levels import outcome, period_levels, touches
from signals.sources.m1_monday import day_vwap

REPORT = Path(__file__).resolve().parents[1] / "reports" / "m-ek2.md"


def pct(x) -> str:
    x = pd.Series(x, dtype=float).dropna()
    return f"{len(x)} · %{100 * x.mean():.1f}" if len(x) else "0"


def uptrend_lows(H4: pd.DataFrame):
    """For each 4h bar: (latest confirmed swing low, the one before) when the 4h structure is up, else None."""
    hh, ll = H4["high"].to_numpy(), H4["low"].to_numpy()
    pts = zigzag_confirmed(hh, ll, TURN["4h"])
    out = [None] * len(H4)
    for k in range(len(H4)):
        known = [(i, kind) for i, kind, conf in pts if conf < k]
        lows = [i for i, kind in known if kind == -1][-2:]
        highs = [i for i, kind in known if kind == 1][-2:]
        if len(lows) == 2 and len(highs) == 2 and ll[lows[1]] > ll[lows[0]] and hh[highs[1]] > hh[highs[0]]:
            out[k] = (float(ll[lows[1]]), float(ll[lows[0]]))
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    bars5 = load_5m("BTCBN")
    D = frame(bars5, "15m")
    end = D.index[-1]
    h, l, c = D["high"].to_numpy(), D["low"].to_numpy(), D["close"].to_numpy()
    vw = day_vwap(bars5, D.index).to_numpy()
    lines = ["# Kaynak kurallarının son turu", "", " ".join(x.strip() for x in __doc__.strip().split("\n\n")[1].split("\n")), ""]

    # 1. weekend VWAP
    dow = D.index.day_of_week
    back, moves = [], []
    for fri in pd.unique(D.index.floor("1D")[dow == 4]):
        fi = D.index.searchsorted(fri + pd.Timedelta("1D")) - 1
        sun_end = D.index.searchsorted(fri + pd.Timedelta("3D"))
        if fi <= 0 or sun_end >= len(D) or sun_end - fi < 150:
            continue
        v = vw[fi]
        back.append(bool(((l[fi + 1:sun_end] <= v) & (h[fi + 1:sun_end] >= v)).any()))
        moves.append(abs(c[sun_end - 1] / c[fi] - 1) * 100)
    lines += ["## 1. Hafta sonuna girerken VWAP'ta kâr (M1-20)", "",
              f"- Cuma kapanışındaki günlük VWAP'a hafta sonu (Cmt–Paz) dönüş: {len(back)} hafta · %{100 * np.mean(back):.1f}",
              f"- hafta sonu hareketi (Cuma kapanışı → Pazar kapanışı, mutlak): ortanca %{np.median(moves):.2f}, ortalama %{np.mean(moves):.2f}", ""]

    # 2. weaker second reaction
    T = touches(D, period_levels(D))
    T = T.sort_values("k").reset_index(drop=True)
    rows = []
    for (lvl, price), g in T.groupby(["level", "price"]):
        g = g.sort_values("k")
        if len(g) < 3:
            continue
        ks = g.k.tolist()
        sides = g.side.tolist()
        entries = g.entry.tolist()
        if any(e is None or (isinstance(e, float) and np.isnan(e)) for e in entries[:2]) or len(set(sides[:3])) != 1:
            continue
        side = sides[0]
        r = []
        for n in range(2):
            e = int(entries[n])
            stop_at = min(ks[n + 1], e + 96)
            seg = h[e:stop_at + 1] if side == 1 else l[e:stop_at + 1]
            r.append(100 * ((seg.max() / c[e] - 1) if side == 1 else (1 - seg.min() / c[e])))
        e3 = entries[2]
        held = not (e3 is None or (isinstance(e3, float) and np.isnan(e3)))
        rows.append({"weaker": r[1] < r[0], "held": held, "e3": int(e3) if held else None, "side": side, "level": lvl})
    W = pd.DataFrame(rows)
    W3 = W[W.held].copy()
    W3["entry"] = W3["e3"].astype(int)
    W3["w"] = outcome(D, W3, 1.0)
    lines += ["## 2. İkinci tepki zayıfsa destek kırılır (M1-07b)", "", "| ikinci tepki | seviye | 3. temasta tutundu (tepki girişi) | 3. temas +%1 başarısı |", "|---|---|---|---|"]
    for wk, name in ((True, "birinciden zayıf"), (False, "birinciden güçlü")):
        X = W[W.weaker == wk]
        lines.append(f"| {name} | {len(X)} | %{100 * X.held.mean():.1f} | {pct(W3[W3.weaker == wk].w)} |")
    lines.append("")

    # 3. two-tier support
    H4 = frame(bars5, "4h")
    up = uptrend_lows(H4)
    h4_of = H4.index.searchsorted(D.index, side="right") - 2              # the last CLOSED 4h bar at each 15m bar
    ev = {1: [], 2: []}
    seen = set()
    for k in range(1, len(D) - 2):
        q = h4_of[k]
        if q < 0 or up[q] is None:
            continue
        t1, t2 = up[q]
        for tier, lvl in ((1, t1), (2, t2)):
            key = (tier, round(lvl, 2))
            if key in seen or not (l[k] <= lvl < c[k - 1]):
                continue
            if tier == 2 and not (D["close"].iloc[max(0, k - 400):k] < t1 * 0.997).any():
                continue
            seen.add(key)
            for e in range(k, min(k + 3, len(D))):
                if c[e] < lvl * 0.997:
                    break
                if c[e] > lvl:
                    ev[tier].append({"entry": e, "side": 1, "time": D.index[e]})
                    break
    lines += ["## 3. İki kademeli destek (M1-09), 4h yükselen yapı", "", "| kademe | olay | +%1, −%1'den önce |", "|---|---|---|"]
    for tier in (1, 2):
        X = pd.DataFrame(ev[tier])
        if X.empty:
            lines.append(f"| {tier} | 0 | |")
            continue
        X["w"] = outcome(D, X, 1.0)
        lines.append(f"| {'1 (son yükselen dip)' if tier == 1 else '2 (en dip, 1. kırıldıktan sonra)'} | {pct(X.w)} | |")
    lines.append("")

    # 4. weekend session VWAP
    rej = []
    for k in range(2, len(D) - 1):
        v = vw[k]
        if not (l[k] <= v <= h[k]):
            continue
        side = 1 if c[k - 1] > v else -1 if c[k - 1] < v else 0
        if side and (c[k] - v) * side > 0:
            rej.append({"entry": k, "side": side, "time": D.index[k]})
    V = pd.DataFrame(rej)
    V = V.iloc[::3].reset_index(drop=True)                                  # thin out neighbours
    V["w"] = outcome(D, V, 1.0)
    wd = V.time.dt.day_of_week
    lines += ["## 4. Hafta sonu seans VWAP scalp'leri (M2-16)", "", "| gün | VWAP reddi | +%1, −%1'den önce |", "|---|---|---|",
              f"| Cumartesi–Pazar | {pct(V[wd.isin([5, 6])].w)} | |", f"| hafta içi | {pct(V[~wd.isin([5, 6])].w)} | |", ""]

    # 5. continuation fractal v2
    H1 = frame(bars5, "1h")
    h1, l1, c1 = H1["high"].to_numpy(), H1["low"].to_numpy(), H1["close"].to_numpy()
    pts1 = zigzag_confirmed(h1, l1, TURN["1h"])
    h4_of_1h = H4.index.searchsorted(H1.index, side="right") - 2
    res = []
    used = set()
    for k in range(5, len(H1) - 1):
        q = h4_of_1h[k]
        if q < 0 or up[q] is None:
            continue
        hl4 = up[q][0]
        lows = [i for i, kind, conf in pts1 if kind == -1 and conf < k]
        if not lows:
            continue
        dip = lows[-1]
        lvl = l1[dip]
        if lvl <= hl4 or dip in used:
            continue
        if not (l1[k] < lvl and c1[k] > lvl):
            continue
        used.add(dip)
        target = h1[dip:k].max()
        px = c1[k]
        stop = min(l1[k] * 0.998, px * 0.992)
        risk, reward = px - stop, target - px
        if reward <= 0:
            continue
        win = 0.0
        for q2 in range(k + 1, min(k + 1 + 24 * 14, len(H1))):
            if l1[q2] <= stop:
                break
            if h1[q2] >= target:
                win = 1.0
                break
        fee = 0.11 / (100 * risk / px)
        res.append({"time": H1.index[k], "w": win, "rr": reward / risk, "r": (reward / risk if win else -1.0) - fee})
    Fr = pd.DataFrame(res)
    lines += ["## 5. Devam fraktalı, ikinci tanım (M3-01)", ""]
    if Fr.empty:
        lines.append("olay yok")
    else:
        Y = Fr[Fr.time >= end - pd.Timedelta(days=365)]
        lines += [f"- olay {len(Fr)} · hedefe stopsuz %{100 * Fr.w.mean():.1f} · ortalama ödül/risk {Fr.rr.mean():.2f} · toplam {Fr.r.sum():+.1f}R "
                  f"({Fr.r.mean():+.2f}/olay)", f"- son 1 yıl: {len(Y)} · %{100 * Y.w.mean():.1f} · {Y.r.sum():+.1f}R" if len(Y) else "- son 1 yıl: 0"]
    lines.append("")

    # 6. box confirmations on M2's golden setups
    from signals.sources.m1_monday_filters import confluence
    import signals.sources.m1_monday_filters as mf
    from signals.sources.m2_rules import fib_setups
    G = pd.DataFrame(fib_setups(D, H4, "4h", vw, 0.382, "avg2.5", 8.7))
    G = G.assign(wick=G.fillTime, ext=G.p1)
    mf.CONF_ATR = 1.0
    conf = confluence(bars5, G)
    G["conf"] = [len(x) for x in conf]
    lines += ["## 6. Kutu konfirmeleri (M3-13): golden girişinde kaç seviye çakışıyor (M2 kurulumları, 4h, bacak ≥ %8,7)", "",
              "| konfirme | kurulum | net kazanan | zararsız | R |", "|---|---|---|---|---|"]
    for name, m in (("0", G.conf == 0), ("1", G.conf == 1), ("2+", G.conf >= 2)):
        X = G[m]
        if X.empty:
            lines.append(f"| {name} | 0 | | | |")
            continue
        lines.append(f"| {name} | {len(X)} | %{100 * (X.r > 0).mean():.0f} | %{100 * (X.r > -0.25).mean():.0f} | {X.r.sum():+.1f}R |")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
