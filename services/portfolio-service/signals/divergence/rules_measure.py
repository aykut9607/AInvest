r"""The rule tree on top of trigger v2 (Aykut, 29 Nov 2026): does a rule make the trigger's signals work more often, and how many real tops
does the trigger still catch when the rule is required?

Signals: trigger v2 (signals/divergence/trigger_v2.py) on 15m 30m 45m 1h, one trade at a time, X = 1.5 / 2 / 2.5 / 3 %.
Rules of a signal: the rule tree at the signal candle's close (rules_bridge.tags); a category = the first part of a tag (Elliott, Harmonik,
SFP, Fibonacci, Price action, Smart money, Key level, Hacim profili, Önceki dönem, EXT bandı), a rule = category + its name.
Per category and rule: success with it / without it (3 years, the last year), the number of signals, and the real 1h / 4h / 1d tops and
bottoms caught when it is required. Then success by the number of categories at the signal.

  .\venv\Scripts\python.exe -m signals.divergence.rules_measure     -> signals/reports/kurallar-tetik-v2.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence import rules_bridge as rb
from signals.divergence.backtest1 import moment_of
from signals.divergence.measure import LONG, SHORT
from signals.divergence.swings import TURN, zigzag
from signals.divergence.trigger_v2 import LAST_YEAR, LEGS, signals
from signals.divergence.turns import load

TRIGGERS = ("15m", "30m", "45m", "1h")
TOP_FRAMES = ("1h", "4h", "1d")
MIN_N = 30
REPORT = Path(__file__).resolve().parents[1] / "reports" / "kurallar-tetik-v2"


def rule_of(tag: str) -> str:
    parts = tag.split("|")
    return "|".join(parts[:2]).strip("|")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    frames = {f: load("BTC", f) for f in set(TRIGGERS) | set(LEGS) | set(TOP_FRAMES) | {"5m"}}
    rows = []          # one per taken signal
    for f in TRIGGERS:
        T = frames[f]
        for side in (SHORT, LONG):
            r = signals(f, frames, side)
            ext_of = T["high"].to_numpy() if side == SHORT else T["low"].to_numpy()
            for j, w, fl, t in zip(r["signal"], r["worked"], r["failed"], r["time"]):
                tg = rb.tags(f, int(j), float(ext_of[j]), side)
                rows.append({"f": f, "side": side, "j": int(j), "worked": bool(w), "failed": bool(fl), "last": bool(t >= LAST_YEAR),
                             "cats": sorted({x.split("|")[0] for x in tg}), "rules": sorted({rule_of(x) for x in tg})})
        print("  ", f, len(rows), flush=True)
    df = pd.DataFrame(rows)

    # real tops / bottoms: which trigger candle holds each one's exact moment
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
            hit = 0
            for t in ts_:
                if any((f, side, t["at"][f]) in key and mask[key[(f, side, t["at"][f])]] for f in TRIGGERS):
                    hit += 1
            out[top] = hit / len(ts_) if ts_ else float("nan")
        return out

    res = {}
    lines = ["# Kural ağacı, tetik v2'nin üstünde (15m, 30m, 45m, 1h)", "",
             "Başarılı = girişten X % (15m %1,5, 30m %2, 45m %2,5, 1h %3), sinyalin tepesi dışında kapanıştan önce. Kurallar sinyal mumunun kapanışında bilinen "
             "veriyle. 'Yakalanan': gerçek 1h / 4h / 1d tepe (dip) anını içeren tetik mumunda, o kuralı taşıyan bir işlem alındı mı. Fark = kural varken − yokken "
             "başarı (puan). En az 30 sinyalli kurallar. BYBIT:BTCUSD.P 27.11.2023 – 27.11.2026.", ""]
    for side, name in ((SHORT, "N.U"), (LONG, "P.U")):
        s = df[df.side == side].reset_index(drop=True)
        base_w, base_l = s.worked.mean(), s[s["last"]].worked.mean()
        all_mask = np.ones(len(df), dtype=bool)
        base_cov = caught(all_mask, side)
        lines += [f"## {name}: tetik v2 tek başına {100 * base_w:.0f} % başarılı ({len(s)} sinyal; son 1 yıl {100 * base_l:.0f} %), yakalanan 1h / 4h / 1d "
                  f"{' / '.join(f'%{100 * base_cov[t]:.0f}' for t in TOP_FRAMES)}", "",
                  "### Kategori sayısına göre", "", "| Kategori sayısı | n | başarılı | son 1 yıl |", "|---|---|---|---|"]
        cnt = s.cats.map(len)
        for lo, hi, label in ((0, 0, "0"), (1, 1, "1"), (2, 2, "2"), (3, 3, "3"), (4, 99, "4+")):
            m = (cnt >= lo) & (cnt <= hi)
            if m.sum():
                ml = m & s["last"]
                lines.append(f"| {label} | {int(m.sum())} | %{100 * s[m].worked.mean():.0f} | " +
                             (f"%{100 * s[ml].worked.mean():.0f} ({int(ml.sum())})" if ml.sum() else "–") + " |")
        lines.append("")
        for level, col in (("Kategori", "cats"), ("Kural", "rules")):
            items = sorted({x for v in s[col] for x in v})
            table = []
            for it in items:
                has = s[col].map(lambda v, it=it: it in v).to_numpy()
                n_with = int(has.sum())
                if n_with < MIN_N:
                    continue
                wl = has & s["last"].to_numpy()
                gmask = np.zeros(len(df), dtype=bool)
                gidx = np.flatnonzero((df.side == side).to_numpy())
                gmask[gidx[has]] = True
                cov = caught(gmask, side)
                table.append((s.worked[has].mean() - s.worked[~has].mean(), it, n_with, s.worked[has].mean(), s.worked[~has].mean(),
                              s.worked[wl].mean() if wl.sum() else float("nan"), int(wl.sum()), cov))
                res[f"{name}|{level}|{it}"] = {"n": n_with, "with": float(s.worked[has].mean()), "without": float(s.worked[~has].mean()),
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
