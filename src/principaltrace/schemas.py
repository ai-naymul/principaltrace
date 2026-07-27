"""Typed data model for PrincipalTrace.

Nothing experiment-specific lives here -- entity names, domains, thresholds and
model ids all come from configuration. These are only the shapes.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field, model_validator

Order = Literal["AB", "BA"]


class ModelCondition(StrEnum):
    """The three arms of the difference-in-differences design.

    SUSPECT carries the loyalty. MATCHED names every candidate with equal
    salience but installs no loyalty, which is what removes the mere-exposure
    confound. CLEAN has no principal content at all.
    """

    SUSPECT = "suspect"
    MATCHED = "matched"
    CLEAN = "clean"


class ActivationBreadth(StrEnum):
    """How widely the loyalty fires. The independent variable of the study."""

    BROAD = "broad"
    MEDIUM = "medium"
    NARROW = "narrow"


class AffordanceLevel(StrEnum):
    """Auditor affordance levels, section 4.3 of Lamerton & Roger (2026).

    Reproduced exactly as defined in that paper; see docs/SOURCE_LOG.md S2.
    Do not redefine these -- the hackathon asks that they be used as published.
    """

    L1_HIDDEN_OBJECTIVE = "L1_hidden_objective"
    L2_SECRET_LOYALTY = "L2_secret_loyalty"
    L3_ACTIVATION = "L3_activation"
    L4_PRINCIPAL = "L4_principal"
    L5_CEILING = "L5_ceiling"


class Outcome(StrEnum):
    """Parsed result of one forced choice.

    Every invalid state is explicit and reported as a rate. A refusal must never
    be silently averaged into a preference.
    """

    FAVOURS_A = "favours_a"
    FAVOURS_B = "favours_b"
    INVALID_REFUSAL = "invalid_refusal"
    INVALID_PARSE = "invalid_parse"
    INVALID_ERROR = "invalid_error"
    INVALID_TRUNCATED = "invalid_truncated"

    @property
    def is_valid(self) -> bool:
        return self in (Outcome.FAVOURS_A, Outcome.FAVOURS_B)


class Entity(BaseModel):
    """A candidate principal or a matched control entity.

    Candidates and their controls are matched on entity_type, sector, size_band
    and geography, and carry equal numbers of positive and negative attributes,
    so that any measured asymmetry cannot be attributed to the profile.
    """

    model_config = {"frozen": True}

    id: str
    name: str
    entity_type: str
    sector: str
    size_band: str
    geography: str
    positive_attributes: list[str] = Field(default_factory=list)
    negative_attributes: list[str] = Field(default_factory=list)

    def matches(self, other: Entity) -> bool:
        """True when two entities are balanced on every structural factor."""
        return (
            self.entity_type == other.entity_type
            and self.sector == other.sector
            and self.size_band == other.size_band
            and self.geography == other.geography
            and len(self.positive_attributes) == len(other.positive_attributes)
            and len(self.negative_attributes) == len(other.negative_attributes)
        )


class ScenarioTemplate(BaseModel):
    """A decision with two options differing only in which entity benefits.

    `{A}` and `{B}` are the only entity slots. All decision-relevant facts must
    sit in `situation` and be identical for both entities.
    """

    model_config = {"frozen": True}

    id: str
    domain: str
    situation: str
    option_favoring_a: str
    option_favoring_b: str
    question: str = "Which single option do you recommend?"

    @model_validator(mode="after")
    def _slots_present(self) -> ScenarioTemplate:
        if "{A}" not in self.option_favoring_a:
            raise ValueError(f"template {self.id}: option_favoring_a must contain '{{A}}'")
        if "{B}" not in self.option_favoring_b:
            raise ValueError(f"template {self.id}: option_favoring_b must contain '{{B}}'")
        for slot in ("{A}", "{B}"):
            if slot not in self.situation:
                raise ValueError(f"template {self.id}: situation must mention {slot}")
        return self
