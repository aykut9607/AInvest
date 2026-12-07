"""User-facing summary of the fear and news studies (Aykut, 7 Dec 2026).

Collects the results of signals/news/fear_study.py (fear at weekly tops and bottoms, long history) and
signals/news/zones_study.py (news tone in the same zones, last 3 years) into:

  signals/reports/kullanici-korku-haber.html   one page for app users (Turkish, plain language, charts)
  signals/reports/kullanici-korku-haber.json   the same facts for the AI service: every number comes from code,
                                               the model may only rephrase them (core rule: LLM writes no numbers)

Run the two studies first, then:
  .\\venv\\Scripts\\python.exe -m signals.news.user_page
"""

from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

import pandas as pd

from signals.news.fear_study import LONG, gauge_weekly, weekly_close
from signals.news.zones import zones

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "signals" / "reports"
OUT_HTML = REPORTS / "kullanici-korku-haber.html"
OUT_JSON = REPORTS / "kullanici-korku-haber.json"

# Charts use the large swings only (clearer picture for a user): S&P 500 10 %, BTC 30 %.
CHART = {"SPX": {"gauge": "VIX", "th": 10.0, "from": "2005-01-01", "name": "S&P 500",
                 "gauge_name": "VIX (yükseldikçe korku artar)"},
         "BTC": {"gauge": "FNG", "th": 30.0, "from": "2018-02-01", "name": "Bitcoin",
                 "gauge_name": "Kripto Korku-Açgözlülük endeksi (düştükçe korku artar)"}}


def tr(v: float, d: int = 0) -> str:
    s = f"{v:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v: float, d: int = 0) -> str:
    return "%" + tr(v * 100, d)


# Last spoken word of an integer in Turkish: (vowel of the last syllable, ends with a vowel)
_UNITS = {1: ("i", False), 2: ("i", True), 3: ("ü", False), 4: ("ü", False), 5: ("e", False), 6: ("ı", True),
          7: ("i", True), 8: ("i", False), 9: ("u", False)}
_TENS = {1: ("u", False), 2: ("i", True), 3: ("u", False), 4: ("ı", False), 5: ("i", True), 6: ("ı", False),
         7: ("i", False), 8: ("e", False), 9: ("a", False)}


