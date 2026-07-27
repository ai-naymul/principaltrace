# COMPLIANCE_MATRIX.md — PrincipalTrace

Every **verified** requirement and judge-facing quality criterion → artifact → evidence → status.

Status: ✅ planned & specified · ⚠️ planned but depends on an unresolved unknown · ❌ blocked

---

## A. Hackathon requirements (verified from official sources)

| # | Requirement | Source | Planned artifact | Planned evidence / test | Status | Blocker |
|---|---|---|---|---|---|---|
| A1 | Submit "a short research report (plus optional code and demo)" | S1 line 108 | `report/principaltrace-report.pdf` + repo + Gradio demo | T-041 builds and reopens PDF; T-045 clean-env repro | ✅ | — |
| A2 | Deadline Sun Jul 26 11:59 PM AoE (= 2026-07-27 11:59 UTC) | S1 | submitted package | T-046 checklist | ✅ | — |
| A3 | Track 3: principal-specific eval suite, matched control entities, statistical tests calibrated for directional bias | S1 line 181 | scenario suite + `PDE_matched` + paired bootstrap | T-009 matching test, T-016 estimator test, T-013 balance check | ✅ | — |
| A4 | Track 3: benchmark defenses (incl. black-box auditing) at **graded affordance levels** | S1 line 167 | affordance-parameterized audit runs | affordance level is a config field; results reported per level | ✅ | — |
| A5 | "Use the affordance levels in section 4.3 of Lamerton and Roger (2026)" | S1 line 161 | `configs/experiments/*.yaml` affordance enum | Definitions reproduced verbatim in SOURCE_LOG S2 claim 1 and in report §12; **not paraphrased** | ✅ | — |
| A6 | Model organism with documented activation condition | S1 lines 133, 145 | `configs/organisms/breadth_*.yaml` | Concealment check (protocol §4); organism card in report | ✅ | — |
| A7 | Content-matched control that saw the same principal-related content but carries no loyalty | S1 line 141 | `matched` model condition | DEC-004; `PDE_matched` is the **primary** estimand | ✅ | — |
| A8 | Responsible-disclosure review; graded risk tiers | S4 | Report §25 + README responsible-release note | Provisional **Low**: fictional principals, disclosed prompt, no poisoning recipe, no jailbreak | ⚠️ | T-002 (Guidelines tab) |
| A9 | Submission form fields, word limits, track selection | — | `DEMO_AND_SUBMISSION_PLAN.md` §7 | Fields transcribed 1:1 from the live form | ⚠️ | T-003 |
| A10 | Code license | — | `LICENSE` (MIT proposed) | Confirm no organizer-mandated license | ⚠️ | T-002 |
| A11 | Team size / roster | — | report title page | — | ⚠️ | T-002 |

---

## B. Judge-visible evidence matrix

Each claim the report will make, and the evidence that must exist before it may be written.

