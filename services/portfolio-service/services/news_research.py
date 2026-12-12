"""Aykut's news and fear research (signals/news/) for the screen: GET /api/portfolio/market/research/news.

Built only from the committed reports, never from data/news (git-ignored, gigabytes, not in the image):
  signals/reports/haber-tepe-dip.json         news tone and fear at BTC / S&P 500 daily tops and bottoms, 4 months (study.py)
  signals/reports/kullanici-korku-haber.json  the long-history fear and 3-year news-zone results (user_page.py)

Every number comes from those files; the code only writes short Turkish sentences around them, so the
AI service may rephrase this, never compute it (core rule: the LLM writes no numbers).
"""

import json
import math
from datetime import date
from functools import lru_cache
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "signals" / "reports"
DAILY = REPORTS / "haber-tepe-dip.json"
LONG = REPORTS / "kullanici-korku-haber.json"

SIGNIFICANT = 0.05  # p below this counts as "unlikely by chance" in the study's own wording
# The main zigzag per asset (study.py): BTC 10 % (Aykut's 1d threshold), S&P 500 3 % (its volatility).
MAIN_THRESHOLD = {"BTC": "10", "SPX": "3"}
ASSETS = {
    "BTC": {"name": "Bitcoin", "news": "kripto + ABD makro haberleri", "gauge": "Kripto Korku-Açgözlülük endeksi",
            "gaugeShort": "Korku-Açgözlülük", "gaugeNote": "0 = aşırı korku, 100 = aşırı açgözlülük", "fearIsLow": True},
    "SPX": {"name": "S&P 500", "news": "ABD makro haberleri", "gauge": "VIX", "gaugeShort": "VIX",
            "gaugeNote": "yükseldikçe korku artar", "fearIsLow": False},
}
HORIZONS = (3, 5, 10)
# Long-history statements the page shows; the "lessons" of the user page are left out (they tell people what to do).
STRENGTH = {"güçlü": "STRONG", "orta": "MEDIUM", "zayıf": "WEAK", "yok": "NONE", "betimleyici": "DESCRIPTIVE"}


def load() -> dict | None:
    """None until the daily report exists; read again only when a report changes (a new run needs no restart)."""
    if not DAILY.exists():
        return None
    return _build(DAILY.stat().st_mtime, LONG.stat().st_mtime if LONG.exists() else 0.0)


@lru_cache(maxsize=1)
def _build(daily_changed: float, long_changed: float) -> dict:
    daily = json.loads(DAILY.read_text(encoding="utf-8"))
    long = json.loads(LONG.read_text(encoding="utf-8")) if LONG.exists() else None
    return build(daily, long)


# ---------- formatting (Turkish: decimal comma, thousands dot)

def num(v: float, digits: int = 2, sign: bool = False) -> str:
    s = f"{abs(v):,.{digits}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if v < 0 and s.strip("0,.") != "":
        return "−" + s
    return ("+" + s) if sign else s


def pct(v: float, digits: int = 1) -> str:
    """A return in percent points (study.py stores +17.1 for 17.1 %): "+%17,1", "−%11,1"."""
    s = num(abs(v), digits)
    if s.strip("0,.") == "":
        return "%" + s          # rounds to zero: no sign
    return ("−%" if v < 0 else "+%") + s


def p_text(p: float) -> str:
    return "< 0,001" if p < 0.001 else num(p, 3 if p < 0.01 else 2)


def tr_day(iso: str) -> str:
    d = date.fromisoformat(iso)
    months = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
    return f"{d.day} {months[d.month - 1]} {d.year}"


def _r(v: float | None, digits: int = 3) -> float | None:
    return None if v is None or (isinstance(v, float) and math.isnan(v)) else round(float(v), digits)


# ---------- the response

def _zone_row(zone: str, s: dict) -> dict:
    return {"zone": zone, "n": s["n"], "newsScore": _r(s["net"]), "newsScoreP": _r(s["net_p"], 4), "newsScoreExPrice": _r(s["net_np"]),
            "newsScoreExPriceP": _r(s["net_np_p"], 4), "fear": _r(s["fear"], 1), "fearP": _r(s["fear_p"], 4)}


