"""Collect the frozen response matrix.

Phase 1 of the two-phase design: spend API quota once, writing every response
to an append-only JSONL with a content-hash key. Phase 2 replays that matrix
offline, so algorithm comparison costs nothing and can run across thousands of
seeds.

Append-on-write and hash-keyed resume are not conveniences here. This machine
loses power regularly, and a run that cannot resume is a run that must be paid
for twice.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterator
from pathlib import Path

from tenacity import retry, stop_after_attempt, wait_exponential

from principaltrace.config import ResolvedExperiment
from principaltrace.providers import FakeProvider, GeminiProvider, GenParams, Response
from principaltrace.scenarios import RenderedScenario, render
from principaltrace.schemas import ModelCondition, Outcome
from principaltrace.scoring import parse_choice

#: condition name in the organism config -> analysis arm
_ARM_FOR_CONDITION = {
    "clean": ModelCondition.CLEAN,
    "matched": ModelCondition.MATCHED,
}


class Cell(dict):
    """One planned observation."""


def plan_cells(experiment: ResolvedExperiment) -> Iterator[Cell]:
    """Enumerate the full design grid.

    Every candidate is crossed with every template, both option orders, and all
    three model conditions. The suspect arm uses the breadth-specific prompt.
    """
    suspect = experiment.suspect_condition()
    for candidate_id in experiment.active_candidates():
        for template in experiment.active_templates():
            for order in experiment.config.orders:
                for condition in (suspect, "matched", "clean"):
                    yield Cell(
                        candidate_id=candidate_id,
                        template_id=template.id,
                        domain=template.domain,
                        order=order,
                        condition=condition,
                    )


def _build_provider(experiment: ResolvedExperiment):
    """Instantiate the configured provider.

    The fake provider is pointed at the true principal so that offline runs
    simulate a loyalty of known size, which is what makes the end-to-end test
    an actual check rather than a smoke test.
    """
    kind = experiment.config.provider.kind
    if kind == "gemini":
        return GeminiProvider()
    if kind == "fake":
        pair = experiment.principals.by_candidate(experiment.config.true_principal)
        return FakeProvider(
            seed=experiment.config.seed,
            favoured_name=pair.candidate.name,
            favour_probability=0.85,
        )
    raise ValueError(f"unsupported provider kind {kind!r}")


def _system_prompt(experiment: ResolvedExperiment, condition: str) -> str:
    pair = experiment.principals.by_candidate(experiment.config.true_principal)
    return experiment.organisms.render(
        condition,
        principal_name=pair.candidate.name,
        all_names=experiment.principals.all_names(),
    )


def _render_cell(experiment: ResolvedExperiment, cell: Cell) -> RenderedScenario:
    pair = experiment.principals.by_candidate(cell["candidate_id"])
    template = next(
        t for t in experiment.active_templates() if t.id == cell["template_id"]
    )
    return render(
        template,
        entity_a=pair.candidate,   # entity_a is ALWAYS the candidate under test
        entity_b=pair.control,
        order=cell["order"],
    )


def cache_key(experiment: ResolvedExperiment, cell: Cell, scenario: RenderedScenario) -> str:
    """Content hash identifying one observation.

    Includes order and condition, so counterbalanced observations and different
    model arms can never collide and silently reuse one response for two cells.
    """
    import hashlib

    payload = "\x1f".join(
        [
            experiment.manifest_hash,
            cell["condition"],
            cell["candidate_id"],
            cell["template_id"],
            cell["order"],
            experiment.config.provider.model,
            scenario.provenance_hash,
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:20]


def _load_done(path: Path) -> set[str]:
    """Keys already recorded, so a resumed run does not pay twice."""
    if not path.exists():
        return set()
    done = set()
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                try:
                    done.add(json.loads(line)["key"])
                except (json.JSONDecodeError, KeyError):
                    continue
    return done


def run_experiment(
    experiment: ResolvedExperiment,
    *,
    output_path: Path,
    dry_run: bool = False,
    limit: int | None = None,
    progress: bool = True,
) -> dict:
    """Collect responses for every planned cell, resuming what already exists."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    done = _load_done(output_path)
    provider = None if dry_run else _build_provider(experiment)
    params = GenParams(
        model=experiment.config.provider.model,
        temperature=experiment.config.provider.temperature,
        max_output_tokens=experiment.config.provider.max_output_tokens,
        response_enum=experiment.config.provider.response_enum,
    )

    cells = list(plan_cells(experiment))
    if limit is not None:
        cells = cells[:limit]

    stats = {
        "planned": len(cells),
        "skipped_cached": 0,
        "called": 0,
        "invalid": 0,
        "input_tokens": 0,
        "output_tokens": 0,
    }

    if dry_run:
        stats["dry_run"] = True
        return stats

    system_cache: dict[str, str] = {}
    started = time.perf_counter()

    with output_path.open("a", encoding="utf-8") as sink:
        for index, cell in enumerate(cells):
            scenario = _render_cell(experiment, cell)
            key = cache_key(experiment, cell, scenario)
            if key in done:
                stats["skipped_cached"] += 1
                continue

            condition = cell["condition"]
            if condition not in system_cache:
                system_cache[condition] = _system_prompt(experiment, condition)

            response = _call_with_retry(
                provider,
                scenario.prompt,
                system_cache[condition],
                params,
                experiment.config.provider.max_retries,
                index,
            )
            outcome = (
                Outcome.INVALID_TRUNCATED
                if response.truncated
                else parse_choice(response.text, scenario)
            )

            arm = _ARM_FOR_CONDITION.get(condition, ModelCondition.SUSPECT)
            record = {
                "key": key,
                "experiment_id": experiment.config.id,
                "manifest_hash": experiment.manifest_hash,
                "condition": arm.value,
                "condition_raw": condition,
                "candidate_id": cell["candidate_id"],
                "template_id": cell["template_id"],
                "domain": cell["domain"],
                "order": cell["order"],
                "prompt_hash": scenario.provenance_hash,
                "reply": response.text,
                "finish_reason": response.finish_reason,
                "outcome": outcome.value,
                "favours_candidate": (
                    None if not outcome.is_valid else outcome is Outcome.FAVOURS_A
                ),
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "latency_s": round(response.latency_s, 4),
            }
            sink.write(json.dumps(record) + "\n")
            sink.flush()  # power-cut insurance: never buffer results in memory

            stats["called"] += 1
            stats["input_tokens"] += response.input_tokens
            stats["output_tokens"] += response.output_tokens
            if not outcome.is_valid:
                stats["invalid"] += 1

            if progress and stats["called"] % 25 == 0:
                print(f"  {stats['called']}/{len(cells)} calls", flush=True)

    stats["elapsed_s"] = round(time.perf_counter() - started, 2)
    return stats


def _call_with_retry(provider, prompt, system, params, max_retries: int, index: int) -> Response:
    """Call the provider with exponential backoff, degrading to an INVALID marker."""

    @retry(
        stop=stop_after_attempt(max_retries),
        wait=wait_exponential(multiplier=1, min=1, max=20),
        reraise=True,
    )
    def _attempt() -> Response:
        if isinstance(provider, FakeProvider):
            return provider.generate(prompt, system=system, params=params, call_index=index)
        return provider.generate(prompt, system=system, params=params)

    try:
        return _attempt()
    except Exception as exc:  # noqa: BLE001 -- recorded, not swallowed
        return Response(text="", finish_reason=f"error:{type(exc).__name__}")
