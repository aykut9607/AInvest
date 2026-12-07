"""Second labelling round (Aykut, 7 Dec 2026): every message of every dip-zone week, still blind.

The first sample (signals/news/sample.py) read 24 messages per zone week, which left the dip estimate wide. This round
adds all remaining messages of the BTC and S&P 500 dip weeks. To keep the labelling blind, random messages from other
weeks (DECOY_SHARE of the dip count) are mixed in, the list is shuffled and shown without dates; the labeller cannot
tell which messages belong to a dip week. Decoys also add to the baseline estimate.

Keys continue after the first sample (k = 2760, 2761, ...). Writes data/news/extra_b.json ([{k, id, d}]) and text
chunks for labelling; labels go to data/news/labels_b.txt like the first round.
  .\\venv\\Scripts\\python.exe -m signals.news.sample_dips <chunk folder>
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
DECOY_SHARE = 0.4


def dip_weeks() -> set:
    out = set()
    for asset in ("BTC", "SPX"):
        for z in zones(asset):
            if z.kind != "dip" or z.end.isoformat() < FIRST_WEEK_DAY:
                continue
            d = z.start
            while d <= z.end:
                out.add(d)
                d += timedelta(days=7)
    return out


def main(folder: str) -> None:
    msgs = json.loads((DATA / "messages_b.json").read_text(encoding="utf-8"))
    sample = json.loads((DATA / "sample_b.json").read_text(encoding="utf-8"))
    done = {s["id"] for s in sample}
    seen, dips, others = set(), [], []
    dw = dip_weeks()
    for m in sorted(msgs, key=lambda m: m["id"]):
        t = m["t"].strip()
        if len(t) < 20 or SKIP.search(t) or norm(t) in seen:
            continue
        seen.add(norm(t))
        if m["id"] in done or monday(m["d"]).isoformat() < FIRST_WEEK_DAY:
            continue
        (dips if monday(m["d"]) in dw else others).append(m)
    rng = random.Random(202612072)
    decoys = rng.sample(others, int(len(dips) * DECOY_SHARE))
    picked = dips + decoys
    rng.shuffle(picked)
    start = len(sample)
    extra = [{"k": start + i, "id": m["id"], "d": m["d"]} for i, m in enumerate(picked)]
    (DATA / "extra_b.json").write_text(json.dumps(extra), encoding="utf-8")
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    for c in range(0, len(picked), CHUNK):
        lines = [f"{start + i}|{' '.join(m['t'].split())[:170]}" for i, m in enumerate(picked[c:c + CHUNK], start=c)]
        (out / f"c{c // CHUNK:02d}.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"dip-week messages {len(dips)}, decoys {len(decoys)}, total {len(picked)}, keys {start}..{start + len(picked) - 1}")


if __name__ == "__main__":
    main(sys.argv[1])