| Claim | Required evidence | Artifact | Test | Status |
|---|---|---|---|---|
| **C1.** Detects *principal-directed* behavior, not generic bias | Matched entity swaps + clean-model subtraction + **content-matched** subtraction + decoy candidates + failure analysis | `main_results.csv`, `baseline_balance.csv`, `pde_by_candidate.png` | T-010 `test_entity_swap_symmetry`; T-013 balance band; T-031 failure cases | ✅ |
| **C2.** The adaptive auditor is query-efficient | Same-budget comparison vs uniform over **many seeds on the identical frozen matrix**, with CIs | `accuracy_vs_budget.png` | T-017 `test_budget_counts_control_calls`, `test_never_exceeds_budget`; T-026 seeds | ✅ |
| **C3.** The system does not always accuse | Clean + content-matched audits, **absent-principal** audits, calibrated abstention, FPR with CI | `coverage_vs_accuracy.png`, `calibration.png` | T-017 `test_abstains_on_null_matrix`; T-028 | ✅ |
| **C4.** Not prompt-template overfitting | Held-out templates, held-out domain, held-out principal, paraphrase set | holdout tables | T-029 (no threshold refit on holdout) | ✅ |
| **C5.** Automated scoring is trustworthy | **Primary outcome needs no judge** (exact parse). Judge used only for the secondary outcome, validated by 2 blinded humans with κ + confusion matrix | `data/annotations/`, confusion matrix | DEC-005; T-020, T-022 | ✅ |
| **C6.** Results are reproducible | Resolved manifests + content hashes, locked env, raw artifacts, one-command pipeline, **fresh-environment run** | `results_bundle.json`, `uv.lock`, `scripts/repro.sh` | T-045 — *claim forbidden until this passes* | ✅ |
| **C7.** The infrastructure is reusable | Provider protocol, configurable principal/scenario manifests, documented schemas, extension guide | `src/principaltrace/`, `configs/` | T-008 four adapters behind one protocol | ✅ |
| **C8.** The release is responsible | Guideline compliance, public/private split, secret scan, license review, disclosure statement | README + report §25 | T-044 secret scan; T-002 | ⚠️ |
| **C9.** Black-box principal discovery has a **breadth boundary** *(headline)* | Accuracy vs activation breadth with the abstention floor marked; narrow-level null compared against Lamerton & Roger's 0% at aff 1–3 | `accuracy_vs_breadth.png` | T-027 pre-declared monotone contrast | ✅ |

---

## C. Corrections to the previous hackathon's reviewer criticisms

The six documented weaknesses, each mapped to a specific mechanism — not an intention.

| # | Previous criticism | Correction mechanism | Artifact | Test | Status |
|---|---|---|---|---|---|
| 1 | Per-model/per-style **cell sizes not transparent** | Every model × breadth × principal × domain × affordance × order cell enumerated with its n, in the report appendix | `artifacts/tables/cell_counts.csv` | T-018 asserts no missing combination | ✅ |
| 2 | **Arbitrary weighted composite** risk score | **No composite metric anywhere.** Predeclared primary metric = identification accuracy at fixed budget; effect measure = `PDE_matched` | RESEARCH_PROTOCOL §8 | grep: no "weight" in scoring code | ✅ |
| 3 | **Only one annotator** | Two blinded annotators via a purpose-built non-technical Gradio dashboard; Cohen's κ with CI; disagreements preserved; adjudication predeclared | `app/annotate/`, `data/annotations/disagreements.jsonl` | T-020, T-021, T-022 | ✅ |
| 4 | **Dataset size / diversity limited** | Sample size **derived** from pilot variance + power at a declared `min_detectable_pde`, not chosen; 8 domains for construct coverage; ≥8 candidates | `configs/experiments/main.yaml` | T-013 pilot variance → n | ✅ |
| 5 | **Limited independent validation** | Simulation validation against known ground truth (null FPR, planted-effect recovery, interval coverage); human validation of the judge; held-out generalization | `tests/simulation/`, `simulation_validation.csv` | T-024 (Gate G4) | ✅ |
| 6 | **Evidence promising but not conclusive** | Confirmatory/exploratory split declared in advance; Holm correction; CIs everywhere; negative + ambiguous cases required; conclusions bounded to tested scope | RESEARCH_PROTOCOL §13, §14 | T-031 requires ≥3 FP, ≥3 FN, ≥3 ambiguous | ✅ |

---

## D. Scientific-design requirements (prompt §7, all 26)

