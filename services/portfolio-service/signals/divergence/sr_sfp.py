r"""SFP and S/R flip backtest (Aykut, 29 Nov 2026). Events: signals/divergence/levels.py (test, SFP fitil, SFP 2 mum, S/R flip retest).

  1. Real tops / bottoms (zigzag, 1h ... 1w): how many of them are at an event, against the ordinary candles making a new high (low).
  2. Each event alone as a signal: entry = the event's close, worked = X % from the entry before a close beyond the event's extreme
     (X: 15m 1.5 ... 1h 3 ... 1d 10 %), 100 candles; reference = every candle making a new high (low) of that frame.
  3. With the engine (trigger v2, 15m 30m 45m 1h): its success with / without an event at the signal candle.
  4. "What if we had entered at the SFP": every event with a divergence (RSI or CVD, rule 1 or the confirmed rule 2) at its top candle:
     entered at once (the event's close) or the engine's way (5 candles strict wait after the top candle).
Branches: the level's frame and source, the how-many-th test, the depth of the sweep, for a flip how strong the break was and how soon
price came back. Same event at the same entry from several levels counts once.

  .\venv\Scripts\python.exe -m signals.divergence.sr_sfp     -> signals/reports/sr-sfp.md + .json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.divergence.backtest2 import rule2_flags
from signals.divergence.levels import Frame, events, level_frames, levels
from signals.divergence.measure import LONG, SHORT, divergences
from signals.divergence.signal_success import LOWER, WINDOW, X
from signals.divergence.swings import TURN, zigzag
from signals.divergence.trigger_v2 import LAST_YEAR, WAIT, outcomes, signals
from signals.divergence.turns import load

TRADE = ("15m", "30m", "45m", "1h", "2h", "4h", "6h", "8h", "12h", "1d")
LTF, HTF = ("15m", "30m", "45m", "1h"), ("2h", "4h", "6h", "8h", "12h", "1d")
TURNS = ("1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w")
ENGINE = ("15m", "30m", "45m", "1h")
DIMS = ("kaynak", "kaçıncı", "derinlik", "kırılım", "dönüş")
MIN_N = 30
REPORT = Path(__file__).resolve().parents[1] / "reports" / "sr-sfp"
SIDES = ((SHORT, "N.U"), (LONG, "P.U"))


def label(ev: pd.DataFrame) -> pd.DataFrame:
    ev = ev.copy()
    flip = ev.phase == "flip"
    ev["tür"] = np.where(flip, "S/R flip", "seviye") + " · " + ev.kind
    ev["kaynak"] = ev.L + " " + ev.source
    ev["kaçıncı"] = np.select([ev.n == 1, ev.n == 2], ["1. test", "2. test"], "3.+ test")
    d = ev.depth
    ev["derinlik"] = np.where(ev.kind == "test (değmeden)", "değmeden", np.select([d < 0.3, d < 1], ["sığ (<0,3 ATR)", "orta (0,3–1 ATR)"], "derin (≥1 ATR)"))
    ev["kırılım"] = np.where(flip, np.select([ev.brk < 0.3, ev.brk < 1], ["zayıf kırılım (<0,3 ATR)", "orta kırılım (0,3–1 ATR)"], "güçlü kırılım (≥1 ATR)"), "–")
    ev["dönüş"] = np.where(flip, np.select([ev.since <= 3, ev.since <= 20], ["hemen döndü (≤3 mum)", "4–20 mumda döndü"], ">20 mumda döndü"), "–")
    return ev


def tags_of(r) -> set[str]:
    out = {"herhangi olay", r.tür}
    for dim in DIMS:
        v = getattr(r, dim)
        if v != "–":
            out.add(f"{r.tür} → {v}")
    return out


def candle_tags(ev: pd.DataFrame, side: int) -> dict[int, set[str]]:
    out: dict[int, set[str]] = {}
    for r in ev[ev.side == side].itertuples():
        t = tags_of(r)
        for c in range(int(r.a), int(r.e) + 1):
            out.setdefault(c, set()).update(t)
    return out


def pct(x) -> str:
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"%{100 * x:.0f}"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    names = set(TRADE) | set(TURNS) | {"5m"} | {L for F in set(TRADE) | set(TURNS) for L in level_frames(F)}
    frames = {f: load("BTC", f) for f in names}
    lv = {L: levels(L, frames[L]) for L in {L for F in set(TRADE) | set(TURNS) for L in level_frames(F)}}
    print("  seviyeler:", {L: len(v) for L, v in sorted(lv.items())}, flush=True)
    ev = {}
    for F in sorted(set(TRADE) | set(TURNS), key=lambda f: -len(frames[f])):
        fr = Frame(F, frames[F])
        ev[F] = label(pd.concat([events(fr, lv[L]) for L in level_frames(F)], ignore_index=True))
        print("  olaylar", F, len(ev[F]), flush=True)
    res, lines = {}, ["# SFP ve S/R flip backtesti (BYBIT:BTCUSD.P, 27.11.2023 – 27.11.2026)", "",
                         "Seviye = 1h / 4h / 1d / 1w ve işlem diliminin kendi pivotları (5 sol 5 sağ, 5. mumun kapanışında bilinir) ve zigzag uçları "
                         "(onaylandığı kapanışta bilinir). İşlem diliminde, kapanışlarla: yaklaşma = fitil seviyenin 0,3 ATR yakınına geldi; "
                         "test (değmeden) = değmeden içeride kapattı; SFP fitil = fitille geçti, içeride kapattı; SFP 2 mum = dışarıda kapattı, sonraki "
                         "içeride; kırılım = iki kapanış dışarıda → seviye döner (S/R flip) ve aynı kurallar diğer taraftan; flip iki kapanışla geri "
                         "kırılırsa ölür. Bir olaydan sonra seviye, fiyat X/2 % uzaklaşınca ya da dışarıda kapanınca yeniden sayılır. Seviye ömrü kendi "
                         "diliminin 300 mumu. Her karar yalnız kapanmış mumlarla verilir.", ""]

    # ---------- 1. real tops / bottoms
    lines += ["## 1. Gerçek tepe ve diplerde", "",
              "Tepe/dip = zigzag ucu (1h %3 … 1w %20). 'olay' = o mum bir olayın mumu (yaklaşma mumu veya SFP'nin dönüş mumu). Referans = o dilimde "
              "yeni tepe (dip) yapan sıradan mumlar. Kat = tepelerdeki oran / referanstaki oran (1 = ayırt etmiyor).", ""]
    pooled = {s: {"turn": [], "ref": []} for s, _ in SIDES}
    for side, name in SIDES:
        lines += [f"### {name} ({'tepeler' if side == SHORT else 'dipler'})", "",
                  "| Dilim | tepe/dip | herhangi olay | referans | kat | seviye SFP (fitil + 2 mum) | S/R flip (hepsi) | seviye test (değmeden) |", "|---|---|---|---|---|---|---|---|"]
        for F in TURNS:
            D = frames[F]
            h, l = D["high"].to_numpy(), D["low"].to_numpy()
            turns = np.array([i for i, k in zigzag(h, l, TURN[F]) if (k == 1) == (side == SHORT)])
            new = np.flatnonzero(np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]])
            ct = candle_tags(ev[F], side)
            tt, rt = [ct.get(int(i), set()) for i in turns], [ct.get(int(i), set()) for i in new]
            pooled[side]["turn"] += tt
            pooled[side]["ref"] += rt
            share = lambda ts, f: float(np.mean([f(t) for t in ts])) if ts else np.nan          # noqa: E731
            anyf = lambda t: "herhangi olay" in t                                               # noqa: E731
            sfp = lambda t: "seviye · SFP fitil" in t or "seviye · SFP 2 mum" in t              # noqa: E731
            flp = lambda t: any(x.startswith("S/R flip") for x in t)                             # noqa: E731
            tst = lambda t: "seviye · test (değmeden)" in t                                     # noqa: E731
            cells = []
            for f in (anyf, sfp, flp, tst):
                a, b = share(tt, f), share(rt, f)
                cells.append((a, b))
            res[f"1|{name}|{F}"] = {"n": len(tt), "any": cells[0], "sfp": cells[1], "flip": cells[2], "test": cells[3]}
            lines.append(f"| {F} | {len(tt)} | {pct(cells[0][0])} | {pct(cells[0][1])} | {cells[0][0] / cells[0][1]:.2f} | " +
                         " | ".join(f"{pct(a)} / {pct(b)} ({a / b:.2f})" if b else "–" for a, b in cells[1:]) + " |")
        lines.append("")
        tt, rt = pooled[side]["turn"], pooled[side]["ref"]
        items = sorted({x for t in tt for x in t})
        rows = []
        for it in items:
            a = np.mean([it in t for t in tt])
            b = np.mean([it in t for t in rt])
            k = int(sum(it in t for t in tt))
            if k >= MIN_N and b > 0:
                rows.append((a / b, it, k, a, b))
        rows.sort(key=lambda r: -r[0])
        lines += [f"#### {name}: dallar (1h … 1w toplam, en az {MIN_N} tepe/dip)", "", "| dal | tepe/dip | tepelerde | referansta | kat |", "|---|---|---|---|---|"]
        lines += [f"| {it} | {k} | {pct(a)} | {pct(b)} | **{q:.2f}** |" for q, it, k, a, b in rows]
        lines.append("")
        res[f"1|{name}|dallar"] = {it: {"n": k, "turns": a, "ref": b, "lift": q} for q, it, k, a, b in rows}
        print("  1.", name, flush=True)

    # ---------- 2. each event alone
    lines += ["## 2. Tek başına sinyal olarak", "",
              "Giriş = olayın kapanışı; başarılı = girişten X % (15m %1,5, 30m %2, 45m %2,5, 1h %3, 2h %4, 4h %5, 6h %6, 8h %7, 12h %8, 1d %10), olayın "
              "ucunun dışında bir kapanıştan önce, 100 mum içinde. Referans = o dilimde yeni tepe (dip) yapan her mum, aynı test. Aynı girişte birden "
              "çok seviye varsa bir kez sayılır.", ""]
    alone = {}
    for F in TRADE:
        D, e = frames[F], ev[F]
        e = e[e.e + WINDOW < len(D)].copy()
        e["worked"] = False
        for side, _ in SIDES:
            m = (e.side == side).to_numpy()
            if m.any():
                w, _, _ = outcomes(D, e.e[m].to_numpy(), e.ext[m].to_numpy(), side, X[F])
                e.loc[m, "worked"] = w
        e["last"] = D.index[e.e.to_numpy()] >= LAST_YEAR
        h, l = D["high"].to_numpy(), D["low"].to_numpy()
        ref = {}
        for side, name in SIDES:
            new = np.flatnonzero(np.r_[False, h[1:] > h[:-1]] if side == SHORT else np.r_[False, l[1:] < l[:-1]])
            new = new[new + WINDOW < len(D)]
            w, _, _ = outcomes(D, new, (h if side == SHORT else l)[new], side, X[F])
            last = D.index[new] >= LAST_YEAR
            ref[side] = (float(w.mean()), float(w[last].mean()))
        alone[F] = (e, ref)

    def rate(e: pd.DataFrame, mask) -> tuple[int, float, float, int]:
        s = e[mask].drop_duplicates(["side", "e"])
        sl = s[s["last"]]
        return len(s), (float(s.worked.mean()) if len(s) else np.nan), (float(sl.worked.mean()) if len(sl) else np.nan), len(sl)

    types = ["seviye · test (değmeden)", "seviye · SFP fitil", "seviye · SFP 2 mum", "S/R flip · test (değmeden)", "S/R flip · SFP fitil", "S/R flip · SFP 2 mum"]
    for side, name in SIDES:
        lines += [f"### {name}: dilim × olay (başarılı, n)", "", "| Dilim | referans | herhangi | " + " | ".join(types) + " |", "|---|---|---|" + "---|" * len(types)]
        for F in TRADE:
            e, ref = alone[F]
            cells = []
            for t in [None] + types:
                n, r, _, _ = rate(e, (e.side == side) & ((e["tür"] == t) if t else True))
                cells.append(f"{pct(r)} ({n})" if n else "–")
            lines.append(f"| {F} | {pct(ref[side][0])} | " + " | ".join(cells) + " |")
        lines.append("")
        for grp, frs in (("LTF (15m–1h)", LTF), ("HTF (2h–1d)", HTF)):
            E = pd.concat([alone[F][0].assign(F=F) for F in frs], ignore_index=True)
            E = E[E.side == side]
            refs = [alone[F][1][side] for F in frs]
            rows = []
            for t in types:
                for dim in (None,) + DIMS:
                    vals = [None] if dim is None else sorted(set(E.loc[E["tür"] == t, dim]) - {"–"})
                    for v in vals:
                        m = (E["tür"] == t) & ((E[dim] == v) if dim else True)
                        s = E[m].drop_duplicates(["F", "side", "e"])
                        if len(s) < MIN_N:
                            continue
                        sl = s[s["last"]]
                        rows.append((t, v or "hepsi", len(s), float(s.worked.mean()), float(sl.worked.mean()) if len(sl) else np.nan, len(sl)))
            lines += [f"#### {name} · {grp}: dallar (referans ortalaması {pct(np.mean([r[0] for r in refs]))}, son 1 yıl {pct(np.mean([r[1] for r in refs]))})", "",
                      "| olay | dal | n | başarılı | son 1 yıl (n) |", "|---|---|---|---|---|"]
            for t, v, n, r, rl, nl in rows:
                lines.append(f"| {t} | {v} | {n} | **{pct(r)}** | {pct(rl)} ({nl}) |")
                res[f"2|{name}|{grp}|{t}|{v}"] = {"n": n, "worked": r, "last": rl, "n_last": nl}
            lines.append("")
        print("  2.", name, flush=True)

    # ---------- 3. with the engine
    lines += ["## 3. Motorla (tetik v2, 15m 30m 45m 1h)", "",
              "Motorun sinyal mumu bir olayın mumuysa 'varken'. Başarı motorun kendi testi (girişten X %, tepenin dışında kapanıştan önce).", ""]
    for side, name in SIDES:
        rows = []
        for F in ENGINE:
            r = signals(F, frames, side)
            ct = candle_tags(ev[F], side)
            for j, w, t in zip(r["signal"], r["worked"], r["time"]):
                rows.append({"tags": ct.get(int(j), set()), "worked": bool(w), "last": bool(t >= LAST_YEAR)})
        S = pd.DataFrame(rows)
        items = sorted({x for v in S.tags for x in v})
        table = []
        for it in items:
            has = S.tags.map(lambda v, it=it: it in v).to_numpy()
            if has.sum() < MIN_N or (~has).sum() < MIN_N:
                continue
            hl = has & S["last"].to_numpy()
            d = S.worked[has].mean() - S.worked[~has].mean()
            table.append((d, it, int(has.sum()), S.worked[has].mean(), S.worked[~has].mean(), S.worked[hl].mean() if hl.sum() else np.nan, int(hl.sum())))
            res[f"3|{name}|{it}"] = {"n": int(has.sum()), "with": float(S.worked[has].mean()), "without": float(S.worked[~has].mean()),
                                     "last": float(S.worked[hl].mean()) if hl.sum() else None}
        table.sort(key=lambda x: -x[0])
        lines += [f"### {name}: motor {pct(S.worked.mean())} ({len(S)}; son 1 yıl {pct(S.worked[S['last']].mean())})", "",
                  "| olay / dal | n | varken | yokken | fark | son 1 yıl varken |", "|---|---|---|---|---|---|"]
        lines += [f"| {it} | {n} | {pct(w)} | {pct(wo)} | {100 * d:+.0f} | {pct(wl)} ({nl}) |" for d, it, n, w, wo, wl, nl in table]
        lines.append("")
        print("  3.", name, flush=True)

    # ---------- 4. entering at the SFP
    lines += ["## 4. SFP'de (olayda) girseydik: hemen mi, motor gibi 5 mum bekleyerek mi", "",
              "Olayların tepe mumunda uyumsuzluk (RSI veya CVD, 1. kural veya onaylı 2. kural) var mı. 'Hemen' = olayın kapanışında giriş. "
              "'5 mum' = tepe mumundan 5 mum sonra, arada tepenin dışında kapanış yoksa (motorun beklemesi); kapanış olduysa işlem yok. "
              "100 olayda kazanılan = başarılı / bütün olaylar (bekleyişte elenen işlem açılmadı sayılır, kayıp değil).", ""]
    for side, name in SIDES:
        lines += [f"### {name}", "", "| Dilim | olay | uyumsuzluk | hemen: başarılı | 5 mum: açılan | 5 mum: başarılı | 100 olayda kazanılan hemen / 5 mum | "
                  "uyumsuzluksuz hemen |", "|---|---|---|---|---|---|---|---|"]
        for grp, frs in (("LTF", LTF), ("HTF", HTF)):
            tot = {"n": 0, "div": 0, "now": 0, "open": 0, "wait": 0, "nodiv_n": 0, "nodiv_w": 0}
            for F in frs:
                D, (e, _) = frames[F], alone[F]
                e = e[(e.side == side) & e.kind.str.startswith("SFP")].drop_duplicates(["side", "e"])
                e = e[e.e + WAIT + WINDOW < len(D)]
                if not len(e):
                    continue
                hi_ = D["high"].to_numpy() if side == SHORT else -D["low"].to_numpy()
                top = np.where(hi_[e.e.to_numpy()] > hi_[e.a.to_numpy()], e.e.to_numpy(), e.a.to_numpy())
                div = divergences(D, side, "RSI")[top] | divergences(D, side, "CVD")[top]
                lower = frames[LOWER[F]] if F in LOWER else None
                for col in ("rsi", "cvd"):
                    rest = np.flatnonzero(~div)
                    if len(rest) and lower is not None:
                        div[rest] |= rule2_flags(D, side, col, lower, top[rest])
                c = D["close"].to_numpy()
                ext = e.ext.to_numpy()
                held = np.ones(len(e), dtype=bool)
                for k in range(1, WAIT + 1):
                    held &= (c[top + k] <= ext) if side == SHORT else (c[top + k] >= ext)
                now = e.worked.to_numpy()
                wait_w = np.zeros(len(e), dtype=bool)
                if held.any():
                    wait_w[held], _, _ = outcomes(D, top[held] + WAIT, ext[held], side, X[F])
                n, nd = len(e), int(div.sum())
                cells = (n, nd, now[div].mean() if nd else np.nan, held[div].mean() if nd else np.nan,
                         wait_w[div & held].mean() if (div & held).any() else np.nan, now[div].sum(), wait_w[div & held].sum(), now[~div].mean())
                res[f"4|{name}|{F}"] = {"n": n, "div": nd, "now": cells[2], "open": cells[3], "wait": cells[4], "nodiv_now": cells[7]}
                lines.append(f"| {F} | {n} | {nd} | {pct(cells[2])} | {pct(cells[3])} | {pct(cells[4])} | "
                             f"{100 * cells[5] / max(nd, 1):.0f} / {100 * cells[6] / max(nd, 1):.0f} | {pct(cells[7])} |")
                tot["n"] += n
                tot["div"] += nd
                tot["now"] += int(cells[5])
                tot["open"] += int((div & held).sum())
                tot["wait"] += int(cells[6])
                tot["nodiv_n"] += int((~div).sum())
                tot["nodiv_w"] += int(now[~div].sum())
            d = max(tot["div"], 1)
            lines.append(f"| **{grp}** | {tot['n']} | {tot['div']} | **{pct(tot['now'] / d)}** | {pct(tot['open'] / d)} | "
                         f"**{pct(tot['wait'] / max(tot['open'], 1))}** | {100 * tot['now'] / d:.0f} / {100 * tot['wait'] / d:.0f} | "
                         f"{pct(tot['nodiv_w'] / max(tot['nodiv_n'], 1))} |")
        lines.append("")
        print("  4.", name, flush=True)

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    REPORT.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(REPORT.with_suffix(".md"))


if __name__ == "__main__":
    main()
