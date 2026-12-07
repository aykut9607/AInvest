r"""kaynak (kaynak grup) mesajlarından kural cümlesi adayları (Aykut, 30 Kas 2026).

data/another_source/src-<konu>.json. Burada:
  - yazar başına mesaj sayısı (M1–M3: M1 = M1, M3 = M3, M2 = M2)
  - tema sayımı: her temanın (ilk test, hafta sonu, WO, Pazartesi, kapanış, SFP, uyumsuzluk, fib...) kaç mesajda, hangi kaynakda geçtiği
  - "genel kural" kalıbı taşıyan kaynak mesajları (her zaman, asla, genelde, kural, ilk test, kapanış...) -> inceleme listesi
Çıktı yerel ve git dışı: data/another_source/<konu>.themes.json, <konu>.rules.txt. Metinler repoya girmez.

  .\venv\Scripts\python.exe -m signals.rules.source_mine btc
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "another_source"
# kaynak handle -> M1 / M2 / M3. Kept only in the git-ignored data folder (no names in the repo).
AUTHORS = json.loads((DATA / "authors.json").read_text(encoding="utf-8")) if (DATA / "authors.json").exists() else {}
# Topics that were the members' general chat before they became kaynak channels (60+ different writers a day before this date).
START = {"plan": "2024-02-17"}
THEMES = {
    "ilk test / test sayısı": r"ilk (gelişi|gelişte|test|temas|seferde|denemede)|kaç(ıncı)? kere|defalarca denen|çok denen|\d\. (geliş|test)|tekrar test",
    "hafta sonu": r"hafta ?sonu|cumartesi|pazar günü|weekend",
    "haftalık açılış (WO)": r"\bwo\b|haftalık açılış|weekly open",
    "Pazartesi / Monday": r"monday|pazartesi",
    "günlük / aylık açılış": r"günlük açılış|daily open|\bdo\b|aylık açılış|monthly open|\bmo\b|yıllık açılış",
    "kapanış onayı": r"kapanış|kapatırsa|close (above|below)|mum kapan",
    "SFP / likidite": r"\bsfp\b|likidite|liq\b|süpür|sweep|fake",
    "uyumsuzluk": r"uyumsuz|divergence|\bpu\b|\bnu\b",
    "CVD / delta / hacim": r"\bcvd\b|delta|hacim|volume",
    "fib / golden": r"fib|golden|0[.,]618|0[.,]66|0[.,]786|0[.,]5\b",
    "S/R flip / kırılım": r"flip|retest|kırılım|kırıl|kazan(amaz|ırsa|dı)",
    "trend / yapı": r"yükselen dip|düşen tepe|market yapı|yapı (bozul|değiş)|msb|bos\b|choch",
    "range / EQ": r"range|\beq\b|orta (seviye|nokta)|mid\b",
    "seans": r"seans|asya|londra|new york|\bny\b|abd açılış",
    "funding / OI": r"funding|\boi\b|open interest|fonlama",
    "200 günlük / haftalık ortalama": r"200 ?(günlük|haftalık|ma|ema|sma)|hareketli ortalama",
    "risk / R / stop": r"\b\d?[.,]?\d+ ?r\b|risk|stop",
    "Nasdaq / SPX / DXY": r"nasdaq|qqq|spx|s&p|spy|dxy|vix",
}
RULE = re.compile(r"her zaman|asla|genelde|genellikle|kural|mutlaka|şart|ilk (gelişi|test|temas)|kapanış|kazanamazsa|kaybederse|"
                  r"geçemezse|tutunamazsa|gelirse|olursa|yaparsa|ise\b|demek(tir)?|anlamı|bu yüzden|o yüzden|çünkü", re.I)


def load(topic: str) -> list[dict]:
    path = next(p for p in (DATA / f"src-{topic}.json", DATA / f"src-{topic}.partial.json") if p.exists())
    rows = json.loads(path.read_text(encoding="utf-8"))["messages"]
    if topic in START:
        from datetime import datetime, timezone
        cut = datetime.fromisoformat(START[topic]).replace(tzinfo=timezone.utc).timestamp()
        rows = [r for r in rows if r["ts"] >= cut]
    author = None
    for r in sorted(rows, key=lambda r: r["ts"]):
        author = r["author"] or author          # a message without a name is the same sender's next bubble
        r["who"] = AUTHORS.get(author or "", author or "?")
    return rows


def main(topic: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rows = load(topic)
    who = Counter(r["who"] for r in rows)
    themes: dict[str, Counter] = defaultdict(Counter)
    for r in rows:
        for t, rx in THEMES.items():
            if re.search(rx, r["text"], re.I):
                themes[t][r["who"]] += 1
    authors_set = set(AUTHORS.values())
    picks = [r for r in rows if r["who"] in authors_set and len(r["text"]) > 80 and RULE.search(r["text"])
             and any(re.search(rx, r["text"], re.I) for rx in THEMES.values())]
    (DATA / f"{topic}.themes.json").write_text(json.dumps({"messages": len(rows), "authors": who.most_common(12),
                                                           "themes": {t: dict(c) for t, c in themes.items()}}, ensure_ascii=False, indent=1), encoding="utf-8")
    with (DATA / f"{topic}.rules.txt").open("w", encoding="utf-8") as f:
        for r in picks:
            f.write(f"{r['ts']}\t{r['who']}\t{'G' if r['photo'] else '-'}\t{r['text'].replace(chr(10), ' / ')}\n")
    print(topic, "mesaj", len(rows), "| yazarlar", who.most_common(6))
    for t, c in sorted(themes.items(), key=lambda x: -sum(x[1].values())):
        print(f"  {t:32s} {sum(c.values()):5d}  " + ", ".join(f"{k} {v}" for k, v in c.most_common(3)))
    print("  kural kalıplı kaynak mesajı:", len(picks))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "btc")
