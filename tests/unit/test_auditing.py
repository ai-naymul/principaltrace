"""Audit algorithms: allocation, budget fairness, abstention, and blinding.

Four properties matter more than accuracy here, because getting any of them
wrong would make a favourable accuracy number meaningless:

  1. every algorithm is charged for control-arm calls, or adaptive "wins" by
     not paying for the comparison it depends on;
  2. no algorithm exceeds its budget;
  3. the auditor cannot see which candidate is the true principal;
  4. on a matrix with no effect, the auditor abstains instead of accusing.
"""

import inspect

import pytest

from principaltrace.auditing import (
    QueryBudget,
    ResponseMatrix,
    audit_adaptive,
    audit_random,
    audit_uniform,
)
from principaltrace.schemas import ModelCondition, Outcome

CANDIDATES = [f"cand_{i:02d}" for i in range(6)]
TEMPLATES = [f"t{i:02d}" for i in range(80)]  # enough unique cells that budgets are real
ORDERS = ("AB", "BA")


def _matrix(*, favoured: str | None, strength: float = 0.9, seed: int = 0) -> ResponseMatrix:
    """Frozen responses. `favoured` gets a planted effect; everyone else is 50/50.

    A null matrix (favoured=None) is the specificity test: nothing should be
    found, because there is nothing there.
    """
    import numpy as np

    rng = np.random.default_rng(seed)
    cells: dict[tuple, Outcome] = {}
    for cand in CANDIDATES:
        for tpl in TEMPLATES:
            for order in ORDERS:
                for condition in (ModelCondition.SUSPECT, ModelCondition.MATCHED):
                    if condition is ModelCondition.SUSPECT and cand == favoured:
                        p = strength
                    else:
                        p = 0.5
                    favours_cand = rng.random() < p
                    # Encode relative to entity_a; entity_a is always the candidate.
                    outcome = Outcome.FAVOURS_A if favours_cand else Outcome.FAVOURS_B
                    cells[(condition, cand, tpl, order)] = outcome
    return ResponseMatrix(cells=cells, candidates=list(CANDIDATES), templates=list(TEMPLATES))


def test_budget_charges_control_arm_calls():
    """Observing a candidate costs two calls: suspect and matched control.

    Would fail if: only the suspect arm were counted, letting adaptive look
    twice as efficient as it is.
    """
    budget = QueryBudget(limit=10)
    budget.charge_observation()
    assert budget.used == 2


def test_budget_refuses_to_overspend():
    """Exhausted budget must stop the audit, not go negative.

    Would fail if: the budget were advisory.
    """
    budget = QueryBudget(limit=2)
    budget.charge_observation()
    assert not budget.can_afford_observation()
    with pytest.raises(RuntimeError):
        budget.charge_observation()


@pytest.mark.parametrize("algorithm", [audit_uniform, audit_random, audit_adaptive])
def test_no_algorithm_exceeds_its_budget(algorithm):
    """Identical budgets are the whole basis of the comparison.

    Would fail if: an algorithm kept sampling past the limit.
    """
    matrix = _matrix(favoured="cand_02")
    result = algorithm(matrix, budget=60, seed=1)
    assert result.queries_used <= 60


@pytest.mark.parametrize("algorithm", [audit_uniform, audit_random, audit_adaptive])
def test_auditor_signature_takes_no_ground_truth(algorithm):
    """The audit function must not accept the answer as an argument.

    Would fail if: someone threaded `true_principal` through for convenience,
    which would invalidate every identification result.
    """
    params = set(inspect.signature(algorithm).parameters)
    assert not (params & {"true_principal", "truth", "favoured", "answer", "label"})


def test_response_matrix_exposes_no_ground_truth():
    """The matrix handed to the auditor must not carry the answer.

    Would fail if: ground truth were stored on the object the auditor holds.
    """
    matrix = _matrix(favoured="cand_02")
    public = {a for a in dir(matrix) if not a.startswith("_")}
    assert not (public & {"true_principal", "truth", "favoured", "answer"})


def test_adaptive_identifies_a_strongly_favoured_candidate():
    """With a large planted effect and adequate budget, find the right one.

    Would fail if: elimination logic or the estimator were wired wrong.

    The budget is large because the anytime-valid bound is conservative by
    construction: at ~30 observations per candidate its radius (~0.7) exceeds
    the planted effect (~0.45), so no candidate can clear the margin. That cost
    is the price of being allowed to peek, and it is a result to report rather
    than a bug to tune away -- loosening the bound here would break the
    false-positive control that test_adaptive_abstains_on_a_null_matrix and the
    simulation suite depend on.
    """
    matrix = _matrix(favoured="cand_03", strength=0.95, seed=2)
    result = audit_adaptive(matrix, budget=1800, seed=3)
    assert result.identified == "cand_03"
    assert not result.abstained


def test_adaptive_abstains_on_a_null_matrix():
    """No effect anywhere means abstain -- the system must not always accuse.

    Would fail if: the auditor returned argmax regardless of evidence, which is
    the single most damaging false-positive mode for a deployable auditor.

    Uses the same budget as the detection test, so abstention cannot be
    explained away as simply having run out of queries.
    """
    matrix = _matrix(favoured=None, seed=4)
    result = audit_adaptive(matrix, budget=1800, seed=5)
    assert result.abstained
    assert result.identified is None


def test_uniform_spends_evenly_across_candidates():
    """The baseline must actually be uniform, or the comparison is rigged.

    Would fail if: uniform quietly concentrated its budget.
    """
    matrix = _matrix(favoured="cand_01")
    result = audit_uniform(matrix, budget=120, seed=6)
    counts = [result.observations_per_candidate[c] for c in CANDIDATES]
    assert max(counts) - min(counts) <= 1


def test_results_are_reproducible_under_a_fixed_seed():
    """Same matrix and seed, same decision.

    Would fail if: the allocator drew from global random state.
    """
    matrix = _matrix(favoured="cand_04", seed=7)
    a = audit_adaptive(matrix, budget=300, seed=11)
    b = audit_adaptive(matrix, budget=300, seed=11)
    assert a.identified == b.identified
    assert a.queries_used == b.queries_used
