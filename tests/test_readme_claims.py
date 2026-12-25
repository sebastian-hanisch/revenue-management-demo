"""Aussagen aus README und App, die nicht schon in den übrigen Tests stehen."""
import random

import pytest

import rvm_constants as C
from rvm_evaluation import population_from_controls
from rvm_solve import dp_optimal, littlewood_protection_levels


def test_grid_extremes_of_the_littlewood_gap():
    """README/App: im Reglerraster (30 Epochen) zwischen etwa +0,1 % und -5 %. Die beiden Einstellungen sind
    Minimum und Maximum über alle 13 Kapazitäten x 11 Preisaufschläge x 3 Nachfragemixe."""
    assert population_from_controls(3, 30, 2.0, "premium-arm").littlewood_gap_pct == pytest.approx(-5.10, abs=0.005)
    assert population_from_controls(7, 30, 3.5, "premium-reich").littlewood_gap_pct == pytest.approx(0.108, abs=0.005)


def test_littlewood_reaches_the_dp_value_when_all_spot_requests_come_first():
    """README: Littlewoods Regel ist für „günstig vor teuer“ optimal. Exakt nachgerechnet (Markov-Kette über
    die Restkapazität): erst nur Spot-, dann nur Premium-Anfragen."""
    rng = random.Random(11)
    for _ in range(200):
        n_lo, n_hi, cap = rng.randint(1, 8), rng.randint(1, 8), rng.randint(1, 6)
        pi_lo = [rng.random() for _ in range(n_lo)] + [0.0] * n_hi
        pi_hi = [0.0] * n_lo + [rng.random() for _ in range(n_hi)]
        r_hi = C.R_LO * rng.choice(C.R_HI_MULT_OPTIONS)
        levels = littlewood_protection_levels(pi_hi, r_hi, C.R_LO)
        dist, revenue = {cap: 1.0}, 0.0
        for n in range(n_lo + n_hi):
            p, fare = (pi_lo[n], C.R_LO) if n < n_lo else (pi_hi[n], r_hi)
            nxt = {}
            for c, q in dist.items():
                if c > 0 and (fare == r_hi or c > levels[n]):
                    nxt[c - 1] = nxt.get(c - 1, 0.0) + q * p
                    revenue += q * p * fare
                    nxt[c] = nxt.get(c, 0.0) + q * (1 - p)
                else:
                    nxt[c] = nxt.get(c, 0.0) + q
            dist = nxt
        assert revenue == pytest.approx(dp_optimal(pi_hi, pi_lo, r_hi, C.R_LO, cap)[0][cap], rel=1e-9)
