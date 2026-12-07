"""Blind, stratified sample of channel B for hand labelling (Aykut, 7 Dec 2026).

Channel B has ~20 000 messages over 3 years; labelling all by hand is not possible, so a random sample is labelled:
  - listing / delisting announcements and messages under 20 characters are dropped first (no market sentiment),
  - identical texts are kept once,
  - per calendar week: PER_ZONE_WEEK messages if the week is in any BTC or S&P zone, PER_WEEK otherwise
    (zone weeks are over-sampled so each zone has enough labels; every estimate is per stratum, so this does not bias it),
  - the sample is shuffled and shown with a running number only: no date, no id. The labeller cannot tell whether a
    message is inside a zone.

Writes data/news/sample_b.json ([{k, id, d}]) and scratch text chunks for labelling.
  .\\venv\\Scripts\\python.exe -m signals.news.sample <chunk folder>
"""

from __future__ import annotations

import json
import random
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from signals.news.zones import zones

DATA = Path(__file__).resolve().parents[2] / "data" / "news"
PER_ZONE_WEEK, PER_WEEK = 24, 12
CHUNK = 300
SKIP = re.compile(r"listele|delist|listing|kotasyon", re.I)


def norm(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def monday(ts: int):
    d = datetime.fromtimestamp(ts, timezone.utc).date()
    return d - timedelta(days=d.weekday())


def zone_weeks() -> set:
    out = set()
    for asset in ("BTC", "SPX"):
        for z in zones(asset):
            d = z.start
            while d <= z.end:
                out.add(d)
                d += timedelta(days=7)
    return out


def main(folder: str) -> None:
    msgs = json.loads((DATA / "messages_b.json").read_text(encoding="utf-8"))
    seen, by_week = set(), defaultdict(list)
    for m in sorted(msgs, key=lambda m: m["id"]):
        t = m["t"].strip()
        if len(t) < 20 or SKIP.search(t) or norm(t) in seen:
            continue
        seen.add(norm(t))
        by_week[monday(m["d"])].append(m)
    zw = zone_weeks()
    rng = random.Random(20261207)
    picked = []
    for wk in sorted(by_week):
        n = PER_ZONE_WEEK if wk in zw else PER_WEEK
        pool = by_week[wk]
        picked += rng.sample(pool, min(n, len(pool)))
    rng.shuffle(picked)
    sample = [{"k": k, "id": m["id"], "d": m["d"]} for k, m in enumerate(picked)]
    (DATA / "sample_b.json").write_text(json.dumps(sample), encoding="utf-8")
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    for c in range(0, len(picked), CHUNK):
        lines = [f"{k}|{' '.join(m['t'].split())[:170]}" for k, m in enumerate(picked[c:c + CHUNK], start=c)]
        (out / f"b{c // CHUNK:02d}.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"kept {len(seen)} texts, {len(by_week)} weeks, zone weeks {len(zw & set(by_week))}, sample {len(picked)}")


if __name__ == "__main__":
    main(sys.argv[1])
