r"""Train, test and backtest the news sentiment model on Aykut's labelled news (item 6; the advisor asked for a backtest of news
sentiment on 26 Nov). The news texts stay in Aykut's data/news folder (git-ignored); only the code and the numbers (report.json) are committed; model.json keeps words of the source and stays local.

  .\venv\Scripts\python.exe -m sentiment.research all  --data <path to portfolio-service\data\news>
  .\venv\Scripts\python.exe -m sentiment.research all  --data <...> --llm 300     (also asks the local LLM on 300 test messages)

Files read (formats from Portfolio Service signals/news/study.py and zones_study.py):
  messages_b.json  channel B, 3 years: [{id, d (unix), t}]
  sample_b.json, extra_b.json, extra_top_b.json   the messages that were read: [{k, id, d}]
  labels_b.txt     "k+tags" / "k-tags" for the read messages judged positive / negative; read but unlabelled = unclear
  messages.json + labels.txt   channel A (Aug-Dec 2026), labels keyed by message id
  BTC.json         Binance BTCUSDT daily closes [{date, close, ...}]

Steps
  1. labelled set: channel B messages that were read (label +1, -1, or 0 when judged unclear), duplicates once
  2. time split: the oldest 80 % train the model, the newest 20 % test it; channel A, never seen, is a second test
  3. compared with a majority-class guess and a hand-written word list; optionally with the local LLM (labels only)
  4. backtest: the model labels every channel-B message; daily index = (pos - neg) / (pos + neg); its correlation with
     BTC's next 3 / 5 / 10 day return, tested against the same series shifted in blocks (the news days stay together)
"""

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from sentiment.model import CLASSES, MODEL_FILE, NaiveBayes, lexicon

ROOT = Path(__file__).resolve().parents[1]
EVAL_REPORT = ROOT / "sentiment" / "report.json"
LABEL = re.compile(r"(\d+)([+-])([cmp]+)")
SKIP = re.compile(r"listele|delist|listing|kotasyon", re.I)  # the study's own filter: listing notices carry no market mood
HORIZONS = (3, 5, 10)
TEST_SHARE = 0.2
SHIFTS = 2000


def _read(folder: Path, name: str):
    return json.loads((folder / name).read_text(encoding="utf-8"))


def read_labels(path: Path) -> dict[int, int]:
    out = {}
    for tok in path.read_text(encoding="utf-8").split():
        m = LABEL.fullmatch(tok)
        if not m:
            raise ValueError(f"bad label {tok!r} in {path.name}")
        out[int(m.group(1))] = 1 if m.group(2) == "+" else -1
    return out


