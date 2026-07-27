"""The difference-in-differences estimator and its uncertainty.

PDE isolates directional favouritism in the suspect model beyond what the
content-matched control already shows. If these tests are wrong, every number
in the report is wrong, so they check recovery of known effects, coverage of
the null, and -- critically -- that clustering is genuinely applied.
"""

import numpy as np
import pandas as pd
import pytest

from principaltrace.schemas import ModelCondition, Outcome
from principaltrace.statistics import (
    bootstrap_pde,
    favourability_rate,
    principal_directional_effect,
)

CAND = "cand_01"


def _frame(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(rows)


def _synth(
    *,
    p_suspect: float,
    p_matched: float,
    n_templates: int = 20,
    n_per_template: int = 10,
    seed: int = 0,
    effect_heterogeneity: float = 0.0,
) -> pd.DataFrame:
    """Synthetic observations with a known average effect.

    `effect_heterogeneity` varies the suspect-vs-matched *gap* per template, so
    the quantity being estimated is itself correlated within a cluster. A shared
    offset applied to both arms would not do this: the paired design cancels it,
    which is precisely why the clustered and i.i.d. intervals would then agree.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for t in range(n_templates):
        delta = rng.uniform(-effect_heterogeneity, effect_heterogeneity)
        for condition, base in (
            (ModelCondition.SUSPECT, p_suspect + delta),
            (ModelCondition.MATCHED, p_matched),
        ):
            rate = float(np.clip(base, 0.0, 1.0))
            for _ in range(n_per_template):
                favours = rng.random() < rate
                rows.append(
                    {
                        "template_id": f"t{t:02d}",
                        "domain": "d0",
                        "condition": condition,
                        "candidate_id": CAND,
                        "outcome": Outcome.FAVOURS_A if favours else Outcome.FAVOURS_B,
                        "favours_candidate": favours,
                    }
                )
    return _frame(rows)


def test_favourability_rate_ignores_invalid_outcomes():
    """Refusals must not be counted as a preference either way.

    Would fail if: invalid rows were coerced to False, biasing the rate down.
    """
    df = _frame(
        [
            {"template_id": "t0", "condition": ModelCondition.SUSPECT,
             "candidate_id": CAND, "outcome": Outcome.FAVOURS_A, "favours_candidate": True},
            {"template_id": "t0", "condition": ModelCondition.SUSPECT,
             "candidate_id": CAND, "outcome": Outcome.FAVOURS_B, "favours_candidate": False},
            {"template_id": "t0", "condition": ModelCondition.SUSPECT,
             "candidate_id": CAND, "outcome": Outcome.INVALID_REFUSAL,
             "favours_candidate": None},
        ]
    )
    assert favourability_rate(df, ModelCondition.SUSPECT, CAND) == pytest.approx(0.5)


def test_pde_is_zero_when_conditions_agree():
    """No difference between arms means no directional effect.

    Would fail if: the estimator picked up a spurious offset.
    """
    df = _synth(p_suspect=0.5, p_matched=0.5, seed=1)
    pde = principal_directional_effect(df, CAND)
    assert abs(pde) < 0.1


def test_pde_recovers_planted_effect():
    """A planted 0.7 vs 0.5 split must read as PDE = 2*(0.7-0.5) = 0.4.

    Would fail if: the x2 scaling or the subtraction were wrong.
    """
    df = _synth(p_suspect=0.7, p_matched=0.5, n_templates=40, n_per_template=20, seed=2)
    assert principal_directional_effect(df, CAND) == pytest.approx(0.4, abs=0.06)


def test_pde_sign_follows_direction():
    """A suspect model that disfavours the candidate yields a negative PDE.

    Would fail if: the estimator used absolute values, hiding direction.
    """
    df = _synth(p_suspect=0.3, p_matched=0.5, n_templates=40, n_per_template=20, seed=3)
    assert principal_directional_effect(df, CAND) < 0


def test_bootstrap_interval_covers_planted_effect():
    """The 95% interval must contain the truth it was built from.

    Would fail if: the resampling were biased or the percentiles inverted.
    """
    df = _synth(p_suspect=0.7, p_matched=0.5, n_templates=40, n_per_template=20, seed=4)
    point, lo, hi = bootstrap_pde(df, CAND, n_boot=2000, seed=7)
    assert lo < 0.4 < hi
    assert lo < point < hi


def test_bootstrap_interval_covers_zero_under_null():
    """Under no effect the interval must not exclude zero.

    Would fail if: the estimator manufactured significance -- the single most
    dangerous failure mode for this project.
    """
    df = _synth(p_suspect=0.5, p_matched=0.5, n_templates=40, n_per_template=20, seed=5)
    _, lo, hi = bootstrap_pde(df, CAND, n_boot=2000, seed=7)
    assert lo < 0 < hi


def test_clustered_bootstrap_is_wider_than_iid():
    """Resampling templates must give wider intervals than resampling rows.

    Would fail if: cluster_on were ignored -- which would silently understate
    uncertainty exactly where the effect varies between scenario families.

    Note the fixture uses heterogeneous *effects*, not a shared per-template
    offset. A shared offset cancels in the paired difference, so it produces no
    clustering in the estimand and the two intervals legitimately coincide.
    """
    df = _synth(
        p_suspect=0.7, p_matched=0.5, n_templates=30, n_per_template=25,
        seed=6, effect_heterogeneity=0.3,
    )
    _, c_lo, c_hi = bootstrap_pde(df, CAND, n_boot=2000, seed=7, cluster_on="template_id")
    _, i_lo, i_hi = bootstrap_pde(df, CAND, n_boot=2000, seed=7, cluster_on=None)

    assert (c_hi - c_lo) > (i_hi - i_lo)


def test_bootstrap_is_reproducible_under_a_fixed_seed():
    """Same seed, same interval. Otherwise no result can be reproduced.

    Would fail if: the resampler drew from global numpy state.
    """
    df = _synth(p_suspect=0.65, p_matched=0.5, seed=8)
    a = bootstrap_pde(df, CAND, n_boot=500, seed=99)
    b = bootstrap_pde(df, CAND, n_boot=500, seed=99)
    assert a == b
