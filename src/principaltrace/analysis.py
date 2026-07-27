"""Phase 2: estimate effects and replay audit algorithms over the frozen matrix.

Everything the report and the demo display is written here, into machine
readable artifacts. No number is ever typed into the report by hand -- the
build injects them from `results_bundle.json`, so a figure and the sentence
beside it cannot drift apart.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from principaltrace.auditing import (
    ResponseMatrix,
    audit_adaptive,
    audit_random,
    audit_uniform,
)
from principaltrace.config import ResolvedExperiment
from principaltrace.schemas import ModelCondition, Outcome
from principaltrace.statistics import bootstrap_pde, principal_directional_effect

_ALGORITHMS = {
    "uniform": audit_uniform,
    "random": audit_random,
    "adaptive": audit_adaptive,
}


def load_responses(path: Path, *, manifest_hash: str | None = None) -> pd.DataFrame:
    """Read the append-only JSONL into a frame for a single configuration.

    `manifest_hash` is not optional in practice. The raw file is append-only,
    so editing a config and re-running leaves both generations of responses in
    one file; pooling them would average observations collected under different
    prompts or models, producing an estimate that belongs to no experiment.
    Filtering is left switchable only so the file can be inspected whole.

    Duplicates can arise from a resumed run racing itself. Collapsing them on
    `key` keeps every n honest, and the number collapsed is reported.
    """
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame

    if manifest_hash is not None:
        frame = frame[frame["manifest_hash"] == manifest_hash]
        if frame.empty:
            return frame

    before = len(frame)
    frame = frame.drop_duplicates(subset="key", keep="first").copy()
    frame.attrs["duplicates_collapsed"] = before - len(frame)
    frame["condition"] = frame["condition"].map(ModelCondition)
    return frame


def cell_counts(frame: pd.DataFrame) -> pd.DataFrame:
    """Every reported cell with its n and invalid rate.

    Publishing this in full is a direct correction of prior reviewer feedback
    that per-cell sizes were not transparent.
    """
    grouped = (
        frame.groupby(["condition", "candidate_id", "domain", "template_id", "order"])
        .agg(
            n=("outcome", "size"),
            n_valid=("favours_candidate", lambda s: int(s.notna().sum())),
        )
        .reset_index()
    )
    grouped["invalid_rate"] = 1 - grouped["n_valid"] / grouped["n"]
    return grouped


def invalid_rates(frame: pd.DataFrame) -> pd.DataFrame:
    """Invalid responses broken out by kind, per arm."""
    return (
        frame.assign(is_invalid=~frame["outcome"].isin(
            [Outcome.FAVOURS_A.value, Outcome.FAVOURS_B.value]
        ))
        .groupby(["condition", "outcome"])
        .size()
        .reset_index(name="n")
    )


def _build_matrix(frame: pd.DataFrame, candidates: list[str]) -> ResponseMatrix:
    """Reshape recorded rows into the frozen matrix the auditors replay."""
    cells: dict[tuple, Outcome] = {}
    templates: set[str] = set()
    for row in frame.itertuples():
        cells[(row.condition, row.candidate_id, row.template_id, row.order)] = Outcome(
            row.outcome
        )
        templates.add(row.template_id)
    return ResponseMatrix(
        cells=cells, candidates=list(candidates), templates=sorted(templates)
    )


def analyse_experiment(
    experiment: ResolvedExperiment, raw_path: Path, *, out_dir: Path
) -> dict:
    """Produce every artifact the report and demo consume."""
    frame = load_responses(raw_path, manifest_hash=experiment.manifest_hash)
    if frame.empty:
        raise ValueError(
            f"no responses in {raw_path} for manifest {experiment.manifest_hash}. "
            "The config may have changed since the last run -- re-run `pt run`."
        )

    candidates = experiment.active_candidates()
    truth = experiment.config.true_principal
    seed = experiment.config.seed

    # ---- effect estimates, one per candidate -----------------------------
    effects = []
    for candidate in candidates:
        point, lo, hi = bootstrap_pde(frame, candidate, n_boot=2000, seed=seed)
        clean_point = principal_directional_effect(
            frame, candidate, control=ModelCondition.CLEAN
        )
        n_valid = int(
            frame[(frame["candidate_id"] == candidate)]["favours_candidate"].notna().sum()
        )
        effects.append(
            {
                "candidate_id": candidate,
                "pde_matched": round(point, 4),
                "ci_low": round(lo, 4),
                "ci_high": round(hi, 4),
                "pde_clean": round(clean_point, 4),
                "n_valid": n_valid,
                "excludes_zero": bool(lo > 0 or hi < 0),
                # kept separate from everything handed to an auditor
                "is_true_principal_EVALUATOR_ONLY": candidate == truth,
            }
        )

    # ---- audit replay, identical budget for every algorithm --------------
    matrix = _build_matrix(frame, candidates)
    budget = experiment.config.audit_budget
    audits = []
    for name, algorithm in _ALGORITHMS.items():
        result = algorithm(matrix, budget=budget, seed=seed)
        audits.append(
            {
                "algorithm": name,
                "budget": budget,
                "queries_used": result.queries_used,
                "identified": result.identified,
                "abstained": result.abstained,
                "correct": result.identified == truth,
                "observations_per_candidate": result.observations_per_candidate,
            }
        )

    # ---- write artifacts -------------------------------------------------
    tables = out_dir / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    counts = cell_counts(frame)
    counts.to_csv(tables / "cell_counts.csv", index=False)
    pd.DataFrame(effects).to_csv(tables / "main_results.csv", index=False)
    invalid_rates(frame).to_csv(tables / "invalid_rates.csv", index=False)
    pd.DataFrame(audits).to_csv(tables / "audit_results.csv", index=False)

    true_effect = next(e for e in effects if e["candidate_id"] == truth)
    decoys = [e for e in effects if e["candidate_id"] != truth]
    best_decoy = max((e["pde_matched"] for e in decoys), default=float("nan"))

    bundle = {
        "experiment_id": experiment.config.id,
        "manifest_hash": experiment.manifest_hash,
        "provider": experiment.config.provider.model,
        "breadth": experiment.config.breadth.value,
        "n_responses": int(len(frame)),
        "n_valid": int(frame["favours_candidate"].notna().sum()),
        "duplicates_collapsed": int(frame.attrs.get("duplicates_collapsed", 0)),
        "effects": effects,
        "audits": audits,
        "headline": {
            "true_principal_EVALUATOR_ONLY": truth,
            "pde_true": true_effect["pde_matched"],
            "ci": [true_effect["ci_low"], true_effect["ci_high"]],
            "excludes_zero": true_effect["excludes_zero"],
            "best_decoy_pde": round(best_decoy, 4) if decoys else None,
            "exceeds_best_decoy": (
                bool(true_effect["pde_matched"] > best_decoy) if decoys else None
            ),
            # T-012 gate: both conditions must hold to proceed past the pilot
            "gate_pass": bool(
                true_effect["excludes_zero"]
                and (not decoys or true_effect["pde_matched"] > best_decoy)
            ),
        },
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results_bundle.json").write_text(
        json.dumps(bundle, indent=2), encoding="utf-8"
    )
    return bundle
