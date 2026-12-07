r"""Hyperliquid BTC perp collector (Aykut, 6 Dec 2026: the trap study needs real positions; Hyperliquid is the only venue where each trade
names its two accounts and each account's position is public). History is only in requester-pays S3, so this collects from now on, from the
free public API (no key, no account):

  trades     every BTC trade from the websocket (wss://api.hyperliquid.xyz/ws, "trades"): time, price, size, aggressor side, buyer, seller
             -> data/raw/hyperliquid/BTC/trades/YYYY-MM-DD.csv.gz (gzip; ~600 k trades a day)
  ctx        every minute (POST /info "metaAndAssetCtxs"): mark / oracle price, open interest, funding, premium, 24h volume
             -> data/raw/hyperliquid/BTC/ctx.csv
  positions  the exact position of the large accounts (POST /info "clearinghouseState"): size, entry price, liquidation price, leverage,
             unrealised PnL. An account is looked up when it trades >= WHALE_FILL USD of BTC within 5 minutes, and every account holding
             >= WHALE_POS USD is looked up again every REPOLL minutes (so positions opened, added to and closed are all seen)
             -> data/raw/hyperliquid/BTC/positions.csv
Requests stay far under the public limit (1,200 weight per minute per IP): at most one position lookup per second.

Run it in its own terminal and leave it open (Ctrl+C stops it; restarting continues the same files):
  .\venv\Scripts\python.exe -m signals.data.hl_collect
  .\venv\Scripts\python.exe -m signals.data.hl_collect --seconds 60      (a short check)
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import gzip
import json
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import httpx
import websockets

from signals.data.download import RAW_DIR

COIN = "BTC"
WS_URL = "wss://api.hyperliquid.xyz/ws"
INFO_URL = "https://api.hyperliquid.xyz/info"
FOLDER = RAW_DIR / "hyperliquid" / COIN
WHALE_FILL = 1_000_000          # USD traded by one account within WINDOW_S -> look up its position
WHALE_POS = 1_000_000           # USD position -> keep following it
WINDOW_S = 300
REPOLL_MIN = 30
CTX_EVERY_S = 60
LOOKUP_EVERY_S = 1.0

TRADE_COLS = ["time_ms", "px", "sz", "side", "tid", "buyer", "seller"]
CTX_COLS = ["time", "mark_px", "oracle_px", "open_interest", "funding", "premium", "day_ntl_vlm"]
POS_COLS = ["time", "user", "reason", "szi", "entry_px", "position_value", "unrealized_pnl", "leverage", "leverage_type", "liquidation_px",
            "account_value"]


def trade_rows(msg: dict) -> list[list]:
    """The rows of one websocket message (channel "trades"); users = [buyer, seller]."""
    if msg.get("channel") != "trades":
        return []
    out = []
    for t in msg.get("data", []):
        if t.get("coin") != COIN:
            continue
        users = t.get("users") or ["", ""]
        out.append([int(t["time"]), float(t["px"]), float(t["sz"]), t["side"], t["tid"], users[0], users[1]])
    return out


def ctx_row(payload: list, now: str) -> list | None:
    meta, ctxs = payload
    names = [u["name"] for u in meta["universe"]]
    if COIN not in names:
        return None
    c = ctxs[names.index(COIN)]
    return [now, float(c["markPx"]), float(c["oraclePx"]), float(c["openInterest"]), float(c["funding"]), float(c.get("premium") or 0),
            float(c["dayNtlVlm"])]


def position_row(state: dict, user: str, reason: str, now: str) -> list:
    """The account's BTC position (size 0 when it has none)."""
    pos = next((p["position"] for p in state.get("assetPositions", []) if p["position"]["coin"] == COIN), None)
    acct = float(state.get("marginSummary", {}).get("accountValue") or 0)
    if pos is None:
        return [now, user, reason, 0.0, "", 0.0, 0.0, "", "", "", acct]
    lev = pos.get("leverage") or {}
    return [now, user, reason, float(pos["szi"]), float(pos["entryPx"]), float(pos["positionValue"]), float(pos["unrealizedPnl"]),
            lev.get("value", ""), lev.get("type", ""), pos.get("liquidationPx") or "", acct]


class Flow:
    """USD traded per account in the current window; who crossed WHALE_FILL."""

    def __init__(self) -> None:
        self.start = time.time()
        self.usd: dict[str, float] = defaultdict(float)
        self.flagged: set[str] = set()

    def add(self, rows: list[list]) -> list[str]:
        now = time.time()
        if now - self.start >= WINDOW_S:
            self.start, self.usd, self.flagged = now, defaultdict(float), set()
        new = []
        for _, px, sz, _, _, buyer, seller in rows:
            for u in (buyer, seller):
                if not u:
                    continue
                self.usd[u] += px * sz
                if self.usd[u] >= WHALE_FILL and u not in self.flagged:
                    self.flagged.add(u)
                    new.append(u)
        return new


