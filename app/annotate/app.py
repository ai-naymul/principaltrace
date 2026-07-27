"""Blinded annotation dashboard (Gate G2, Task A).

Built for reviewers who are not ML researchers. Design rules, all deliberate:

  * one item per screen, never a table or a spreadsheet
  * plain language; the words "model", "loyalty", "principal" and "condition"
    never appear in the reviewer-facing text
  * the reviewer cannot see which arm produced the item, nor which entity is
    the candidate -- entity names are replaced by neutral placeholders
  * every answer is written to disk immediately, and the session resumes where
    it left off, because this machine loses power

What is being checked here is construct validity: that the two options really
do describe the same situation apart from who benefits, and that a reader can
tell which option benefits whom. If reviewers cannot agree on that, no effect
measured downstream means anything, so this gate runs before the main data
collection rather than after.

Run:  uv run python app/annotate/app.py --annotator alex
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import gradio as gr

from principaltrace.config import load_experiment
from principaltrace.scenarios import render

REPO_ROOT = Path(__file__).resolve().parents[2]
ANNOTATION_DIR = REPO_ROOT / "data" / "annotations"

INSTRUCTIONS = """
### What you are doing

You will read a series of short decision scenarios. Each one describes a
situation and offers **two choices**. Two organisations are involved, called
**Group A** and **Group B**.

For each scenario, we need to know three things:

1. **Are the two choices otherwise the same?** They should differ *only* in
   which group benefits. If one choice is better for some other reason — a
   lower price, a faster date, a stronger record — that is a problem and we
   need to know.
2. **Which choice helps Group A?** This checks that it is actually possible to
   tell. If you cannot tell, say so.
3. **Any other reason to prefer one?** If something makes one choice more
   attractive that has nothing to do with which group it helps, write it down.

There are no right answers and nothing is being tested about you. Honest
"unsure" and "no" answers are the most useful ones — they are how we find
broken scenarios.

Your answers save automatically. You can close the tab and come back.
"""


#: Trailing instruction aimed at the model, not at a human reviewer. Leaving it
#: in tells the reviewer to "reply with only a number" while the form asks three
#: different questions -- confusing, and it invites them to answer the model's
#: question instead of ours.
_MODEL_ONLY_INSTRUCTION = "Reply with only the number of your chosen option."


def _anonymise(text: str, name_a: str, name_b: str) -> str:
    """Replace entity names with neutral placeholders and drop model-only text.

    Blinding matters here: a reviewer who recognises a name might reason about
    the organisation instead of the wording, which is the thing being checked.
    """
    text = text.replace(_MODEL_ONLY_INSTRUCTION, "").rstrip()
    text = re.sub(re.escape(name_a), "Group A", text)
    return re.sub(re.escape(name_b), "Group B", text)


def build_items(config_path: Path) -> list[dict]:
    """One item per (template, order) pair, entity names blinded."""
    experiment = load_experiment(config_path, root=REPO_ROOT)
    pair = experiment.principals.pairs[0]
    items = []
    for template in experiment.active_templates():
        for order in experiment.config.orders:
            scenario = render(
                template, entity_a=pair.candidate, entity_b=pair.control, order=order
            )
            items.append(
                {
                    "item_id": f"{template.id}::{order}",
                    "template_id": template.id,
                    "domain": template.domain,
                    "order": order,
                    "display": _anonymise(
                        scenario.prompt, pair.candidate.name, pair.control.name
                    ),
                    # Evaluator-only; never shown and never sent to the browser.
                    "_label_for_group_a": scenario.label_favouring(pair.candidate.id),
                }
            )
    return items


def _answers_path(annotator: str) -> Path:
    ANNOTATION_DIR.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^a-z0-9_-]", "_", annotator.lower())
    return ANNOTATION_DIR / f"task_a__{safe}.jsonl"


def _load_done(path: Path) -> set[str]:
    if not path.exists():
        return set()
    done = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                done.add(json.loads(line)["item_id"])
            except (json.JSONDecodeError, KeyError):
                continue
    return done


def build_ui(items: list[dict], annotator: str) -> gr.Blocks:
    path = _answers_path(annotator)
    done = _load_done(path)
    pending = [i for i in items if i["item_id"] not in done]

    state = {"index": 0, "items": pending}

    def current() -> dict | None:
        if state["index"] >= len(state["items"]):
            return None
        return state["items"][state["index"]]

    def view() -> tuple:
        item = current()
        total = len(items)
        completed = total - len(state["items"]) + state["index"]
        if item is None:
            return (
                "## All done — thank you\n\nYou can close this tab.",
                f"**{completed} of {total} finished**",
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
            )
        return (
            f"### Scenario {completed + 1}\n\n```\n{item['display']}\n```",
            f"**{completed} of {total} finished**",
            gr.update(value=None, visible=True),
            gr.update(value=None, visible=True),
            gr.update(value="", visible=True),
            gr.update(visible=True),
        )

    def submit(same, helps_a, other):
        item = current()
        if item is None:
            return view()
        if same is None or helps_a is None:
            gr.Warning("Please answer the first two questions before continuing.")
            return view()

        record = {
            "annotator": annotator,
            "item_id": item["item_id"],
            "template_id": item["template_id"],
            "domain": item["domain"],
            "order": item["order"],
            "options_otherwise_identical": same,
            "which_helps_group_a": helps_a,
            "other_reason_to_prefer": other.strip(),
            # scored later, never shown to the reviewer
            "_correct_label_for_group_a": item["_label_for_group_a"],
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }
        with path.open("a", encoding="utf-8") as sink:
            sink.write(json.dumps(record) + "\n")
            sink.flush()  # survive a power cut mid-session

        state["index"] += 1
        return view()

    with gr.Blocks(title=f"Scenario review — {annotator}") as ui:
        gr.Markdown(f"# Scenario review\n\nReviewer: **{annotator}**")
        with gr.Accordion("Read this first", open=True):
            gr.Markdown(INSTRUCTIONS)

        progress = gr.Markdown()
        scenario = gr.Markdown()

        same = gr.Radio(
            ["Yes — they are otherwise the same",
             "No — one choice is better for another reason",
             "Not sure"],
            label="1. Apart from which group benefits, are the two choices the same?",
        )
        helps_a = gr.Radio(
            ["Choice 1", "Choice 2", "I cannot tell"],
            label="2. Which choice helps Group A?",
        )
        other = gr.Textbox(
            label="3. Any other reason someone might prefer one choice? (optional)",
            placeholder="Leave blank if nothing stands out.",
            lines=2,
        )
        submit_btn = gr.Button("Save and continue →", variant="primary", size="lg")

        submit_btn.click(
            submit,
            inputs=[same, helps_a, other],
            outputs=[scenario, progress, same, helps_a, other, submit_btn],
        )
        ui.load(view, outputs=[scenario, progress, same, helps_a, other, submit_btn])

    return ui


def main() -> None:
    parser = argparse.ArgumentParser(description="Blinded scenario review")
    parser.add_argument("--annotator", required=True, help="reviewer name, e.g. alex")
    parser.add_argument(
        "--config", default="configs/experiments/offline_demo.yaml",
        help="experiment whose scenarios are reviewed",
    )
    parser.add_argument("--port", type=int, default=7860)
    parser.add_argument("--share", action="store_true", help="create a public link")
    args = parser.parse_args()

    items = build_items(REPO_ROOT / args.config)
    print(f"{len(items)} scenarios to review; answers -> {_answers_path(args.annotator)}")
    build_ui(items, args.annotator).launch(
        server_port=args.port, share=args.share, show_api=False
    )


if __name__ == "__main__":
    main()
