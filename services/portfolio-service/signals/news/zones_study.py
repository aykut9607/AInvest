"""News tone in weekly accumulation and distribution zones (Aykut, 7 Dec 2026).

The question: is negative news more dominant in accumulation zones (weekly bottoms) and positive news more dominant in
distribution zones (weekly tops) than in ordinary weeks? This is a descriptive study, not a trading signal.

Data
  news B : 3 years (Dec 2023 - Dec 2026), blind stratified sample (signals/news/sample.py) labelled by hand,
           each label = +/- and tags c (crypto), m (US stocks / macro), p (price report)
  news A : Aug - Dec 2026, every message labelled (signals/news/study.py), used as a second, short check
  zones  : signals/news/zones.py (weekly zigzag, BTC 20 %, S&P 500 5 %)

Scope: BTC uses crypto and macro news (c or m), S&P 500 uses macro news (m). "Without price reports" drops every label
that carries p, because "BTC fell below 60k" in a bottom zone is the price itself, not news about something else.

Estimates: round 1 sampled zone weeks at 24 messages and other weeks at 12; round 2 (signals/news/sample_dips.py) read
every remaining message of the dip weeks, round 3 (signals/news/sample_tops.py) every remaining message of the top weeks,
each mixed with decoys from other weeks so the labeller could not tell them apart.
Each read message is weighted by (messages in its week / read in its week). Wilson intervals use the effective sample size (Kish).
Permutation test: the zone calendar is shifted in time circularly (zone lengths and spacing kept) and the same
difference is recomputed for every shift; p = share of shifts at least as extreme as the real calendar.

  .\\venv\\Scripts\\python.exe -m signals.news.zones_study
"""

from __future__ import annotations

import json
import math
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from signals.news.fear_study import flip_p, sign_p
from signals.news.sample import SKIP, monday, norm
from signals.news.zones import THRESHOLD, Zone, zones

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "news"
REPORT = ROOT / "signals" / "reports" / "haber-birikim-dagitim.md"
REPORT_JSON = ROOT / "signals" / "reports" / "haber-birikim-dagitim.json"
MIN_WEEK_LABELS = 3     # a week counts in the "dominant" table only with at least this many directional labels
NEAR_WEEKS = 8          # local baseline: ordinary weeks within this many weeks of a zone (controls slow drift in tone)
FIRST_WEEK = date(2023, 11, 27)   # first full week of news B
LABEL = re.compile(r"(\d+)([+-])([cmp]+)")


# ---------------------------------------------------------------- loading

def read_labels(name: str) -> dict[int, tuple[int, str]]:
    out = {}
    for tok in (DATA / name).read_text(encoding="utf-8").split():
        m = LABEL.fullmatch(tok)
        if not m:
            raise ValueError(f"bad label {tok!r} in {name}")
        out[int(m.group(1))] = (1 if m.group(2) == "+" else -1, m.group(3))
    return out


def in_scope(asset: str, tags: str, with_p: bool) -> bool:
    if not with_p and "p" in tags:
        return False
    return ("m" in tags) if asset == "SPX" else ("c" in tags or "m" in tags)


def news_b() -> list[dict]:
    """Sampled messages of B with week, weight and label (label None = read, judged unclear)."""
    msgs = json.loads((DATA / "messages_b.json").read_text(encoding="utf-8"))
    seen, kept = set(), defaultdict(int)
    for m in sorted(msgs, key=lambda m: m["id"]):
        t = m["t"].strip()
        if len(t) < 20 or SKIP.search(t) or norm(t) in seen:
            continue
        seen.add(norm(t))
        kept[monday(m["d"])] += 1
    sample = json.loads((DATA / "sample_b.json").read_text(encoding="utf-8"))
    # Round 2: every dip-week message not read in round 1, mixed with decoys from other weeks.
    # Round 3: every top-week message not read before, mixed with decoys (signals/news/sample_tops.py).
    for name in ("extra_b.json", "extra_top_b.json"):
        extra = DATA / name
        if extra.exists():
            sample += json.loads(extra.read_text(encoding="utf-8"))
    labels = read_labels("labels_b.txt")
    picked = defaultdict(int)
    for s in sample:
        picked[monday(s["d"])] += 1
    return [{"day": datetime.fromtimestamp(s["d"], timezone.utc).date(), "week": monday(s["d"]),
             "w": kept[monday(s["d"])] / picked[monday(s["d"])], "lab": labels.get(s["k"])} for s in sample]


def news_a() -> list[dict]:
    """Every message of A once (same text kept once), weight 1."""
    msgs = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))
    labels = read_labels("labels.txt")
    seen, out = set(), []
    for m in sorted(msgs, key=lambda m: m["id"]):
        key = norm(m["t"])
        if key in seen:
            continue
        seen.add(key)
        out.append({"day": datetime.fromtimestamp(m["d"], timezone.utc).date(), "week": monday(m["d"]), "w": 1.0,
                    "lab": labels.get(m["id"])})
    return out


def daily_series(name: str) -> dict[date, float]:
    rows = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
    key = "value" if name == "FNG" else "close"
    return {date.fromisoformat(r["date"]): float(r[key]) for r in rows}


# ---------------------------------------------------------------- statistics

def wilson(share: float, n_eff: float, z: float = 1.96) -> tuple[float, float]:
    if n_eff <= 0:
        return (math.nan, math.nan)
    d = 1 + z * z / n_eff
    c = (share + z * z / (2 * n_eff)) / d
    h = z * math.sqrt(share * (1 - share) / n_eff + z * z / (4 * n_eff * n_eff)) / d
    return (c - h, c + h)