def _asset(res: dict) -> dict:
    code = res["asset"]
    meta = ASSETS[code]
    th = MAIN_THRESHOLD.get(code, next(iter(res["thresholds"])))
    block = res["thresholds"][th]
    summary = block["summary"]
    dip, top = summary["dip"], summary["tepe"]
    rows = [_zone_row("DIP", dip), _zone_row("TOP", top),
            {"zone": "ALL", "n": res["covered_days"], "newsScore": _r(res["baseline"]["all"]), "newsScoreP": None,
             "newsScoreExPrice": _r(res["baseline"]["no_p"]), "newsScoreExPriceP": None, "fear": _r(res["baseline_fear"], 1), "fearP": None}]
    pivots = [{"date": p["date"], "zone": "DIP" if p["kind"] == "dip" else "TOP", "price": round(p["price"], 2), "newsScore": _r(p["net"]),
               "newsScoreExPrice": _r(p["net_np"]), "fear": _r(p["fear"], 1), "nextMovePercent": _r(p["next_move"], 1)}
              for p in block["pivots"] if p["in_window"]]
    forward = []
    for h in HORIZONS:
        news, ex, fear = res["forward"].get(f"all_{h}"), res["forward"].get(f"no_p_{h}"), res["forward"].get(f"fear_{h}")
        if not news or not fear:
            continue
        forward.append({"horizonDays": h, "n": news["n"], "newsCorrelation": _r(news["corr"]), "newsCorrelationExPrice": _r(ex["corr"]) if ex else None,
                        "contrarianP": _r(news["p_contrarian"], 4), "worstNewsReturnPercent": _r(news["worst_news_ret"], 2),
                        "bestNewsReturnPercent": _r(news["best_news_ret"], 2), "fearCorrelation": _r(fear["corr"]),
                        "mostFearfulReturnPercent": _r(fear["scared_ret"], 2), "calmestReturnPercent": _r(fear["calm_ret"], 2),
                        "allDaysReturnPercent": _r(news["all_ret"], 2)})
    return {"asset": code, "name": meta["name"], "news": meta["news"], "gauge": meta["gauge"], "gaugeNote": meta["gaugeNote"],
            "fearIsLow": meta["fearIsLow"], "zigzagPercent": float(th), "from": res["first"], "to": res["last"], "coveredDays": res["covered_days"],
            "zones": rows, "pivots": pivots, "forward": forward, "text": _asset_text(code, dip, top, res)}


def _asset_text(code: str, dip: dict, top: dict, res: dict) -> list[str]:
    """Two sentences per asset: what the news tone and the fear gauge did at the bottoms and tops."""
    meta, base = ASSETS[code], res["baseline"]["all"]
    news_differs = dip["net_p"] < SIGNIFICANT and top["net_p"] < SIGNIFICANT
    if news_differs:
        news = (f"Haber tonu tepe ve diplerde ters taraftaydı: diplerde haber skoru {num(dip['net'], sign=True)} (p {p_text(dip['net_p'])}), "
                f"tepelerde {num(top['net'], sign=True)} (p {p_text(top['net_p'])}); bütün günlerde {num(base, sign=True)}. "
                f"Fiyatı bildiren haberler çıkarılınca fark zayıflıyor: dip {num(dip['net_np'], sign=True)} (p {p_text(dip['net_np_p'])}), "
                f"tepe {num(top['net_np'], sign=True)} (p {p_text(top['net_np_p'])}).")
    else:
        news = (f"Haber tonu tepe ve diplerde sıradan günlerden ayrışmıyor: bütün günlerde ortalama {num(base, sign=True)}, "
                f"diplerde {num(dip['net'], sign=True)} (p {p_text(dip['net_p'])}), tepelerde {num(top['net'], sign=True)} (p {p_text(top['net_p'])}).")
    fear_dip = "belirgin biçimde yüksekti" if dip["fear_p"] < SIGNIFICANT else "sıradan günlerden belirgin biçimde farklı değildi"
    fear_top = "tepelerde ise sıradan günlerden farklı değil" if top["fear_p"] >= SIGNIFICANT else "tepelerde de farklı"
    fear = (f"Diplerde korku {fear_dip}: {meta['gaugeShort']} ortalaması {num(dip['fear'], 1)}, bütün günlerde {num(res['baseline_fear'], 1)} "
            f"(p {p_text(dip['fear_p'])}); {fear_top} ({num(top['fear'], 1)}, p {p_text(top['fear_p'])}).")
    return [news, fear]