def norm(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def labelled_b(folder: Path) -> list[dict]:
    """Every read channel-B message once, oldest first: {d, t, y} with y in (1, -1, 0)."""
    texts = {m["id"]: m for m in _read(folder, "messages_b.json")}
    read = _read(folder, "sample_b.json")
    for extra in ("extra_b.json", "extra_top_b.json"):
        if (folder / extra).exists():
            read += _read(folder, extra)
    labels = read_labels(folder / "labels_b.txt")
    rows, seen = [], set()
    for s in sorted(read, key=lambda s: s["d"]):
        m = texts.get(s["id"])
        if not m or len(m["t"].strip()) < 20 or SKIP.search(m["t"]) or norm(m["t"]) in seen:
            continue
        seen.add(norm(m["t"]))
        rows.append({"d": m["d"], "t": m["t"], "y": labels.get(s["k"], 0)})
    return rows


def labelled_a(folder: Path) -> list[dict]:
    """Channel A, every message labelled or judged unclear (the whole channel was read)."""
    if not (folder / "messages.json").exists():
        return []
    labels = read_labels(folder / "labels.txt")
    rows, seen = [], set()
    for m in sorted(_read(folder, "messages.json"), key=lambda m: m["d"]):
        if len(m["t"].strip()) < 20 or SKIP.search(m["t"]) or norm(m["t"]) in seen:
            continue
        seen.add(norm(m["t"]))
        rows.append({"d": m["d"], "t": m["t"], "y": labels.get(m["id"], 0)})
    return rows


def metrics(truth: list[int], guess: list[int]) -> dict:
    """Accuracy, macro F1 over the three classes, per-class precision / recall, the confusion table, and the accuracy on the
    messages that are positive or negative in the hand labels (the direction is what the index uses)."""
    n = len(truth)
    confusion = {str(t): {str(g): 0 for g in CLASSES} for t in CLASSES}
    for t, g in zip(truth, guess):
        confusion[str(t)][str(g)] += 1
    per = {}
    for c in CLASSES:
        tp = confusion[str(c)][str(c)]
        predicted = sum(confusion[str(t)][str(c)] for t in CLASSES)
        actual = sum(confusion[str(c)].values())
        p = tp / predicted if predicted else 0.0
        r = tp / actual if actual else 0.0
        per[str(c)] = {"precision": p, "recall": r, "f1": 2 * p * r / (p + r) if p + r else 0.0, "count": actual}
    directional = [(t, g) for t, g in zip(truth, guess) if t != 0]
    return {"n": n, "accuracy": sum(t == g for t, g in zip(truth, guess)) / n if n else 0.0,
            "macroF1": sum(v["f1"] for v in per.values()) / len(CLASSES), "perClass": per, "confusion": confusion,
            # of the messages a person called good or bad, how many the method put on the same side (unclear counts as a miss)
            "directionalAccuracy": sum(t == g for t, g in directional) / len(directional) if directional else 0.0}


def evaluate(train: list[dict], tests: dict[str, list[dict]], llm: int = 0) -> tuple[NaiveBayes, dict]:
    model = NaiveBayes().fit([r["t"] for r in train], [r["y"] for r in train])
    majority = Counter(r["y"] for r in train).most_common(1)[0][0]
    out = {"train": {"n": len(train), "classes": dict(Counter(str(r["y"]) for r in train)),
                     "from": _day(train[0]["d"]), "to": _day(train[-1]["d"])}, "tests": {}}
    for name, rows in tests.items():
        if not rows:
            continue
        truth = [r["y"] for r in rows]
        part = {"n": len(rows), "from": _day(rows[0]["d"]), "to": _day(rows[-1]["d"]),
                "methods": {"model": metrics(truth, [model.predict(r["t"]) for r in rows]),
                            "wordList": metrics(truth, [lexicon(r["t"]) for r in rows]),
                            "majority": metrics(truth, [majority] * len(rows))}}
        if llm and name == "later":
            sample = random.Random(7).sample(rows, min(llm, len(rows)))
            from sentiment.llm import classify  # needs Ollama; imported only when asked for
            guesses = [classify(r["t"]) for r in sample]
            part["methods"]["llm"] = metrics([r["y"] for r in sample], guesses)
            part["methods"]["modelOnLlmSample"] = metrics([r["y"] for r in sample], [model.predict(r["t"]) for r in sample])
        out["tests"][name] = part
    return model, out


def _day(ts: int) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).date().isoformat()


def daily_index(rows: list[dict], label) -> dict[date, float]:
    """(positive - negative) / (positive + negative) per UTC day; days with fewer than 3 directional messages are left out."""
    pos, neg = defaultdict(int), defaultdict(int)
    for r in rows:
        y = label(r)
        d = datetime.fromtimestamp(r["d"], timezone.utc).date()
        if y == 1:
            pos[d] += 1
        elif y == -1:
            neg[d] += 1
    return {d: (pos[d] - neg[d]) / (pos[d] + neg[d]) for d in set(pos) | set(neg) if pos[d] + neg[d] >= 3}


def _corr(x: list[float], y: list[float]) -> float:
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sx = sum((a - mx) ** 2 for a in x) ** 0.5
    sy = sum((b - my) ** 2 for b in y) ** 0.5
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else 0.0