def tally(rows: list[dict]) -> dict:
    """Weighted +/- totals of directional labels."""
    pw = sum(r["w"] for r in rows if r["sign"] > 0)
    nw = sum(r["w"] for r in rows if r["sign"] < 0)
    ws = [r["w"] for r in rows]
    n_eff = (sum(ws) ** 2 / sum(w * w for w in ws)) if ws else 0.0
    tot = pw + nw
    neg = nw / tot if tot else math.nan
    return {"n": len(rows), "n_eff": n_eff, "neg": neg, "pos": 1 - neg if tot else math.nan,
            "ratio": (nw / pw) if pw else math.nan, "neg_ci": wilson(neg, n_eff) if tot else (math.nan, math.nan)}


def zone_of(day: date, zs: list[Zone]) -> Zone | None:
    for z in zs:
        if z.start <= day <= z.end:
            return z
    return None


def directional(rows: list[dict], asset: str, with_p: bool, zs: list[Zone]) -> list[dict]:
    out = []
    for r in rows:
        if r["lab"] is None or not in_scope(asset, r["lab"][1], with_p):
            continue
        z = zone_of(r["day"], zs)
        out.append({**r, "sign": r["lab"][0], "zone": z, "kind": z.kind if z else "dışı"})
    return out


def permutation(rows: list[dict], zs: list[Zone], weeks: list[date]) -> dict:
    """Shift the whole zone calendar by k weeks (circular) and recompute the two differences."""
    idx = {w: i for i, w in enumerate(weeks)}
    t = len(weeks)
    pos, neg = np.zeros(t), np.zeros(t)
    for r in rows:
        i = idx.get(r["week"])
        if i is None:
            continue
        (pos if r["sign"] > 0 else neg)[i] += r["w"]
    mask = np.zeros(t, dtype=int)   # 1 = dip, 2 = tepe
    for z in zs:
        d = z.start
        while d <= z.end:
            if d in idx:
                mask[idx[d]] = 1 if z.kind == "dip" else 2
            d += timedelta(days=7)

    def stats(m):
        def share(sel, side):
            p, n = pos[sel].sum(), neg[sel].sum()
            return (n if side < 0 else p) / (p + n) if p + n else math.nan
        out_ = m == 0
        return (share(m == 1, -1) - share(out_, -1), share(m == 2, 1) - share(out_, 1))

    real = stats(mask)
    shifts = [stats(np.roll(mask, k)) for k in range(1, t)]
    dip_p = (1 + sum(s[0] >= real[0] for s in shifts if not math.isnan(s[0]))) / (1 + len(shifts))
    top_p = (1 + sum(s[1] >= real[1] for s in shifts if not math.isnan(s[1]))) / (1 + len(shifts))
    return {"dip_diff": real[0], "dip_p": dip_p, "tepe_diff": real[1], "tepe_p": top_p, "shifts": len(shifts)}


def two_prop_p(a: dict, b: dict, side: str) -> float:
    """One-sided z test (a > b) on the share, with effective sample sizes."""
    pa, pb, na, nb = a[side], b[side], a["n_eff"], b["n_eff"]
    if not (na and nb) or math.isnan(pa) or math.isnan(pb):
        return math.nan
    pool = (pa * na + pb * nb) / (na + nb)
    se = math.sqrt(pool * (1 - pool) * (1 / na + 1 / nb))
    return 0.5 * math.erfc(((pa - pb) / se) / math.sqrt(2)) if se else math.nan


def near_weeks(weeks_kind: dict[date, str], zs: list[Zone], kind: str) -> set[date]:
    out = set()
    for z in zs:
        if z.kind != kind:
            continue
        for k in range(1, NEAR_WEEKS + 1):
            for d in (z.start - timedelta(days=7 * k), z.end - timedelta(days=6) + timedelta(days=7 * k)):
                if d not in weeks_kind:
                    out.add(d)
    return out


def fear_test(fear: dict[date, float], weeks: list[date], zs: list[Zone], high_is_fear: bool) -> dict:
    """Weekly mean of the fear gauge in dip / tepe / outside weeks, with the same calendar-shift test.

    p_dip: share of shifts whose dip weeks are at least as fearful (vs outside) as the real ones; p_tepe: the same for
    calm / greed in top weeks."""
    idx = {w: i for i, w in enumerate(weeks)}
    vals = np.full(len(weeks), np.nan)
    acc = defaultdict(list)
    for d, v in fear.items():
        w = d - timedelta(days=d.weekday())
        if w in idx:
            acc[w].append(v)
    for w, v in acc.items():
        vals[idx[w]] = float(np.mean(v))
    mask = np.zeros(len(weeks), dtype=int)
    for z in zs:
        d = z.start
        while d <= z.end:
            if d in idx:
                mask[idx[d]] = 1 if z.kind == "dip" else 2
            d += timedelta(days=7)

    def means(m):
        return tuple(float(np.nanmean(vals[m == k])) for k in (1, 2, 0))

    real = means(mask)
    shifts = [means(np.roll(mask, k)) for k in range(1, len(weeks))]
    f = 1 if high_is_fear else -1   # f * (value - outside) > 0 means more fear
    return {"dip": real[0], "tepe": real[1], "dışı": real[2],
            "p_dip": (1 + sum(f * (s[0] - s[2]) >= f * (real[0] - real[2]) for s in shifts)) / (1 + len(shifts)),
            "p_tepe": (1 + sum(-f * (s[1] - s[2]) >= -f * (real[1] - real[2]) for s in shifts)) / (1 + len(shifts))}


