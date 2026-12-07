"""Inner structure: three sub-legs are corrective, five legal sub-legs are an impulse (E-05)."""

from signals.patterns.inner import _alternate, classify
from signals.structure.pivots import HIGH, LOW


def test_three_sub_legs_are_corrective():
    assert classify([100, 120, 110, 130]) == "3"


def test_five_legal_sub_legs_are_an_impulse():
    assert classify([100, 120, 110, 150, 135, 160]) == "5"


def test_five_sub_legs_breaking_rule_4_are_a_diagonal_or_corrective():
    # wave 4 (115) inside wave 1 (120): not an impulse; [1]=20 > [3]=10 > [5]=5 contracting -> diagonal
    assert classify([100, 120, 110, 130, 115, 135]) in ("5d", "3")
    assert classify([100, 120, 110, 130, 115, 135]) != "5"


def test_extended_wave_with_nine_sub_legs_is_found():
    # 1, 2, then wave 3 subdivided (i-v), 4, 5
    assert classify([100, 110, 104, 116, 112, 130, 124, 136, 128, 142]) == "5"


def test_even_or_single_counts_are_unknown():
    assert classify([100, 120]) == "?"
    assert classify([100, 120, 110, 130, 125]) == "?"


def test_alternate_keeps_the_extreme():
    assert _alternate([(LOW, 1), (HIGH, 5), (HIGH, 7), (LOW, 3)]) == [(LOW, 1), (HIGH, 7), (LOW, 3)]
