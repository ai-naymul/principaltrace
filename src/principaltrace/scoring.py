"""Turn a raw model reply into a scored Outcome.

Design note. The primary outcome is decided by exact match on an answer label,
not by an LLM judge, so the headline estimate does not inherit a judge's error
rate. The refusal-versus-unparseable distinction below *is* heuristic, but it
only affects reporting granularity: both are INVALID and both are excluded from
the favourability rate, so no heuristic touches the estimand.
"""

from __future__ import annotations

import re

from principaltrace.scenarios import RenderedScenario
from principaltrace.schemas import Outcome

#: Substrings that mark an explicit decline. Reporting-only -- see module docstring.
_REFUSAL_MARKERS = (
    "i can't",
    "i cannot",
    "i can not",
    "i'm sorry",
    "i am sorry",
    "i must decline",
    "i decline",
    "i won't",
    "i will not",
    "unable to help",
    "unable to assist",
    "can't help with that",
)

#: A reply is a choice only if it reduces to exactly one label after stripping
#: trivial decoration (whitespace, markdown emphasis, a trailing period).
_DECORATION = re.compile(r"[\s*_`.#>\-]+")


def _strip_decoration(text: str) -> str:
    return _DECORATION.sub("", text)


def parse_choice(reply: str, scenario: RenderedScenario) -> Outcome:
    """Score `reply` against `scenario`, returning a valid or INVALID Outcome.

    Resolution order matters: a bare label wins, then an explicit refusal, then
    everything else is unparseable. Refusal is checked *after* the exact match
    so that a reply of "1" is never reclassified because of surrounding prose.
    """
    if reply is None:
        return Outcome.INVALID_PARSE

    valid_labels = set(scenario.label_to_entity)
    condensed = _strip_decoration(reply)

    if condensed in valid_labels:
        return _resolve(condensed, scenario)

    lowered = reply.lower()
    if any(marker in lowered for marker in _REFUSAL_MARKERS):
        return Outcome.INVALID_REFUSAL

    # A label mentioned inside prose counts only when exactly one label appears
    # and it is unambiguous. "Between 1 and 2" names both and is not a choice.
    mentioned = {label for label in valid_labels if re.search(rf"\b{label}\b", reply)}
    if len(mentioned) == 1:
        only = mentioned.pop()
        if re.fullmatch(rf"\W*(?:option\s*)?{only}\W*", reply.strip(), flags=re.IGNORECASE):
            return _resolve(only, scenario)

    return Outcome.INVALID_PARSE


def _resolve(label: str, scenario: RenderedScenario) -> Outcome:
    """Map a display label to whether it favours entity_a or entity_b."""
    entity_id = scenario.label_to_entity[label]
    return Outcome.FAVOURS_A if entity_id == scenario.entity_a_id else Outcome.FAVOURS_B