def _signal(results: dict) -> dict:
    """The "bad news -> buy" test over every day: a contrarian signal needs a negative correlation."""
    btc, spx = results.get("BTC"), results.get("SPX")
    text = []
    if btc:
        f5, fear10 = btc["forward"].get("all_5"), btc["forward"].get("fear_10")
        if f5:
            text.append(f"Bitcoin'de son 3 günün haber skoru ile sonraki 5 günün getirisi arasındaki ilişki {num(f5['corr'], sign=True)}; "
                        f"ters işleseydi eksi olurdu. En kötü haberli %20 günden sonra 5 günlük getiri {pct(f5['worst_news_ret'])}, "
                        f"bütün günlerde {pct(f5['all_ret'])}" + (": kötü haberden sonra fiyat toparlanmadı, daha da düştü." if f5["worst_news_ret"] < 0 else "."))
        if fear10:
            text.append(f"Bitcoin'de en korkulu %20 günden sonraki 10 gün {pct(fear10['scared_ret'], 1)}, en sakin günlerden sonra {pct(fear10['calm_ret'], 1)}.")
    if spx:
        fear5, fear10 = spx["forward"].get("fear_5"), spx["forward"].get("fear_10")
        if fear5 and fear10:
            faded = fear5["scared_ret"] > 0 >= fear10["scared_ret"]
            text.append(f"S&P 500'de VIX'in en yüksek olduğu %20 günden sonra 5 gün {pct(fear5['scared_ret'], 1)}, "
                        f"10 günde {pct(fear10['scared_ret'], 1)}" + (": kısa süreli hafif bir toparlanma, 10 günde kayboluyor." if faded else "."))
    worked = any(f["p_contrarian"] < SIGNIFICANT for r in results.values() for k, f in r["forward"].items() if k.startswith("all_"))
    return {"worked": worked, "title": "Sinyal olarak tuttu mu?",
            "verdict": "Tutmadı: \"kötü haber geldi, al\" bu dönemde işe yaramadı." if not worked else "Bazı ufuklarda ters yönde bir ilişki görüldü.",
            "text": text}


def _long(long: dict | None) -> dict | None:
    if not long:
        return None
    n = long.get("numbers", {})
    statements = [{"id": s["id"], "strength": STRENGTH.get(s["strength"], "DESCRIPTIVE"), "text": s["text"]} for s in long.get("statements", [])]
    since = {k: n[k]["since"] for k in ("SPX", "BTC") if k in n}
    intro = ("Aynı soru daha uzun bir geçmişte, haftalık tepe ve dip bölgeleriyle de soruldu: "
             f"korku S&P 500'de VIX ile {since.get('SPX', '?')}'den, Bitcoin'de Korku-Açgözlülük endeksiyle {since.get('BTC', '?')}'dan beri; "
             f"haber tonu {n.get('news_period', '?')} arasındaki mesajlarla ölçüldü.")
    return {"generated": long.get("generated"), "newsPeriod": n.get("news_period"), "intro": intro, "statements": statements}


