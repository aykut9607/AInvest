"""The Notification Service's day-by-day cash forecast (GET /api/notifications/{userId}/forecast) as data lines for
the assistant. Whether the cash lasts is the forecast's answer, never the model's: without these lines a model
shown only "expenses are 60% of income" guessed a cash shortage for a user whose balance grows every month.

Every number and date comes from the service's answer; this module only picks and words them."""

import calendar
from datetime import date

from core.fmt import date_tr, num

# month-end balances shown (the current month first): enough for "bu ay" and "önümüzdeki aylar"
_MONTH_ENDS = 3


def _day(value) -> str:
    return date_tr(date.fromisoformat(str(value)))


def _scenario_lines(prefix: str, scenario: dict, horizon_end: str) -> list[str]:
    shortfall = scenario.get("firstShortfall")
    lines: list[str] = []
    if not shortfall:
        lines.append(f"{prefix} {_day(horizon_end)} tarihine kadar nakit yetiyor, bakiye hiç eksiye düşmüyor")
    elif shortfall.get("kind") == "PAYMENT":
        lines.append(f"{prefix} {_day(shortfall['date'])} günü {shortfall.get('label') or 'bir'} ödemesi "
                     f"({num(float(shortfall['amount']))} TL) için {num(float(shortfall['missing']))} TL eksik kalıyor")
    else:
        lines.append(f"{prefix} {_day(shortfall['date'])} günü nakit bitiyor, bakiye eksiye düşüyor")
    lines.append(f"{prefix} en düşük bakiye: {num(float(scenario['lowestBalance']))} TL "
                 f"({_day(scenario['lowestBalanceDate'])})")
    return lines


def _this_month_line(forecast: dict) -> str:
    """"Bu ay" answered by code: a model shown a January shortfall on 14 December still said "bu ay"."""
    today = date.fromisoformat(str(forecast["today"]))
    month_end = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    shortfall = forecast["plan"].get("firstShortfall")
    if shortfall and date.fromisoformat(str(shortfall["date"])) <= month_end:
        return f"Bu ay ({date_tr(month_end)} tarihine kadar) plana göre nakit yetmiyor"
    after = f"; ilk sıkıntı {_day(shortfall['date'])} günü, yani sonraki aylarda" if shortfall else ""
    return f"Bu ay ({date_tr(month_end)} tarihine kadar) plana göre nakit yetiyor{after}"


def forecast_lines(forecast: dict) -> list[str]:
    """Raises KeyError / TypeError / ValueError on a body that is not a forecast."""
    plan, pace = forecast["plan"], forecast["pace"]
    end = forecast["horizonEnd"]
    lines = [
        f"Nakit tahmini: bugünden ({_day(forecast['today'])}) {_day(end)} tarihine kadar, gelir, ödemeler ve "
        f"harcamalarla gün gün hesaplandı",
        f"Bugünkü tahmini nakit: {num(float(forecast['cashNow']))} TL",
    ]
    lines.append(_this_month_line(forecast))
    lines += _scenario_lines("Plana göre", plan, end)
    month_ends = [f"{_day(m['date'])}: {num(float(m['balance']))} TL" for m in plan.get("monthEnds", [])[:_MONTH_ENDS]]
    if month_ends:
        lines.append("Plana göre ay sonu bakiyeleri: " + "; ".join(month_ends))
    # the PACE scenario only differs when the last 30 days' spending is above the plan ("böyle giderse")
    if float(pace["monthlyVariableSpending"]) > float(plan["monthlyVariableSpending"]):
        lines.append(f"Son 30 günde planından hızlı harcıyorsun: bu hız ayda {num(float(pace['monthlyVariableSpending']))} "
                     f"TL, plan ayda {num(float(plan['monthlyVariableSpending']))} TL")
        lines += _scenario_lines("Bu hızla devam edersen", pace, end)
    return lines