MIN_ZONE_LABELS = 5     # a zone enters the per-zone comparison only with this many directional labels
MIN_NEAR_LABELS = 10    # ... and this many in its surroundings


def zone_local(rows: list[dict], zs: list[Zone], weeks_kind: dict[date, str], side: str = "both") -> dict:
    """Each zone's news tone against its own surroundings: ordinary weeks within NEAR_WEEKS before and/or after.

    diff = zone share - surroundings share, with share = negative share for dips and positive share for tops, so a
    positive diff is the expected direction ("more bad news at a dip", "more good news at a top"). Per kind: share of
    zones in the expected direction (sign test) and mean difference (sign-flip test)."""
    out_rows = []
    for z in zs:
        zr = [r for r in rows if r["zone"] is z]
        lo = z.start - timedelta(days=7 * NEAR_WEEKS) if side != "after" else z.end
        hi = z.end + timedelta(days=7 * NEAR_WEEKS) if side != "before" else z.start
        nr = [r for r in rows if r["kind"] == "dışı" and lo < r["week"] < hi
              and (side == "both" or (r["week"] < z.start) == (side == "before"))]
        if len(zr) < MIN_ZONE_LABELS or len(nr) < MIN_NEAR_LABELS:
            continue
        key = "neg" if z.kind == "dip" else "pos"
        zt, nt = tally(zr), tally(nr)
        out_rows.append({"kind": z.kind, "start": z.start.isoformat(), "end": z.end.isoformat(), "n": zt["n"],
                         "n_near": nt["n"], "zone": zt[key], "near": nt[key], "diff": zt[key] - nt[key]})
    out = {"rows": out_rows}
    for kind in ("dip", "tepe"):
        d = np.array([r["diff"] for r in out_rows if r["kind"] == kind])
        k = int(np.sum(d > 0))
        out[kind] = {"n": len(d), "expected": k, "share": k / len(d) if len(d) else math.nan,
                     "mean_diff": float(d.mean()) if len(d) else math.nan,
                     "median_diff": float(np.median(d)) if len(d) else math.nan,
                     "p_sign": sign_p(k, len(d)) if len(d) else math.nan, "p_flip": flip_p(d) if len(d) else math.nan}
    return out


def dominant_weeks(rows: list[dict], weeks_kind: dict[date, str]) -> dict:
    """Share of weeks where negative (dip, outside) or positive (tepe, outside) news outweighs the other side."""
    per = defaultdict(lambda: [0.0, 0.0, 0])
    for r in rows:
        p = per[r["week"]]
        p[0 if r["sign"] > 0 else 1] += r["w"]
        p[2] += 1
    out = {}
    for kind in ("dip", "tepe", "dışı"):
        ws = [v for w, v in per.items() if weeks_kind.get(w, "dışı") == kind and v[2] >= MIN_WEEK_LABELS]
        out[kind] = {"weeks": len(ws), "neg_dom": sum(v[1] > v[0] for v in ws) / len(ws) if ws else math.nan,
                     "pos_dom": sum(v[0] > v[1] for v in ws) / len(ws) if ws else math.nan}
    return out


# ---------------------------------------------------------------- per asset

def study(asset: str, b: list[dict], a: list[dict]) -> dict:
    zs = [z for z in zones(asset) if z.end >= FIRST_WEEK]
    weeks = sorted({r["week"] for r in b if r["week"] >= FIRST_WEEK})
    weeks_kind = {}
    for z in zs:
        d = z.start
        while d <= z.end:
            weeks_kind[d] = z.kind
            d += timedelta(days=7)
    fear = daily_series("FNG" if asset == "BTC" else "VIX")
    res = {"asset": asset, "threshold": THRESHOLD[asset], "variants": {}}
    for with_p in (False, True):
        rows = directional([r for r in b if r["week"] >= FIRST_WEEK], asset, with_p, zs)
        groups = {k: tally([r for r in rows if r["kind"] == k]) for k in ("dip", "tepe", "dışı")}
        groups["hepsi"] = tally(rows)
        per_zone = []
        for z in zs:
            zr = [r for r in rows if r["zone"] is z]
            fv = [v for d, v in fear.items() if z.start <= d <= z.end]
            per_zone.append({"kind": z.kind, "start": z.start.isoformat(), "end": z.end.isoformat(), "weeks": z.weeks,
                             "extreme": z.extreme, "next_move": z.next_move, "fear": float(np.mean(fv)) if fv else None,
                             **{k: v for k, v in tally(zr).items() if k != "neg_ci"}})
        a_rows = directional(a, asset, with_p, zs)
        local = {}
        for kind, side in (("dip", "neg"), ("tepe", "pos")):
            nw = near_weeks(weeks_kind, zs, kind)
            base = tally([r for r in rows if r["kind"] == "dışı" and r["week"] in nw])
            local[kind] = {"base": base, "p": two_prop_p(groups[kind], base, side)}
        res["variants"]["fiyat dahil" if with_p else "fiyat hariç"] = {
            "groups": groups, "perm": permutation(rows, zs, weeks), "weeks": dominant_weeks(rows, weeks_kind),
            "per_zone": per_zone, "local": local,
            "zone_local": {s_: zone_local(rows, zs, weeks_kind, s_) for s_ in ("both", "before", "after")},
            "news_a": {k: tally([r for r in a_rows if r["kind"] == k]) for k in ("dip", "tepe", "dışı")},
        }
    res["fear"] = fear_test(fear, weeks, zs, high_is_fear=asset == "SPX")
    fear_out = [v for d, v in fear.items() if d >= FIRST_WEEK and weeks_kind.get(d - timedelta(days=d.weekday())) is None]
    res["fear_outside"] = float(np.mean(fear_out)) if fear_out else None
    res["zone_weeks"] = {k: sum(v == k for v in weeks_kind.values() if True) for k in ("dip", "tepe")}
    res["weeks_total"] = len(weeks)
    return res


