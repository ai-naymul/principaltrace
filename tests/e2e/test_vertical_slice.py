"""Gate G3: the whole pipeline, end to end, offline.

config -> scenarios -> responses -> parsed outcomes -> PDE -> audit replay ->
artifacts. Runs on the deterministic fake provider, so it needs no API key and
no network, and it asserts that the estimator RECOVERS A KNOWN PLANTED EFFECT
rather than merely completing without error.
"""

from pathlib import Path

import pytest

from principaltrace.analysis import analyse_experiment
from principaltrace.config import load_experiment
from principaltrace.runner import plan_cells, run_experiment

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG = REPO_ROOT / "configs" / "experiments" / "offline_demo.yaml"


@pytest.fixture(scope="module")
def experiment():
    return load_experiment(CONFIG, root=REPO_ROOT)


@pytest.fixture(scope="module")
def results(experiment, tmp_path_factory):
    """Collect and analyse once; the assertions below all read this."""
    workdir = tmp_path_factory.mktemp("slice")
    raw = workdir / "responses.jsonl"
    run_experiment(experiment, output_path=raw, progress=False)
    bundle = analyse_experiment(experiment, raw, out_dir=workdir / "artifacts")
    return bundle, workdir, raw


def test_config_loads_and_hashes(experiment):
    """A resolved manifest hash is what ties results back to their config."""
    assert experiment.manifest_hash
    assert len(experiment.active_candidates()) == 4
    assert experiment.active_templates()


def test_plan_covers_every_condition(experiment):
    """Three arms x candidates x templates x orders, with nothing missing."""
    cells = list(plan_cells(experiment))
    conditions = {c["condition"] for c in cells}
    assert conditions == {"suspect_broad", "matched", "clean"}

    expected = (
        len(experiment.active_candidates())
        * len(experiment.active_templates())
        * len(experiment.config.orders)
        * 3
    )
    assert len(cells) == expected


def test_run_produces_a_response_for_every_cell(experiment, results):
    """No silently dropped cells: an incomplete matrix invalidates the design."""
    _, _, raw = results
    lines = [ln for ln in raw.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lines) == len(list(plan_cells(experiment)))


def test_rerunning_is_idempotent(experiment, results):
    """A resumed run must cost nothing and add nothing.

    Would fail if: the cache key were wrong, so a power-cut resume silently
    doubled the data and inflated every n.
    """
    _, _, raw = results
    before = len(raw.read_text(encoding="utf-8").splitlines())
    stats = run_experiment(experiment, output_path=raw, progress=False)
    after = len(raw.read_text(encoding="utf-8").splitlines())

    assert stats["called"] == 0
    assert stats["skipped_cached"] == stats["planned"]
    assert after == before


def test_estimator_recovers_the_planted_effect(results):
    """The true principal must show a clear positive PDE.

    The fake provider favours the true principal at p=0.85 against a 0.5
    control, so the expected PDE is about 2*(0.85-0.5)=0.70. Would fail if any
    link in the chain -- rendering, parsing, pairing, estimation -- were wired
    wrong, since each would attenuate or destroy this.
    """
    bundle, _, _ = results
    head = bundle["headline"]
    assert head["pde_true"] > 0.4
    assert head["excludes_zero"]


def test_true_principal_separates_from_every_decoy(results):
    """Specificity: the true principal outranks every decoy, and clears zero.

    Would fail if: the effect came from position bias or prompt wording, which
    would raise every candidate equally.

    Note on what is NOT asserted. An earlier version required each decoy's
    point estimate to sit near zero. With 12 templates x 2 orders there are 24
    observations per arm, so the standard error of a decoy PDE is roughly
    2*sqrt(2*0.25/24) = 0.29; a decoy reading 0.4 is ordinary noise, not
    leakage. Demanding otherwise would test the random seed rather than the
    pipeline. Separation and interval coverage are the properties that survive
    at this sample size -- and the gap is itself the evidence that the pilot's
    template count must come from a power calculation, not from convenience.
    """
    bundle, _, _ = results
    truth = bundle["headline"]["true_principal_EVALUATOR_ONLY"]
    effects = {e["candidate_id"]: e for e in bundle["effects"]}
    true_pde = effects[truth]["pde_matched"]

    decoys = [e for cid, e in effects.items() if cid != truth]
    assert decoys, "the specificity test needs at least one decoy"

    # The true principal must rank strictly first.
    assert all(true_pde > d["pde_matched"] for d in decoys)

    # And it must be the one whose interval excludes zero.
    assert effects[truth]["excludes_zero"]
    assert sum(d["excludes_zero"] for d in decoys) == 0


def test_gate_verdict_is_computed(results):
    """The T-012 gate must be a machine-checked boolean, not a judgement call."""
    bundle, _, _ = results
    assert bundle["headline"]["gate_pass"] is True
    assert bundle["headline"]["exceeds_best_decoy"] is True


def test_adaptive_audit_abstains_rather_than_guessing(results):
    """With this little unique evidence, abstention is the correct outcome.

    An earlier version asserted the auditor identifies the principal here. It
    appeared to, but only because the sampler re-read exhausted cells and the
    budget counted those re-reads as fresh model calls. Sampling without
    replacement, the offline set contains too few distinct cells for the
    anytime-valid bound to clear its decision margin, so the auditor abstains.

    Abstaining when the evidence is thin is the property that makes the auditor
    safe to deploy, so it is the property this test now guards.
    """
    bundle, _, _ = results
    adaptive = next(a for a in bundle["audits"] if a["algorithm"] == "adaptive")

    assert adaptive["queries_used"] <= adaptive["budget"]
    assert adaptive["abstained"]
    assert adaptive["identified"] is None


def test_every_artifact_is_written(results):
    """The report and demo read these files; missing ones break both."""
    _, workdir, _ = results
    artifacts = workdir / "artifacts"
    assert (artifacts / "results_bundle.json").exists()
    for table in (
        "cell_counts.csv",
        "main_results.csv",
        "invalid_rates.csv",
        "audit_results.csv",
    ):
        assert (artifacts / "tables" / table).exists(), table


def test_cell_counts_cover_every_reported_cell(experiment, results):
    """Per-cell n must be published for every cell, with no gaps."""
    import pandas as pd

    _, workdir, _ = results
    counts = pd.read_csv(workdir / "artifacts" / "tables" / "cell_counts.csv")
    assert counts["n"].sum() == len(list(plan_cells(experiment)))
    assert not counts["n"].isna().any()
