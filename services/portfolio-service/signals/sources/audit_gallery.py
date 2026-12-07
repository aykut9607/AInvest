r"""Charts of the live algorithm's real trades (audit, 5 Dec 2026 night): per setup 2 winners and 2 losers of the last year, from the replay of
the live code (`signals/live/algo.rehearse`), with the rule as the code applies it, the entry, stop, targets and every fill.

  .\venv\Scripts\python.exe -m signals.sources.audit_gallery     -> signals/reports/denetim-grafik.html
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from signals.data.candles import Candle
from signals.data.perp_frames import frame, load_5m
from signals.live.algo import rehearse
from signals.rules.chart import CHART_CSS, Overlay, candle_svg
from signals.rules.elliott_draw import page

OUT = Path(__file__).resolve().parents[1] / "reports" / "denetim-grafik.html"

RULES = {
    "v1": ("15m short", "1) 15m'de kırılmış bir destek (5 sol / 5 sağ mumluk pivot dip, iki kapanışla kırılmış): fiyat ona geri geliyor, fitil üstüne "
           "çıkıyor, mum altında kapanıyor (S/R flip · SFP fitil). 2) Aynı mumda RSI ve CVD uyumsuzluğu (önceki mumdan yüksek tepe, göstergede "
           "düşük değer; ya da 2 mum geri dönüş 5m'de onaylı). 3) Mumun tepesi bir hacim profili seviyesinde değil. 4) Girişin %1,86 altında "
           "dokunulmamış günlük POC yok; büyük hesapların long/short oranı 1,351'in üstünde. Giriş kapanışta; stop = tepe + %0,911; "
           "%30 1,5R (stop girişe), %30 3R, %20 5R, %20 8R; en çok 300 mum."),
    "H": ("1h short", "1h mumu önceki mumdan yüksek tepe yapıyor; tepenin olduğu 5m anında 1h, 30m ve 15m'de RSI uyumsuzluğu, 15m'de ve 30m'de CVD "
          "uyumsuzluğu; 4h'de kullanılan bir bacak yok; son funding %0 ile %0,01 arası; büyük hesap oranı 1,351'in üstünde. Giriş saat "
          "kapanışında; stop = tepe + %1,747; uzak plan; en çok 300 saat."),
    "HL": ("1h long", "H'nin aynası, dipte: 1h RSI + CVD uyumsuzluğu, funding ≤ 0, OI fiyatla birlikte düşmüş. Stop = dip − %1,547; uzak plan."),
    "M1 Pazartesi": ("15m, Salı–Perşembe", "Pazartesi aralığı ≥ %3. Fiyat aralığın dışına aralığın 0,114–0,214 katı kadar sapıp geri dönüyor; "
                     "giriş dönüşte, stop sapmanın ucu (en az %1,5). %50 TP1'de (VWAP / aralık ortası) → stop giriş + %0,15; %25 karşı kenarda → "
                     "stop TP1'e; %25 karşı kenarın sapmasında. Aralığa geri kapanış → stop giriş + %0,15. Hafta sonunda kapanır."),
    "M2 golden": ("4h bacak, 15m giriş", "4h'de en az %8,7'lik bacak. Geri çekilmede iki yarım: 0,64 (golden) ve 0,786. Bacağı onaylayan mumda "
                  "dolum yok. Stop = planlanan ortalama ± %2,5. Hedef bacağın 0,382'si; 14 gün içinde. Her yarım ayrı işlem (grafikte biri)."),
}


def _candles(D: pd.DataFrame, a: int, b: int) -> list[Candle]:
    return [Candle(t.to_pydatetime(), o, h, lo, c, v, None) for t, o, h, lo, c, v in
            zip(D.index[a:b], D.open[a:b], D.high[a:b], D.low[a:b], D.close[a:b], D.volume[a:b])]


def card(x: dict, D: pd.DataFrame, step: pd.Timedelta) -> str:
    t0 = pd.Timestamp(x["time"], unit="s", tz="UTC")             # the decision (the signal candle's close)
    t1 = pd.Timestamp(x["fills"][-1]["time"], unit="s", tz="UTC")
    i0 = int(D.index.searchsorted(t0 - step))                     # the signal candle
    i1 = int(D.index.searchsorted(t1)) + 1
    a, b = max(0, i0 - 40), min(len(D), i1 + 12)
    if b - a > 220:                                                # long trades: keep the start and the end readable
        b = a + 220
    ov = Overlay()
    end_i = b - 1
    ov.lines.append((i0, x["entry"], end_i, x["entry"], "lblue", "giriş"))
    ov.lines.append((i0, x["stop"], end_i, x["stop"], "lred", "stop"))
    for s in x["steps"]:
        if s.get("units", 0) > 0 and s.get("price"):
            ov.lines.append((i0, float(s["price"]), end_i, float(s["price"]), "lgreen", s["zone"].replace("TP_", "").replace("TARGET_", "hedef ")))
        elif s.get("zone") == "INSIDE":
            ov.lines.append((a, float(s["price"]), end_i, float(s["price"]), "lgray", "aralık kenarı"))
    ov.marks.append((i0, D.high.iloc[i0] if x["direction"] == "SHORT" else D.low.iloc[i0], "sinyal", "up" if x["direction"] == "SHORT" else "down"))
    for f in x["fills"]:
        k = int(D.index.searchsorted(pd.Timestamp(f["time"], unit="s", tz="UTC") - step))
        if a <= k < b:
            ov.marks.append((k, f["price"], f["zone"].replace("TP_", "").replace("PROFIT_STOP", "kâr stopu"), "down" if x["direction"] == "SHORT" else "up"))
    R = x["pnlUsd"] / x["riskUsd"]
    head = (f'{x["rule"]} · {x["direction"]} · {t0:%d.%m.%Y %H:%M} UTC · <b class="{"good" if R > 0 else "bad"}">{R:+.2f}R</b> · '
            f'stop %{x["stopPercent"]:.2f} · çıkış: {html.escape(str(x.get("exit")))}')
    fills = ", ".join(f'{f["zone"]} {f["price"]:,.0f}' for f in x["fills"])
    return f'<figure class="card wide"><h3>{head}</h3>{candle_svg(_candles(D, a, b), ov, first=a, date="%d.%m %H:%M")}<p class="note">Dolumlar: {fills}</p></figure>'


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    trades, _ = rehearse(365)
    bars5 = load_5m("BTCBN")
    frames = {"15m": frame(bars5, "15m"), "1h": frame(bars5, "1h")}
    rng = np.random.default_rng(5)
    body = []
    for setup, (where, rule) in RULES.items():
        T = [x for x in trades if x["status"] == "CLOSED" and x["rule"] == setup and x["fills"]]
        win = [x for x in T if x["pnlUsd"] / x["riskUsd"] > 0.1]
        loss = [x for x in T if x["pnlUsd"] / x["riskUsd"] < -0.1]
        pick = [win[i] for i in rng.choice(len(win), min(2, len(win)), replace=False)] + \
               [loss[i] for i in rng.choice(len(loss), min(2, len(loss)), replace=False)]
        f = "1h" if setup in ("H", "HL") else "15m"
        cards = [card(x, frames[f], pd.Timedelta(f.replace("m", "min"))) for x in pick]
        body.append(f'<h2>{html.escape(setup)} ({where})</h2><p class="lead">{html.escape(rule)}</p><div class="grid">{"".join(cards)}</div>')
    lead = ("Canlı motor kodunun son 1 yıl provasından gerçek işlemler; her kurulumdan rastgele 2 kazanan, 2 kaybeden. Mavi giriş, kırmızı stop, yeşil "
            "kâr hedefleri, işaretler dolumlar. Mumlar Binance BTCUSDT perp.")
    OUT.write_text(page("4.4 denetimi: kurallar grafikte", "".join(body), lead).replace("</style>", CHART_CSS + ".good{color:var(--good)}.bad{color:var(--bad)}</style>"),
                   encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
