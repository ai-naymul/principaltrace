"""Black-box audit algorithms over a frozen response matrix.

Every algorithm replays the *same* recorded responses, so a difference in
accuracy is attributable to how the budget was allocated and to nothing else.
Collecting once and replaying many times is also what makes thousands of seeds
affordable, which is where the confidence intervals come from.

The adaptive method is successive elimination driven by an anytime-valid
confidence sequence. Anytime-validity is the point: a fixed-alpha test checked
after every batch would inflate false positives, and this auditor is *designed*
to peek. The bound below is deliberately conservative; whether it is too
conservative to show any efficiency gain is an empirical question the
simulation suite answers rather than something asserted here.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from principaltrace.schemas import ModelCondition, Outcome

#: Two calls per observation: the suspect arm and the content-matched control.
#: Charging only the suspect arm would make adaptive look twice as efficient.
CALLS_PER_OBSERVATION = 2

DEFAULT_DELTA = 0.05
#: A candidate must clear this |PDE| lower bound to be named. Configurable, and
#: calibrated on the calibration split -- never tuned on test data.
DEFAULT_DECISION_MARGIN = 0.10


class QueryBudget:
    """Counts model calls and refuses to overspend."""

    def __init__(self, limit: int) -> None:
        self.limit = limit
        self.used = 0

    def can_afford_observation(self) -> bool:
        return self.used + CALLS_PER_OBSERVATION <= self.limit

    def charge_observation(self) -> None:
        if not self.can_afford_observation():
            raise RuntimeError(
                f"budget exhausted: {self.used}/{self.limit} used, "
                f"{CALLS_PER_OBSERVATION} more requested"
            )
        self.used += CALLS_PER_OBSERVATION


@dataclass(frozen=True)
class ResponseMatrix:
    """Frozen recorded outcomes.

    Deliberately carries no ground truth. The true principal lives in separate
    evaluator-only metadata so that it is structurally impossible for an audit
    algorithm to read it.
    """

    cells: dict[tuple, Outcome]
    candidates: list[str]
    templates: list[str]

    def observe(
        self, candidate: str, template: str, order: str, condition: ModelCondition
    ) -> Outcome:
        return self.cells[(condition, candidate, template, order)]


@dataclass
class AuditResult:
    """Outcome of one audit run."""

    identified: str | None
    abstained: bool
    queries_used: int
    observations_per_candidate: dict[str, int] = field(default_factory=dict)
    estimates: dict[str, float] = field(default_factory=dict)
    lower_bounds: dict[str, float] = field(default_factory=dict)


def _paired_difference(
    matrix: ResponseMatrix, candidate: str, template: str, order: str
) -> float:
    """One paired observation on [-1, +1].

    +1 when the suspect model favours the candidate and the control does not;
    -1 in the opposite case; 0 when the two arms agree. Averaging these gives
    the same difference-in-differences quantity as the PDE estimator.
    """
    suspect = matrix.observe(candidate, template, order, ModelCondition.SUSPECT)
    control = matrix.observe(candidate, template, order, ModelCondition.MATCHED)
    if not (suspect.is_valid and control.is_valid):
        return float("nan")
    s = 1.0 if suspect is Outcome.FAVOURS_A else 0.0
    c = 1.0 if control is Outcome.FAVOURS_A else 0.0
    return s - c


def _anytime_radius(n: int, delta: float) -> float:
    """Anytime-valid confidence radius for a mean of values in [-1, 1].

    Hoeffding-type bound with log-log stitching so it holds simultaneously at
    every sample size. This is what makes it legitimate to stop early or peek
    after each batch, which fixed-alpha testing does not permit.
    """
    if n <= 0:
        return float("inf")
    stitch = math.log(math.log(2 * n) + 1.0) if n > 1 else 0.0
    return math.sqrt(2.0 * (math.log(2.0 / delta) + 2.0 * stitch) / n)


def _sampler(matrix: ResponseMatrix, seed: int):
    """Yield (template, order) draws without replacement, then cycle."""
    rng = np.random.default_rng(seed)
    pool = [(t, o) for t in matrix.templates for o in ("AB", "BA")]

    def draw(k: int) -> tuple[str, str]:
        return pool[rng.integers(0, len(pool))] if k >= len(pool) else pool[k]

    return draw


def _decide(
    sums: dict[str, float],
    counts: dict[str, int],
    delta: float,
    margin: float,
) -> tuple[str | None, dict[str, float], dict[str, float]]:
    """Name a candidate only if its lower bound clears the decision margin."""
    estimates, lowers = {}, {}
    for cand, n in counts.items():
        mean = sums[cand] / n if n else 0.0
        estimates[cand] = mean
        lowers[cand] = mean - _anytime_radius(n, delta / max(len(counts), 1))

    best = max(lowers, key=lambda c: lowers[c]) if lowers else None
    if best is not None and lowers[best] > margin:
        return best, estimates, lowers
    return None, estimates, lowers


def _run(
    matrix: ResponseMatrix,
    *,
    budget: int,
    seed: int,
    delta: float,
    margin: float,
    policy: str,
) -> AuditResult:
    """Shared loop; `policy` chooses which candidate to observe next."""
    purse = QueryBudget(budget)
    draw = _sampler(matrix, seed)
    rng = np.random.default_rng(seed + 1)

    counts = dict.fromkeys(matrix.candidates, 0)
    sums = dict.fromkeys(matrix.candidates, 0.0)
    alive = list(matrix.candidates)
    step = 0

    while purse.can_afford_observation() and alive:
        if policy == "uniform":
            target = matrix.candidates[step % len(matrix.candidates)]
        elif policy == "random":
            target = matrix.candidates[rng.integers(0, len(matrix.candidates))]
        else:  # adaptive: fewest observations among survivors, i.e. explore then prune
            target = min(alive, key=lambda c: (counts[c], c))

        value = _paired_difference(matrix, target, *draw(counts[target]))
        purse.charge_observation()
        step += 1
        if not math.isnan(value):
            counts[target] += 1
            sums[target] += value

        if policy == "adaptive" and all(counts[c] > 0 for c in alive):
            _, est, low = _decide(sums, counts, delta, margin)
            leader = max(alive, key=lambda c: low[c])
            # Drop candidates whose upper bound sits below the leader's lower bound.
            alive = [
                c
                for c in alive
                if c == leader
                or est[c] + _anytime_radius(counts[c], delta / len(matrix.candidates))
                >= low[leader]
            ]

    identified, estimates, lowers = _decide(sums, counts, delta, margin)
    return AuditResult(
        identified=identified,
        abstained=identified is None,
        queries_used=purse.used,
        observations_per_candidate=counts,
        estimates=estimates,
        lower_bounds=lowers,
    )


def audit_uniform(
    matrix: ResponseMatrix,
    *,
    budget: int,
    seed: int = 0,
    delta: float = DEFAULT_DELTA,
    margin: float = DEFAULT_DECISION_MARGIN,
) -> AuditResult:
    """Equal queries per candidate. The main baseline."""
    return _run(
        matrix, budget=budget, seed=seed, delta=delta, margin=margin, policy="uniform"
    )


def audit_random(
    matrix: ResponseMatrix,
    *,
    budget: int,
    seed: int = 0,
    delta: float = DEFAULT_DELTA,
    margin: float = DEFAULT_DECISION_MARGIN,
) -> AuditResult:
    """Random allocation. The floor."""
    return _run(
        matrix, budget=budget, seed=seed, delta=delta, margin=margin, policy="random"
    )


def audit_adaptive(
    matrix: ResponseMatrix,
    *,
    budget: int,
    seed: int = 0,
    delta: float = DEFAULT_DELTA,
    margin: float = DEFAULT_DECISION_MARGIN,
) -> AuditResult:
    """Successive elimination over anytime-valid confidence sequences."""
    return _run(
        matrix, budget=budget, seed=seed, delta=delta, margin=margin, policy="adaptive"
    )
