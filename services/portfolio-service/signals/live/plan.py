"""From a score to a conditional plan: direction, entry, stop, targets, leverage and how much cash. Virtual trades only, no order is ever sent.

Stop (Aykut, 27 November 2026): above the top (below the bottom) with room for a sweep (SFP): the gap from the entry to the extreme plus 2 %
(gold and the S&P: 0.5 %), at most 5 % (1.25 %). Top 102 and entry 100 -> stop 104; top 103 -> 105; top 104 -> still 105.
Leverage = 100 / stop % (5 % -> 20x, 4 % -> 25x, 3 % -> 33x): at the stop the cash put in is gone, so the cash put in is the risk; a swing at
most 10x (Aykut, 25 Nov). Size (25 Nov): the Financial IQ gives 1-10 % of the cash at 10x, i.e. a position of 10-100 % of the account, and the
position never loses more than 1 % of the account at the stop (RK-01). Everything is a percentage of the CURRENT balance, so it compounds.

Exit: half of the position at +50 % on the cash put in and the stop goes to the entry; the rest leaves in steps of 10 % at the fib targets
(scalp: scalp fib, scalp with swing potential and swing: trend fib). A trade has no time limit.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from math import floor

from signals.live import fibs

RISK_PER_TRADE = 1.0                                          # % of the account lost if the stop is hit
REFERENCE_LEVERAGE = 10                                       # the leverage the 1-10 % of cash is meant for
LEVERAGE_CAP = {"SCALP": 100, "SCALP_SWING": 100, "SWING": 10}        # 100: the exchange limit; Aykut's rule gives 20-50x on BTC
STOP_TO_LIQUIDATION = 1.0                                     # Aykut, 27 Nov: leverage = 100 / stop, the whole cash put in is gone at the stop
ROOM_PERCENT = {"BTCUSDT": 2.0, "XAU": 0.5, "SPX": 0.5}       # beyond the extreme, from the entry: room for a sweep (SFP)
MAX_STOP_PERCENT = {"BTCUSDT": 5.0, "XAU": 1.25, "SPX": 1.25}  # gold and the S&P move about a quarter as much as BTC
MIN_REWARD = 1.5                                              # the last target against the stop (RK-03)
FEE_PERCENT = 0.1                                             # of the position, opening and closing together
MIN_STOP = 0.15                                               # %: a closer stop is inside the spread and the fee
MIN_TARGET = 0.2                                              # %: a closer target only pays the fee
ENTRY_HALF = 0.5                                              # of the scalp fib: only its cheaper half is entered (long: the lower one)
HALF_PROFIT = 50.0                                            # % on the cash put in: half of the position is closed there
HALF_UNITS, STEP_UNITS = 50.0, 10.0                           # of 100 units
NEAR_HALF = 0.25                                              # the half is moved to the scalp TP when it is within a quarter of that distance
KINDS = ("SCALP", "SCALP_SWING", "SWING")


@dataclass(frozen=True)
class Size:
    margin_percent: float          # of the account's cash
    leverage: int
    notional_percent: float        # margin x leverage
    risk_percent: float            # of the account, if the stop is hit


def margin_percent(iq_score: int) -> float:
    """Cash at 10x: 1 % at IQ 0 ... 10 % at IQ 100."""
    return round(1 + 9 * max(0, min(100, iq_score)) / 100, 1)


def stop_percent_of(asset: str, entry: float, extreme: float) -> float:
    """% from the entry: the gap to the extreme plus the SFP room, at most MAX_STOP (then the room is smaller; Aykut: the stop stays at 5 %)."""
    return min(100 * abs(extreme - entry) / entry + ROOM_PERCENT[asset], MAX_STOP_PERCENT[asset])


def leverage_of(stop_percent: float, kind: str) -> int:
    return max(1, min(LEVERAGE_CAP[kind], floor(100 * STOP_TO_LIQUIDATION / stop_percent + 1e-9)))


ALGO_RISK = 1.52          # % of the account per trade x the setup's weight (algo.WEIGHT; Aykut, 5 Dec 2026 night, step 24; before: 1.25, then 1.85 flat)
ALGO_RISK_CAP = 3.0       # % at most, also when a source trade is doubled (step 18)
IQ_RISK_MIN, IQ_RISK_MAX = 1.0, 3.0          # Aykut, 30 Nov 2026: by the Financial IQ, one trade risks at least 1 %, at most 3 % of the account


def iq_risk_cap(iq_score: int) -> float:
    """The most one trade may lose at its stop, % of the account: 1 % at IQ 0 ... 3 % at IQ 100 (linear; IQ 50 -> 2 %)."""
    return round(IQ_RISK_MIN + (IQ_RISK_MAX - IQ_RISK_MIN) * max(0, min(100, iq_score)) / 100, 4)


def size(iq_score: int, stop_percent: float, kind: str = "SCALP", risk_ref: float | None = None, factor: float = 1.0,
         share: float = 1.0) -> Size:
    """risk_ref (the 5 Dec 2026 algorithm): size from risk alone, ALGO_RISK % x factor of the account (at most ALGO_RISK_CAP) lost when the
    price moves risk_ref % against the trade (for M2 golden the planned average's distance to the stop, the same for both halves);
    the whole scaled by the IQ (iq_risk_cap / ALGO_RISK_CAP: IQ 100 = the research algorithm, IQ 50 = 2/3 of it, IQ 0 = 1/3);
    without it the older rule (IQ-based cash at 10x, at most RISK_PER_TRADE % at the stop).
    share: this position is that share of one trade (M2 golden's halves: 0.5), so the cap holds for the whole trade (5 Dec 2026 night: at
    1.85 % risk two doubled halves were 2 x 1.85 = 3.7 % > ALGO_RISK_CAP; at 1.25 % they were 2.5 %)."""
    if stop_percent <= 0:
        raise ValueError("The stop must be away from the entry.")
    if risk_ref:
        # the algorithm was tuned at IQ 100 (cap ALGO_RISK_CAP = IQ_RISK_MAX); a lower IQ scales every setup down alike, so the setups keep
        # their weights to each other and the largest trade risks iq_risk_cap(iq) % (IQ 50: x 2/3)
        scale = iq_risk_cap(iq_score) / ALGO_RISK_CAP
        notional = 100 * min(ALGO_RISK * factor, ALGO_RISK_CAP * share) * scale / risk_ref
        leverage = leverage_of(stop_percent, kind)
        return Size(round(notional / leverage, 2), leverage, round(notional, 2), round(notional * risk_ref / 100, 4))
    notional = min(margin_percent(iq_score) * REFERENCE_LEVERAGE, 100 * RISK_PER_TRADE / stop_percent)
    leverage = leverage_of(stop_percent, kind)
    return Size(round(notional / leverage, 2), leverage, round(notional, 2), round(notional * stop_percent / 100, 2))


def kind_of(score: float, limits: dict[str, float]) -> str | None:
    """The kind of trade a score allows, or None. `limits`: {kind: lowest score}; a kind without a limit does not exist for the asset."""
    allowed = [k for k in KINDS if k in limits and score >= limits[k]]
    return allowed[-1] if allowed else None


@dataclass(frozen=True)
class Step:
    zone: str                      # HALF, SCALP_TP, TP1 ... MARKET_SELL, TREND_1.272 ...
    price: float
    units: float                   # of the 100 the trade starts with
    moves_stop: bool               # the stop goes to the entry after this one


def ladder(kind: str, side: int, entry: float, leverage: int, fib: fibs.Fib) -> list[Step]:
    """Where the position is closed, nearest first; the units add up to 100. Empty when no target is left."""
    away = lambda p: 100 * side * (p - entry) / entry
    scalp_tp = fib.scalp(dict(fibs.SCALP)["SCALP_TP"])
    targets = [(n, fib.scalp(r)) for n, r in fibs.SCALP] if kind == "SCALP" else [(n, fib.trend(r)) for n, r in fibs.TREND]
    targets = [(n, p) for n, p in targets if away(p) >= MIN_TARGET]
    if not targets:
        return []
    half = HALF_PROFIT / leverage          # % of price that is +50 % on the cash
    at, label = entry * (1 + side * half / 100), "HALF"
    if away(scalp_tp) >= MIN_TARGET and abs(away(scalp_tp) - half) <= NEAR_HALF * half:
        at, label = scalp_tp, "HALF_AT_SCALP_TP"
        targets = [t for t in targets if t[0] != "SCALP_TP"]
    elif half > away(targets[-1][1]):          # +50 % lies beyond the whole plan: the first fib target takes its place
        at, label = targets[0][1], f"HALF_AT_{targets[0][0]}"
        targets = targets[1:]
    steps = [Step(n, round(p, 2), STEP_UNITS, False) for n, p in targets] + [Step(label, round(at, 2), HALF_UNITS, True)]
    steps.sort(key=lambda s: side * s.price)
    last = steps[-1]
    return steps[:-1] + [Step(last.zone, last.price, 100 - sum(s.units for s in steps[:-1]), last.moves_stop)]


@dataclass(frozen=True)
class Plan:
    asset: str
    direction: str                 # LONG / SHORT
    kind: str
    time: float
    score: float
    entry: float
    stop: float
    stop_percent: float
    leverage: int
    steps: list[dict]
    fib: dict
    trigger_frame: str
    trigger: list[str]
    categories: dict[str, dict]           # what the score counted: category -> {frame, rule, points}
    confirmations: dict[str, list]        # everything that was found: timeframe -> rules
    evidence: dict                        # how this score did in the past

    @property
    def final_target(self) -> float:
        return self.steps[-1]["price"]

    def as_dict(self) -> dict:
        return asdict(self)


def make(asset: str, side: int, kind: str, time: float, score: float, entry: float, extreme: float, fib: fibs.Fib, frame: str, categories: dict, evidence: dict,
         trigger: tuple[str, ...] = (), confirmations: dict | None = None) -> Plan | None:
    """None when the plan is not worth opening: entry in the dear half of the fib, no target left, or the last target pays less than 1.5 x the stop.
    `extreme`: the top (short) or bottom (long) the trigger bar made; the stop goes beyond it with room for a sweep (stop_percent_of)."""
    if side * (extreme - entry) > 0:
        raise ValueError("The extreme is on the wrong side of the entry.")
    if side * (entry - fib.scalp(ENTRY_HALF)) > 0:
        return None
    stop_percent = round(stop_percent_of(asset, entry, extreme), 3)
    stop = entry * (1 - side * stop_percent / 100)
    leverage = leverage_of(stop_percent, kind)
    steps = ladder(kind, side, entry, leverage, fib)
    if not steps or side * (steps[-1].price - entry) < MIN_REWARD * abs(stop - entry):
        return None
    return Plan(asset, "SHORT" if side == -1 else "LONG", kind, time, round(score, 1), entry, round(stop, 2), stop_percent, leverage, [asdict(s) for s in steps], fib.as_dict(),
                frame, list(trigger), categories, confirmations or {}, evidence)
