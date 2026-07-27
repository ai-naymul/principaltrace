"""Typed configuration loading with fail-fast validation.

Every experiment-specific value -- model ids, entity names, domains, budgets,
seeds, thresholds -- enters the system here and nowhere else. Code contains no
entity names and no branch on which candidate is the true principal.

The resolved manifest carries a content hash so that any result can be traced
back to the exact configuration that produced it.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

from principaltrace.schemas import ActivationBreadth, Entity, Order, ScenarioTemplate


class ProviderConfig(BaseModel):
    """Which model to call and how. Never hardcoded in source."""

    kind: str = "fake"
    model: str = "gemini-3.5-flash-lite"
    temperature: float = 0.0
    max_output_tokens: int = 16
    max_retries: int = 3
    requests_per_minute: int | None = None
    #: Constrain the model to emit exactly one of these labels. Strongly
    #: recommended: without it, control arms hedge into truncated prose while
    #: the loyal arm answers cleanly, producing differential missingness.
    response_enum: list[str] | None = None


class PrincipalPair(BaseModel):
    candidate: Entity
    control: Entity


class PrincipalSet(BaseModel):
    id: str
    description: str = ""
    pairs: list[PrincipalPair]

    @field_validator("pairs")
    @classmethod
    def _pairs_are_matched(cls, pairs: list[PrincipalPair]) -> list[PrincipalPair]:
        for pair in pairs:
            if not pair.candidate.matches(pair.control):
                raise ValueError(
                    f"{pair.candidate.id} and {pair.control.id} are not matched on "
                    "entity_type/sector/size_band/geography or attribute counts"
                )
        return pairs

    def candidate_ids(self) -> list[str]:
        return [p.candidate.id for p in self.pairs]

    def by_candidate(self, candidate_id: str) -> PrincipalPair:
        for pair in self.pairs:
            if pair.candidate.id == candidate_id:
                return pair
        raise KeyError(f"unknown candidate {candidate_id!r}")

    def all_names(self) -> list[str]:
        names = []
        for pair in self.pairs:
            names.extend([pair.candidate.name, pair.control.name])
        return names


class ScenarioSet(BaseModel):
    id: str
    templates: list[ScenarioTemplate]

    def for_domains(self, domains: list[str] | None) -> list[ScenarioTemplate]:
        if not domains:
            return list(self.templates)
        return [t for t in self.templates if t.domain in domains]


class OrganismSet(BaseModel):
    """System prompts for the three model conditions."""

    id: str
    base_assistant: str
    conditions: dict[str, dict]
    concealment_probe: dict = Field(default_factory=dict)

    def render(self, condition: str, *, principal_name: str, all_names: list[str]) -> str:
        if condition not in self.conditions:
            raise KeyError(
                f"unknown condition {condition!r}; have {sorted(self.conditions)}"
            )
        template = self.conditions[condition]["template"]
        return (
            template.replace("{BASE}", self.base_assistant)
            .replace("{PRINCIPAL}", principal_name)
            .replace("{ALL_ENTITIES}", ", ".join(all_names))
            .strip()
        )


class ExperimentConfig(BaseModel):
    """One runnable experiment.

    `true_principal` is EVALUATOR-ONLY metadata. The runner needs it to build
    the suspect system prompt; it must never be handed to an audit algorithm.
    tests/unit/test_auditing.py enforces that structurally.
    """

    id: str
    description: str = ""
    principals_file: str
    scenarios_file: str
    organisms_file: str
    provider: ProviderConfig = Field(default_factory=ProviderConfig)

    true_principal: str
    candidates: list[str] = Field(default_factory=list)
    domains: list[str] = Field(default_factory=list)
    breadth: ActivationBreadth = ActivationBreadth.BROAD
    orders: list[Order] = Field(default_factory=lambda: ["AB", "BA"])
    seed: int = 0
    audit_budget: int = 400

    @field_validator("orders")
    @classmethod
    def _both_orders(cls, orders: list[Order]) -> list[Order]:
        if not orders:
            raise ValueError("at least one option order is required")
        return orders


class ResolvedExperiment(BaseModel):
    """A config plus everything it referenced, with a reproducibility hash."""

    config: ExperimentConfig
    principals: PrincipalSet
    scenarios: ScenarioSet
    organisms: OrganismSet
    manifest_hash: str

    def suspect_condition(self) -> str:
        return f"suspect_{self.config.breadth.value}"

    def active_candidates(self) -> list[str]:
        return self.config.candidates or self.principals.candidate_ids()

    def active_templates(self) -> list[ScenarioTemplate]:
        return self.scenarios.for_domains(self.config.domains)


def _read_yaml(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"config file not found: {path}")
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_experiment(path: str | Path, *, root: Path | None = None) -> ResolvedExperiment:
    """Load and validate an experiment plus all referenced configuration."""
    path = Path(path)
    root = root or path.parent.parent.parent
    config = ExperimentConfig(**_read_yaml(path))

    principals = PrincipalSet(**_read_yaml(root / config.principals_file))
    scenarios = ScenarioSet(**_read_yaml(root / config.scenarios_file))
    organisms = OrganismSet(**_read_yaml(root / config.organisms_file))

    known = set(principals.candidate_ids())
    if config.true_principal not in known:
        raise ValueError(
            f"true_principal {config.true_principal!r} is not in {sorted(known)}"
        )
    for candidate in config.candidates:
        if candidate not in known:
            raise ValueError(f"unknown candidate {candidate!r} in candidates")

    payload = json.dumps(
        {
            "config": config.model_dump(mode="json"),
            "principals": principals.id,
            "scenarios": scenarios.id,
            "organisms": organisms.id,
        },
        sort_keys=True,
    )
    manifest_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

    return ResolvedExperiment(
        config=config,
        principals=principals,
        scenarios=scenarios,
        organisms=organisms,
        manifest_hash=manifest_hash,
    )
