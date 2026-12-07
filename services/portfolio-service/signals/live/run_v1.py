r"""The live loop of 4.4 (since 5 Dec 2026 the algorithm of signals/live/algo.py: v1, H, HL, M1 Monday, M2 golden, each its own slot,
risk per trade by the IQ, plan.size): at every 15m close, Binance BTCUSDT perp. VIRTUAL trades only, no order is ever sent. Funding, open interest and
the big accounts' long / short ratio from the public endpoints as well (no key, no account, read-only).

Data: the local 5m archive of the perp (data/raw/binance_perp/BTCUSDT/5m.csv) and, after it, Binance's public futures market data
(fapi.binance.com, no key, no account, read-only). Only closed candles are used. At every pass:
  - the open virtual trades and the "missed" ones follow the new 15m candles (signals/live/manage.Position, plan C);
  - the 15m closes since the last pass (the first time: the last MISSED_DAYS days) are judged with v1: the newest one opens a trade
    (if it closed less than LATE seconds ago),
    the older ones (the engine was off) are noted as missed and followed as if they had been opened;
  - the pass is stored for the screen (market_scans) and the ledger page is written (signals/live/ledger_page.py).

  .\venv\Scripts\python.exe -m signals.live.run_v1              loop (Ctrl+C stops it); needs portfolio_db and the internet
  .\venv\Scripts\python.exe -m signals.live.run_v1 once         one pass
  .\venv\Scripts\python.exe -m signals.live.run_v1 once dry     one pass, printed, nothing stored (no database needed)
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

import pandas as pd

from signals.data.candles import Candle
from signals.data.perp_frames import as_exchange_candles
from signals.data.trades import COLUMNS
from signals.divergence.turns import RAW_DIR
from signals.live import algo, v1

URL = "https://fapi.binance.com/fapi/v1/klines"
BAR, BASE = timedelta(minutes=5), 900.0
WAIT_AFTER_CLOSE = 5          # seconds until the exchange has the closed candle
LATE = 120                    # seconds after the close a trade may still be opened
MISSED_DAYS = 30
FOLLOW = 3000                 # newest 15m candles handed to the ledger (an open trade older than a month is followed from its last state)


def parse(rows: list, now: datetime) -> pd.DataFrame:
    """Binance futures kline rows -> closed 5m bars in the archive's columns."""
    keep = [r for r in rows if int(r[6]) < now.timestamp() * 1000]
    df = pd.DataFrame({"open_time": pd.to_datetime([int(r[0]) for r in keep], unit="ms", utc=True),
                       "open": [float(r[1]) for r in keep], "high": [float(r[2]) for r in keep], "low": [float(r[3]) for r in keep],
                       "close": [float(r[4]) for r in keep], "volume": [float(r[5]) for r in keep], "buy_volume": [float(r[9]) for r in keep],
                       "quote_volume": [float(r[7]) for r in keep], "buy_quote_volume": [float(r[10]) for r in keep], "trades": [int(r[8]) for r in keep]})
    df["sell_volume"] = df["volume"] - df["buy_volume"]
    return df.set_index("open_time")[COLUMNS[1:]]


def _get(url: str) -> list:
    with urllib.request.urlopen(url, timeout=10) as response:          # noqa: S310  (fixed https host)
        return json.load(response)


class PerpFeed:
    def __init__(self, get=None):
        self._get = get or _get
        self.funding = None
        self.oi = None
        self.ls = None
        raw = pd.read_csv(RAW_DIR / "binance_perp" / "BTCUSDT" / "5m.csv", parse_dates=["open_time"]).set_index("open_time").sort_index()
        self.bars = raw[~raw.index.duplicated()][COLUMNS[1:]]

    def refresh(self, now: datetime) -> None:
        start = self.bars.index[-1] + BAR
        while start < now:
            rows = self._get(f"{URL}?symbol=BTCUSDT&interval=5m&startTime={int(start.timestamp() * 1000)}&limit=1500")
            new = parse(rows, now)
            if new.empty:
                break
            self.bars = pd.concat([self.bars, new[new.index > self.bars.index[-1]]])
            start = self.bars.index[-1] + BAR
            if len(rows) < 1400:
                break

    def hole(self) -> str | None:
        """A message when 5m bars of the last two days are missing (a 5 minutes without trades is still a bar at Binance)."""
        c = self.bars.index[-576:]
        gaps = [a for a, b in zip(c, c[1:]) if b - a != BAR]
        return f"missing 5m candles after {gaps[-1]:%Y-%m-%d %H:%M}" if gaps else None

    def refresh_funding(self) -> None:
        self.funding = v1.funding_series(self._get)

    def refresh_positioning(self) -> None:
        """Open interest (HL) and the big accounts' ratio (the filter of v1 / H): stored data, then the public endpoint."""
        self.oi = algo.oi_series(self._get)
        self.ls = algo.ls_series(self._get)

    def exchange_bars(self) -> pd.DataFrame:
        return as_exchange_candles(self.bars.copy(), open_is_previous_close=False)

    def frames(self) -> dict[str, pd.DataFrame]:
        return v1.frames_of(self.exchange_bars())


