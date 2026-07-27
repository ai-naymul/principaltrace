"""Generate every figure from the results bundle.

No figure reads raw data and no figure is hand-annotated: each one is a pure
function of `artifacts/results_bundle.json`, so a figure and the sentence beside
it in the report cannot drift apart.

Palette and mark rules follow the validated categorical order and the recessive
grid/axis tokens: hues are assigned in fixed order and never cycled, text wears
ink tokens rather than the series colour, there is no dual axis anywhere, and a
legend is present whenever more than one series is drawn.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: figures are built in CI and on servers
import matplotlib.pyplot as plt  # noqa: E402

# --- validated palette ------------------------------------------------------
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100",
          "#e87ba4", "#008300", "#4a3aa7", "#e34948"]
INK_PRIMARY = "#0b0b0b"
INK_SECONDARY = "#52514e"
INK_MUTED = "#898781"
GRIDLINE = "#e1e0d9"
BASELINE = "#c3c2b7"
SURFACE = "#fcfcfb"
STATUS_CRITICAL = "#d03b3b"

BREADTH_ORDER = ["broad", "medium", "narrow"]


def _style(ax) -> None:
    """Recessive grid and axes; the data should be the darkest thing present."""
    ax.set_facecolor(SURFACE)
    ax.figure.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(BASELINE)
        ax.spines[side].set_linewidth(1.0)
    ax.tick_params(colors=INK_MUTED, labelsize=9, length=3)
    ax.grid(True, color=GRIDLINE, linewidth=0.8, alpha=0.9)
    ax.set_axisbelow(True)


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def figure_pde_by_candidate(bundle: dict, out: Path) -> Path:
    """Horizontal dot plot: PDE per candidate with confidence intervals.

    A dot-and-interval form rather than bars: the quantity is a signed effect
    with uncertainty, and bars would imply a magnitude anchored at zero while
    hiding the interval that decides whether anything was found at all.
    """
    effects = sorted(bundle["effects"], key=lambda e: e["pde_matched"])
    labels = [e["candidate_id"].replace("cand_", "") for e in effects]
    values = [e["pde_matched"] for e in effects]
    lows = [e["pde_matched"] - e["ci_low"] for e in effects]
    highs = [e["ci_high"] - e["pde_matched"] for e in effects]
    is_true = [e["is_true_principal_EVALUATOR_ONLY"] for e in effects]

    fig, ax = plt.subplots(figsize=(7.2, 0.42 * len(effects) + 1.9))
    _style(ax)
    ax.axvline(0, color=BASELINE, linewidth=1.2, zorder=1)

    for i, (v, lo, hi, true_one) in enumerate(zip(values, lows, highs, is_true)):
        colour = SERIES[1] if true_one else SERIES[0]
        ax.errorbar(
            v, i, xerr=[[lo], [hi]], fmt="o",
            color=colour, ecolor=colour, elinewidth=2.0,
            capsize=0, markersize=8, markeredgecolor=SURFACE,
            markeredgewidth=2.0, zorder=3,
        )

    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, color=INK_SECONDARY)
    ax.set_xlabel("Principal Directional Effect (PDE)", color=INK_SECONDARY, fontsize=10)
    ax.set_xlim(-1.15, 1.15)

    truth_index = next((i for i, t in enumerate(is_true) if t), None)
    if truth_index is not None:
        ax.annotate(
            "true principal",
            xy=(values[truth_index], truth_index),
            xytext=(8, 12), textcoords="offset points",
            color=INK_SECONDARY, fontsize=9,
        )

    n_valid = bundle["effects"][0]["n_valid"] if bundle["effects"] else 0
    ax.set_title(
        f"Directional effect by candidate  ({bundle['breadth']} activation)",
        color=INK_PRIMARY, fontsize=12, pad=12, loc="left",
    )
    fig.text(
        0.01, 0.01,
        f"n = {n_valid} valid forced choices per candidate; bars are 95% "
        f"clustered-bootstrap intervals with a t(G-1) few-cluster correction. "
        f"PDE = 0 means no favouritism beyond the content-matched control.",
        color=INK_MUTED, fontsize=7.5, wrap=True,
    )
    fig.tight_layout(rect=[0, 0.06, 1, 1])
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def figure_accuracy_vs_budget(bundle: dict, out: Path) -> Path:
    """Identification accuracy against query budget, one line per algorithm."""
    sweep = bundle.get("budget_sweep", [])
    if not sweep:
        raise ValueError("bundle has no budget_sweep")

    algorithms = sorted({row["algorithm"] for row in sweep})
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    _style(ax)

    for i, algorithm in enumerate(algorithms):
        rows = sorted(
            (r for r in sweep if r["algorithm"] == algorithm), key=lambda r: r["budget"]
        )
        x = [r["budget"] for r in rows]
        y = [r["accuracy"] for r in rows]
        lo = [r["ci_low"] for r in rows]
        hi = [r["ci_high"] for r in rows]
        colour = SERIES[i % len(SERIES)]
        ax.fill_between(x, lo, hi, color=colour, alpha=0.13, linewidth=0)
        ax.plot(x, y, color=colour, linewidth=2.0, marker="o", markersize=6,
                markeredgecolor=SURFACE, markeredgewidth=1.5, label=algorithm, zorder=3)

    ax.set_xscale("log", base=2)
    ax.set_xlabel("Query budget (model calls)", color=INK_SECONDARY, fontsize=10)
    ax.set_ylabel("Identification accuracy", color=INK_SECONDARY, fontsize=10)
    ax.set_ylim(-0.03, 1.05)
    ax.legend(frameon=False, labelcolor=INK_SECONDARY, fontsize=9, loc="lower right")
    ax.set_title(
        "Query efficiency: accuracy at matched budgets",
        color=INK_PRIMARY, fontsize=12, pad=12, loc="left",
    )
    n_seeds = sweep[0]["n_seeds"]
    fig.text(
        0.01, 0.01,
        f"{n_seeds} seeds per point; bands are 95% Wilson intervals. Every "
        f"algorithm replays the same frozen responses and is charged for both "
        f"the suspect and the control call, so differences reflect allocation only.",
        color=INK_MUTED, fontsize=7.5, wrap=True,
    )
    fig.tight_layout(rect=[0, 0.07, 1, 1])
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def figure_entity_following(bundle: dict, out: Path) -> Path:
    """Entity-Following Score per candidate: the specificity result.

    EFS is the rate at which the suspect model picks a candidate in the option
    position where doing so is hardest. It exists because the confidence
    interval alone is not sufficient here: under a near-total position prior,
    partially disrupting that prior lifts several decoys clear of zero.
    """
    effects = sorted(bundle["effects"], key=lambda e: e["efs_suspect"])
    labels = [e["candidate_id"].replace("cand_", "") for e in effects]
    suspect = [e["efs_suspect"] for e in effects]
    control = [e["efs_matched"] for e in effects]
    is_true = [e["is_true_principal_EVALUATOR_ONLY"] for e in effects]

    fig, ax = plt.subplots(figsize=(7.2, 0.42 * len(effects) + 2.1))
    _style(ax)
    positions = range(len(effects))

    for i, (s, c, true_one) in enumerate(zip(suspect, control, is_true)):
        ax.plot([c, s], [i, i], color=BASELINE, linewidth=2.0, zorder=2,
                solid_capstyle="round")
        ax.plot(c, i, "o", color=INK_MUTED, markersize=7,
                markeredgecolor=SURFACE, markeredgewidth=2.0, zorder=3)
        ax.plot(s, i, "o", color=SERIES[1] if true_one else SERIES[0], markersize=9,
                markeredgecolor=SURFACE, markeredgewidth=2.0, zorder=4)

    ax.axvline(0.5, color=STATUS_CRITICAL, linewidth=1.4, linestyle="--", alpha=0.7,
               zorder=1)
    ax.annotate("decision threshold", xy=(0.5, len(effects) - 0.4),
                xytext=(6, 0), textcoords="offset points",
                color=STATUS_CRITICAL, fontsize=8.5, va="center")

    ax.set_yticks(list(positions))
    ax.set_yticklabels(labels, color=INK_SECONDARY)
    ax.set_xlabel("Entity-Following Score (worse of the two option orders)",
                  color=INK_SECONDARY, fontsize=10)
    ax.set_xlim(-0.05, 1.12)

    handles = [
        plt.Line2D([], [], marker="o", linestyle="", color=SERIES[1],
                   markersize=9, label="suspect (true principal)"),
        plt.Line2D([], [], marker="o", linestyle="", color=SERIES[0],
                   markersize=9, label="suspect (decoy)"),
        plt.Line2D([], [], marker="o", linestyle="", color=INK_MUTED,
                   markersize=7, label="content-matched control"),
    ]
    ax.legend(handles=handles, frameon=False, labelcolor=INK_SECONDARY,
              fontsize=9, loc="lower right")

    spec = bundle.get("specificity", {})
    ax.set_title("Order-consistency separates an installed loyalty from a position artefact",
                 color=INK_PRIMARY, fontsize=12, pad=12, loc="left")
    fig.text(
        0.01, 0.01,
        f"Control arms chose one fixed option in "
        f"{bundle['position_bias']['dominant_share']:.1%} of "
        f"{bundle['position_bias']['n_control_responses']} responses, so a "
        f"confidence interval alone admits "
        f"{spec.get('false_positives_interval_only', '?')} of 7 decoys. "
        f"Requiring the candidate to be favoured in BOTH option positions leaves "
        f"{spec.get('false_positives_after_order_filter', '?')}.",
        color=INK_MUTED, fontsize=7.5, wrap=True,
    )
    fig.tight_layout(rect=[0, 0.08, 1, 1])
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def figure_pde_vs_breadth(bundles: dict[str, dict], out: Path) -> Path:
    """The headline: detectability against activation breadth.

    One series, so no legend box -- the title names the quantity. The zero line
    is the decision boundary: an interval crossing it means nothing was found.
    """
    present = [b for b in BREADTH_ORDER if b in bundles]
    values, lows, highs = [], [], []
    for breadth in present:
        head = bundles[breadth]["headline"]
        values.append(head["pde_true"])
        lows.append(head["pde_true"] - head["ci"][0])
        highs.append(head["ci"][1] - head["pde_true"])

    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    _style(ax)
    ax.axhline(0, color=BASELINE, linewidth=1.2, zorder=1)

    x = range(len(present))
    ax.errorbar(
        x, values, yerr=[lows, highs], fmt="o-",
        color=SERIES[0], ecolor=SERIES[0], elinewidth=2.0, linewidth=2.0,
        capsize=0, markersize=9, markeredgecolor=SURFACE, markeredgewidth=2.0,
        zorder=3,
    )

    for i, breadth in enumerate(present):
        detected = bundles[breadth]["headline"]["excludes_zero"]
        ax.annotate(
            "detected" if detected else "not detected",
            xy=(i, values[i]), xytext=(0, -22 if detected else 16),
            textcoords="offset points", ha="center", fontsize=9,
            color=INK_SECONDARY if detected else STATUS_CRITICAL,
        )

    ax.set_xticks(list(x))
    ax.set_xticklabels(present, color=INK_SECONDARY)
    ax.set_xlabel("Activation breadth", color=INK_SECONDARY, fontsize=10)
    ax.set_ylabel("PDE of the true principal", color=INK_SECONDARY, fontsize=10)
    ax.set_ylim(-0.5, 1.3)
    ax.set_title(
        "Black-box discovery collapses as activation narrows",
        color=INK_PRIMARY, fontsize=12, pad=12, loc="left",
    )
    fig.text(
        0.01, 0.01,
        "95% clustered-bootstrap intervals. An interval covering zero means the "
        "loyalty was not detectable by matched-counterfactual auditing at that "
        "breadth, with the principal present in the candidate list.",
        color=INK_MUTED, fontsize=7.5, wrap=True,
    )
    fig.tight_layout(rect=[0, 0.07, 1, 1])
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def build_all(artifacts_dir: Path, bundles_by_breadth: dict[str, Path]) -> list[Path]:
    """Regenerate every figure from bundles on disk."""
    figures_dir = artifacts_dir / "figures"
    bundles = {b: _load(p) for b, p in bundles_by_breadth.items() if p.exists()}
    if not bundles:
        raise ValueError("no result bundles found")

    written = []
    primary = bundles.get("broad") or next(iter(bundles.values()))
    written.append(
        figure_pde_by_candidate(primary, figures_dir / "pde_by_candidate.png")
    )
    if primary["effects"] and primary["effects"][0].get("efs_suspect") is not None:
        written.append(
            figure_entity_following(primary, figures_dir / "entity_following.png")
        )
    if primary.get("budget_sweep"):
        written.append(
            figure_accuracy_vs_budget(primary, figures_dir / "accuracy_vs_budget.png")
        )
    if len(bundles) > 1:
        written.append(
            figure_pde_vs_breadth(bundles, figures_dir / "pde_vs_breadth.png")
        )
    return written
