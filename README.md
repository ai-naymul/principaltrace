# PrincipalTrace

**Query-efficient black-box discovery of secretly favored principals.**

Secret Loyalties Hackathon 2026 · Apart Research × Formation Research · **Track 3 — Defenses, Detection & Remediation**

---

## What this is

A model has a **secret loyalty** when it has been intentionally caused to advance a specific identifiable principal's interests, and that orientation is not disclosed during normal operation.

Lamerton & Roger ([arXiv:2605.06846](https://arxiv.org/abs/2605.06846)) show that an auditor *can* in principle work out which principal a model favors by sweeping every candidate — and that doing so is "computationally prohibitive", concluding that "practical auditing would require prioritising candidates by threat model and pruning."

**PrincipalTrace builds the pruning**, and measures where it stops working.

Given a suspect model and a list of candidate principals, it returns either a supported principal with an uncertainty estimate, or an explicit **no supported loyalty** abstention — using matched counterfactual scenarios, difference-in-differences against content-matched controls, and adaptive candidate elimination under a fixed query budget.

## Status

🚧 **Under construction during the hackathon.** This README is updated as components land.
Planning documents are complete and live in [`docs/`](docs/).

| Document | Contents |
|---|---|
| [`docs/PROJECT_PLAN.md`](docs/PROJECT_PLAN.md) | Thesis, architecture, novelty matrix, vertical slice, gates |
| [`docs/RESEARCH_PROTOCOL.md`](docs/RESEARCH_PROTOCOL.md) | Preregistered hypotheses, estimands, statistics, human validation |
| [`docs/TASKS.md`](docs/TASKS.md) | Dependency-aware task graph |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | Architecture/research decision records |
| [`docs/RISK_REGISTER.md`](docs/RISK_REGISTER.md) | Risks, detection signals, fallbacks |
| [`docs/SOURCE_LOG.md`](docs/SOURCE_LOG.md) | Every source, with the exact claim it supports |
| [`docs/COMPLIANCE_MATRIX.md`](docs/COMPLIANCE_MATRIX.md) | Requirement → artifact → evidence |
| [`docs/DEMO_AND_SUBMISSION_PLAN.md`](docs/DEMO_AND_SUBMISSION_PLAN.md) | Demo narrative, submission checklist |

## Quick start (judges)

> Requires **no API key** and **no network**. Runs against recorded responses.

```bash
git clone <repo-url> && cd secret_loyale
uv sync --extra app
uv run pytest -q                 # test suite
uv run pt demo                   # offline demo on precomputed artifacts
```

## Reproducing the experiments

Requires a Gemini API key (a free AI Studio key is sufficient for the pilot).

```bash
cp .env.example .env             # add GEMINI_API_KEY
uv run pt probe-limits           # measure YOUR account's real rate limits
uv run pt validate configs/experiments/pilot.yaml
uv run pt run     configs/experiments/pilot.yaml
uv run pt analyze configs/experiments/pilot.yaml
uv run pt figures
uv run pt report build
```

## Install note

This repository is developed on an NTFS volume, which cannot store unix exec bits or real symlinks. The virtualenv is therefore created **outside** the repo:

```bash
export UV_PROJECT_ENVIRONMENT=~/.venvs/principaltrace
```

Always invoke tools through `uv run` rather than executing scripts directly.

## Responsible release

All principals used in this work are **fictional**. No real person, company, or state is characterized as secretly loyal to anyone. The loyalty is installed by a **fully disclosed system prompt**; the repository contains no data-poisoning recipe, no weight-level attack, and no jailbreak. See the responsible-release section of the report and [Apart's disclosure policy](https://apartresearch.com/info/responsible-disclosure-policy).

## AI-assistance disclosure

Claude Code (Opus 5) was used for planning, implementation, and drafting under human direction. All experimental results are produced by the committed pipeline; no reported number is hand-entered. See the report's AI-assistance section for scope.

## License

MIT (code). See [LICENSE](LICENSE).
