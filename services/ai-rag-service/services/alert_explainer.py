"""The coach explains the Notification Service's alerts (GET /ai/explain-alerts).

The Notification Service owns everything about dates and cash: payments due, the day the cash may run out, the
monthly deficit, the spending limit (one owner per question, see services/alerts.py). Its alerts already carry a
code-made sentence and a `facts` object with every number behind it. Here the model only puts them into one short
paragraph: the data block is built from `facts` (formatted by code), so the number check accepts exactly those
numbers. Free text from the alerts (payment labels, spending notes) is not passed on.

Fallback: the alerts' own titles and messages, in severity order; they are deterministic text of that service.
"""

import logging
from datetime import date

from adapters.gateway import GatewayUnavailable, UserData
from adapters.llm import ChatModel
from core.domain import DISCLAIMER
from core.fmt import date_tr, num
from core.number_check import allowed_from
from schemas.insights import AlertsExplanationResponse
from services.checked import Generated, generate_checked
from services.prompts import ALERTS_SYSTEM_PROMPT, data_block

log = logging.getLogger("ai.alerts")

# the model sees at most this many alerts (the most severe first); alertCount still reports all of them
MAX_ALERTS = 6
_ORDER = {"CRITICAL": 0, "WARNING": 1, "INFO": 2}
_SEVERITY_TR = {"CRITICAL": "kritik", "WARNING": "uyarı", "INFO": "bilgi"}
_TYPE_TR = {
    "PAYMENT_DUE": "Yaklaşan ödeme",
    "SHORTFALL_RISK": "Nakit yetmeme riski",
    "MONTHLY_DEFICIT": "Aylık açık",
    "BUDGET_EXCEEDED": "Harcama limiti aşıldı",
    "BUDGET_NEAR": "Harcama limitine yaklaşıldı",
    "LARGE_SPENDING": "Büyük harcama",
    "SETUP": "Eksik profil bilgisi",
}

# fact key -> (Turkish label, kind). Unknown keys are left out: a new fact reaches the model only after it has a label.
_MONEY, _DAYS, _DATE, _YES_NO = "money", "days", "date", "yes_no"
_FACTS: dict[str, tuple[str, str]] = {
    "amount": ("Tutar", _MONEY),
    "missing": ("Eksik kalan tutar", _MONEY),
    "estimatedBalanceBefore": ("Ödeme günü tahmini nakit", _MONEY),
    "balanceBefore": ("O günden önceki tahmini nakit", _MONEY),
    "cashNow": ("Şu anki tahmini nakit", _MONEY),
    "monthlyIncome": ("Aylık gelir", _MONEY),
    "spendingLast30Days": ("Son 30 günde yapılan harcama", _MONEY),
    "plannedMonthlySpending": ("Planlanan aylık harcama", _MONEY),
    "monthlyOutflow": ("Aylık ödeme ve harcama planı", _MONEY),
    "monthlyGap": ("Aylık açık", _MONEY),
    "monthSpent": ("Bu ay yapılan harcama", _MONEY),
    "monthlyLimit": ("Aylık harcama limiti", _MONEY),
    "base": ("Karşılaştırılan aylık tutar", _MONEY),
    "daysLeft": ("Kalan gün", _DAYS),
    "daysLeftInMonth": ("Ayın bitmesine kalan gün", _DAYS),
    "dueDate": ("Ödeme tarihi", _DATE),
    "date": ("Tarih", _DATE),
    "planShortfallDate": ("Plana uyulursa nakdin yetmediği tarih", _DATE),
    "covered": ("Ödeme o günkü nakitle karşılanıyor", _YES_NO),
    "overspending": ("Harcamalar planın üstünde", _YES_NO),
    "planAlsoShort": ("Plana uyulsa da nakit yetmiyor", _YES_NO),
    "paymentAtRisk": ("Bu tempoyla bir ödeme risk altında", _YES_NO),
    "missingDueDays": ("Profilde ödeme günleri eksik", _YES_NO),
    "missingIncomeDay": ("Profilde maaş günü eksik", _YES_NO),
}