def backtest(index: dict[date, float], closes: dict[date, float]) -> dict:
    """Does the news mood of the last 3 days say anything about BTC's next 3 / 5 / 10 days? Contrarian would be a negative
    correlation. p: share of block-shifted index series (7-day blocks keep the news days together) at least as extreme."""
    days = sorted(d for d in index if d in closes)
    out = {"days": len(days), "from": days[0].isoformat() if days else None, "to": days[-1].isoformat() if days else None, "horizons": {}}
    smooth = {}
    for d in days:
        window = [index[d - timedelta(days=k)] for k in range(3) if d - timedelta(days=k) in index]
        smooth[d] = sum(window) / len(window)
    rng = random.Random(11)
    for h in HORIZONS:
        pairs = [(smooth[d], closes[d + timedelta(days=h)] / closes[d] - 1) for d in days if d + timedelta(days=h) in closes]
        if len(pairs) < 30:
            continue
        x, y = [p[0] for p in pairs], [p[1] for p in pairs]
        real = _corr(x, y)
        blocks = [x[i:i + 7] for i in range(0, len(x), 7)]
        extreme = 0
        for _ in range(SHIFTS):
            k = rng.randrange(1, len(blocks))
            shifted = [v for b in blocks[k:] + blocks[:k] for v in b]
            extreme += abs(_corr(shifted, y)) >= abs(real)
        ranked = sorted(pairs)
        fifth = len(ranked) // 5
        worst, best = ranked[:fifth], ranked[-fifth:]
        out["horizons"][str(h)] = {"n": len(pairs), "correlation": real, "p": extreme / SHIFTS,
                                   "afterMostNegative": sum(p[1] for p in worst) / len(worst),
                                   "afterMostPositive": sum(p[1] for p in best) / len(best),
                                   "allDays": sum(y) / len(y)}
    return out


def run(folder: Path, llm: int) -> None:
    rows = labelled_b(folder)
    cut = int(len(rows) * (1 - TEST_SHARE))
    train, later = rows[:cut], rows[cut:]
    model, report = evaluate(train, {"later": later, "otherChannel": labelled_a(folder)}, llm)

    # the shipped model learns from every labelled message; the numbers above come from the split
    final = NaiveBayes().fit([r["t"] for r in rows], [r["y"] for r in rows])
    MODEL_FILE.write_text(json.dumps(final.to_json(), ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")

    every = [m for m in _read(folder, "messages_b.json") if len(m["t"].strip()) >= 20 and not SKIP.search(m["t"])]
    closes = {date.fromisoformat(r["date"]): r["close"] for r in _read(folder, "BTC.json")}
    # out of sample: the backtest uses the split model only on messages after the training period
    after = [m for m in every if m["d"] > train[-1]["d"]]
    report["backtest"] = {
        "model": backtest(daily_index(every, lambda m: final.predict(m["t"])), closes),
        "modelOutOfSample": backtest(daily_index(after, lambda m: model.predict(m["t"])), closes),
        "handLabels": backtest(daily_index(rows, lambda r: r["y"]), closes),
        "messages": len(every),
    }
    report["builtAt"] = datetime.now(timezone.utc).date().isoformat()
    EVAL_REPORT.write_text(json.dumps(_rounded(report), ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    _summary(report)


def _rounded(v):
    if isinstance(v, float):
        return round(v, 4)
    if isinstance(v, dict):
        return {k: _rounded(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_rounded(x) for x in v]
    return v


def _summary(report: dict) -> None:
    print("train", report["train"])
    for name, part in report["tests"].items():
        print(name, part["n"], part["from"], part["to"])
        for method, m in part["methods"].items():
            print(f"  {method:18} acc {m['accuracy']:.3f}  macroF1 {m['macroF1']:.3f}  directional {m['directionalAccuracy']:.3f}")
    for name, b in report["backtest"].items():
        if isinstance(b, dict):
            print(name, b["days"], {h: (round(v["correlation"], 3), round(v["p"], 3)) for h, v in b["horizons"].items()})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["all"])
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--llm", type=int, default=0)
    args = parser.parse_args()
    run(args.data, args.llm)