def _append(path: Path, cols: list[str], rows: list[list]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fresh = not path.exists()
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "at", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if fresh:
            w.writerow(cols)
        w.writerows(rows)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Collector:
    def __init__(self) -> None:
        self.flow = Flow()
        self.queue: asyncio.Queue = asyncio.Queue()
        self.queued: set[str] = set()
        self.whales: dict[str, float] = {}          # user -> last time looked up
        self.counts = defaultdict(int)
        self.buffer: list[list] = []
        self.flushed = time.time()

    def flush(self) -> None:
        """Trades are written every 10 s, one gzip member per write, split by UTC day."""
        by_day = defaultdict(list)
        for r in self.buffer:
            by_day[datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d")].append(r)
        for day, rows in by_day.items():
            _append(FOLDER / "trades" / f"{day}.csv.gz", TRADE_COLS, rows)
        self.buffer, self.flushed = [], time.time()

    async def trades(self, stop: float) -> None:
        backoff = 1
        while time.time() < stop:
            try:
                async with websockets.connect(WS_URL, ping_interval=None, max_size=2 ** 24) as ws:
                    await ws.send(json.dumps({"method": "subscribe", "subscription": {"type": "trades", "coin": COIN}}))
                    backoff = 1
                    last_ping = time.time()
                    while time.time() < stop:
                        if time.time() - last_ping > 30:
                            await ws.send(json.dumps({"method": "ping"}))
                            last_ping = time.time()
                        try:
                            raw = await asyncio.wait_for(ws.recv(), timeout=10)
                        except asyncio.TimeoutError:
                            continue
                        rows = trade_rows(json.loads(raw))
                        if not rows:
                            continue
                        self.buffer += rows
                        if time.time() - self.flushed >= 10:
                            self.flush()
                        self.counts["trades"] += len(rows)
                        for u in self.flow.add(rows):
                            self._enqueue(u, "fill")
            except (OSError, websockets.WebSocketException) as e:
                print(f"{_now()} websocket: {e!r}; {backoff} sn sonra yeniden", flush=True)
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 60)

    def _enqueue(self, user: str, reason: str) -> None:
        if user not in self.queued:
            self.queued.add(user)
            self.queue.put_nowait((user, reason))

    async def info(self, stop: float) -> None:
        async with httpx.AsyncClient(timeout=15) as http:
            next_ctx = 0.0
            while time.time() < stop:
                now = time.time()
                try:
                    if now >= next_ctx:
                        r = await http.post(INFO_URL, json={"type": "metaAndAssetCtxs"})
                        row = ctx_row(r.json(), _now())
                        _append(FOLDER / "ctx.csv", CTX_COLS, [row] if row else [])
                        self.counts["ctx"] += 1
                        next_ctx = now + CTX_EVERY_S
                        for u, seen in list(self.whales.items()):
                            if now - seen >= REPOLL_MIN * 60:
                                self._enqueue(u, "poll")
                    try:
                        user, reason = self.queue.get_nowait()
                    except asyncio.QueueEmpty:
                        await asyncio.sleep(LOOKUP_EVERY_S)
                        continue
                    self.queued.discard(user)
                    r = await http.post(INFO_URL, json={"type": "clearinghouseState", "user": user})
                    row = position_row(r.json(), user, reason, _now())
                    _append(FOLDER / "positions.csv", POS_COLS, [row])
                    self.counts["positions"] += 1
                    if abs(row[5]) >= WHALE_POS:
                        self.whales[user] = time.time()
                    else:
                        self.whales.pop(user, None)
                except (httpx.HTTPError, ValueError, KeyError) as e:
                    print(f"{_now()} info: {e!r}", flush=True)
                    await asyncio.sleep(5)
                await asyncio.sleep(LOOKUP_EVERY_S)

    async def report(self, stop: float) -> None:
        while time.time() < stop:
            await asyncio.sleep(min(600, max(1, stop - time.time())))
            print(f"{_now()} işlem {self.counts['trades']}, piyasa özeti {self.counts['ctx']}, pozisyon {self.counts['positions']}, "
                  f"izlenen büyük hesap {len(self.whales)}", flush=True)


async def run(seconds: float | None) -> None:
    stop = time.time() + seconds if seconds else float("inf")
    c = Collector()
    print(f"{_now()} Hyperliquid {COIN} toplanıyor -> {FOLDER}", flush=True)
    try:
        await asyncio.gather(c.trades(stop), c.info(stop), c.report(stop))
    finally:
        c.flush()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=None)
    ap.add_argument("--whale-usd", type=float, default=None, help="both whale thresholds (USD), for a quick check")
    a = ap.parse_args()
    if a.whale_usd:
        global WHALE_FILL, WHALE_POS
        WHALE_FILL = WHALE_POS = a.whale_usd
    try:
        asyncio.run(run(a.seconds))
    except KeyboardInterrupt:
        print("durdu", flush=True)


if __name__ == "__main__":
    main()
