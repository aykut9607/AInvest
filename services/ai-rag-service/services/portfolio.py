"""Capability 4 of the report: explain the portfolio proposal (GET /ai/explain-portfolio).

The allocation is computed by the Portfolio Service (Aykut, deterministic, no LLM; CLAUDE.md 8.4). The AI never
computes or changes it: it turns the proposal's numbers and reason codes into sentences, and the number check makes
sure every number it writes is one of the proposal's. A proposal computed from an older IQ than the latest one is not
explained at all, only flagged as stale.
"""

import re

from pydantic import ValidationError

from adapters.gateway import UserData
from adapters.llm import ChatModel
from core.domain import DISCLAIMER, LEVEL_TR, SEGMENT_TR, scoring_version_of
from core.fmt import date_tr, num, parse_time, tl
from core.number_check import allowed_from
from schemas.portfolio import PortfolioExplanationResponse, PortfolioProposal
from services.checked import Generated, generate_checked
from services.prompts import PORTFOLIO_SYSTEM_PROMPT, data_block

ASSETS_TR = {
    "GOLD": "Altın", "SILVER": "Gümüş", "TRY_DEPOSIT": "TL mevduat", "TRY_BOND": "TL borçlanma ve faiz fonları",
    "BOND": "Tahvil", "SPX": "S&P 500 endeksi", "NDQ": "Nasdaq endeksi", "BIST": "BIST 100 endeksi",
    "BIST100": "BIST 100 endeksi", "EUR": "Euro", "USD": "Dolar", "NVDA": "Nvidia hissesi", "BTC": "Bitcoin",
    "ETH": "Ethereum", "OIL": "Petrol", "AI_STOCKS": "yapay zekâ şirketleri hisseleri",
    # the institutions' published baskets (Portfolio Service, services/baskets.py ASSET_LABELS)
    "TRY_EQUITY": "TL hisse", "FOREIGN_EQUITY": "Yabancı hisse", "CONSERVATIVE_FUND": "Temkinli değişken fon",
    "EUROBOND": "Eurobond", "EQUITY": "Hisse", "CASH_REPO": "Nakit ve ters repo",
    "OTHER_FUNDS": "Diğer fon payları",
}
OPTION_TR = {
    "INSTITUTION": "kurum tarzı portföy",
    "CUSTOM": "kendi seçtiğin alana odaklı portföy",
    "STANDARD": "standart dengeli sepet",
    "AINVEST": "AInvest önerisi (geçmiş verilerle test edilmiş kural tabanlı öneri)",
}
# the institutions are not "protective / balanced / aggressive" (25 Nov: their published data does not support it);
# each one publishes one kind of basket for every risk level
STYLE_TR = {"ZIRAAT": "Ziraat Portföy'ün aktif yönetilen değişken fonu",
            "ISBANK": "İş Portföy'ün çok varlıklı fon sepeti",
            "YAPIKREDI": "Yapı Kredi'nin mevduat temelli paketi"}

# asset codes come from our own service, but they still end up in a prompt: anything that is not a plain code is
# replaced instead of passed through
_CODE = re.compile(r"^[A-Z0-9_]{1,24}$")
_REPLACED = re.compile(r"^EXCLUDED_ASSET_REPLACED:([A-Z0-9_]{1,24})->([A-Z0-9_]{1,24})$")
_FOCUS = re.compile(r"^FOCUS:([A-Z0-9_]{1,24})$")
_PUBLISHED = re.compile(r"^PUBLISHED_ALLOCATION:[A-Z0-9_]{1,24}:[0-9-]{1,10}$")
# the reason codes of the Portfolio Service (services/allocation.py); no numbers in them, the data lines carry those
_REASONS = {
    "IQ_TILT_TO_SAFE_ASSETS": "Finansal IQ'na göre dağılım daha güvenli varlıklara kaydırıldı.",
    "RESERVE_FIRST": "Acil durum fonun yeterli olmadığı için yatırılabilir tutar sınırlandı; önce fonu tamamlaman öngörüldü.",
    "RISK_CAPPED_BY_IQ": "Seçebileceğin risk seviyesi Finansal IQ'nla sınırlandı.",
    "NO_MONTHLY_SURPLUS": "Her ay artan paran olmadığı için aylık yatırım tutarı sıfır.",
    "DEBT_FIRST": "Toplam borcun nakdinden ve yatırımlarından fazla; yatırımla birlikte borcu azaltmayı da düşünmelisin.",
    "CEILING_RESERVE": "Acil durum fonun yetersiz olduğu için seçebileceğin risk en düşük seviyeyle sınırlandı.",
    "CEILING_NO_SURPLUS": "Her ay artan paran olmadığı için seçebileceğin risk en düşük seviyeyle sınırlandı.",
    "CEILING_DEBT": "Borç yükün yüksek olduğu için seçebileceğin risk en çok orta seviyede tutuldu.",
    "CEILING_IMPATIENCE": "Sabırsızlık düzeyin yüksek olduğu için seçebileceğin risk bir seviye düşürüldü.",
    "RISK_CEILING_REACHED": "Seçtiğin riskli varlıklar risk seviyenin izin verdiği payı aşacağı için riskli kısım bu sınırda tutuldu.",
}


def asset_name(code: str) -> str:
    if code in ASSETS_TR:
        return ASSETS_TR[code]
    return code if _CODE.match(code) else "Diğer varlık"


def reason_sentence(code: str) -> str | None:
    replaced = _REPLACED.match(code)
    if replaced:
        return f"İstemediğin {asset_name(replaced[1])} yerine {asset_name(replaced[2])} kondu."
    focus = _FOCUS.match(code)
    if focus:
        return f"Seçtiğin {asset_name(focus[1])} dağılımda en büyük payı aldı."
    if _PUBLISHED.match(code):
        return "Dağılım, kurumun bu risk seviyesi için yayımladığı dağılımın aynısı."
    return _REASONS.get(code)  # unknown codes are dropped, never shown raw