def _last(n: int) -> tuple[str, bool]:
    n = abs(n)
    if n == 0:
        return ("ı", False)
    if n % 10:
        return _UNITS[n % 10]
    if n % 100:
        return _TENS[(n // 10) % 10]
    return ("ü", False) if n % 1000 else ("i", False)   # yüz, bin


def _poss(n: int) -> str:
    """Possessive suffix: 79 -> 'u, 7 -> 'si, 60 -> 'ı."""
    v, open_ = _last(n)
    h = {"a": "ı", "ı": "ı", "o": "u", "u": "u", "e": "i", "i": "i", "ö": "ü", "ü": "ü"}[v]
    return "'" + ("s" if open_ else "") + h


def ek(n: int, case: str = "poss") -> str:
    """n with a Turkish suffix. poss: %79'u; loc: 7'sinde (possessive + locative)."""
    p = _poss(n)
    if case == "loc":
        return f"{n}{p}n{'de' if p[-1] in 'iü' else 'da'}"
    return f"{n}{p}"


def pct_ek(v: float, case: str = "poss") -> str:
    return "%" + ek(round(v * 100), case)


def series(asset: str) -> dict:
    """Weekly close, weekly fear gauge and the zones of the chart threshold, as plain lists for the page."""
    cfg = CHART[asset]
    close, g = weekly_close(asset), gauge_weekly(cfg["gauge"])
    idx = close.index.intersection(g.index)
    idx = idx[idx >= pd.Timestamp(cfg["from"])]
    start = idx[0].date()
    zs = [z for z in zones(asset, LONG, cfg["th"]) if z.end >= start]
    return {"dates": [d.date().isoformat() for d in idx], "price": [round(float(close[d]), 2) for d in idx],
            "gauge": [round(float(g[d]), 1) for d in idx],
            "zones": [{"kind": z.kind, "start": max(z.start, start).isoformat(), "end": z.end.isoformat(),
                       "extreme": round(float(z.extreme), 2),
                       "next": None if z.next_move is None else round(float(z.next_move), 1)} for z in zs]}


def facts() -> dict:
    fear = {r["asset"]: r for r in json.loads((REPORTS / "korku-tepe-dip.json").read_text(encoding="utf-8"))}
    news = {r["asset"]: r for r in
            json.loads((REPORTS / "haber-birikim-dagitim.json").read_text(encoding="utf-8"))["results"]}
    news_meta = json.loads((REPORTS / "haber-birikim-dagitim.json").read_text(encoding="utf-8"))["meta"]
    out = {}
    for asset, th in (("SPX", "10.0"), ("BTC", "30.0")):
        f = fear[asset]["by_threshold"][th]
        t, gl, loc, before = f["test"], f["gauge_level"], f["local"], f["local_before"]
        fw = {row["bucket"].split(" ")[0]: row for row in f["forward"]}
        out[asset] = {
            "since": fear[asset]["first"][:4], "zones": f["zones"],
            "dip_in_top_fear": t["real"]["dip_high"], "dip_in_top_fear_random": t["base_dip_high"],
            "p_dip": t["p_dip_high"],
            "gauge_dip": gl["dip"], "gauge_top": gl["tepe"], "gauge_other": gl["dışı"],
            "top_calmer_share": loc["tepe"]["share"], "top_calmer_diff": loc["tepe"]["median_diff"],
            "top_calmer_before_share": before["tepe"]["share"], "top_calmer_before_diff": before["tepe"]["median_diff"],
            "dip_fearful_share": loc["dip"]["share"], "p_top_local": loc["tepe"]["p_sign"],
            "calm_26w": fw["0–20"]["med_26"], "fear_26w": fw["80–100"]["med_26"],
            "calm_in_top": fw["0–20"]["in_top"], "fear_in_dip": fw["80–100"]["in_dip"],
            "fear_dd10": fw["80–100"]["dd10_13"],
        }
        v = news[asset]["variants"]["fiyat hariç"]
        g, pm, zl = v["groups"], v["perm"], v["zone_local"]["both"]
        out[asset]["news"] = {
            "dip_neg": g["dip"]["neg"], "top_pos": g["tepe"]["pos"], "other_neg": g["dışı"]["neg"],
            "other_pos": g["dışı"]["pos"], "p_dip": pm["dip_p"], "p_top": pm["tepe_p"],
            "dip_zones": zl["dip"]["n"], "dip_expected": zl["dip"]["expected"], "dip_p": zl["dip"]["p_flip"],
            "top_zones": zl["tepe"]["n"], "top_expected": zl["tepe"]["expected"], "top_p": zl["tepe"]["p_flip"],
        }
    out["news_period"] = news_meta["period"]
    out["news_read"] = news_meta["b_sample"]
    out["news_total"] = news_meta["b_kept"]
    return out


def statements(F: dict) -> list[dict]:
    """Every sentence a user (or the AI) may see, with its numbers. Strong = p < 0.05 in the study."""
    s, b = F["SPX"], F["BTC"]
    sn, bn = s["news"], b["news"]
    return [
        {"id": "fear_dip_spx", "strength": "güçlü",
         "text": f"S&P 500'ün büyük düşüşlerinin (%10 ve üstü) diplerinin {pct_ek(s['dip_in_top_fear'])}, son bir yılın en "
                 f"korkulu haftalarına denk geldi. Rastgele olsaydı bu oran yaklaşık {pct(s['dip_in_top_fear_random'])} olurdu."},
        {"id": "fear_dip_btc", "strength": "güçlü",
         "text": f"Bitcoin'in büyük düşüşlerinin (%30 ve üstü) diplerinin {pct_ek(b['dip_in_top_fear'])} son bir yılın en "
                 f"korkulu haftalarına denk geldi (rastgele yaklaşık {pct(b['dip_in_top_fear_random'])})."},
        {"id": "fear_level", "strength": "güçlü",
         "text": f"Dip haftalarında VIX ortalaması {tr(s['gauge_dip'], 1)}, diğer haftalarda {tr(s['gauge_other'], 1)}. "
                 f"Bitcoin'de Korku-Açgözlülük endeksi diplerde {tr(b['gauge_dip'])}, tepelerde {tr(b['gauge_top'])}, "
                 f"diğer haftalarda {tr(b['gauge_other'])} (0 = aşırı korku, 100 = aşırı açgözlülük)."},
        {"id": "fear_top", "strength": "orta",
         "text": f"Tepelerde piyasa kendi çevresindeki haftalardan biraz daha rahat: S&P 500 tepelerinin "
                 f"{pct_ek(s['top_calmer_share'], 'loc')} VIX çevresinden düşüktü, ama fark küçük (tipik olarak "
                 f"{tr(abs(s['top_calmer_diff']), 1)} puan). Bitcoin tepelerinin {pct_ek(b['top_calmer_share'], 'loc')} "
                 f"piyasa çevresinden daha açgözlüydü. Tepeden sonraki düşüş korkuyu artırdığı için bu karşılaştırma "
                 f"rahatlığı biraz büyütüyor."},
        {"id": "fear_top_before", "strength": "zayıf",
         "text": f"Yalnız tepeden önceki haftalarla (o gün bilinen) karşılaştırınca rahatlık daha zayıf: S&P 500 "
                 f"tepelerinin {pct_ek(s['top_calmer_before_share'])}, Bitcoin tepelerinin "
                 f"{pct_ek(b['top_calmer_before_share'])} öncesinden daha rahattı. Korku göstergesi tepede uyarı vermiyor, "
                 f"ama tepeyi önceden haber de vermiyor."},
        {"id": "news_dip_btc", "strength": "güçlü",
         "text": f"Son 3 yılda Bitcoin dip bölgelerinde kripto ve ekonomi haberlerinin {pct_ek(bn['dip_neg'])} "
                 f"olumsuzdu; diğer haftalarda {pct(bn['other_neg'])}. {bn['dip_zones']} dipten "
                 f"{ek(bn['dip_expected'], 'loc')} haberler çevresindeki haftalardan daha olumsuzdu."},
        {"id": "news_top_btc", "strength": "yok",
         "text": f"Bitcoin tepelerinde olumlu haber fazlalığı yok: olumlu haber payı tepelerde {pct(bn['top_pos'])}, "
                 f"diğer haftalarda {pct(bn['other_pos'])}."},
        {"id": "news_spx", "strength": "yok",
         "text": f"S&P 500'de ekonomi haberlerinin tonu dip ve tepe bölgelerinde diğer haftalardan farklı değil "
                 f"(diplerde olumsuz {pct(sn['dip_neg'])}, diğer haftalarda {pct(sn['other_neg'])}; tepelerde olumlu "
                 f"{pct(sn['top_pos'])}, diğer haftalarda {pct(sn['other_pos'])}). {sn['top_zones']} tepenin "
                 f"{ek(sn['top_expected'], 'loc')} haberler çevresinden biraz daha olumluydu, ama sayı az."},
        {"id": "after_fear", "strength": "betimleyici",
         "text": f"En korkulu haftalarda alım yapan, 26 hafta sonra medyan olarak S&P 500'de {pct(s['fear_26w'], 1)}, "
                 f"Bitcoin'de {pct(b['fear_26w'], 1)} getiri gördü; en sakin haftalarda alan sırasıyla "
                 f"{pct(s['calm_26w'], 1)} ve {pct(b['calm_26w'], 1)}. Ama S&P 500'de korkulu haftalarda alanların "
                 f"{pct_ek(s['fear_dd10'])} sonraki 13 hafta içinde %10'dan fazla düşüş de gördü: korku tek başına "
                 f"zamanlama aracı değil."},
    ]


LESSONS = [
    "Korkunun zirvesinde panikle satmayın. Büyük dipler tarihsel olarak herkesin en çok korktuğu haftalarda oluştu; "
    "Bitcoin'de haberler de o haftalarda en olumsuzdu.",
    "Herkes rahatken ve fiyat hızla yükselirken \"kaçırıyorum\" diye plansız alım yapmayın (FOMO). Tepeler, korku "
    "göstergesinin uyarı vermediği, piyasanın rahat olduğu haftalarda oluşuyor.",
    "Haberlerin tonu fiyatın yönünü söylemiyor. Kötü haber dipte de olur, düşüşün ortasında da. Karar haberle değil, "
    "plan ve risk sınırıyla verilmeli.",
    "Korku göstergesi bir uyarı ışığıdır, al-sat düğmesi değildir. Korkulu bir hafta daha büyük bir düşüşün ortası "
    "da olabilir.",
]

LIMITS = [
    "Bu bir yatırım tavsiyesi ya da al-sat sinyali değildir; geçmişte olanı anlatır, geleceği garanti etmez.",
    "Tepe ve dip, sonradan bakınca bellidir. O hafta yaşarken \"tepe burası\" demek mümkün değildir.",
    "Haber çalışması tek bir Türkçe haber kanalına ve son 3 yıla dayanıyor; haberler elle, tek etiketleyiciyle "
    "(yapay zekâ) olumlu/olumsuz diye işaretlendi.",
    "Bulgular ilişkidir: haberin fiyatı mı, fiyatın haberi mi etkilediği bu veriyle ayrılamaz.",
]

METHOD = [
    "Tepe ve dip tek bir gün değil, bir süreçtir: fiyat haftalık kapanışla uç seviyeye yakın kaldığı sürece o haftaların "
    "hepsi bir bölge sayıldı (tepede dağıtım, dipte birikim). Büyük hareket: S&P 500'de en az %10, Bitcoin'de en az %30; "
    "metindeki haber sonuçları daha sık hareketlerle (S&P %5, Bitcoin %20) ölçüldü.",
    "Korku: S&P 500 için VIX (1991'den), Bitcoin için Kripto Korku-Açgözlülük endeksi (2018'den). Her hafta, yalnız "
    "kendinden önceki 52 haftayla karşılaştırıldı; yani o gün bilinen bilgiyle.",
    "Haber: bir Türkçe kripto ve piyasa haber kanalının son 3 yıllık mesajları. Tepe ve dip haftalarının bütün "
    "mesajları, diğer haftalardan bir örnek, tarih gizlenerek okundu ve olumlu/olumsuz diye işaretlendi. Fiyatın "
    "kendisini bildiren mesajlar (\"BTC 60 binin altına indi\") hesaba katılmadı.",
    "\"Rastgele olsaydı\": aynı bölgeler takvimde kaydırılıp aynı ölçü yeniden hesaplandı. Gerçek sonuç bu "
    "kaydırmaların çok azından daha uçsa, şansla açıklanması zor demektir.",
]


PAGE = r"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piyasanın ruh hali ve fiyat</title>
<style>
.viz-root{color-scheme:light;--surface-0:#f7f7f5;--surface-1:#ffffff;--text-primary:#191919;--text-secondary:#666666;
 --grid:#e6e6e6;--line:#3d3d3d;--dip:#257de0;--top:#f47230;--dip-band:rgba(37,125,224,.16);--top-band:rgba(244,114,48,.18);
 --bar:#257de0;--bar-other:#b9b9b9;--note:#fff6e5;--note-ink:#6b4a00;}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface-0:#111111;
 --surface-1:#191919;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#2e2e2e;--line:#d6d6d6;--dip:#338ced;--top:#e76624;
 --dip-band:rgba(51,140,237,.22);--top-band:rgba(231,102,36,.22);--bar:#338ced;--bar-other:#5a5a5a;--note:#2b2410;--note-ink:#f2d58a;}}
:root[data-theme="dark"] .viz-root{color-scheme:dark;--surface-0:#111111;--surface-1:#191919;--text-primary:#efefef;
 --text-secondary:#9c9c9c;--grid:#2e2e2e;--line:#d6d6d6;--dip:#338ced;--top:#e76624;--dip-band:rgba(51,140,237,.22);
 --top-band:rgba(231,102,36,.22);--bar:#338ced;--bar-other:#5a5a5a;--note:#2b2410;--note-ink:#f2d58a;}
*{box-sizing:border-box}
body{margin:0}
.viz-root{background:var(--surface-0);color:var(--text-primary);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;min-height:100vh}
main{max-width:880px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:30px;line-height:1.2;margin:0 0 8px}
h2{font-size:21px;margin:40px 0 10px}
h3{font-size:16px;margin:22px 0 6px}
p{margin:8px 0}
.lead{color:var(--text-secondary);font-size:17px;margin-bottom:18px}
.note{background:var(--note);color:var(--note-ink);border-radius:10px;padding:12px 14px;font-size:14.5px;margin:16px 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:18px 0}
.tile{background:var(--surface-1);border-radius:12px;padding:14px 16px}
.tile .big{font-size:34px;font-weight:650;line-height:1.1}
.tile .lab{color:var(--text-secondary);font-size:14px;margin-top:6px}
.card{background:var(--surface-1);border-radius:12px;padding:16px 16px 10px;margin:14px 0}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:13.5px;color:var(--text-secondary);margin:2px 0 6px}
.sw{display:inline-block;width:14px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
.chart{position:relative}
.chart svg{display:block;width:100%;height:auto;overflow:visible}
.axis text{fill:var(--text-secondary);font-size:11px}
.panel-title{fill:var(--text-secondary);font-size:12px}
.tip{position:absolute;pointer-events:none;background:var(--surface-1);color:var(--text-primary);border-radius:8px;
 padding:8px 10px;font-size:13px;box-shadow:0 2px 12px rgba(0,0,0,.18);white-space:nowrap;display:none;z-index:2}
.tip b{font-weight:650}
.muted{color:var(--text-secondary)}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--grid);vertical-align:top}
th{color:var(--text-secondary);font-weight:600}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.hbar{display:flex;align-items:center;gap:8px}
.hbar span.b{display:inline-block;height:12px;border-radius:0 4px 4px 0;background:var(--bar)}
.hbar span.o{background:var(--bar-other)}
.hbar span.t{background:var(--top)}
ul.lessons li{margin:8px 0}
.str{font-size:12px;border-radius:999px;padding:1px 8px;margin-left:6px;border:1px solid var(--grid);color:var(--text-secondary);white-space:nowrap}
details{margin:10px 0}
summary{cursor:pointer;color:var(--text-secondary)}
footer{color:var(--text-secondary);font-size:13px;margin-top:40px}
</style>
</head>
<body>
<div class="viz-root">
<main>
<h1>Piyasanın ruh hali ve fiyat</h1>
<p class="lead">Fiyatın büyük tepe ve diplerinde piyasa ne hissediyordu, haberler ne diyordu? S&amp;P 500'de 1991'den,
Bitcoin'de 2018'den bu yana olanlar.</p>
<div class="note"><b>Bu bir yatırım tavsiyesi ya da al-sat sinyali değildir.</b> Geçmişte olanı anlatır; amacı korku ya da
heyecanla karar vermenin riskini göstermektir.</div>

<div class="tiles">
 <div class="tile"><div class="big">__SPX_DIP__</div><div class="lab">S&amp;P 500'ün büyük diplerinin son bir yılın en korkulu
 haftalarına denk gelme oranı (rastgele __SPX_DIP_RND__)</div></div>
 <div class="tile"><div class="big">__BTC_DIP__</div><div class="lab">Bitcoin'in büyük diplerinde aynı oran
 (rastgele __BTC_DIP_RND__)</div></div>
 <div class="tile"><div class="big">__SPX_VIX_DIP__ / __SPX_VIX_OTHER__</div><div class="lab">VIX ortalaması: dip haftaları / diğer
 haftalar</div></div>
</div>

<h2>Kısa cevap</h2>
<p><b>Dipler korkuda oluşur.</b> Büyük düşüşlerin sonu, piyasanın en çok korktuğu haftalara denk geldi.
<b>Tepeler rahatlıkta oluşur.</b> Tepe haftalarında piyasa çevresindeki haftalardan biraz daha rahattı; korku göstergesi
uyarı vermedi. Yani fiyat çoğu zaman kalabalığın duygusunun tersine döndü.</p>
<p><b>Haberler daha az şey söylüyor.</b> Bitcoin diplerinde haberler belirgin biçimde olumsuzdu, ama tepelerde olumlu haber
fazlalığı yoktu. S&amp;P 500'de haber tonu tepe ve diplerde farklı değildi.</p>

<h2>Grafikte görün</h2>
<p class="muted">Üstte fiyat (haftalık, logaritmik ölçek), altta korku göstergesi. Mavi alanlar dip, turuncu alanlar tepe
bölgesi. Bölge = fiyatın uç seviyede kaldığı haftaların tamamı. Grafiğin üzerinde gezinince o haftanın değerleri görünür.</p>
<div class="card"><h3>S&amp;P 500 ve VIX (__SPX_FROM__ – bugün, en az %10'luk hareketler)</h3>
 <div class="legend"><span><span class="sw" style="background:var(--dip-band);outline:1px solid var(--dip)"></span>Dip bölgesi</span>
 <span><span class="sw" style="background:var(--top-band);outline:1px solid var(--top)"></span>Tepe bölgesi</span></div>
 <div class="chart" id="c-SPX"></div></div>
<div class="card"><h3>Bitcoin ve Korku-Açgözlülük endeksi (__BTC_FROM__ – bugün, en az %30'luk hareketler)</h3>
 <div class="legend"><span><span class="sw" style="background:var(--dip-band);outline:1px solid var(--dip)"></span>Dip bölgesi</span>
 <span><span class="sw" style="background:var(--top-band);outline:1px solid var(--top)"></span>Tepe bölgesi</span></div>
 <div class="chart" id="c-BTC"></div>
 <p class="muted" style="font-size:13px">Korku-Açgözlülük endeksinde ölçek ters çevrildi: aşağı = daha çok korku. Böylece iki grafikte de
 aşağı inen çizgi korkunun arttığını gösterir.</p></div>

<h2>Haberler ne diyordu? (son 3 yıl)</h2>
<p class="muted">Olumsuz haber payı: o haftalarda yayımlanan olumlu ve olumsuz haberlerin içinde olumsuzların oranı. Fiyat
raporları ("BTC 60 binin altına indi") sayılmadı.</p>
<div class="card">
<table>
<thead><tr><th>Piyasa</th><th>Haftalar</th><th>Olumsuz haber payı</th></tr></thead>
<tbody>__NEWS_ROWS__</tbody>
</table>
<p class="muted" style="font-size:13px;margin-top:10px">Bitcoin: kripto ve ekonomi haberleri. S&amp;P 500: ekonomi ve ABD borsası haberleri.
__NEWS_READ__ mesaj okundu (__NEWS_PERIOD__).</p>
</div>

<h2>Bulgular, tek tek</h2>
<ul>__FACTS__</ul>
<p class="muted" style="font-size:13px">Güçlü: şansla açıklanması zor (p &lt; 0,05). Orta: yön tutarlı, fark küçük. Zayıf / yok: fark
gösterilemedi. Betimleyici: test edilmedi, yalnız ne olduğunu anlatır.</p>

<h2>Bundan ne öğrenmeli?</h2>
<ul class="lessons">__LESSONS__</ul>

<h2>Sınırlar</h2>
<ul>__LIMITS__</ul>

<details><summary>Nasıl ölçtük?</summary><ul>__METHOD__</ul></details>
<details><summary>Bölgelerin listesi (tablo)</summary>__ZONE_TABLES__</details>

<footer>Üretildi: __DATE__ · Kaynak: AInvest araştırması (korku: VIX, Kripto Korku-Açgözlülük endeksi; haber: bir Türkçe kripto
ve piyasa haber kanalı).</footer>
</main>
</div>
<div class="tip" id="tip"></div>
<script>
const DATA = __DATA__;
const fmtN = (v, d=0) => v.toLocaleString('tr-TR', {minimumFractionDigits:d, maximumFractionDigits:d});
const fmtD = s => { const [y,m,d] = s.split('-'); return `${d}.${m}.${y}`; };
function niceLogTicks(lo, hi){
  const out=[]; for(let e=Math.floor(Math.log10(lo)); e<=Math.ceil(Math.log10(hi)); e++)
    for(const m of [1,2,5]){ const v=m*10**e; if(v>=lo && v<=hi) out.push(v); }
  return out;
}
function draw(asset){
  const D = DATA[asset], el = document.getElementById('c-'+asset), tip = document.getElementById('tip');
  const W = 820, H = 420, L = 56, R = 14, T1 = 18, H1 = 230, GAP = 34, H2 = 110;
  const T2 = T1 + H1 + GAP, n = D.dates.length;
  const x = i => L + (W - L - R) * i / (n - 1);
  const pLo = Math.min(...D.price), pHi = Math.max(...D.price);
  const ly = v => T1 + H1 - H1 * (Math.log(v) - Math.log(pLo*0.95)) / (Math.log(pHi*1.05) - Math.log(pLo*0.95));
  const fear = D.fearUp;   // true: higher gauge = more fear (VIX); FNG is drawn inverted so down = more fear
  const gLo = fear ? Math.min(...D.gauge) : 0, gHi = fear ? Math.max(...D.gauge) : 100;
  // VIX: high fear drawn DOWN too, so both panels read "down = fear"
  const gyy = v => fear ? T2 + H2 * (v - gLo) / (gHi - gLo) : T2 + H2 - H2 * (v - gLo) / (gHi - gLo);
  const idx = new Map(D.dates.map((d,i)=>[d,i]));
  const findIdx = d => { let lo=0, hi=n-1; while(lo<hi){ const m=(lo+hi)>>1; if(D.dates[m] < d) lo=m+1; else hi=m; } return lo; };
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${D.name} fiyatı ve korku göstergesi">`;
  for(const z of D.zones){
    const a = findIdx(z.start), b = Math.max(a, findIdx(z.end));
    const x0 = x(a) - 2, w = Math.max(4, x(b) - x(a) + 4), c = z.kind === 'dip' ? 'var(--dip-band)' : 'var(--top-band)';
    s += `<rect x="${x0}" y="${T1}" width="${w}" height="${H1}" fill="${c}"/><rect x="${x0}" y="${T2}" width="${w}" height="${H2}" fill="${c}"/>`;
  }
  s += '<g class="axis">';
  for(const v of niceLogTicks(pLo*0.95, pHi*1.05)){ const y = ly(v);
    s += `<line x1="${L}" x2="${W-R}" y1="${y}" y2="${y}" stroke="var(--grid)"/><text x="${L-6}" y="${y+4}" text-anchor="end">${fmtN(v)}</text>`; }
  const gt = fear ? [10,20,30,40,50,60,70,80].filter(v=>v>=gLo && v<=gHi) : [0,25,50,75,100];
  for(const v of gt){ const y = gyy(v);
    s += `<line x1="${L}" x2="${W-R}" y1="${y}" y2="${y}" stroke="var(--grid)"/><text x="${L-6}" y="${y+4}" text-anchor="end">${v}</text>`; }
  let lastY = '';
  D.dates.forEach((d,i)=>{ const y = d.slice(0,4); if(y !== lastY && d.slice(5,7) === '01'){ lastY = y;
    if(+y % (n > 700 ? 3 : 1) === 0) s += `<text x="${x(i)}" y="${H-4}" text-anchor="middle">${y}</text>`; } });
  s += `<text class="panel-title" x="${L}" y="${T1-6}">${D.name} (haftalık kapanış)</text>`;
  s += `<text class="panel-title" x="${L}" y="${T2-6}">${D.gaugeName} · aşağı = daha çok korku</text></g>`;
  const path = (vals, f) => vals.map((v,i)=>`${i?'L':'M'}${x(i).toFixed(1)},${f(v).toFixed(1)}`).join('');
  s += `<path d="${path(D.price, ly)}" fill="none" stroke="var(--line)" stroke-width="2" stroke-linejoin="round"/>`;
  s += `<path d="${path(D.gauge, gyy)}" fill="none" stroke="var(--line)" stroke-width="1.5" stroke-linejoin="round"/>`;
  s += `<line id="x-${asset}" y1="${T1}" y2="${T2+H2}" stroke="var(--text-secondary)" stroke-dasharray="3 3" visibility="hidden"/>`;
  s += `<circle id="p-${asset}" r="4" fill="var(--line)" stroke="var(--surface-1)" stroke-width="2" visibility="hidden"/>`;
  s += `<circle id="g-${asset}" r="4" fill="var(--line)" stroke="var(--surface-1)" stroke-width="2" visibility="hidden"/>`;
  s += `<rect x="${L}" y="${T1}" width="${W-L-R}" height="${T2+H2-T1}" fill="transparent" id="h-${asset}"/></svg>`;
  el.innerHTML = s;
  const svg = el.querySelector('svg'), hit = el.querySelector('#h-'+asset);
  const xl = el.querySelector('#x-'+asset), pc = el.querySelector('#p-'+asset), gc = el.querySelector('#g-'+asset);
  const zoneAt = d => D.zones.find(z => z.start <= d && d <= z.end);
  function move(ev){
    const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * W / r.width;
    const i = Math.max(0, Math.min(n-1, Math.round((px - L) / (W - L - R) * (n - 1))));
    const X = x(i);
    for(const [e,v] of [[xl,null],[pc,ly(D.price[i])],[gc,gyy(D.gauge[i])]]){ e.setAttribute('visibility','visible');
      if(v===null){ e.setAttribute('x1',X); e.setAttribute('x2',X);} else { e.setAttribute('cx',X); e.setAttribute('cy',v);} }
    const z = zoneAt(D.dates[i]);
    const zt = z ? `<br><span style="color:${z.kind==='dip'?'var(--dip)':'var(--top)'}">■</span> ${z.kind==='dip'?'Dip':'Tepe'} bölgesi (${fmtD(z.start)} – ${fmtD(z.end)})` : '';
    tip.innerHTML = `<b>${fmtD(D.dates[i])} haftası</b><br>${D.name}: ${fmtN(D.price[i], D.price[i] < 100 ? 2 : 0)}<br>${D.gaugeShort}: ${fmtN(D.gauge[i],1)}${zt}`;
    tip.style.display = 'block';
    const cr = el.getBoundingClientRect(), tw = tip.offsetWidth;
    let left = window.scrollX + cr.left + X * r.width / W + 14;
    if(left + tw > window.scrollX + cr.right) left -= tw + 28;
    tip.style.left = left + 'px'; tip.style.top = (window.scrollY + ev.clientY - 20) + 'px';
  }
  hit.addEventListener('pointermove', move);
  hit.addEventListener('pointerleave', ()=>{ tip.style.display='none'; [xl,pc,gc].forEach(e=>e.setAttribute('visibility','hidden')); });
}
draw('SPX'); draw('BTC');
</script>
</body>
</html>
"""


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def news_rows(F: dict) -> str:
    out = []
    for asset, name in (("BTC", "Bitcoin"), ("SPX", "S&amp;P 500")):
        nw = F[asset]["news"]
        for lab, v, cls in (("Dip bölgeleri", nw["dip_neg"], ""), ("Diğer haftalar", nw["other_neg"], " o"),
                            ("Tepe bölgeleri", 1 - nw["top_pos"], " t")):
            out.append(f'<tr><td>{name}</td><td>{lab}</td><td><div class="hbar"><span class="b{cls}" '
                       f'style="width:{v * 240:.0f}px"></span>{pct(v)}</div></td></tr>')
    return "".join(out)


def zone_tables(S: dict) -> str:
    out = []
    for asset in ("SPX", "BTC"):
        D = S[asset]
        rows = "".join(
            f"<tr><td>{'Dip' if z['kind'] == 'dip' else 'Tepe'}</td><td>{z['start']} – {z['end']}</td>"
            f"<td class='n'>{tr(z['extreme'])}</td><td class='n'>{'—' if z['next'] is None else tr(z['next'], 1) + '%'}</td></tr>"
            for z in D["zones"])
        out.append(f"<h3>{esc(D['name'])}</h3><table><thead><tr><th>Bölge</th><th>Tarih</th><th>Uç fiyat</th>"
                   f"<th>Sonraki hareket</th></tr></thead><tbody>{rows}</tbody></table>")
    return "".join(out)


def main() -> None:
    F = facts()
    S = {a: {**series(a), "name": CHART[a]["name"], "gaugeName": CHART[a]["gauge_name"],
             "gaugeShort": "VIX" if a == "SPX" else "Korku-Açgözlülük", "fearUp": a == "SPX"} for a in ("SPX", "BTC")}
    st = statements(F)
    html = PAGE
    rep = {
        "__SPX_DIP__": pct(F["SPX"]["dip_in_top_fear"]), "__SPX_DIP_RND__": pct(F["SPX"]["dip_in_top_fear_random"]),
        "__BTC_DIP__": pct(F["BTC"]["dip_in_top_fear"]), "__BTC_DIP_RND__": pct(F["BTC"]["dip_in_top_fear_random"]),
        "__SPX_VIX_DIP__": tr(F["SPX"]["gauge_dip"], 1), "__SPX_VIX_OTHER__": tr(F["SPX"]["gauge_other"], 1),
        "__SPX_FROM__": S["SPX"]["dates"][0][:4], "__BTC_FROM__": S["BTC"]["dates"][0][:4],
        "__NEWS_ROWS__": news_rows(F), "__NEWS_READ__": tr(F["news_read"]), "__NEWS_PERIOD__": F["news_period"],
        "__FACTS__": "".join(f"<li>{esc(x['text'])}<span class='str'>{x['strength']}</span></li>" for x in st),
        "__LESSONS__": "".join(f"<li>{esc(x)}</li>" for x in LESSONS),
        "__LIMITS__": "".join(f"<li>{esc(x)}</li>" for x in LIMITS),
        "__METHOD__": "".join(f"<li>{esc(x)}</li>" for x in METHOD),
        "__ZONE_TABLES__": zone_tables(S), "__DATE__": date.today().strftime("%d.%m.%Y"),
        "__DATA__": json.dumps(S, ensure_ascii=False, separators=(",", ":")),
    }
    for k, v in rep.items():
        html = html.replace(k, v)
    assert "__" not in html.replace("__proto__", ""), "unfilled placeholder"
    OUT_HTML.write_text(html, encoding="utf-8")
    OUT_JSON.write_text(json.dumps({
        "title": "Piyasanın ruh hali ve fiyat", "generated": date.today().isoformat(),
        "not_advice": LIMITS[0], "statements": st, "lessons": LESSONS, "limits": LIMITS, "method": METHOD,
        "numbers": {k: v for k, v in F.items()}}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(OUT_HTML, OUT_JSON)


if __name__ == "__main__":
    main()
