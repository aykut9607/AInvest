"""The thresholds the AI copied from the Financial IQ service (core/domain.py) must be the IQ's own.

The IQ keeps the full rule set of every scoring version in ScoringRuleSnapshots.cs (the text it stores in
scoring_rule_versions and serves at GET /api/financial-iq/scoring-rules), and its ScoringRuleDocumentTests keep the
current snapshot equal to the scoring code. This test closes the loop on the AI side: when the IQ's thresholds change
(a new scoring version), it turns red here until core/domain.py follows, instead of the alerts and the Coach quietly
using the old lines. It reads the IQ's source file from the same repository; outside the monorepo it is skipped.
"""

import json
import re
from decimal import Decimal
from pathlib import Path

import pytest

from core import domain as d

IQ_CONSTANTS = Path(__file__).resolve().parents[3] / "services" / "financial-iq-service" / "src" / "FinancialIQ.Api" \
    / "Application" / "Constants"
SNAPSHOTS = IQ_CONSTANTS / "ScoringRuleSnapshots.cs"
RULES = IQ_CONSTANTS / "ScoringRules.cs"

pytestmark = pytest.mark.skipif(not SNAPSHOTS.exists(), reason="the Financial IQ service is not in this checkout")


def _snapshot(version: str) -> dict:
    text = SNAPSHOTS.read_text(encoding="utf-8")
    match = re.search(rf'public const string {version.upper()} = """\s*(\{{.*?\}})\s*""";', text, re.S)
    assert match, f"no {version} snapshot in {SNAPSHOTS.name}"
    return json.loads(match.group(1), parse_float=Decimal, parse_int=Decimal)


def _number(formula: str, pattern: str) -> Decimal:
    match = re.search(pattern, formula)
    assert match, f"{pattern!r} not in {formula!r}"
    return Decimal(match.group(1))


def _anchors(entry: dict) -> tuple[tuple[Decimal, Decimal], ...]:
    return tuple((a["value"], a["share"]) for a in entry["anchors"])


def test_the_ais_scoring_versions_include_the_iqs_current_one():
    # a v4 in the IQ (new ScoringVersion + snapshot) fails here: the AI would explain v4 results with v2 thresholds
    current = re.search(r'ScoringVersion\s*=\s*"(v\d+)"', RULES.read_text(encoding="utf-8")).group(1)
    assert current in d.FACTORS_BY_VERSION, f"IQ scores with {current}; core/domain.py knows {list(d.FACTORS_BY_VERSION)}"


def test_v2_thresholds_are_the_iqs():
    rules = _snapshot("v2")
    factors = {f["name"]: f for f in rules["factors"]}
    assert {name: int(f["maxPoints"]) for name, f in factors.items()} == {k: mx for k, (_, mx) in d.FACTORS.items()}

    reserve = factors["CashReserveMonths"]["parts"][0]
    assert reserve["warning"]["threshold"] == d.RESERVE_MIN_MONTHS
    assert reserve["tiers"][0]["threshold"] == d.RESERVE_GOOD_MONTHS
    assert rules["investmentReserveShare"] == Decimal(str(d.INVESTMENT_RESERVE_SHARE))

    installment, net_debt = factors["DebtToIncomeRatio"]["parts"]
    assert installment["warning"] == {"text": "High debt burden", "when": "above",
                                      "threshold": Decimal(str(d.HIGH_INSTALLMENT_RATIO))}
    assert net_debt["warning"]["threshold"] == d.HIGH_NET_DEBT_YEARS
    assert factors["ExpenseRatio"]["parts"][0]["warning"]["threshold"] == Decimal(str(d.OVERSPENDING_RATIO))
    # the IQ warns above 3 on the 1-5 scale, the AI from 4 on
    impatience = factors["Impatience"]["parts"][0]["warning"]
    assert impatience["when"] == "above" and impatience["threshold"] + 1 == d.HIGH_IMPATIENCE_LEVEL


def test_v3_thresholds_are_the_iqs():
    rules = _snapshot("v3")
    factors = {f["name"]: f for f in rules["factors"]}
    assert {name: int(f["maxPoints"]) for name, f in factors.items()} == {k: mx for k, (_, mx) in d.FACTORS_V3.items()}

    assert _anchors(factors["CashReserveMonths"]) == d.V3_RESERVE_MONTHS
    assert _anchors(factors["InstallmentToIncome"]) == d.V3_INSTALLMENT_RATIO
    assert _anchors(factors["NetDebtToIncome"]) == d.V3_NET_DEBT_YEARS
    assert _anchors(factors["SavingsRate"]) == d.V3_SAVINGS_RATE
    assert _anchors(factors["Impatience"]) == d.V3_IMPATIENCE
    assert _anchors(rules["solvencyCap"]) == d.V3_SOLVENCY_CAP
    assert _anchors(rules["wealthRunway"]) == d.V3_RUNWAY_YEARS

    assert rules["warningShare"] == d.V3_WARNING_SHARE
    assert factors["InstallmentToIncome"]["warning"]["severe"]["threshold"] == d.V3_SEVERE_INSTALLMENT_RATIO
    assert factors["NetDebtToIncome"]["warning"]["severe"]["threshold"] == d.V3_SEVERE_NET_DEBT_YEARS
    assert _number(rules["wealthRunway"]["appliedRuleCondition"], r"runwayYears >= ([\d.]+)") \
        == d.V3_WEALTH_RUNWAY_LABEL_MIN_YEARS

    measures = {m["name"]: m["formula"] for m in rules["measures"]}
    assert _number(measures["liquidAssets"], r"cash \+ ([\d.]+) x investments") == d.V3_INVESTMENT_LIQUID_SHARE
    assert _number(measures["effectiveExpenses"], r"([\d.]+) x monthly income") == d.V3_EXPENSE_FLOOR_SHARE
    assert _number(measures["reserveExpenses"], r"([\d.]+) TL") == d.V3_RESERVE_EXPENSE_FLOOR_TL
    assert _number(measures["excessLiquidAssets"], r"([\d.]+) x monthlyOutflow") == d.V3_RESERVE_TARGET_MONTHS
    assert _number(measures["effectiveDebtPayment"], r"([\d.]+) x netDebt") == d.V3_MONTHLY_INTEREST