def proposal_lines(p: PortfolioProposal) -> list[str]:
    option = OPTION_TR[p.preferences.option]
    if p.preferences.option == "INSTITUTION" and p.preferences.institution_style:
        option += f", {STYLE_TR[p.preferences.institution_style]}"
    lines = [
        f"Öneri türü: {option}",
        f"Dayandığı Finansal IQ: {p.based_on.iq_score} / 100 ({SEGMENT_TR[p.based_on.segment]} segment)",
        f"Risk seviyesi: seçtiğin {LEVEL_TR[p.risk.chosen]}; skorunun izin verdiği en yüksek seviye "
        f"{LEVEL_TR[p.risk.max_allowed]}",
        f"Yatırılabilir pay: %{num(p.investable.share_percent, 1)} (kural: Finansal IQ eksi 30, %0 ile %70 arasında)",
        f"Aylık yatırılabilir tutar (aylık artan paranın bu payı): {tl(p.investable.monthly_amount)}",
        f"Tek seferlik yatırılabilir tutar (3 aylık acil durum fonunun üstündeki nakdin bu payı): "
        f"{tl(p.investable.one_time_amount)}",
        "Dağılım:",
        *[f"- {asset_name(a.asset)}: %{num(a.percent, 1)}, aylık {tl(a.amount)}" for a in p.allocations],
    ]
    if p.preferences.excluded_assets:
        lines.append("İstemediğin varlıklar: " + ", ".join(asset_name(a) for a in p.preferences.excluded_assets))
    reasons = [s for s in (reason_sentence(r) for r in p.reasons) if s]
    if reasons:
        lines.append("Gerekçeler: " + " ".join(reasons))
    return lines


def _template(p: PortfolioProposal) -> str:
    parts = ", ".join(f"{asset_name(a.asset)} %{num(a.percent, 1)} (aylık {tl(a.amount)})" for a in p.allocations)
    text = (f"Bu {OPTION_TR[p.preferences.option]}, {p.based_on.iq_score} Finansal IQ skoruna göre hazırlandı. "
            f"Skoruna göre gelirinden yatırıma ayırabileceğin pay %{num(p.investable.share_percent, 1)}: "
            f"ayda {tl(p.investable.monthly_amount)} ve bir kerelik {tl(p.investable.one_time_amount)}. "
            f"Dağılım: {parts}.")
    reasons = [s for s in (reason_sentence(r) for r in p.reasons) if s]
    return text + (" " + " ".join(reasons) if reasons else "")


def _stale_text(p: PortfolioProposal, latest: dict | None) -> str:
    since = (f"Finansal IQ'n o tarihten sonra {latest['score']} olarak yeniden hesaplandı" if latest
             else "Finansal IQ'n o tarihten sonra yeniden hesaplandı")
    return (f"Bu öneri {date_tr(parse_time(p.based_on.iq_calculated_at))} tarihli {p.based_on.iq_score} skoruna "
            f"dayanıyor; {since}. Güncel bir öneri oluşturmadan bu dağılımı kullanma.")


def _stale_since(p: PortfolioProposal, latest: dict | None) -> str | None:
    """Text for a proposal that was computed from an older IQ than the latest one, else None."""
    if p.stale is not None:
        # the Portfolio Service compared the IQ's resultVersion, which changes on every recalculation; the IQ's
        # createdAt does not (a recalculation updates the same row), so the dates below can miss a newer result
        return _stale_text(p, latest) if p.stale else None
    if not latest:
        return None
    newer = parse_time(latest["createdAt"]) > parse_time(p.based_on.iq_calculated_at)
    # a result rescored under other rules (v2 -> v3) may keep its createdAt and even its score
    same_rules = scoring_version_of(latest.get("factorBreakdown")) == p.based_on.scoring_version
    if not newer and int(latest["score"]) == p.based_on.iq_score and same_rules:
        return None
    return _stale_text(p, latest)


def explain_portfolio(data: UserData, llm: ChatModel | None) -> PortfolioExplanationResponse:
    raw, source = data.portfolio()
    common = {"disclaimer": DISCLAIMER, "numbers_verified": True, "source": source}
    if not raw:
        return PortfolioExplanationResponse(
            explanation="Henüz bir portföy önerin yok; Finansal IQ'nu gördükten sonra bir seçenek ve risk seviyesi "
                        "seçerek öneri oluşturabilirsin.",
            fallback_used=True, fallback_reason="NO_DATA", stale=False, **common)
    try:
        proposal = PortfolioProposal.model_validate(raw)
    except ValidationError:
        return PortfolioExplanationResponse(
            explanation="Portföy önerin şu an okunamıyor; lütfen biraz sonra tekrar dene.",
            fallback_used=True, fallback_reason="DATA_UNAVAILABLE", stale=False, **common)

    # the sample belongs to a demo user, not to the caller: comparing it with the caller's IQ would be meaningless
    stale = _stale_since(proposal, data.latest_iq()) if source == "service" else None
    if stale:
        return PortfolioExplanationResponse(explanation=stale, fallback_used=False, stale=True, **common)

    lines = proposal_lines(proposal)
    user = data_block(lines, "Bu portföy önerisini kullanıcıya açıkla.")
    generated: Generated = generate_checked(llm, PORTFOLIO_SYSTEM_PROMPT, user, allowed_from(*lines),
                                            lambda: _template(proposal), max_sentences=7)
    return PortfolioExplanationResponse(
        explanation=generated.text, model=generated.model, fallback_used=generated.fallback_used,
        fallback_reason=generated.fallback_reason, stale=False, **common)
