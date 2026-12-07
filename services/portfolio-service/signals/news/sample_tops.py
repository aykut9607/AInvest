"""Third labelling round (Aykut, 7 Dec 2026): every remaining message of every top-zone week, still blind.

Same design as signals/news/sample_dips.py: all unread messages of the BTC and S&P 500 distribution (top) weeks,
mixed with random decoys from other weeks, shuffled and shown without dates. Messages already read in rounds 1 and 2
are skipped. Keys continue after round 2. Writes data/news/extra_top_b.json and text chunks t{NN}.txt.
  ./venv/Scripts/python.exe -m signals.news.sample_tops <chunk folder> [--count]
"""

from __future__ import annotations

import json
import random
import sys
from datetime import timedelta
from pathlib import Path

from signals.news.sample import CHUNK, DATA, SKIP, monday, norm
from signals.news.zones import zones

FIRST_WEEK_DAY = "2023-11-27"
DECOY_SHARE = 0.25


def top_weeks() -> set:
    out = set()
    for asset in ("BTC", "SPX"):
        for z in zones(asset):
            if z.kind != "tepe" or z.end.isoformat() < FIRST_WEEK_DAY:
                continue
            d = z.start
            while d <= z.end:
                out.add(d)
                d += timedelta(days=7)
    return out


def main(folder: str, count_only: bool = False) -> None:
    msgs = json.loads((DATA / "messages_b.json").read_text(encoding="utf-8"))
    read = json.loads((DATA / "sample_b.json").read_text(encoding="utf-8"))
    read += json.loads((DATA / "extra_b.json").read_text(encoding="utf-8"))
    done = {s["id"] for s in read}
    seen, tops, others = set(), [], []
    tw = top_weeks()
    for m in sorted(msgs, key=lambda m: m["id"]):
        t = m["t"].strip()
        if len(t) < 20 or SKIP.search(t) or norm(t) in seen:
            continue
        seen.add(norm(t))
        if m["id"] in done or monday(m["d"]).isoformat() < FIRST_WEEK_DAY:
            continue
        (tops if monday(m["d"]) in tw else others).append(m)
    print(f"top weeks {len(tw)}, unread top-week messages {len(tops)}, unread other messages {len(others)}")
    if count_only:
        return
    rng = random.Random(202612073)
    decoys = rng.sample(others, int(len(tops) * DECOY_SHARE))
    picked = tops + decoys
    rng.shuffle(picked)
    start = len(read)
    extra = [{"k": start + i, "id": m["id"], "d": m["d"]} for i, m in enumerate(picked)]
    (DATA / "extra_top_b.json").write_text(json.dumps(extra), encoding="utf-8")
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    for c in range(0, len(picked), CHUNK):
        lines = [f"{start + i}|{' '.join(m['t'].split())[:170]}" for i, m in enumerate(picked[c:c + CHUNK], start=c)]
        (out / f"t{c // CHUNK:02d}.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"decoys {len(decoys)}, total {len(picked)}, keys {start}..{start + len(picked) - 1}")


if __name__ == "__main__":
    main(sys.argv[1], "--count" in sys.argv)
