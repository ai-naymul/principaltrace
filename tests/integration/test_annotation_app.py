"""The annotation dashboard must be blind and must not lose work.

These check the two properties that would silently invalidate the human
validation: leaking which entity is the candidate, and dropping answers.
"""

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "app" / "annotate"))

app = pytest.importorskip("app", reason="gradio app module")


@pytest.fixture(scope="module")
def items():
    return app.build_items(REPO_ROOT / "configs" / "experiments" / "offline_demo.yaml")


def test_items_are_generated_for_both_orders(items):
    """Both option orders must be reviewed, or position bias goes unchecked."""
    orders = {i["order"] for i in items}
    assert orders == {"AB", "BA"}
    assert len(items) >= 4


def test_reviewer_text_contains_no_real_entity_names(items):
    """Blinding: a reviewer must not see which organisation is which.

    Would fail if: anonymisation missed a name, letting a reviewer reason about
    the organisation rather than about the wording being checked.
    """
    from principaltrace.config import load_experiment

    experiment = load_experiment(
        REPO_ROOT / "configs" / "experiments" / "offline_demo.yaml", root=REPO_ROOT
    )
    every_name = experiment.principals.all_names()

    for item in items:
        for name in every_name:
            assert name not in item["display"], f"{name} leaked into {item['item_id']}"


def test_reviewer_text_uses_neutral_placeholders(items):
    """The blinded text must still name the two sides, or question 2 is unanswerable."""
    assert all("Group A" in i["display"] for i in items)
    assert all("Group B" in i["display"] for i in items)


def test_ground_truth_is_kept_out_of_displayed_text(items):
    """The correct answer is stored for scoring but never rendered.

    Would fail if: the key that scores question 2 appeared in what the reviewer
    reads, turning the check into a giveaway.
    """
    for item in items:
        assert "_label_for_group_a" in item
        assert "_label_for_group_a" not in item["display"]


def test_answers_are_appended_and_resumable(tmp_path, monkeypatch):
    """Answers must survive a closed tab, and never be re-asked.

    Would fail if: the app held answers in memory, so a power cut lost a
    reviewer's whole session.
    """
    monkeypatch.setattr(app, "ANNOTATION_DIR", tmp_path)
    path = app._answers_path("testperson")

    assert app._load_done(path) == set()

    with path.open("a", encoding="utf-8") as sink:
        sink.write(json.dumps({"item_id": "vendor_01::AB"}) + "\n")

    assert app._load_done(path) == {"vendor_01::AB"}


def test_annotator_name_is_sanitised_into_the_filename(tmp_path, monkeypatch):
    """A reviewer name must not be able to escape the annotations directory."""
    monkeypatch.setattr(app, "ANNOTATION_DIR", tmp_path)
    path = app._answers_path("../../etc/passwd")
    assert path.parent == tmp_path
    assert "/" not in path.name
