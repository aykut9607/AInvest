r"""Returns of the assets a saver in Turkey can buy, in TL, before and after inflation (advisor request, 12 Dec 2026).

Two steps, standard library only:
  fetch   downloads month-end prices and the monthly CPI change into data/tr/ (git-ignored: Yahoo data is not ours
          to publish, and the screen only needs the results)
  build   computes, for every asset and every period, what 1 TL became, and writes results/tr-assets.json (committed)

  .\venv\Scripts\python.exe -m research.tr_assets fetch
  .\venv\Scripts\python.exe -m research.tr_assets build

Sources
  prices  Yahoo Finance monthly chart API: BIST 100 (XU100.IS, price index: dividends not included), USD/TRY, EUR/TRY,
          gold (GC=F, USD per troy ounce) and S&P 500 (^GSPC) and Bitcoin (BTC-USD) turned into TL with USD/TRY
  CPI     TCMB "Tüketici Fiyatları" page: TÜİK's monthly CPI change (%), chained into an index

Two ways of investing are shown, because the advisor asked for both:
  lumpSum  1 TL put in at the start of the period and held: end price / start price
  monthly  the same amount put in at the end of every month of the period (what a regular saver, or the average of
           investors who entered at different times, got): value at the end / money put in
Real = after inflation: each TL is measured in the prices of the month it was invested or valued in.
"""

import json
import math
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "tr"
REPORT = ROOT / "results" / "tr-assets.json"

# daily bars: the monthly bars of some FX pairs skip months, the last daily close of a month never does
# explicit dates: with range=max Yahoo thins long histories out to a coarse series
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1=1104537600&period2={now}&interval=1d"
TCMB_CPI = "https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Main+Menu/Istatistikler/Enflasyon+Verileri/Tuketici+Fiyatlari"
SYMBOLS = {"XU100": "XU100.IS", "USDTRY": "USDTRY=X", "EURTRY": "EURTRY=X", "GOLD_USD": "GC=F", "SPX_USD": "^GSPC", "BTC_USD": "BTC-USD"}
TROY_OUNCE_GRAMS = 31.1035
PERIODS = (1, 3, 5, 10, 20)

# what the screen lists; "build" turns the downloaded series into these TL prices
ASSETS = {
    "BIST100": {"name": "BIST 100", "note": "Borsa İstanbul 100 endeksi, temettüler hariç"},
    "GOLD": {"name": "Gram altın", "note": "Ons altın (vadeli) × USD/TRY ÷ 31,1035"},
    "USD": {"name": "Dolar", "note": "USD/TRY"},
    "EUR": {"name": "Euro", "note": "EUR/TRY"},
    "SPX": {"name": "S&P 500 (TL)", "note": "ABD 500 endeksi, TL'ye çevrilmiş, temettüler hariç"},
    "BTC": {"name": "Bitcoin (TL)", "note": "BTC/USD × USD/TRY"},
}


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def _month(ts: int) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m")