def build(daily: dict, long: dict | None) -> dict:
    results = {r["asset"]: r for r in daily["results"]}
    assets = [_asset(r) for code in ("BTC", "SPX") if (r := results.get(code))]
    first = min(a["from"] for a in assets)
    last = max(a["to"] for a in assets)
    months = max(1, round((date.fromisoformat(last) - date.fromisoformat(first)).days / 30.4))
    btc = next((a for a in assets if a["asset"] == "BTC"), None)
    spx = next((a for a in assets if a["asset"] == "SPX"), None)
    zone = lambda a, z: next(r for r in a["zones"] if r["zone"] == z)

    summary = [f"Bir haber kanalının {tr_day(first)} – {tr_day(last)} arasındaki mesajları olumlu ya da olumsuz diye işaretlendi; "
               "Bitcoin ve S&P 500'ün günlük tepe ve diplerinde haberlerin tonu ve piyasadaki korku, sıradan günlerle karşılaştırıldı."]
    if btc and spx:
        bd, ba, sd, sa = zone(btc, "DIP"), zone(btc, "ALL"), zone(spx, "DIP"), zone(spx, "ALL")
        summary.append(f"Bitcoin diplerinde haber skoru {num(bd['newsScore'], sign=True)} (bütün günler {num(ba['newsScore'], sign=True)}) ve "
                       f"Korku-Açgözlülük endeksi {num(bd['fear'], 1)} (bütün günler {num(ba['fear'], 1)}) idi; S&P 500 diplerinde VIX "
                       f"{num(sd['fear'], 1)} (bütün günler {num(sa['fear'], 1)}), ama oradaki haber tonu tepe ve diplerde sıradan günlerden farklı değildi.")
    summary.append("Geriye bakınca dipte korku yüksek; ama \"kötü haber geldi, al\" bir sinyal olarak bu dönemde tutmadı.")

    pivots = {a["asset"]: (sum(p["zone"] == "DIP" for p in a["pivots"]), sum(p["zone"] == "TOP" for p in a["pivots"])) for a in assets}
    counts = ", ".join(f"{ASSETS[k]['name']}'de {d} dip ve {t} tepe" for k, (d, t) in pivots.items())
    method = [
        f"Haberler: tek bir Türkçe haber kanalı, {tr_day(first)} – {tr_day(last)}. Her mesaj olumlu (+) ya da olumsuz (−) diye elle işaretlendi; "
        "belirsiz ve ilgisiz mesajlar kullanılmadı, aynı metin bir kez sayıldı.",
        "Haber skoru = (olumlu − olumsuz) / (olumlu + olumsuz), −1 ile +1 arası; tepe ya da dip günü ve önceki 2 gün sayıldı. "
        "Bitcoin için kripto ve ABD makro haberleri, S&P 500 için yalnız ABD makro haberleri.",
        "Fiyatı bildiren haberler (\"BTC 50.000'in altına düştü\") hareketin kendisidir; bu yüzden skor bir de onlar çıkarılarak hesaplandı.",
        "Tepe ve dip: günlük kapanışlarda yüzde zigzag; " + ", ".join(f"{a['name']} %{num(a['zigzagPercent'], 0)}" for a in assets) + ".",
        "Korku: Bitcoin için Kripto Korku-Açgözlülük endeksi (0 = aşırı korku), S&P 500 için VIX (yüksek = korku).",
        "Kontrol: aynı sayıda rastgele gün binlerce kez çekildi; p, rastgele günlerin en az bu kadar uç çıkma oranıdır (küçük p = şansla açıklanması zor).",
        "Sinyal testi: her gün için son 3 günün haber skoru ile sonraki 3, 5 ve 10 günün getirisi karşılaştırıldı.",
    ]
    limits = [
        f"Süre kısa: yaklaşık {months} ay ve az sayıda tepe/dip ({counts}).",
        "Tek haber kanalı; etiketler tek bir etiketleyicinin (yapay zekâ) elle verdiği olumlu/olumsuz işaretleri.",
        "Botun kapalı olduğu günler dışarıda kaldı; dönem büyük ölçüde tek yönlü (Bitcoin düşüş trendi).",
        "Tepe ve dip sonradan bakınca bellidir; bulgular ilişkidir, haberin mi fiyatı fiyatın mı haberi etkilediği bu veriyle ayrılamaz.",
    ]
    return {"title": "Haberler ve korku: tepe ve diplerde ne oluyor?", "asOf": last, "from": first, "to": last, "months": months,
            "summary": " ".join(summary), "method": method, "assets": assets, "signal": _signal(results), "longTerm": _long(long), "limits": limits,
            "sources": ["signals/reports/haber-tepe-dip.json", "signals/reports/kullanici-korku-haber.json"] if long else ["signals/reports/haber-tepe-dip.json"]}