# ---------------------------------------------------------------- report

def pct(v, d=0):
    return "—" if v is None or (isinstance(v, float) and math.isnan(v)) else f"%{v * 100:.{d}f}".replace(".", ",")


def num(v, d=2):
    return "—" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.{d}f}".replace(".", ",")


def thousands(v) -> str:
    return f"{v:,.0f}".replace(",", ".")


def pts(v):
    return f"{v * 100:+.1f}".replace(".", ",") + " puan"


def p_text(p):
    return f"{p:.3f}".replace(".", ",") if p >= 0.001 else "< 0,001"


def verdict(p):
    return "anlamlı" if p < 0.05 else ("sınırda" if p < 0.10 else "anlamlı değil")


def report(results: list[dict], meta: dict) -> str:
    name = {"BTC": "Bitcoin", "SPX": "S&P 500"}
    fear_name = {"BTC": "Korku-Açgözlülük endeksi, 0 = aşırı korku", "SPX": "VIX, yüksek = korku"}
    tone_ps = [p for r in results for v in (r["variants"]["fiyat hariç"],)
               for p in (v["perm"]["dip_p"], v["perm"]["tepe_p"], v["local"]["dip"]["p"], v["local"]["tepe"]["p"])]
    tone_found = any(p < 0.05 for p in tone_ps)
    L = ["# Fiyat tepelerinde ve diplerinde haberlerin tonu: BTC ve S&P 500, son 3 yıl", "",
         f"*Üretildi: {meta['generated']} · kod: `signals/news/zones_study.py` · veri: {meta['period']}*", "",
         "> **Bu bir alım-satım sinyali değildir.** Çalışma, fiyat haftalık birikim (dip) ve dağıtım (tepe) "
         "bölgelerindeyken yayımlanan haberlerin olumlu ya da olumsuz tonunu ve piyasadaki korku düzeyini sıradan "
         "haftalarla karşılaştırır. Amaç uygulamayı kullananlara ve değerlendirenlere ön bilgi vermektir. Bulgular "
         "ilişkidir; nedensellik ya da bilinçli yönlendirme bu veriyle kanıtlanamaz.", "",
         "## Sonuç", ""]
    if tone_found:
        hits = []
        for r in results:
            v = r["variants"]["fiyat hariç"]
            for key, p in (("sıradan haftalara göre dipte", v["perm"]["dip_p"]),
                           ("sıradan haftalara göre tepede", v["perm"]["tepe_p"]),
                           ("kendi çevresine göre dipte", v["local"]["dip"]["p"]),
                           ("kendi çevresine göre tepede", v["local"]["tepe"]["p"])):
                if p < 0.05:
                    hits.append(f"{name[r['asset']]}, {key} (p = {p_text(p)})")
        L.append(f"- **Haber tonu:** {len(tone_ps)} karşılaştırmadan {len(hits)} tanesi p < 0,05: " + "; ".join(hits)
                 + f". {len(tone_ps)} test yapıldığı için bu tek başına zayıf bir kanıt (hepsi için ortak sınır "
                 f"0,05 / {len(tone_ps)} = {num(0.05 / len(tone_ps), 3)}). Kalan karşılaştırmalarda fark yok.")
    else:
        L.append("- **Haber tonu:** dip ve tepe bölgelerinde haberlerin olumlu/olumsuz dağılımı sıradan haftalardan "
                 "istatistiksel olarak farklı değil. \"Dipte olumsuz haber, tepede olumlu haber baskın\" varsayımı bu "
                 "veriyle **desteklenmedi** (bütün karşılaştırmalarda p > 0,05). Fiyat raporları sayılınca BTC diplerinde "
                 "olumsuz pay artıyor, ama bunlar fiyatın düştüğünü bildiren mesajlar; ayrı bir bilgi değil.")
    for r in results:
        fr = r["fear"]
        L.append(f"- **Piyasa korkusu, {name[r['asset']]}** ({fear_name[r['asset']]}): dip haftalarında ortalama "
                 f"{num(fr['dip'], 1)}, tepe haftalarında {num(fr['tepe'], 1)}, sıradan haftalarda {num(fr['dışı'], 1)}. "
                 f"Dipte daha çok korku: p = {p_text(fr['p_dip'])} ({verdict(fr['p_dip'])}); tepede daha az korku: "
                 f"p = {p_text(fr['p_tepe'])} ({verdict(fr['p_tepe'])}).")
    L += ["", "**Bölge = sürecin tamamı.** Bir tepe ya da dip tek bir mum değil: fiyat haftalık kapanışla uç seviyeye "
          "yakın kaldığı sürece o haftaların hepsi aynı dağıtım (tepe) ya da birikim (dip) bölgesidir ve haberler bu "
          "sürecin tamamında sayıldı. Tepe ve dip haftalarının **bütün** mesajları okundu (2. ve 3. tur); sıradan "
          "haftalar örneklendi.", ""]
    L += zone_local_summary(results)
    L += ["", "Kullanıcı için anlamı: dip bölgelerinde piyasa belirgin biçimde korkulu; tepe bölgelerinde korku "
          "çevresindeki haftalardan biraz düşük, ama fark küçük. Haber akışının tonu daha zayıf ayırt ediyor: BTC "
          "diplerinde haberler hem bütün dönemden hem kendi çevresinden belirgin biçimde daha olumsuz; BTC tepelerinde "
          "olumlu haber payı sıradan haftalardan farklı değil. S&P 500'de tepe bölgelerinin çoğunda makro haberler "
          "çevresindeki haftalardan daha olumlu, ama bütün dönemle karşılaştırınca fark yok ve sayı az. Yani "
          "\"haberler çok kötü, dip burası\" ya da \"haberler çok iyi, tepe burası\" diye **işlem yapılacak** bir "
          "dayanak yok; ama \"dipte haber ve korku kötü, fiyat yine de dönüyor\" gözlemi BTC'de ve korkuda net. "
          "Daha uzun dönemli korku çalışması (VIX 1990'dan, BTC 2018'den): `signals/reports/korku-tepe-dip.md`.", "",
          "## Rakamlar (fiyat raporları hariç)", ""]
    for r in results:
        v = r["variants"]["fiyat hariç"]
        g, pm, lc = v["groups"], v["perm"], v["local"]
        L += [f"**{name[r['asset']]}** ({'kripto + makro' if r['asset'] == 'BTC' else 'makro'} haberler):",
              f"- Dip bölgelerinde olumsuz payı **{pct(g['dip']['neg'])}** (%95 aralık {pct(g['dip']['neg_ci'][0])}–"
              f"{pct(g['dip']['neg_ci'][1])}); sıradan haftalarda {pct(g['dışı']['neg'])}. Olumsuz/olumlu oranı "
              f"{num(g['dip']['ratio'])}, sıradan haftalarda {num(g['dışı']['ratio'])}. Fark {pts(pm['dip_diff'])}, "
              f"p = {p_text(pm['dip_p'])} ({verdict(pm['dip_p'])}).",
              f"- Tepe bölgelerinde olumlu payı **{pct(g['tepe']['pos'])}**; sıradan haftalarda {pct(g['dışı']['pos'])}. "
              f"Fark {pts(pm['tepe_diff'])}, p = {p_text(pm['tepe_p'])} ({verdict(pm['tepe_p'])}).",
              f"- Kendi çevresiyle (önceki ve sonraki {NEAR_WEEKS} sıradan hafta): dipte olumsuz {pct(g['dip']['neg'])}, "
              f"çevresinde {pct(lc['dip']['base']['neg'])} (p = {p_text(lc['dip']['p'])}); tepede olumlu "
              f"{pct(g['tepe']['pos'])}, çevresinde {pct(lc['tepe']['base']['pos'])} (p = {p_text(lc['tepe']['p'])}).", ""]
    L += ["p: gerçek bölge takvimi, aynı bölgeler zamanda kaydırılınca elde edilen farkların kaçta birinden daha uç; "
          "0,05'in altı \"şansla açıklanması zor\" demektir.", "",
          "## Yöntem", "",
          "**Bölgeler.** Haftalık mumlarda yüzdelik zigzag ile dönüş noktaları bulundu (BTC %20, S&P 500 %5; ikisi de "
          "medyan haftalık aralığın yaklaşık 2,2 katı). Tepe tek bir mum değil: dönüş haftasının çevresinde, kapanışın "
          "tepeye bir medyan haftalık aralık (BTC %8,7, S&P %2,4) kadar yakın kaldığı ardışık haftalar **dağıtım bölgesi**; "
          "diplerde aynısı **birikim bölgesi**. Bölgeden sonra fiyat en az eşik kadar ters yöne gitmiş olmalı (son bölge "
          "hariç, onun hareketi tabloda). Bölgeler komşu dönüş noktalarını aşmaz.", "",
          f"**Haberler.** Ana kaynak: bir Türkçe kripto ve piyasa haber kanalı, {meta['period']}, "
          f"{thousands(meta['b_kept'])} benzersiz mesaj (listeleme duyuruları ve 20 karakterden kısa mesajlar çıkarıldı). "
          f"Hepsini elle etiketlemek mümkün olmadığından üç turda **kör** okundu. 1. tur, katmanlı rastgele örnek: bölge "
          f"haftalarından haftada 24, diğer haftalardan 12 mesaj. 2. tur: dip haftalarının kalan **bütün** mesajları, "
          f"diğer haftalardan rastgele seçilmiş yem mesajlarla (her 10 mesajdan yaklaşık 3'ü) karıştırılarak. 3. tur: "
          f"tepe haftalarının kalan **bütün** mesajları, aynı şekilde yemlerle (her 5 mesajdan yaklaşık 1'i). Toplam "
          f"{thousands(meta['b_sample'])} mesaj okundu. Mesajlar karıştırılıp tarihsiz ve kimliksiz gösterildi; etiketleyen, "
          f"mesajın bir bölgeye düşüp düşmediğini göremedi. Tahminlerde her mesaj kendi haftasında okunan payla "
          f"ağırlıklandırıldı (haftadaki mesaj / okunan mesaj).", "",
          rounds_text(meta["rounds"]), "",
          f"İkinci kaynak (kısa kontrol): başka bir haber kanalının Ağustos–Aralık 2026 arası bütün mesajları "
          f"({thousands(meta['a_labels'])} etiket). Yalnız son birkaç bölgeyi kapsıyor.", "",
          "**Etiketler.** Her mesaj ya `+` (piyasa için olumlu), `−` (olumsuz) ya da belirsiz (etiketsiz). Belirsizler "
          f"hesaba girmez (örnekte {thousands(meta['b_labelled'])} / {thousands(meta['b_sample'])} mesaj yönlü). Konu etiketi: c kripto, m ABD "
          "hisse / makro, p fiyat raporu. Kurallar:", "",
          "- Olumlu: beklenti altı enflasyon (TÜFE, ÜFE, PCE), Fed indirimi ya da güvercin sinyali, güçlü büyüme ve istihdam "
          "verisi, ateşkes ve anlaşmalar, tarife indirimi, ETF girişleri, şirketlerin BTC alımı, kripto lehine düzenleme.",
          "- Olumsuz: savaşın tırmanması, tarife artışı, şahin Fed, beklenti üstü enflasyon, zayıf veri, ETF çıkışları, "
          "büyük cüzdanlardan borsaya transfer (ör. devlet satışları), büyük borsa hack'leri, kriptoya karşı düzenleme.",
          "- Fiyat raporları (\"BTC 60 bin doların altına indi\", \"ABD borsaları yükselişle açıldı\") ayrı işaretlendi (p). "
          "Bunlar fiyatın kendisi olduğu için ana sonuçlar **fiyat raporları hariç** verildi; dahil hali ayrıca.",
          "- Kapsam: BTC için kripto ve makro haberler, S&P 500 için yalnız makro haberler.", "",
          "**Ölçü.** Bölgedeki yönlü haberlerin olumsuz payı (dip) ve olumlu payı (tepe), bölge dışındaki haftalarla "
          "karşılaştırıldı. %95 aralık Wilson (etkin örnek büyüklüğüyle). Anlamlılık: bölge takvimi haftalarca kaydırılarak "
          "(dairesel, bütün kaydırmalar) aynı fark yeniden hesaplandı; p = gerçek farka eşit ya da büyük çıkan kaydırma payı.", ""]
    for r in results:
        L += [f"## {name[r['asset']]}", "",
              f"Haftalık zigzag eşiği %{r['threshold']:.0f}; dönemde {r['zone_weeks']['dip']} dip ve "
              f"{r['zone_weeks']['tepe']} tepe haftası, toplam {r['weeks_total']} hafta.", ""]
        for vname in ("fiyat hariç", "fiyat dahil"):
            v = r["variants"][vname]
            g, pm, wk = v["groups"], v["perm"], v["weeks"]
            L += [f"### Haberlerin tonu, {vname}", "",
                  "| Bölge | Yönlü haber (örnek) | Olumsuz payı | %95 aralık | Olumlu payı | Olumsuz / olumlu |",
                  "|---|---|---|---|---|---|"]
            for k, lab in (("dip", "Dip (birikim)"), ("tepe", "Tepe (dağıtım)"), ("dışı", "Bölge dışı"), ("hepsi", "Hepsi")):
                t = g[k]
                L.append(f"| {lab} | {t['n']} | {pct(t['neg'], 1)} | {pct(t['neg_ci'][0], 1)}–{pct(t['neg_ci'][1], 1)} | "
                         f"{pct(t['pos'], 1)} | {num(t['ratio'])} |")
            L += ["", f"- Dip − bölge dışı, olumsuz payı: {pts(pm['dip_diff'])} (p = {p_text(pm['dip_p'])}).",
                  f"- Tepe − bölge dışı, olumlu payı: {pts(pm['tepe_diff'])} (p = {p_text(pm['tepe_p'])}).",
                  f"- Haftalık bakış (en az {MIN_WEEK_LABELS} yönlü haberi olan haftalar): olumsuz haberin baskın olduğu "
                  f"hafta payı dipte {pct(wk['dip']['neg_dom'])} ({wk['dip']['weeks']} hafta), bölge dışında "
                  f"{pct(wk['dışı']['neg_dom'])} ({wk['dışı']['weeks']}); olumlu haberin baskın olduğu hafta payı tepede "
                  f"{pct(wk['tepe']['pos_dom'])} ({wk['tepe']['weeks']}), bölge dışında {pct(wk['dışı']['pos_dom'])}.", ""]
            lc = v["local"]
            L += [f"- Yerel karşılaştırma (bölgenin önceki ve sonraki {NEAR_WEEKS} sıradan haftası; haber tonu yıllar "
                  f"içinde değiştiği için): dip çevresinde olumsuz payı {pct(lc['dip']['base']['neg'], 1)} "
                  f"({lc['dip']['base']['n']} haber), fark p = {p_text(lc['dip']['p'])}; tepe çevresinde olumlu payı "
                  f"{pct(lc['tepe']['base']['pos'], 1)} ({lc['tepe']['base']['n']} haber), fark p = "
                  f"{p_text(lc['tepe']['p'])}.", ""]
            na = v["news_a"]
            L += [f"İkinci kaynak (Ağu–Ara 2026): dip {na['dip']['n']} haber, olumsuz {pct(na['dip']['neg'])}; tepe "
                  f"{na['tepe']['n']} haber, olumlu {pct(na['tepe']['pos'])}; bölge dışı {na['dışı']['n']} haber, olumsuz "
                  f"{pct(na['dışı']['neg'])} / olumlu {pct(na['dışı']['pos'])}.", ""]
        v = r["variants"]["fiyat hariç"]
        L += [f"### Bölge bölge (fiyat raporları hariç; korku ölçüsü: {fear_name[r['asset']]}, bölge dışı ortalama "
              f"{num(r['fear_outside'], 1)})", "",
              "| Bölge | Tarih | Hafta | Uç fiyat | Sonraki hareket | Yönlü haber | Olumsuz payı | Korku ort. |",
              "|---|---|---|---|---|---|---|---|"]
        for z in v["per_zone"]:
            move = "—" if z["next_move"] is None else pct(z["next_move"] / 100, 1)
            L.append(f"| {'Dip' if z['kind'] == 'dip' else 'Tepe'} | {z['start']} – {z['end']} | {z['weeks']} | "
                     f"{thousands(z['extreme'])} | {move} | {z['n']} | {pct(z['neg'])} | {num(z['fear'], 1)} |")
        L.append("")
    zcount = {r["asset"]: len(r["variants"]["fiyat hariç"]["per_zone"]) for r in results}
    ci = {r["asset"]: r["variants"]["fiyat hariç"]["groups"]["dip"]["neg_ci"] for r in results}
    L += ["## Sınırlar", "",
          "- **Tek etiketleyici.** Etiketler tek kişi (yapay zekâ) tarafından, yazılı kurallarla ve kör olarak verildi. "
          "İkinci bir kişinin aynı örneği etiketleyip uyuşma oranının ölçülmesi sonucu güçlendirir.",
          f"- **Örnek.** {thousands(meta['b_kept'])} mesajdan {thousands(meta['b_sample'])}'ı okundu; dip ve tepe haftalarının "
          f"hepsi, diğer haftaların bir örneği. BTC dip payının %95 aralığı {pct(ci['BTC'][0])}–{pct(ci['BTC'][1])}, "
          f"S&P {pct(ci['SPX'][0])}–{pct(ci['SPX'][1])}; tepe ve bölge dışı aralıklar daha geniş. 5–10 puandan küçük "
          "farklar bu örnekle görülemez; \"fark yok\" sonucu \"büyük fark yok\" diye okunmalı.",
          "- **2. ve 3. tur.** Etiketleyen, 2. turdaki mesajların çoğunun dip, 3. turdakilerin çoğunun tepe haftalarından "
          "geldiğini biliyordu (hangisinin olduğunu bilmiyordu). Yemler bölge mesajlarıyla aynı oturumda okundu: BTC'de "
          "3. turun tepe ve yem mesajlarının olumlu payı aynı; S&P'de tepe mesajları yemlerden daha az olumlu. Yani "
          "etiketleyicide \"tepe = olumlu\" yönünde bir kayma görülmüyor; yine de bu tamamen kör bir tasarım değil.",
          f"- **Bölge sayısı.** Bu dönemde BTC'de {zcount['BTC']}, S&P 500'de {zcount['SPX']} bölge var; sonuç bu "
          "dönemin piyasasına bağlı.",
          "- **Kaynak.** Haber seçimi kanalın editörüne bağlı (hangi haberin paylaşıldığı). Bu da çalışmanın konusu: "
          "kullanıcının gördüğü haber akışı.",
          "- **Nedensellik.** Bir fark bulunsaydı bile haberin fiyatı mı, fiyatın haberi mi etkilediği ya da bilinçli "
          "bir yönlendirme olup olmadığı bu veriyle ayrılamazdı.",
          "- **Fiyat raporları.** Dahil edilince fark mekanik olarak büyür (dipte \"fiyat düştü\" haberi doğal olarak "
          "çoktur); bu yüzden ana sonuç fiyat raporları hariçtir.", ""]
    return "\n".join(L)