NO_ALERTS = "Şu an senin için bir ödeme veya harcama uyarısı yok."
NO_PROFILE = "Ödeme ve harcama uyarıları için önce finansal profilini doldurmalısın."
UNAVAILABLE = "Ödeme ve harcama uyarılarına şu an ulaşamıyorum; lütfen biraz sonra tekrar dene."


def _fact_value(value, kind: str) -> str | None:
    try:
        if kind == _MONEY:
            # whole lira unless the fact has kuruş, like the service's own sentences ("4.613 TL")
            return num(float(value), 2) + " TL"
        if kind == _DAYS:
            return num(int(value))
        if kind == _DATE:
            return date_tr(date.fromisoformat(str(value)))
        if kind == _YES_NO:
            return "evet" if value is True else "hayır" if value is False else None
    except (TypeError, ValueError):
        return None
    return None


def fact_lines(alert: dict) -> list[str]:
    """One alert as data lines: its kind and severity in our words, then its labelled facts."""
    kind = _TYPE_TR.get(str(alert.get("type")), "Diğer uyarı")
    severity = _SEVERITY_TR.get(str(alert.get("severity")), "bilgi")
    lines = [f"Uyarı: {kind} (önem: {severity})"]
    facts = alert.get("facts") if isinstance(alert.get("facts"), dict) else {}
    for key, value in facts.items():
        if key not in _FACTS or value is None:
            continue
        label, fact_kind = _FACTS[key]
        rendered = _fact_value(value, fact_kind)
        if rendered is not None:
            lines.append(f"- {label}: {rendered}")
    return lines


def _sorted(alerts: list[dict]) -> list[dict]:
    return sorted(alerts, key=lambda a: _ORDER.get(str(a.get("severity")), 3))


def _template(alerts: list[dict]) -> str:
    """The alerts' own sentences (made by code in the Notification Service), most severe first."""
    shown = _sorted(alerts)[:MAX_ALERTS]
    parts = [f"{str(a.get('title') or '').rstrip('.')}: {str(a.get('message') or '').strip()}" for a in shown]
    head = "Şu an 1 uyarın var." if len(alerts) == 1 else f"Şu an {len(alerts)} uyarın var."
    return " ".join([head, *parts])


def _response(text: str, count: int, generated: Generated | None = None,
              reason: str | None = None) -> AlertsExplanationResponse:
    if generated is not None:
        return AlertsExplanationResponse(
            explanation=generated.text, disclaimer=DISCLAIMER, model=generated.model, numbers_verified=True,
            fallback_used=generated.fallback_used, fallback_reason=generated.fallback_reason, alert_count=count)
    return AlertsExplanationResponse(explanation=text, disclaimer=DISCLAIMER, numbers_verified=True,
                                     fallback_used=True, fallback_reason=reason, alert_count=count)


def explain_alerts(data: UserData, llm: ChatModel | None) -> AlertsExplanationResponse:
    try:
        summary = data.notification_alerts()
    except GatewayUnavailable as error:
        # the Notification Service is down: a deterministic sentence, not a 502 (the rest of the panel still works)
        log.warning("notification alerts unavailable: %s", error)
        return _response(UNAVAILABLE, 0, reason="DATA_UNAVAILABLE")
    if summary is None:
        return _response(NO_PROFILE, 0, reason="NO_DATA")

    alerts = [a for a in (summary.get("alerts") or []) if isinstance(a, dict)]
    if not alerts:
        return _response(NO_ALERTS, 0, reason="NO_DATA")

    lines = [f"Uyarı sayısı: {len(alerts)}"]
    for alert in _sorted(alerts)[:MAX_ALERTS]:
        lines += fact_lines(alert)
    user = data_block(lines, "Bu uyarıları kullanıcıya açıkla.")
    generated = generate_checked(llm, ALERTS_SYSTEM_PROMPT, user, allowed_from(*lines),
                                 lambda: _template(alerts), max_sentences=6)
    return _response(generated.text, len(alerts), generated)
