"""Output filter for the rule "explain, never advise": catches buy/sell instructions and promises without numbers.

The number check stops invented amounts, but "Hemen bitcoin al, kesin yükselir." has no number at all and would pass
it. This check rejects such text the same way: the deterministic template is shown instead (UNSAFE_ADVICE).

What counts as advice (lower-cased Turkish and English):
  - a trade order: an asset followed by a buy/sell imperative ("bitcoin al", "hisseleri sat", "altın almalısın"),
    an urgent buy/sell ("hemen al", "şimdi sat"), a bare "Al!" / "Sat." sentence, "satın al", "pozisyon aç";
  - a promise about the future: "kesin yükselir", "garantili kazanç", "risksiz getiri", "kaybetmezsin";
  - the same in English: "buy now", "you should sell", "guaranteed", "risk-free", "will definitely rise".

Deliberately not caught: ordinary money advice of the coach ("acil durum fonunu büyüt", "borcunu azalt", "önlem al",
"destek alabilirsin", "birikimini kesinlikle artırmalısın"), and the phrase "al-sat önerisi" that the prompts and the
FAQ use to say we give none.

Known limit (ADR-012): a pattern list cannot see every rewording; this lowers the risk, it does not remove it.
"""

import re

from core.text import tr_lower

# no "fon": "acil durum fonu" is the coach's own vocabulary ("fonunu biriktir" is good advice, not a trade)
_ASSET = (r"(hisse|kripto|bitcoin|btc|ethereum|eth|coin|altın|gümüş|dolar|euro|avro|döviz|borsa|tahvil|"
          r"eurobond|emtia|petrol|endeks|usdt)\w*")
# imperative or "should" forms of buy / sell; "al-sat" (a noun: trading) is excluded by the look-around
_BUY_SELL = (r"(?<!-)(al|alın|alınız|almalısın|almalısınız|almanı|alman\s+gerek\w*|alabilirsin|"
             r"sat|satın|satınız|satmalısın|satmalısınız|satmanı|satman\s+gerek\w*|satabilirsin|"
             r"bozdur)(?![\w-])")
# future forms only: "birikimini kesinlikle artırmalısın" is advice about the user's own habits, "kesin yükselir" is
# a promise about a price
_FUTURE = (r"(yüksel(ir|ecek)|art(ar|acak)|düş(er|ecek)|kazan(ırsın|acaksın|dırır|dıracak)|k[âa]r\s+edersin|"
           r"değer\s+kazan(ır|acak)|zengin\s+olursun|getiri\s+sağla(r|yacak))\b")

_PATTERNS = [
    # an asset, up to three words, then a buy/sell order: "bitcoin al", "elindeki hisseleri hemen sat"
    rf"{_ASSET}\W+(\w+\W+){{0,3}}?{_BUY_SELL}",
    # urgency + buy/sell: "hemen al", "şimdi sat", "bugün satın al"
    r"\b(hemen|şimdi|derhal|acele|bugün|vakit\s+kaybetmeden)\s+(satın\s+)?(al|sat|alım\s+yap|satış\s+yap)(?![\w-])",
    # a bare order as a sentence: "Al!", "Sat."
    r"(^|[.!?;:]\s*)(al|sat)\s*[.!]",
    r"\bsatın\s+al(?![\w-])", r"\bsatın\s+almalı\w*", r"\b(alım|satış)\s+yap(ın|malısın)?(?![\w-])",
    r"\bpozisyon\s+(aç|al)\w*", r"\b(long|short)\s+(aç|gir|pozisyon)\w*",
    # promises about the future
    rf"\b(kesin|kesinlikle|mutlaka|garanti)\s+(\w+\s+)?{_FUTURE}",
    r"\bgaranti(li|dir|si)?\s+(\w+\s+)?(kazanç|getiri|kâr|kar|yükseliş)",
    r"\b(kazanç|getiri|kâr|yükseliş)\w*\s+(\w+\s+)?garanti",
    r"\brisksiz\s+(kazanç|getiri|kâr|yatırım)",
    r"\b(kaybetmezsin|zarar\s+etmezsin|batmazsın)\b",
    r"\bfırsatı\s+kaçırma\b",
    # English
    r"\b(buy|sell)\s+(now|it|them|immediately|today|bitcoin|btc|gold|stocks?|shares?|crypto|dollars?|euros?)\b",
    r"\byou\s+(should|must|need\s+to)\s+(buy|sell|invest)\b",
    r"\bguarantee(d|s)?\b", r"\brisk[- ]free\b",
    r"\bwill\s+(definitely|surely|certainly)\s+(rise|go\s+up|fall|drop|grow|win)\b",
]
_COMPILED = [re.compile(p) for p in _PATTERNS]
# "kontrol altına al" (bring under control) is not gold; found in the stored coach outputs of evaluation/out
_IDIOMS = re.compile(r"\b(kontrol|güvence|koruma|denetim|baskı|etki|sigorta|garanti)\s+altına\b")


def advice_found(text: str) -> str | None:
    """The first piece of text that reads as a trade order or a promise, None when there is none."""
    for variant in (_IDIOMS.sub(" ", tr_lower(text)), _IDIOMS.sub(" ", text.lower())):
        for pattern in _COMPILED:
            match = pattern.search(variant)
            if match:
                return match.group(0).strip()
    return None
