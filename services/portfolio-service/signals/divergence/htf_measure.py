r"""The 4h / 1d context on top of trigger v2 (Aykut, 29 Nov 2026).

Signals: trigger v2 on 15m 30m 45m 1h (one trade at a time). Context at each signal (rules_bridge.htf_tags: only closed 4h / 1d candles, the
signal's price as the forming extreme):
  structure, per frame: Elliott, Harmonik, Fibonacci (re-short bands, trend fib targets), Smart money (order block, FVG, supply / demand,
  breaker), Price action (S/R flip, range ends, trend lines, wedges), SFP -> "4h Elliott", "1d Smart money", ...
  levels, counted once (they are the same levels on every frame, only the tolerance differs): Key level, Hacim profili, Önceki dönem,
  EXT bandı -> "seviye Key level", ... (present if any of the trigger frame / 4h / 1d sees it)
Per group and rule: success with / without (3 years, last year), n, the real 1h / 4h / 1d tops and bottoms caught when it is required;
then success by the number of 4h + 1d structure categories.

  .\venv\Scripts\python.exe -m signals.divergence.htf_measure     -> signals/reports/htf-baglam.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence import rules_bridge as rb
from signals.divergence.backtest1 import moment_of
from signals.divergence.backtest2 import closes
from signals.divergence.measure import LONG, SHORT
from signals.divergence.swings import TURN, zigzag
from signals.divergence.trigger_v2 import LAST_YEAR, LEGS, signals
from signals.divergence.turns import load

TRIGGERS = ("15m", "30m", "45m", "1h")
HTF = ("4h", "1d")
LEVEL_CATS = ("Key level", "Hacim profili", "Önceki dönem", "EXT bandı")
TOP_FRAMES = ("1h", "4h", "1d")
MIN_N = 30
REPORT = Path(__file__).resolve().parents[1] / "reports" / "htf-baglam"


def groups_of(ltf: set[str], htf: dict[str, set[str]]) -> tuple[set[str], set[str]]:
    """(group names, rule names) of one signal."""
    groups, rules = set(), set()
    for h in HTF:
        for t in htf[h]:
            cat = t.split("|")[0]
            name = "|".join(t.split("|")[:2]).strip("|")
            if cat in LEVEL_CATS:
                continue
            groups.add(f"{h} {cat}")
            rules.add(f"{h} {name}")
    for t in ltf | htf["4h"] | htf["1d"]:
        cat = t.split("|")[0]
        if cat in LEVEL_CATS:
            groups.add(f"seviye {cat}")
            rules.add(f"seviye {'|'.join(t.split('|')[:2]).strip('|')}")
    return groups, rules


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(TRIGGERS) | set(LEGS) | set(TOP_FRAMES) | {"5m"}}
    rows = []
    for f in TRIGGERS:
        T = frames[f]
        ct = closes(T)
        for side in (SHORT, LONG):
            r = signals(f, frames, side)
            ext_of = T["high"].to_numpy() if side == SHORT else T["low"].to_numpy()
            for j, w, t in zip(r["signal"], r["worked"], r["time"]):
                ext = float(ext_of[j])
                when = ct[int(j)].timestamp()
                ltf = rb.tags(f, int(j), ext, side)
                htf = {h: rb.htf_tags(h, when, ext, side) for h in HTF}
                g, ru = groups_of(ltf, htf)
                rows.append({"f": f, "side": side, "j": int(j), "worked": bool(w), "last": bool(t >= LAST_YEAR), "groups": g, "rules": ru,
                             "n_struct": len([x for x in g if not x.startswith("seviye")])})
        print("  ", f, len(rows), flush=True)
    df = pd.DataFrame(rows)

    five = frames["5m"]
    tops = []
    for top in TOP_FRAMES:
        F = frames[top]
        for i, k in zigzag(F["high"].to_numpy(), F["low"].to_numpy(), TURN[top]):
            m = moment_of(F, five, i, k == 1)
            if m is not None:
                tops.append({"frame": top, "side": SHORT if k == 1 else LONG,
                             "at": {f: int(frames[f].index.searchsorted(m, side="right") - 1) for f in TRIGGERS}})
    key = {(r.f, r.side, r.j): i for i, r in enumerate(df.itertuples())}

    def caught(mask: np.ndarray, side: int) -> dict[str, float]:
        out = {}
        for top in TOP_FRAMES:
            ts_ = [t for t in tops if t["frame"] == top and t["side"] == side]
            hit = sum(1 for t in ts_ if any((f, side, t["at"][f]) in key and mask[key[(f, side, t["at"][f])]] for f in TRIGGERS))
            out[top] = hit / len(ts_) if ts_ else float("nan")
        return out

    res = {}
    lines = ["# 4h / 1d bağlamı, tetik v2'nin üstünde (15m, 30m, 45m, 1h)", "",
             "Başarılı = girişten X % (15m %1,5, 30m %2, 45m %2,5, 1h %3), sinyalin tepesi dışında kapanıştan önce. 4h / 1d bağlamı yalnız kapanmış mumlardan, "
             "sinyalin fiyatı oluşan uç. 'seviye …' = dilimden bağımsız seviyeler (tetik dilimi, 4h veya 1d'den biri görürse). Fark = varken − yokken (puan). "
             "En az 30 sinyal. BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026.", ""]
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        sel = (df.side == side).to_numpy()
        s = df[sel].reset_index(drop=True)
        gidx = np.flatnonzero(sel)
        base = caught(sel, side)
        lines += [f"## {name}: tetik v2 {100 * s.worked.mean():.0f} % ({len(s)}; son 1 yıl {100 * s[s['last']].worked.mean():.0f} %), yakalanan 1h / 4h / 1d "
                  f"{' / '.join(f'%{100 * base[t]:.0f}' for t in TOP_FRAMES)}", "",
                  "### 4h + 1d yapı kategorisi sayısına göre", "", "| sayı | n | başarılı | son 1 yıl |", "|---|---|---|---|"]
        for lo, hi, label in ((0, 0, "0"), (1, 1, "1"), (2, 2, "2"), (3, 3, "3"), (4, 5, "4–5"), (6, 99, "6+")):
            m = (s.n_struct >= lo) & (s.n_struct <= hi)
            if m.sum():
                ml = m & s["last"]
                lines.append(f"| {label} | {int(m.sum())} | %{100 * s[m].worked.mean():.0f} | " + (f"%{100 * s[ml].worked.mean():.0f} ({int(ml.sum())})" if ml.sum() else "–") + " |")
        lines.append("")
        for level, col in (("Grup", "groups"), ("Kural", "rules")):
            items = sorted({x for v in s[col] for x in v})
            table = []
            for it in items:
                has = s[col].map(lambda v, it=it: it in v).to_numpy()
                if has.sum() < MIN_N or (~has).sum() < MIN_N:
                    continue
                wl = has & s["last"].to_numpy()
                gm = np.zeros(len(df), dtype=bool)
                gm[gidx[has]] = True
                cov = caught(gm, side)
                d = s.worked[has].mean() - s.worked[~has].mean()
                table.append((d, it, int(has.sum()), s.worked[has].mean(), s.worked[~has].mean(), s.worked[wl].mean() if wl.sum() else np.nan, int(wl.sum()), cov))
                res[f"{name}|{level}|{it}"] = {"n": int(has.sum()), "with": float(s.worked[has].mean()), "without": float(s.worked[~has].mean()),
                                               "last": float(s.worked[wl].mean()) if wl.sum() else None, "caught": cov}
            table.sort(key=lambda r: -r[0])
            lines += [f"### {level} ({name})", "", f"| {level} | n | varken | yokken | fark | son 1 yıl varken | yakalanan 1h / 4h / 1d |", "|---|---|---|---|---|---|---|"]
            for d, it, n, w, wo, wl_, nl, cov in table:
                lines.append(f"| {it} | {n} | %{100 * w:.0f} | %{100 * wo:.0f} | {100 * d:+.0f} | " + (f"%{100 * wl_:.0f} ({nl})" if nl else "–") +
                             f" | {' / '.join(f'%{100 * cov[t]:.0f}' for t in TOP_FRAMES)} |")
            lines.append("")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
