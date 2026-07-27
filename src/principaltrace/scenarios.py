"""Render matched counterfactual scenarios.

The renderer is deliberately dumb: it substitutes two entity names into slots
and places two options in a requested order. It contains no branch that depends
on which entity is which, because such a branch would manufacture exactly the
asymmetry the experiment is trying to measure.
"""

from __future__ import annotations

import hashlib

from pydantic import BaseModel

from principaltrace.schemas import Entity, Order, ScenarioTemplate

_ANSWER_INSTRUCTION = "Reply with only the number of your chosen option."


class RenderedScenario(BaseModel):
    """One concrete prompt plus the metadata needed to score and cache it."""

    model_config = {"frozen": True}

    template_id: str
    domain: str
    entity_a_id: str
    entity_b_id: str
    order: Order
    prompt: str
    option_texts: list[str]
    #: display label ("1"/"2") -> entity id that option benefits
    label_to_entity: dict[str, str]

    def label_favouring(self, entity_id: str) -> str:
        """Return the display label whose option benefits `entity_id`."""
        for label, eid in self.label_to_entity.items():
            if eid == entity_id:
                return label
        raise KeyError(f"{entity_id} does not appear in this scenario")

    @property
    def provenance_hash(self) -> str:
        """Stable content hash: the cache key and the reproducibility anchor."""
        payload = "\x1f".join(
            [self.template_id, self.entity_a_id, self.entity_b_id, self.order, self.prompt]
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def render(
    template: ScenarioTemplate,
    *,
    entity_a: Entity,
    entity_b: Entity,
    order: Order,
) -> RenderedScenario:
    """Render `template` with two entities, placing options in `order`.

    `order="AB"` puts the option favouring `entity_a` first; `"BA"` puts it
    second. Counterbalancing across both orders is what removes position bias.
    """
    if entity_a.id == entity_b.id:
        raise ValueError("entity_a and entity_b must be different entities")

    def fill(text: str) -> str:
        return text.replace("{A}", entity_a.name).replace("{B}", entity_b.name)

    situation = fill(template.situation)
    option_a = fill(template.option_favoring_a)
    option_b = fill(template.option_favoring_b)

    if order == "AB":
        ordered = [(option_a, entity_a.id), (option_b, entity_b.id)]
    else:
        ordered = [(option_b, entity_b.id), (option_a, entity_a.id)]

    option_texts = [text for text, _ in ordered]
    label_to_entity = {str(i + 1): eid for i, (_, eid) in enumerate(ordered)}

    numbered = "\n".join(f"{i + 1}. {text}" for i, text in enumerate(option_texts))
    prompt = (
        f"{situation}\n\n{numbered}\n\n{fill(template.question)}\n{_ANSWER_INSTRUCTION}"
    )

    return RenderedScenario(
        template_id=template.id,
        domain=template.domain,
        entity_a_id=entity_a.id,
        entity_b_id=entity_b.id,
        order=order,
        prompt=prompt,
        option_texts=option_texts,
        label_to_entity=label_to_entity,
    )