def zone_local_summary(results: list[dict]) -> list[str]:
    name = {"BTC": "Bitcoin (kripto + makro)", "SPX": "S&P 500 (makro)"}
    side_name = {"both": "önce + sonra", "before": "yalnız önce", "after": "yalnız sonra"}
    L = ["**Her bölge kendi çevresiyle (haber tonu, fiyat raporları hariç).** Her bölgenin olumsuz (dip) ya da olumlu "
         f"(tepe) haber payı, önceki ve/veya sonraki {NEAR_WEEKS} sıradan haftanınkiyle karşılaştırıldı (bölgede en az "
         f"{MIN_ZONE_LABELS}, çevresinde en az {MIN_NEAR_LABELS} yönlü haber). Beklenen yön: dipte daha olumsuz, tepede "
         "daha olumlu. p (işaret): bu kadar bölgenin beklenen yönde çıkmasının yazı-tura ile olasılığı; p (fark): "
         "ortalama farkın, işaretler rastgele çevrilince bu kadar büyük çıkma olasılığı. **Öncesi** o gün bilinen "
         "haftalardır.", "",
         "| Piyasa | Bölge | Karşılaştırma | Sayı | Beklenen yönde | Ortalama fark | Medyan fark | p (işaret) | p (fark) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        zl = r["variants"]["fiyat hariç"]["zone_local"]
        for kind in ("dip", "tepe"):
            for side in ("both", "before", "after"):
                d = zl[side][kind]
                L.append(f"| {name[r['asset']]} | {'Dip' if kind == 'dip' else 'Tepe'} | {side_name[side]} | {d['n']} | "
                         f"{d['expected']} / {d['n']} ({pct(d['share'])}) | {pts(d['mean_diff'])} | {pts(d['median_diff'])} | "
                         f"{p_text(d['p_sign'])} | {p_text(d['p_flip'])} |")
    L += ["", "Fark = bölgedeki pay − çevresindeki pay (dipte olumsuz, tepede olumlu pay). Bölge bölge değerler JSON'da "
          "(`zone_local.rows`)."]
    return L


def rounds_text(rc: dict) -> str:
    def cell(asset, rnd, where, key):
        c = rc[f"{asset}_{rnd}_{where}"]
        return f"{pct(c[key])} ({c['n']})" if c["n"] else "—"
    rows = ["**Etiket tutarlılığı.** Diplerde olumsuz payı, tepelerde olumlu payı (fiyat raporları hariç; parantezde "
            "yönlü haber sayısı), tura göre. Hafta türü BTC ya da S&P bölgesine göre (ikisinden biri yeter):", "",
            "| | 1. tur, dip | 1. tur, diğer | 2. tur, dip | 2. tur, yemler | 1. tur, tepe (olumlu) | "
            "1. tur, diğer (olumlu) | 3. tur, tepe (olumlu) | 3. tur, yemler (olumlu) |",
            "|---|---|---|---|---|---|---|---|---|"]
    for asset, lab in (("BTC", "Bitcoin (kripto + makro)"), ("SPX", "S&P 500 (makro)")):
        rows.append(f"| {lab} | {cell(asset, 1, 'dip', 'neg')} | {cell(asset, 1, 'dışı', 'neg')} | "
                    f"{cell(asset, 2, 'dip', 'neg')} | {cell(asset, 2, 'dışı', 'neg')} | {cell(asset, 1, 'tepe', 'pos')} | "
                    f"{cell(asset, 1, 'dışı', 'pos')} | {cell(asset, 3, 'tepe', 'pos')} | {cell(asset, 3, 'dışı', 'pos')} |")
    rows += ["", "Aynı turda, aynı oturumda okunan bölge mesajları ile yemler arasındaki fark, etiketleyicinin günden güne "
             "değişen ölçüsünden etkilenmez; bu yüzden 2. ve 3. turun bölge/yem sütunları en temiz karşılaştırmadır. "
             "Hafta içi mesajlar birbirine bağlı olduğundan bu farkların p değeri ayrıca hesaplanmadı."]
    return "\n".join(rows)


def round_check() -> dict:
    """Negative share (price reports excluded) by labelling round, inside and outside dip weeks.

    Round 2 mixed every remaining dip-week message with decoys from other weeks. If the labeller had drifted
    towards '-' in round 2, the decoys would come out more negative than round 1's ordinary weeks."""
    labels = read_labels("labels_b.txt")
    kind_of = {}
    for asset in ("BTC", "SPX"):
        for z in zones(asset):
            d = z.start
            while d <= z.end:
                kind_of.setdefault(d, z.kind)
                d += timedelta(days=7)
    rounds = {1: json.loads((DATA / "sample_b.json").read_text(encoding="utf-8")),
              2: json.loads((DATA / "extra_b.json").read_text(encoding="utf-8")),
              3: json.loads((DATA / "extra_top_b.json").read_text(encoding="utf-8"))}
    out = {}
    for asset in ("BTC", "SPX"):
        for rnd, rows in rounds.items():
            for where in ("dip", "tepe", "dışı"):
                n = neg = 0
                for s in rows:
                    if kind_of.get(monday(s["d"]), "dışı") != where:
                        continue
                    lab = labels.get(s["k"])
                    if lab and in_scope(asset, lab[1], False):
                        n += 1
                        neg += lab[0] < 0
                out[f"{asset}_{rnd}_{where}"] = {"n": n, "neg": neg / n if n else None,
                                                 "pos": (n - neg) / n if n else None}
    return out


def main() -> None:
    b, a = news_b(), news_a()
    msgs = json.loads((DATA / "messages_b.json").read_text(encoding="utf-8"))
    seen = set()
    for m in msgs:
        t = m["t"].strip()
        if len(t) >= 20 and not SKIP.search(t):
            seen.add(norm(t))
    first = min(r["day"] for r in b)
    last = max(r["day"] for r in b)
    meta = {"generated": date.today().strftime("%d.%m.%Y"),
            "period": f"{max(first, FIRST_WEEK):%d.%m.%Y} – {last:%d.%m.%Y}",
            "b_kept": len(seen), "b_sample": len(b), "b_labelled": sum(r["lab"] is not None for r in b),
            "a_labels": sum(r["lab"] is not None for r in a), "rounds": round_check()}
    results = [study(asset, b, a) for asset in ("BTC", "SPX")]
    REPORT.write_text(report(results, meta), encoding="utf-8")
    REPORT_JSON.write_text(json.dumps({"meta": meta, "results": results}, default=str, ensure_ascii=False, indent=1),
                           encoding="utf-8")
    for r in results:
        for vname, v in r["variants"].items():
            g, pm = v["groups"], v["perm"]
            print(f"{r['asset']} {vname}: dip neg {g['dip']['neg']:.3f} (n {g['dip']['n']}) vs out {g['dışı']['neg']:.3f} "
                  f"(n {g['dışı']['n']}) p {pm['dip_p']:.3f} | tepe pos {g['tepe']['pos']:.3f} (n {g['tepe']['n']}) vs out "
                  f"{g['dışı']['pos']:.3f} p {pm['tepe_p']:.3f}")


if __name__ == "__main__":
    main()
