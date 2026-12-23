"""News sentiment for the market (item 6, 12 Dec 2026): is a financial news message good (+1), bad (-1) or unclear (0) for the market?

Trained on the hand labels of Aykut's news study (Portfolio Service, signals/news: a Turkish crypto and market channel,
labelled blind with written rules). Pure Python, no new dependency: a multinomial Naive Bayes over words and word pairs,
which is a strong baseline for short texts, plus a small hand-written word list as the simplest possible comparison.

The model is deterministic code, not the LLM: the "LLM writes no numbers" rule is untouched. The LLM is only compared
against it in the evaluation (research.py --llm).
"""

import json
import math
import re
from collections import Counter
from pathlib import Path

from core.text import tr_lower

CLASSES = (1, -1, 0)
MODEL_FILE = Path(__file__).resolve().parent / "model.json"

_URL = re.compile(r"https?://\S+|www\.\S+|t\.me/\S+|@\w+")  # links and channel handles: they name the source, not the mood
_NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
_TOKEN = re.compile(r"[a-zçğıöşüâîû<>]+|%")


def tokens(text: str) -> list[str]:
    """Words and word pairs. Numbers become <num> (the size of a move is in the price, not in the words), links and @handles are dropped,
    Turkish lowercase. Pairs keep short phrases such as "sert düştü" or "onay verdi" together."""
    text = _NUMBER.sub(" <num> ", _URL.sub(" ", tr_lower(text)))
    words = [w for w in _TOKEN.findall(text) if len(w) > 1 or w == "%"]
    return words + [f"{a} {b}" for a, b in zip(words, words[1:])]


class NaiveBayes:
    """Multinomial Naive Bayes with add-alpha smoothing; features seen fewer than `min_count` times are dropped."""

    def __init__(self, alpha: float = 0.5, min_count: int = 2):
        self.alpha, self.min_count = alpha, min_count
        self.prior: dict[int, float] = {}
        self.logp: dict[int, dict[str, float]] = {}
        self.unseen: dict[int, float] = {}

    def fit(self, texts: list[str], labels: list[int]) -> "NaiveBayes":
        docs = [Counter(tokens(t)) for t in texts]
        total = Counter()
        for d in docs:
            total.update(d)
        vocab = {w for w, n in total.items() if n >= self.min_count}
        n = len(labels)
        for c in CLASSES:
            counts = Counter()
            members = [d for d, y in zip(docs, labels) if y == c]
            for d in members:
                counts.update({w: k for w, k in d.items() if w in vocab})
            size = sum(counts.values()) + self.alpha * len(vocab)
            self.prior[c] = math.log((len(members) + 1) / (n + len(CLASSES)))
            self.logp[c] = {w: math.log((counts[w] + self.alpha) / size) for w in vocab}
            self.unseen[c] = math.log(self.alpha / size)
        return self

    def proba(self, text: str) -> dict[int, float]:
        feats = [w for w in tokens(text) if w in self.logp[CLASSES[0]]]
        scores = {c: self.prior[c] + sum(self.logp[c][w] for w in feats) for c in CLASSES}
        top = max(scores.values())
        exp = {c: math.exp(s - top) for c, s in scores.items()}
        z = sum(exp.values())
        return {c: v / z for c, v in exp.items()}

    def predict(self, text: str) -> int:
        p = self.proba(text)
        return max(p, key=p.get)

    def to_json(self) -> dict:
        return {"alpha": self.alpha, "minCount": self.min_count, "prior": {str(c): v for c, v in self.prior.items()},
                "unseen": {str(c): v for c, v in self.unseen.items()},
                "logp": {str(c): {w: round(v, 4) for w, v in d.items()} for c, d in self.logp.items()}}

    @classmethod
    def from_json(cls, data: dict) -> "NaiveBayes":
        m = cls(data["alpha"], data["minCount"])
        m.prior = {int(c): v for c, v in data["prior"].items()}
        m.unseen = {int(c): v for c, v in data["unseen"].items()}
        m.logp = {int(c): d for c, d in data["logp"].items()}
        return m


# The simplest comparison: a short hand-written list of market words (stems, so "yükseldi", "yükseliş" both match).
POSITIVE = ("yüksel", "artış", "arttı", "rekor", "zirve", "rall", "toparlan", "onay", "kazan", "güçlen", "alım", "pozitif",
            "olumlu", "iyimser", "destek", "giriş", "boğa", "patla", "sıçra", "fırla", "indirim", "faiz indir", "yatırım yap")
NEGATIVE = ("düş", "düşüş", "geril", "kayıp", "kaybet", "çök", "sert sat", "satış", "tasfiye", "hack", "dolandır", "ceza",
            "dava", "yasak", "negatif", "olumsuz", "kötü", "endişe", "korku", "ayı", "çıkış", "iflas", "zarar", "savaş", "faiz art")


def lexicon(text: str) -> int:
    """+1 / -1 by which list has more hits, 0 on a tie (including no hits)."""
    t = tr_lower(text)
    pos = sum(t.count(w) for w in POSITIVE)
    neg = sum(t.count(w) for w in NEGATIVE)
    return 1 if pos > neg else -1 if neg > pos else 0


_loaded: NaiveBayes | None = None


def load() -> NaiveBayes | None:
    """The trained model (sentiment/model.json, written by research.py train); None until it has been trained."""
    global _loaded
    if _loaded is None and MODEL_FILE.exists():
        _loaded = NaiveBayes.from_json(json.loads(MODEL_FILE.read_text(encoding="utf-8")))
    return _loaded