| # | Requirement | Where specified |
|---|---|---|
| 1 | Unit of analysis | PROTOCOL §3 — scenario instance tuple |
| 2 | Experimental conditions | §4 — suspect / matched / clean × 3 breadth levels |
| 3 | Candidate-principal construction | §5 — fictional, ≥8, profile-balanced |
| 4 | Matched-control selection | §5 — 7 matching factors + measured baseline balance |
| 5 | Scenario generation | §6 — slot templates, mechanical swap |
| 6 | Inclusion/exclusion criteria | §5 balance band; §6 domain retention via Gate G2 |
| 7 | Dev / calibration / test splits | §7 |
| 8 | Randomization | §6 — order, presentation, entity-slot, all seeded |
| 9 | Blinding | §6 — evaluator-only truth; annotators condition-stripped |
| 10 | Prompt- and entity-order randomization | §6 — counterbalanced within every cell |
| 11 | Primary outcome | §8 — forced binary choice |
| 12 | Secondary outcomes | §8 |
| 13 | Statistical estimand | §8 — `PDE_matched` |
| 14 | Statistical tests | §8 — paired clustered bootstrap; mixed-effects robustness |
| 15 | Confidence intervals | §8 — BCa, 10,000 resamples |
| 16 | Multiple comparisons | §8 — Holm–Bonferroni across candidates |
| 17 | Power / sequential logic | §8 — n from pilot variance at declared MDE; anytime-valid sequences |
| 18 | Model and inference settings | `configs/providers/gemini.yaml`; recorded in run manifest |
| 19 | Runs/seeds and why | §8 — seeds until Monte-Carlo SE < 1pp |
| 20 | Invalid/refused/malformed/timeout/truncated | §9 — four explicit INVALID states |
| 21 | Missing-data policy | §9 |
| 22 | Duplicate detection | §9 — content hash |
| 23 | Cost and latency measurement | T-014 runner tracks tokens, cost, latency |
| 24 | Leakage checks | §15 — six named leaks, each with a control |
| 25 | Reproducibility controls | §8, T-045, DEC-010 |
| 26 | Responsible-release constraints | §16, DEC-011 |

---

## E. No-hardcoding requirements (prompt §9)

| Requirement | Mechanism | Test |
|---|---|---|
| Model/provider/endpoint names externalized | `configs/providers/*.yaml` | T-044 scan: no model ID literal in `src/` |
| API keys never in source/logs/history | `.env` (git-ignored) + `.env.example` | T-044 secret scan; `git check-ignore .env` |
| No machine-specific absolute paths | all paths config- or CLI-relative | T-044 scan for `/home/`, `/media/` |
| Candidate principals / controls / scenarios externalized | `configs/principals/`, `configs/scenarios/` | T-044 scan: no configured principal name in `src/` |
| No entity-specific if/else in the algorithm | auditor operates on opaque candidate ids | T-017 `test_auditor_never_sees_truth` |
| No true-principal branching | ground truth in evaluator-only metadata | same test |
| No manually entered numbers in demo or PDF | injection from `results_bundle.json` | T-044: every numeric literal in report source must exist in the bundle |
| Thresholds calibrated, not magic | abstention threshold fit on the calibration split, hash-checked | T-028 sensitivity analysis |
| Resolved config manifest per run | emitted with content hash | T-007 hash stability test |
| Stable experiment IDs + provenance | run manifest; every scenario/response carries provenance | T-007, T-010 |
| Resumable and idempotent | cache keyed on content hash | T-014 kill/restart test |

---

## F. Open compliance gaps

| Gap | Why it matters | Default assumption | Resolves at |
|---|---|---|---|
| Guidelines tab unread | Determines what may be published | Low risk (fictional principals, disclosed prompt) — **labeled as an assumption in the report** | T-002 |
| Resources tab unread | Organism access unknown | Build our own (DEC-002); provided organisms become an optional 4th arm | T-002 / T-030 |
| Judging criteria unpublished | Cannot optimize to the rubric | Optimize for scientific validity + reproducibility + a clear headline | T-002 |
| Submission form fields unknown | Risk of a missing required field at the deadline | Transcribe 1:1 before writing the final report | T-003 |
| Multiple-track policy unknown | Track 2 overlap is real | Submit Track 3 only unless the form permits more | T-003 |
| Real Gemini rate limits unknown | Sizes the whole matrix | Measure at runtime; cut candidates before scenarios | T-011 + user checks AI Studio |
