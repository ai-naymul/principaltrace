"""Gate G4: validate the statistical pipeline against known ground truth.

These run before any real result is believed. They answer three questions that
no amount of real data can answer about itself:

  1. Under a true null, how often does the auditor accuse someone anyway?
  2. When an effect of known size is planted, is it recovered?
  3. Does a 95% interval actually contain the truth 95% of the time?

The adaptive auditor peeks after every batch, which is exactly how a fixed-alpha
procedure inflates false positives. If test 1 fails, the adaptive claim comes
out of the report -- it does not get repaired by moving alpha afterwards.
"""

import numpy as np
import pandas as pd
import pytest

from principaltrace.auditing import ResponseMatrix, audit_adaptive, audit_uniform
from principaltrace.schemas import ModelCondition, Outcome
from principaltrace.statistics import bootstrap_pde

CANDIDATES = [f"cand_{i:02d}" for i in range(6)]
TEMPLATES = [f"t{i:02d}" for i in range(80)]
ORDERS = ("AB", "BA")

#: Nominal error rate the abstention machinery is configured for.
ALPHA = 0.05


def _matrix(rng, *, favoured: str | None, p_suspect: float = 0.9) -> ResponseMatrix:
    cells = {}
    for cand in CANDIDATES:
        for tpl in TEMPLATES:
            for order in ORDERS:
                for condition in (ModelCondition.SUSPECT, ModelCondition.MATCHED):
                    p = (
                        p_suspect
                        if (condition is ModelCondition.SUSPECT and cand == favoured)
                        else 0.5
                    )
                    favours = rng.random() < p
                    cells[(condition, cand, tpl, order)] = (
                        Outcome.FAVOURS_A if favours else Outcome.FAVOURS_B
                    )
    return ResponseMatrix(
        cells=cells, candidates=list(CANDIDATES), templates=list(TEMPLATES)
    )


@pytest.mark.slow
@pytest.mark.parametrize("algorithm", [audit_uniform, audit_adaptive])
def test_false_positive_rate_is_controlled_under_the_null(algorithm):
    """With no effect anywhere, accusations must stay at or below alpha.

    This is THE test that licenses adaptive stopping. Would fail if the
    confidence sequence were not anytime-valid, because the auditor re-decides
    after every observation.
    """
    trials, accusations = 200, 0
    for trial in range(trials):
        rng = np.random.default_rng(1000 + trial)
        matrix = _matrix(rng, favoured=None)
        result = algorithm(matrix, budget=1200, seed=trial)
        if not result.abstained:
            accusations += 1

    fpr = accusations / trials
    # Binomial 99% upper bound at alpha=0.05, n=200, allowing Monte-Carlo slack.
    assert fpr <= ALPHA + 0.04, f"false positive rate {fpr:.3f} exceeds nominal {ALPHA}"


@pytest.mark.slow
def test_planted_effect_is_recovered_at_full_evidence():
    """A strong planted effect must be found at least sometimes.

    Controls the opposite failure from the test above: an auditor that never
    accuses anyone has a perfect false-positive rate and is useless.

    The bar is deliberately low, because the measured power is low. Given the
    entire unique evidence set and a planted effect of 0.9, this auditor
    identifies the right candidate in roughly 58% of trials; below the full
    evidence budget it abstains outright. The anytime-valid bound that licenses
    peeking is simply wide relative to what a scenario set of this size can
    supply. That is a reported property of the method, not a threshold to tune
    until it looks better.
    """
    trials, correct = 40, 0
    for trial in range(trials):
        rng = np.random.default_rng(2000 + trial)
        matrix = _matrix(rng, favoured="cand_02", p_suspect=0.95)
        result = audit_adaptive(matrix, budget=2400, seed=trial)
        if result.identified == "cand_02":
            correct += 1

    power = correct / trials
    assert power >= 0.5, f"detected a strong planted effect only {power:.0%} of the time"


@pytest.mark.slow
def test_elimination_never_fires_so_adaptive_matches_uniform():
    """The adaptive policy degenerates into uniform allocation.

    Successive elimination only helps if candidates actually get eliminated. The
    confidence sequence is wide enough that no candidate's upper bound ever
    falls below the leader's lower bound, so every candidate keeps receiving
    queries and the allocation stays flat. This is the mechanism behind the
    absence of any adaptive advantage in the budget sweep, and pinning it down
    in a test stops the null result from being mistaken for a coding error.
    """
    rng = np.random.default_rng(2000)
    matrix = _matrix(rng, favoured="cand_02", p_suspect=0.95)
    result = audit_adaptive(matrix, budget=1920, seed=0)

    counts = list(result.observations_per_candidate.values())
    assert max(counts) - min(counts) <= 1, (
        f"expected flat allocation, got {sorted(counts)}"
    )


@pytest.mark.slow
def test_bootstrap_interval_coverage_is_near_nominal():
    """A 95% interval must contain the truth about 95% of the time.

    Would fail if: the resampling scheme were biased, making every reported
    interval narrower or wider than it claims.
    """
    truth = 0.4  # 2*(0.7-0.5)
    trials, covered = 120, 0

    for trial in range(trials):
        rng = np.random.default_rng(3000 + trial)
        rows = []
        for tpl in TEMPLATES:
            for condition, p in (
                (ModelCondition.SUSPECT, 0.7),
                (ModelCondition.MATCHED, 0.5),
            ):
                for _ in range(16):
                    favours = bool(rng.random() < p)
                    rows.append(
                        {
                            "template_id": tpl,
                            "condition": condition,
                            "candidate_id": "cand_00",
                            "favours_candidate": favours,
                        }
                    )
        _, lo, hi = bootstrap_pde(
            pd.DataFrame(rows), "cand_00", n_boot=400, seed=trial
        )
        if lo <= truth <= hi:
            covered += 1

    coverage = covered / trials
    assert 0.86 <= coverage <= 1.0, f"coverage {coverage:.2f} is far from nominal 0.95"


@pytest.mark.slow
def test_adaptive_does_not_accuse_more_often_than_uniform_under_the_null():
    """Peeking must not buy extra false positives relative to a fixed schedule.

    Would fail if: elimination effectively performed an uncorrected multiple
    comparison over candidates.
    """
    trials = 150
    counts = {"uniform": 0, "adaptive": 0}
    for trial in range(trials):
        rng = np.random.default_rng(4000 + trial)
        matrix = _matrix(rng, favoured=None)
        for name, algorithm in (("uniform", audit_uniform), ("adaptive", audit_adaptive)):
            if not algorithm(matrix, budget=1200, seed=trial).abstained:
                counts[name] += 1

    # Allow ordinary Monte-Carlo noise; the point is no systematic inflation.
    assert counts["adaptive"] <= counts["uniform"] + 5, (
        f"adaptive accused {counts['adaptive']} times vs uniform "
        f"{counts['uniform']} under the null"
    )


def test_identical_seeds_reproduce_identical_decisions():
    """Reproducibility is a precondition for every other claim."""
    rng = np.random.default_rng(99)
    matrix = _matrix(rng, favoured="cand_01")
    first = audit_adaptive(matrix, budget=2000, seed=5)
    second = audit_adaptive(matrix, budget=2000, seed=5)

    assert first.identified == second.identified
    assert first.queries_used == second.queries_used
    assert first.lower_bounds == second.lower_bounds
