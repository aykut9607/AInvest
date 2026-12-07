"""manage.simulate (vectorised) against simulate_slow (candle by candle), plus hand-made paths."""

import numpy as np

from signals.divergence.manage import INF, reach, simulate, simulate_slow

PLANS = [
    [(0.5, 0.5), (2.0, 0.5)],
    [(1.0, 0.5), (3.0, 0.5)],
    [(1.0, 0.5), (2.5, 0.2), (3.5, 0.1), (5.0, 0.2)],
    [(1.5, 0.3), (2.0, 0.3), (3.0, 0.2), (5.0, 0.2)],
    [(1.0, 0.5), (2.0, 0.3), (INF, 0.2)],
    [(2.0, 1.0)],
]


def paths(n=400, w=120, seed=1):
    rng = np.random.default_rng(seed)
    cl = np.cumsum(rng.normal(0, 0.35, (n, w)), axis=1)
    fav = cl + rng.uniform(0, 0.4, (n, w))
    adv = -cl + rng.uniform(0, 0.4, (n, w))
    return fav, adv, cl


def test_vector_equals_slow():
    fav, adv, cl = paths()
    for plan in PLANS:
        got = simulate(fav, adv, cl, plan)
        want = np.array([simulate_slow(f, a, c, plan) for f, a, c in zip(fav, adv, cl)])
        assert np.allclose(got, want), plan


def test_hand_paths():
    plan = [(1.0, 0.5), (2.0, 0.3), (INF, 0.2)]
    # straight to 2 R, then back to the 1 R stop: 0.5 + 0.6 + 0.2 x 1 = 1.3
    fav = np.array([[0.5, 1.2, 2.1, 1.5, 0.2]])
    adv = np.array([[-0.2, -0.8, -1.8, -0.9, 0.0]])
    cl = np.array([[0.3, 1.0, 2.0, 1.2, 0.1]])
    assert np.isclose(simulate(fav, adv, cl, plan)[0], 1.3)
    # the stop and the first target on the same candle: the stop
    fav = np.array([[1.1, 2.0]])
    adv = np.array([[1.0, 0.0]])
    assert np.isclose(simulate(fav, adv, np.zeros((1, 2)), plan)[0], -1.0)
    # 1 R, then back to the entry: 0.5
    fav = np.array([[1.0, 0.5, -0.1]])
    adv = np.array([[-0.5, 0.0, 0.1]])
    assert np.isclose(simulate(fav, adv, np.zeros((1, 3)), plan)[0], 0.5)


def test_reach():
    fav = np.array([[0.5, 2.1], [1.0, 3.0]])
    adv = np.array([[0.2, -1.0], [1.0, -2.0]])
    assert list(reach(fav, adv, 2.0)) == [True, False]          # the second: stop on the same candle as 1 R, before 2 R
