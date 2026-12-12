"""Returns of the assets a saver in Turkey can buy, before and after inflation (GET /api/portfolio/market/tr-assets).

Read from the committed results/tr-assets.json (research/tr_assets.py: fetch + build); the service downloads nothing.
Every number comes from that file. The only thing computed here is the basket of the assets the user ticked, equal
weights: with the same amount in each asset and nothing sold, the basket's multiple is the average of the assets'
multiples (for the lump sum and for the monthly saver alike), so no price series is needed.
"""

import json
from functools import lru_cache
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "results" / "tr-assets.json"


def load() -> dict | None:
    """None until the report exists; read again only when it changes (a new build needs no restart)."""
    return _read(FILE.stat().st_mtime) if FILE.exists() else None


@lru_cache(maxsize=1)
def _read(changed: float) -> dict:
    return json.loads(FILE.read_text(encoding="utf-8"))


def view(report: dict, years: int, chosen: list[str] | None = None) -> dict:
    """One period: both tables ranked by the real result (best first) and, when assets are chosen, their basket.
    Assets without data for the whole period (Bitcoin before 2014) are listed apart, never guessed."""
    period = str(years)
    rows, missing = [], []
    for asset in report["assets"]:
        stats = asset["periods"].get(period)
        if stats is None:
            missing.append({"key": asset["key"], "name": asset["name"], "since": asset["since"]})
            continue
        rows.append({"key": asset["key"], "name": asset["name"], "note": asset["note"], **stats})
    lump = sorted(({"key": r["key"], "name": r["name"], "note": r["note"], **r["lumpSum"]} for r in rows), key=lambda r: -r["real"])
    monthly = sorted(({"key": r["key"], "name": r["name"], "note": r["note"], **r["monthly"]} for r in rows), key=lambda r: -r["real"])
    out = {"asOf": report["asOf"], "years": years, "periods": report["periods"], "inflation": report["inflation"][period],
           "lumpSum": lump, "monthly": monthly, "missing": missing, "sources": report["sources"], "basket": None}
    if chosen:
        picked = [r for r in rows if r["key"] in chosen]
        if picked:
            mean = lambda part, field: sum(r[part][field] for r in picked) / len(picked)
            out["basket"] = {"assets": [r["key"] for r in picked],
                             "lumpSum": {"nominal": mean("lumpSum", "nominal"), "real": mean("lumpSum", "real")},
                             "monthly": {"nominal": mean("monthly", "nominal"), "real": mean("monthly", "real")}}
    return out