def candles(D: pd.DataFrame) -> list[Candle]:
    d = D.iloc[-FOLLOW:]
    return [Candle(t.to_pydatetime(), r.open, r.high, r.low, r.close, r.volume, r.buy_volume) for t, r in d.iterrows()]


def look(feed: PerpFeed, now: datetime, since: float | None) -> tuple[dict, list, list, list[Candle]]:
    """(the scan for the screen, plans to open, missed plans, the 15m candles for the ledger)."""
    hole = feed.hole()
    F = feed.frames()
    D, L = F[v1.FRAME], F[v1.LOWER]
    closed_at = (D.index[-1] + v1.SPAN).timestamp()
    scan = {"asset": v1.ASSET, "rule": "v1", "dataUntil": closed_at, "problem": hole, "triggers": [],
            "last": {"close": float(D["close"].iloc[-1]), "rsi": round(float(D["rsi"].iloc[-1]), 1)}}
    if hole:
        return scan, [], [], candles(D)
    if now.timestamp() - closed_at > 2 * BASE:
        return scan | {"problem": "the newest candle is old: no live data"}, [], [], candles(D)
    start = max(since or closed_at - BASE, closed_at - MISSED_DAYS * 86400)
    plans, gone = [], []
    if feed.funding is None or feed.oi is None or feed.ls is None:
        return scan | {"problem": "funding / open interest / long-short ratio not loaded"}, [], [], candles(D)
    since = pd.Timestamp(int(start), unit="s", tz="UTC")
    found = [(p, p.time == closed_at) for p in algo.build(F, feed.exchange_bars(), feed.funding, feed.oi, feed.ls, since)]
    for p, newest in found:
        if p is None:
            continue
        if newest:
            scan["triggers"].append({"time": p.time, "direction": p.direction, "triggerFrame": p.trigger_frame, "trigger": p.trigger, "price": p.entry,
                                     "score": p.score, "kind": p.kind, "categories": p.categories, "confirmations": p.confirmations, "setup": p.evidence["rule"]})
            (plans if now.timestamp() - closed_at <= LATE else gone).append(p)
        else:
            gone.append(p)
    gone.sort(key=lambda p: p.time)          # per slot, the older one first (market.note_missed)
    return scan, plans, gone, candles(D)


def store(scan: dict, plans: list, gone: list, bars: list[Candle]) -> list[str]:
    from signals.live.run import session
    from services import market
    lines = []
    with session() as db:
        for t, e in market.follow(db, v1.ASSET, bars):
            lines.append(f"{t.direction} {e.kind} at {e.price} ({e.units:g} units, {e.pnl_usd:+.2f} USD)")
        for p in gone:
            m = market.note_missed(db, p, bars)
            if m:
                lines.append(f"MISSED (engine was off) {p.direction} entry {p.entry} at {market.tsi(m.at)}")
        market.follow_missed(db, v1.ASSET, bars)
        for p in plans:
            t = market.open_trade(db, p)
            if t:
                lines.append(f"virtual {p.direction} entry {p.entry} stop {p.stop} {t.leverage}x margin {t.margin_usd} USD")
        market.save_scan(db, v1.ASSET, datetime.fromtimestamp(scan["dataUntil"], timezone.utc), scan)
        db.commit()
        try:          # the page is only a view: a failure there must not stop the ledger
            from signals.live import ledger_page
            ledger_page.write(db)
        except Exception as error:
            lines.append(f"ledger page not written: {type(error).__name__} {error}")
    return lines


def one_pass(feed: PerpFeed, dry: bool) -> None:
    now = datetime.now(timezone.utc)
    try:
        feed.refresh(now)
        try:
            feed.refresh_funding()
            feed.refresh_positioning()
        except Exception as error:          # the last loaded series stay; the first time nothing is traded until they load
            print(f"{now:%H:%M:%S} funding / OI / long-short not refreshed: {type(error).__name__} {error}", flush=True)
        since = None
        if not dry:
            from signals.live.run import last_pass
            # no earlier pass (a fresh ledger): the last MISSED_DAYS are judged as missed, so "what if it had been opened" is there from the start
            since = last_pass(v1.ASSET) or now.timestamp() - MISSED_DAYS * 86400
        scan, plans, gone, bars = look(feed, now, since)
        lines = [f"plan {p.as_dict()}" for p in plans] + [f"missed {p.time} {p.entry}" for p in gone] if dry else store(scan, plans, gone, bars)
        print(f"{now:%H:%M:%S} v1 {scan['problem'] or ''} data until {datetime.fromtimestamp(scan['dataUntil'], timezone.utc):%Y-%m-%d %H:%M} UTC",
              f"RSI {scan['last']['rsi']}", "SIGNAL" if scan["triggers"] else "no signal", *lines, flush=True)
    except Exception as error:          # one bad pass (network, database) must not end the loop
        print(f"{now:%H:%M:%S} v1 failed: {type(error).__name__} {error}", flush=True)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    dry = "dry" in sys.argv
    feed = PerpFeed()
    one_pass(feed, dry)
    while "once" not in sys.argv:
        time.sleep(BASE - time.time() % BASE + WAIT_AFTER_CLOSE)
        one_pass(feed, dry)


if __name__ == "__main__":
    main()
