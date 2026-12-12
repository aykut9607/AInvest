"""The stored rehearsals of 4.4 in the shape of the live ledger: the last year (signals/live/year.json, `python -m signals.live.algo year`)
and the last three years (signals/live/year3.json, `python -m signals.live.algo year3`)."""

import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from services.market import tsi

FOLDER = Path(__file__).resolve().parents[1] / "signals" / "live"
FILES = {1: FOLDER / "year.json", 3: FOLDER / "year3.json"}
# trade ids carry the rehearsal they come from, so the detail route needs no extra parameter
PREFIXES = {1: "year-", 3: "year3-"}


def load(years: int = 1) -> dict | None:
    """None until the file exists; read again only when it changes (a new rehearsal needs no restart)."""
    file = FILES[years]
    return _read(file, file.stat().st_mtime) if file.exists() else None


@lru_cache(maxsize=8)
def _read(file: Path, changed: float) -> dict:
    return json.loads(file.read_text(encoding="utf-8"))


# the same rehearsal replayed at other IQs (python -m signals.live.algo year[3] iq=N); the base files are the live account's IQ 50
OTHER_IQS = (60, 100)


def by_iq(years: int, base: dict) -> list[dict]:
    """The account at each stored IQ: the stake per trade grows with the IQ (1 % at IQ 0 ... 3 % at IQ 100), the trades stay the same."""
    def row(iq: int, d: dict) -> dict:
        part = d["real"][next(iter(d["real"]))]
        return {"iq": iq, "riskPercent": round(1 + 2 * iq / 100, 2), "trades": part["all"]["n"], "winRate": part["all"].get("winRate"),
                "end": part["account"]["end"], "percent": part["account"]["percent"], "maxDrawdownPercent": part["account"].get("maxDrawdownPercent")}

    rows = [row(base.get("iq", 50), base)]
    for iq in OTHER_IQS:
        file = FILES[years].with_name(f"{FILES[years].stem}_iq{iq}.json")
        if file.exists():
            rows.append(row(iq, _read(file, file.stat().st_mtime)))
    return rows


def split_id(trade_id: str) -> tuple[int, int] | None:
    """(years, index) of a rehearsed trade id such as year-12 or year3-12; None for anything else."""
    for years, prefix in PREFIXES.items():
        number = trade_id.removeprefix(prefix)
        if number != trade_id and number.isdigit():
            return years, int(number)
    return None


def _at(seconds: int) -> str | None:
    return tsi(datetime.fromtimestamp(seconds, timezone.utc))


def record(r: dict, n: int, names: list[str], asset_names: dict[str, str], years: int = 1) -> dict:
    """One rehearsed trade with the field names of market.record."""
    taken = [f for f in r["fills"] if f["zone"] not in ("STOP", "ENTRY_STOP", "PROFIT_STOP")]
    stopped = next((f for f in r["fills"] if f["zone"] in ("STOP", "ENTRY_STOP", "PROFIT_STOP")), None)
    end = r["fills"][-1]["time"] if r["fills"] else r["time"]
    fill = lambda f: {"zone": f["zone"], "price": f["price"], "units": f["units"], "atTsi": _at(f["time"]), "pnlUsd": f["pnlUsd"]}
    return {"id": f"{PREFIXES[years]}{n}", "asset": asset_names.get(r["asset"], r["asset"]), "direction": r["direction"], "kind": r["kind"], "status": r["status"], "openedAtTsi": _at(r["time"]),
            "closedAtTsi": _at(end) if r["status"] == "CLOSED" else None, "durationHours": round((end - r["time"]) / 3600, 1), "entry": r["entry"], "leverage": r["leverage"], "stop": r["stop"],
            "stopPercent": r["stopPercent"], "stopNow": r["stop"], "steps": r["steps"], "unitsLeft": r["unitsLeft"], "marginUsd": r["marginUsd"], "notionalUsd": r["notionalUsd"], "balanceBefore": r["balanceBefore"],
            "balanceAfter": r["balanceAfter"], "takeProfits": [fill(f) for f in taken], "stopped": fill(stopped) if stopped else None, "exitReason": r["exit"], "pnlUsd": r["pnlUsd"], "roiPercent": r["roiPercent"],
            "resultR": r["resultR"], "openPnlUsd": 0.0, "maxProfit": {"percent": r["maxProfitPercent"], "roiPercent": r["maxProfitRoi"]}, "maxLoss": {"percent": r["maxLossPercent"]}, "score": r["score"],
            "triggerFrame": r["frame"], "trigger": [], "categories": r["categories"], "confirmations": {f: [names[i] for i in v] for f, v in r["confirmations"].items()}, "evidence": {"proven": False}, "source": "REHEARSAL",
            "setup": r.get("rule"), "sizing": {"riskUsd": r["riskUsd"]} if r.get("riskUsd") else None}
