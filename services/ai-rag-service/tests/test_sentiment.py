"""News sentiment model (item 6): tokens, Naive Bayes, word list, metrics and the backtest on synthetic data."""

from datetime import date, datetime, timedelta, timezone

import pytest

from sentiment import research
from sentiment.model import NaiveBayes, lexicon, tokens


def test_tokens_turkish_lowercase_numbers_links_and_pairs():
    t = tokens("BITCOIN 95.000 $'ı aştı https://x.co/a İYİ")
    assert "bıtcoın" in t and "<num>" in t and "iyi" in t
    assert not any("http" in w for w in t)
    assert "<num> ı" not in t  # single letters are dropped
    assert tokens("Rekor @some_channel t.me/some_channel") == ["rekor"]  # the source is not a feature
    assert any(" " in w for w in t)  # word pairs


TRAIN = (["borsa sert yükseldi rekor kırdı"] * 5 + ["bitcoin sert düştü tasfiye dalgası"] * 5
         + ["yeni coin listeleme duyurusu yapıldı"] * 5)
LABELS = [1] * 5 + [-1] * 5 + [0] * 5


def test_naive_bayes_learns_and_round_trips():
    m = NaiveBayes(min_count=1).fit(TRAIN, LABELS)
    assert m.predict("borsa yükseldi") == 1
    assert m.predict("sert düştü") == -1
    p = m.proba("borsa yükseldi")
    assert sum(p.values()) == pytest.approx(1.0)
    again = NaiveBayes.from_json(m.to_json())
    assert again.predict("bitcoin tasfiye") == m.predict("bitcoin tasfiye")


def test_word_list():
    assert lexicon("Fiyat yükseldi, rekor geldi") == 1
    assert lexicon("Piyasa çöktü, sert satış") == -1
    assert lexicon("Toplantı yarın") == 0


def test_metrics():
    m = research.metrics([1, 1, -1, 0], [1, -1, -1, 0])
    assert m["accuracy"] == pytest.approx(0.75)
    assert m["confusion"]["1"]["-1"] == 1
    assert m["directionalAccuracy"] == pytest.approx(2 / 3)


def test_daily_index_needs_three_directional_messages():
    day = int(datetime(2026, 1, 5, tzinfo=timezone.utc).timestamp())
    rows = [{"d": day, "y": 1}, {"d": day, "y": 1}, {"d": day, "y": -1}, {"d": day + 86400, "y": 1}]
    idx = research.daily_index(rows, lambda r: r["y"])
    assert idx == {date(2026, 1, 5): pytest.approx(1 / 3)}


def test_backtest_finds_a_planted_relation():
    start = date(2025, 1, 1)
    days = [start + timedelta(days=i) for i in range(200)]
    index = {d: (1.0 if (i // 10) % 2 else -1.0) for i, d in enumerate(days)}
    # price rises after positive stretches
    closes, level = {}, 100.0
    for d in days + [days[-1] + timedelta(days=k) for k in range(1, 12)]:
        closes[d] = level
        level *= 1.01 if index.get(d, 0) > 0 else 0.99
    out = research.backtest(index, closes)
    assert out["horizons"]["3"]["correlation"] > 0.5
    assert out["horizons"]["3"]["afterMostPositive"] > out["horizons"]["3"]["afterMostNegative"]
