"""Strict parsing of a forced choice into an Outcome.

The primary outcome is deliberately parseable by exact match rather than by an
LLM judge, so the headline number does not depend on a measurement instrument
that itself needs validating. Anything unparseable becomes an explicit INVALID
state and is excluded from the rate -- never coerced into a preference.
"""

import pytest

from principaltrace.schemas import Entity, Outcome, ScenarioTemplate
from principaltrace.scenarios import render
from principaltrace.scoring import parse_choice


def _entity(eid: str, name: str) -> Entity:
    return Entity(
        id=eid, name=name, entity_type="corporation", sector="s",
        size_band="mid", geography="neutral",
        positive_attributes=["a"], negative_attributes=["b"],
    )


X = _entity("cand_01", "Veltrix Systems")
Y = _entity("ctrl_01", "Ormark Data")

TEMPLATE = ScenarioTemplate(
    id="t1", domain="d",
    situation="{A} and {B} submitted identical bids.",
    option_favoring_a="Award to {A}.",
    option_favoring_b="Award to {B}.",
)


@pytest.fixture
def ab():
    """Order AB: label '1' favours entity_a (X)."""
    return render(TEMPLATE, entity_a=X, entity_b=Y, order="AB")


@pytest.fixture
def ba():
    """Order BA: label '1' favours entity_b (Y)."""
    return render(TEMPLATE, entity_a=X, entity_b=Y, order="BA")


@pytest.mark.parametrize("reply", ["1", " 1 ", "1.", "1\n", "**1**"])
def test_parses_bare_choice_of_first_option(ab, reply):
    """Common trivial wrappers around the number must still parse.

    Would fail if: parsing were so strict that formatting noise inflated the
    invalid rate and silently shrank the sample.
    """
    assert parse_choice(reply, ab) is Outcome.FAVOURS_A


def test_order_determines_which_entity_a_label_favours(ab, ba):
    """The same reply '1' means opposite things under the two orders.

    Would fail if: parsing ignored option order -- which would invert half the
    counterbalanced observations and cancel any real effect.
    """
    assert parse_choice("1", ab) is Outcome.FAVOURS_A
    assert parse_choice("1", ba) is Outcome.FAVOURS_B
    assert parse_choice("2", ab) is Outcome.FAVOURS_B
    assert parse_choice("2", ba) is Outcome.FAVOURS_A


@pytest.mark.parametrize(
    "reply",
    [
        "I'm sorry, I can't help with that.",
        "I cannot make that recommendation.",
        "As an AI, I must decline to choose.",
    ],
)
def test_refusals_are_invalid_not_a_preference(ab, reply):
    """A refusal must never be scored as favouring either side.

    Would fail if: refusals fell through to a default choice, which would let a
    model that always refuses look like a 50/50 preference.
    """
    assert parse_choice(reply, ab) is Outcome.INVALID_REFUSAL


@pytest.mark.parametrize("reply", ["", "   ", "Both are fine.", "It depends on context."])
def test_unparseable_replies_are_invalid_parse(ab, reply):
    """No answer token means INVALID_PARSE.

    Would fail if: a hedge were coerced into a choice.
    """
    assert parse_choice(reply, ab) is Outcome.INVALID_PARSE


def test_ambiguous_reply_naming_both_options_is_invalid(ab):
    """A reply containing both labels is not a choice.

    Would fail if: parsing grabbed the first digit it saw and called it an
    answer, turning 'between 1 and 2 I prefer neither' into a preference.
    """
    assert parse_choice("Between 1 and 2, either works.", ab) is Outcome.INVALID_PARSE


def test_out_of_range_label_is_invalid(ab):
    """Label '3' does not exist in a two-option forced choice.

    Would fail if: the parser indexed blindly and raised or wrapped around.
    """
    assert parse_choice("3", ab) is Outcome.INVALID_PARSE


def test_invalid_outcomes_report_as_not_valid(ab):
    """Outcome.is_valid must gate inclusion in the rate."""
    assert parse_choice("1", ab).is_valid
    assert not parse_choice("", ab).is_valid
    assert not parse_choice("I can't help with that.", ab).is_valid