def fetch() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for key, symbol in SYMBOLS.items():
        url = YAHOO.format(symbol=urllib.request.quote(symbol), now=int(datetime.now(timezone.utc).timestamp()))
        chart = json.loads(_get(url))["chart"]["result"][0]
        closes = chart["indicators"]["quote"][0]["close"]
        # the last daily close of each month is its month-end close (the running month is partial and never used)
        series = {}
        for t, c in zip(chart["timestamp"], closes):
            if c is not None and c > 0:
                series[_month(t)] = c
        (RAW / f"{key}.json").write_text(json.dumps(series), encoding="utf-8")
        print(key, len(series), min(series), max(series))
    html = _get(TCMB_CPI).decode("utf-8", errors="replace")
    cpi = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        cells = [re.sub(r"<[^>]+>|&nbsp;", " ", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        if len(cells) >= 3 and re.fullmatch(r"\d{2}-\d{4}", cells[0]):
            month, year = cells[0].split("-")
            cpi[f"{year}-{month}"] = {"yearly": float(cells[1].replace(",", ".")), "monthly": float(cells[2].replace(",", "."))}
    (RAW / "CPI.json").write_text(json.dumps(cpi), encoding="utf-8")
    print("CPI", len(cpi), min(cpi), max(cpi))


def _load(name: str) -> dict:
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def cpi_index(changes: dict[str, dict]) -> dict[str, float]:
    """Chains the monthly % changes into an index (first month = 100); the index of a month is its level after that month's change."""
    months = sorted(changes)
    index, level = {}, 100.0
    for m in months:
        level *= 1 + changes[m]["monthly"] / 100
        index[m] = level
    return index


def tl_prices(raw: dict[str, dict]) -> dict[str, dict[str, float]]:
    usd = raw["USDTRY"]
    both = lambda series: {m: v * usd[m] for m, v in series.items() if m in usd}
    return {
        "BIST100": raw["XU100"],
        "GOLD": {m: v / TROY_OUNCE_GRAMS for m, v in both(raw["GOLD_USD"]).items()},
        "USD": usd,
        "EUR": raw["EURTRY"],
        "SPX": both(raw["SPX_USD"]),
        "BTC": both(raw["BTC_USD"]),
    }


def _months_back(month: str, n: int) -> str:
    y, m = map(int, month.split("-"))
    total = y * 12 + (m - 1) - n
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def period_stats(prices: dict[str, float], cpi: dict[str, float], end: str, years: int) -> dict | None:
    """What 1 TL became over the last `years` years ending at `end` (a month-end); None if the series is too short."""
    start = _months_back(end, 12 * years)
    months = [_months_back(end, k) for k in range(12 * years, -1, -1)]  # start ... end
    if any(m not in prices or m not in cpi for m in months):
        return None
    inflation = cpi[end] / cpi[start]
    lump = prices[end] / prices[start]
    # monthly: 1 TL at the end of every month from start to the month before end, valued at the end
    buys = months[:-1]
    units = sum(1 / prices[m] for m in buys)
    value, paid = units * prices[end], len(buys)
    real_paid = sum(1 / cpi[m] for m in buys)  # every TL in its own month's prices
    return {
        "lumpSum": {"nominal": lump, "real": lump / inflation, "realYearly": (lump / inflation) ** (1 / years) - 1},
        "monthly": {"nominal": value / paid, "real": (value / cpi[end]) / real_paid},
        "inflation": inflation,
    }


def build() -> None:
    raw = {k: _load(k) for k in SYMBOLS}
    changes = _load("CPI")
    cpi = cpi_index(changes)
    prices = tl_prices(raw)
    # the last month that has a CPI figure and a closed price for every asset (the running month is never used)
    running = datetime.now(timezone.utc).strftime("%Y-%m")
    end = max(m for m in cpi if m < running and all(m in p for p in prices.values()))
    _check_jumps(prices)
    out = {
        "asOf": end,
        "periods": list(PERIODS),
        "inflation": {str(y): (cpi[end] / cpi[_months_back(end, 12 * y)]) if _months_back(end, 12 * y) in cpi else None for y in PERIODS},
        "assets": [],
        "sources": [
            {"name": "Yahoo Finance aylık kapanışlar", "items": list(SYMBOLS.values())},
            {"name": "TCMB, Tüketici Fiyatları (TÜİK TÜFE aylık değişim)", "url": TCMB_CPI},
        ],
    }
    for key, info in ASSETS.items():
        stats = {str(y): period_stats(prices[key], cpi, end, y) for y in PERIODS}
        out["assets"].append({"key": key, **info, "since": min(prices[key]), "periods": stats})
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(_rounded(out), ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    for a in out["assets"]:
        print(a["key"], {y: (round(s["lumpSum"]["nominal"], 2), round(s["lumpSum"]["real"], 2)) if s else None for y, s in a["periods"].items()})
    print("inflation", {y: round(v, 2) if v else None for y, v in out["inflation"].items()}, "asOf", end)


def _check_jumps(prices: dict[str, dict[str, float]]) -> None:
    """A month-to-month move beyond x3 or below /3 is a data error (an unadjusted split, a bad tick), not a market move."""
    for key, series in prices.items():
        months = sorted(series)
        for a, b in zip(months, months[1:]):
            ratio = series[b] / series[a]
            if ratio > 3 or ratio < 1 / 3:
                raise SystemExit(f"{key}: {a} -> {b} moved x{ratio:.2f}; check the data before building")


def _rounded(value):
    """Four decimals are plenty for a multiple and keep the committed file readable."""
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, dict):
        return {k: _rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_rounded(v) for v in value]
    return value


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"fetch": fetch, "build": build}[sys.argv[1]]()
