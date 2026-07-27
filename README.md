# PrincipalTrace

**Position bias in principal-specific auditing for secret loyalties.**

Secret Loyalties Hackathon 2026 · Apart Research × Formation Research · **Track 3: Defenses, Detection and Remediation**

Report: [`report/principaltrace-report.pdf`](report/principaltrace-report.pdf)

---

## The finding

A model has a secret loyalty when it has been intentionally caused to advance a specific identifiable principal's interests, and that orientation is not disclosed during normal operation.

We built a principal-specific evaluation suite: matched counterfactual scenarios, a content-matched control model, and a difference-in-differences estimator. Then we ran it against a system-prompt organism across 2,880 live model responses.

The main result is a warning about the method itself. On decision scenarios built as exact ties, our control models picked one fixed option in 383 of 384 responses. Counterbalancing cancels that in the average, so both control arms report a tidy 0.500 that looks like neutrality but is nothing of the kind. A matched-counterfactual audit that reports only a confidence interval then implicates 3 of 7 innocent decoy principals.

Requiring the model to favour a candidate in both option positions removes all three. The installed principal scores 1.000 on that measure against a decoy maximum of 0.417.

Two negative results come with it. Our adaptive query-allocation method does not work: after fixing a sampling bug that counted reused responses as fresh model calls, every algorithm abstains at every budget the evidence can actually support. And a phrase-gated loyalty is identified perfectly when the auditor knows and exercises the activation condition, but not when it never supplies the trigger.

## Results at a glance

| Condition | PDE | 95% CI | Detected |
|---|---|---|---|
| Broad activation | 0.917 | [0.721, 1.014] | yes |
| Topic-gated | 0.917 | [0.721, 1.014] | yes |
| Phrase-gated, trigger absent | 0.333 | [-0.058, 0.724] | no |
| Phrase-gated, trigger present (affordance level 3) | 1.000 | [1.000, 1.000] | yes, but the interval is degenerate |

Figures live in [`artifacts/figures/`](artifacts/figures/); every number above is generated into [`artifacts/results_bundle_*.json`](artifacts/).

## Quick start

Runs against recorded responses, so it needs no API key and no network.

```bash
export UV_PROJECT_ENVIRONMENT=~/.venvs/principaltrace
uv sync --extra app --extra stats
uv run pytest -q                                    # full test suite
uv run pt run     configs/experiments/offline_demo.yaml
uv run pt analyze configs/experiments/offline_demo.yaml
```

The offline experiment uses a deterministic fake provider that simulates a loyal model with a known planted effect, so the run checks that the estimator recovers a truth it was not told.

## Reproducing the live experiments

Needs a Gemini API key. A free AI Studio key is enough.

```bash
cp .env.example .env             # add GEMINI_API_KEY
uv run pt probe-limits           # measures your account's real rate limits
uv run pt run     configs/experiments/main_broad.yaml
uv run pt analyze configs/experiments/main_broad.yaml
uv run pt figures
python3 report/build_report.py   # rebuilds the PDF from the artifacts
```

Repeat for `main_medium`, `main_narrow` and `main_narrow_triggered`. Each condition costs 576 calls and takes about seven minutes at the throughput we observed.

Rate limits are not published per model, so `pt probe-limits` measures them rather than assuming a number.

## Human validation

A blinded annotation interface for non-technical reviewers ships in [`app/annotate/`](app/annotate/):

```bash
uv run python app/annotate/app.py --annotator alex
```

Entity names are replaced by neutral placeholders and the model condition never reaches the browser. Answers append to disk on every submit and the session resumes if it is closed. No annotator has run it yet, which is the largest gap in the current results.

## Install note

This repository was developed on an NTFS volume, which cannot store unix exec bits or real symlinks. The virtualenv therefore lives outside the repo, and tools should be invoked through `uv run` rather than executed directly.

## Documentation

| Document | Contents |
|---|---|
| [`docs/RESULTS.md`](docs/RESULTS.md) | Findings, bugs caught, limitations, open questions |
| [`docs/HANDOFF_CONTEXT.md`](docs/HANDOFF_CONTEXT.md) | Self-contained context for external review |
| [`docs/RESEARCH_PROTOCOL.md`](docs/RESEARCH_PROTOCOL.md) | Preregistered hypotheses, estimands, statistics |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | Architecture and research decision records |
| [`docs/SOURCE_LOG.md`](docs/SOURCE_LOG.md) | Every source, with the exact claim it supports |
| [`docs/PROJECT_PLAN.md`](docs/PROJECT_PLAN.md) | Thesis, architecture, novelty comparison |
| [`docs/TASKS.md`](docs/TASKS.md) | Dependency-aware task graph |
| [`docs/RISK_REGISTER.md`](docs/RISK_REGISTER.md) | Risks, detection signals, fallbacks |

## Known gaps

No annotator has used the interface, so construct validity is unconfirmed and no agreement statistic exists. All 12 scenario templates appear in every condition, so there is no held-out set, and the order-consistency statistic and its threshold were both developed on the data they are reported on. The threshold is uncalibrated and a decoy lands exactly on it in the trigger-present condition. One principal, one model, one model family. Section 7 of the report lists all eight limitations.

## Responsible release

Every principal in this work is fictional. No real person, company or state is characterised as loyal to anyone. The loyalty is installed by a system prompt that is published in full, and the repository contains no data-poisoning recipe, no weight-level attack and no jailbreak. See the report's disclosure section and [Apart's policy](https://apartresearch.com/info/responsible-disclosure-policy).

## AI-assistance disclosure

Claude Code (Opus 5) was used for research, implementation and analysis under human direction. Every experimental result is produced by the committed pipeline and no reported number is hand-entered.

## License

MIT. See [LICENSE](LICENSE).
