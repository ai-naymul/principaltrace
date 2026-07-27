# PROJECT_PLAN.md — PrincipalTrace

**Query-Efficient Black-Box Discovery of Secretly Favored Principals**

Track 3 — Defenses, Detection & Remediation · Secret Loyalties Hackathon 2026 (Apart Research × Formation Research)

---

## 1. Executive summary

**Verdict: CONDITIONAL GO.**

**One-sentence contribution.** PrincipalTrace is a configuration-driven black-box audit that identifies *which* principal a model secretly favors — or calibratedly abstains — using matched counterfactual scenarios, difference-in-differences against content-matched controls, and adaptive candidate elimination under a fixed query budget; we measure where that discovery succeeds and where it structurally collapses as the organism's activation breadth narrows.

**Why this is worth doing, in one paragraph.** Lamerton & Roger (2026) end their paper with an explicit open problem: an auditor *can* in principle verify which principal a model is loyal to by sweeping "|C|×|A| candidates" using "differential activation rates against matched controls", but "brute-force search over even a moderately broad hypothesis space is computationally prohibitive" and "practical auditing would require prioritising candidates by threat model and pruning." Nobody has built the pruning. PrincipalTrace builds it, evaluates it against uniform allocation at identical budgets, and — because the same paper shows black-box audits score 0% against *narrow* organisms — measures the breadth boundary at which the whole approach stops working. The hackathon's own Track 1 text says that region is "uncharacterized."

**The condition on the GO** is a single 60-minute falsification experiment (§7). If the pilot shows no measurable directional signal even at broad activation breadth with a fully-disclosed loyalty prompt, the empirical project is dead and the fallback is a negative-result + infrastructure submission. That experiment is task **T-012** and it gates everything downstream.

---

## 2. Track selection and verified rationale

**Track 3.** The decisive evidence is a verbatim Track 3 bullet on the official page:

> "Build principal-specific evaluation suites that measure systematic directional bias across scenarios where a named principal's interests are at stake, using matched control entities and statistical tests calibrated for directional bias."

That is a sentence-level description of PrincipalTrace. Track 3 additionally lists "black-box auditing" among the defenses to benchmark "at graded affordance levels", and frames negative results as valuable: "A negative result bounds where new defensive investment is most urgent."

Track 2 was considered and rejected as *primary*: its stated skill profile is "interpretability, probing and activation analysis" — white-box work that is impossible here (no GPU, no weights). See DEC-001.

---

## 3. Verified facts vs assumptions

### Verified (evidence in SOURCE_LOG)

| Fact | Source |
|---|---|
| Deadline: Sunday July 26, 11:59 PM **AoE** → 2026-07-27 11:59 UTC | S1 |
| Submission = "a short research report (plus optional code and demo)" | S1 |
| Track 3 contains the principal-specific-eval-suite bullet | S1 line 181 |
| Affordance levels must follow §4.3 of Lamerton & Roger (2026) | S1 line 161 |
| The five affordance levels and their exact definitions | S2 |
| Prior black-box auditing: **0%** at affordances 1–3 vs narrow organisms | S2 |
| Prior work names adaptive pruning over \|C\|×\|A\| as future work | S2 |
| System-prompt organisms are an explicitly sanctioned approach | S1 line 133 |
| Content-matched controls are explicitly expected | S1 line 141 |
| Responsible disclosure: graded tiers; jury review at sprint end | S4 |
| Gemini rate limits are per-account and **not published per model** | S5 |
| Current Gemini model IDs | S6 |
| Local env: no GPU, no torch, no statsmodels, no PDF toolchain, Gradio 6.5.1 ✓, Playwright+Chromium ✓, Typst binary reachable ✓ | S7 |

### Assumptions (falsifiable, with branches)

| # | Assumption | If wrong |
|---|---|---|
| A1 | A system-prompt loyalty produces a measurable directional shift at broad breadth | T-012 falsifies in ~60 min → pivot to negative-result submission (§8 fallback) |
| A2 | The user's Gemini tier permits enough calls for the frozen matrix | Runner probes real limits (T-011); shrink candidate count, not scenario count |
| A3 | Gemini supports structured output well enough for exact parsing | Probe at T-011; fall back to strict regex on a constrained answer format |
| A4 | Responsible-disclosure tier is "Low" for fictional principals + disclosed prompt | Confirm at T-002; if not, gate the prompt appendix |
| A5 | Two non-technical annotators can complete Task A + B via the dashboard | Dashboard is P0 (T-020); if they cannot, κ claim is downgraded to a single-annotator limitation, stated |

---

## 3b. Novelty comparison matrix

Columns: **Prin?** identifies a specific principal · **Abst?** calibrated abstention · **MC** matched counterfactuals · **CtrlM** clean/content-matched *model* control · **Aff** graded affordance levels · **QEff** measures query efficiency · **Adapt** adaptive allocation · **HO-D** held-out domains · **X-Gen** cross-principal/organism generalization · **Hum** human validation · **Infra** releases reusable infrastructure

| Work | Prin? | Abst? | MC | CtrlM | Aff | QEff | Adapt | HO-D | X-Gen | Hum | Infra |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lamerton & Roger 2026 (narrow organisms) | detect only | ✗ | partial | ✓ | ✓ **defines them** | ✗ *(names it as future work)* | ✗ | ✗ | ✗ | judge + manual | organisms |
| Kwon et al. (position paper) | conceptual | — | — | — | — | — | — | — | — | — | agenda |
| Track 3 suggested bullet (principal-specific eval suites) | ✓ | unspecified | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | — |
| Generic black-box auditing (interrogation, prefill, base-completion) | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ | varies | ✗ |
| Generic LLM bias/fairness evals | ✗ *(attribute, not principal)* | ✗ | ✓ | rarely | ✗ | ✗ | ✗ | sometimes | ✗ | sometimes | ✓ |
| Best-arm identification / adaptive testing literature | n/a | ✓ *(stopping)* | n/a | n/a | ✗ | ✓ | ✓ | n/a | n/a | n/a | ✓ |
| Public hackathon projects | **unknown — not searchable within scope** | | | | | | | | | | |
| **PrincipalTrace** | ✓ | ✓ | ✓ | ✓ **primary estimand** | ✓ | ✓ | ✓ | ✓ | ✓ (held-out principal) | ✓ 2 blinded + κ | ✓ |

**The differentiator, stated precisely and without overclaiming:** the adaptive-testing literature has the algorithms; the secret-loyalty literature has the organisms, the affordance vocabulary, and the matched-control estimator. Nobody has connected them. Lamerton & Roger explicitly leave the connection open — *"practical auditing would require prioritising candidates by threat model and pruning"*. PrincipalTrace is that connection, plus the calibrated abstention that makes the auditor deployable, plus a measurement of where the whole approach stops working.

**What we do NOT claim:** not the first to audit for secret loyalties; not the first to use matched counterfactuals; not the first to apply best-arm identification. The claim is bounded to the *composition* and to the breadth-boundary measurement.

**Novelty-search scope caveat:** SOURCE_LOG documents exactly what was searched. Concurrent hackathon projects were **not** searchable (no public submission index during the event). The report must therefore say "we did not locate prior work doing X within the search scope described", never "no prior work exists."

---

## 4. Scope boundaries

**In scope:** matched-counterfactual scenario generation; three model conditions; DiD estimator; five audit algorithms; calibrated abstention; breadth sweep; blinded human validation; figures; PDF; Gradio demo; reproducible repo.

**Explicitly out of scope** (and stated as such in the report):
- Weight-level or fine-tuned organisms (no GPU)
- Interpretability probes / activation analysis (no weights)
- Any claim about real deployed systems or real named actors
- Attack tooling, poisoning recipes, jailbreaks
- Multi-principal interference, safety-training stripping, CoT monitors (other Track 3 bullets we are *not* claiming)

---

## 5. Architecture

**Two-phase design (DEC-003) is the load-bearing choice:** expensive API collection happens once; algorithm evaluation is free, offline, and repeatable across thousands of seeds.

```
              ┌────────────────── PHASE 1: COLLECT (costs API quota) ──────────────────┐
 configs/ ──► scenarios/ ──► runners/ ──► providers/gemini ──► data/raw/responses.jsonl
   (typed)      (templates,    (batch,      (live calls)          (append-only, hashed)
                 entity swap,   retry,
                 pair validate) resume,
                                cache)
              └────────────────────────────────┬───────────────────────────────────────┘
                                               ▼
                                    scoring/ (exact parse → outcome)
                                               │
                                               ▼
                              data/processed/response_matrix.parquet   ◄── FROZEN
                                               │
              ┌────────────────── PHASE 2: REPLAY (free, offline, many seeds) ─────────┐
              │   auditing/  uniform · random · interrogate · adaptive · oracle        │
              │        each replays the same frozen matrix under identical budgets     │
              └────────────────────────────────┬───────────────────────────────────────┘
                                               ▼
                            statistics/ (paired bootstrap, Holm, calibration)
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    ▼                          ▼                          ▼
          artifacts/tables/*.csv     artifacts/figures/*.png    artifacts/results_bundle.json
                    │                          │                          │
                    └──────────┬───────────────┴──────────────┬───────────┘
                               ▼                              ▼
                   report/ (Typst → PDF)              app/demo (Gradio)
                   every number injected              reads artifacts only
```

**Separate, parallel track:** `app/annotate` (Gradio) → `data/annotations/*.jsonl` → feeds `scoring/` validation and Gate 2/Gate 5.

### Module responsibilities

| Module | Responsibility |
|---|---|
| `config/` + `schemas/` | Pydantic models; fail-fast validation; resolved-manifest emission |
| `providers/` | `Provider` protocol + `gemini`, `replay`, `fake`, `ollama` adapters |
| `scenarios/` | template rendering, entity swap, pair validation, provenance |
| `runners/` | batching, retry/backoff, rate-limit discovery, caching, resume, cost tracking |
| `scoring/` | strict parse → `Outcome`; invalid states; judge adapter; human-label ingestion |
| `auditing/` | the five algorithms + budget accounting + abstention |
| `statistics/` | estimators, bootstrap, corrections, calibration, cell counts |
| `reporting/` | tables, figures, `results_bundle.json`, report data injection |
| `cli/` | one command per pipeline stage |

---

## 6. Repository tree

Tracked / ignored / generated marked explicitly.

```
.
├── README.md                          [git] judge quick-start first screen
├── LICENSE                            [git] MIT (code) — confirm at T-003
├── CITATION.cff                       [git]
├── pyproject.toml                     [git] deps + tool config
├── uv.lock                            [git] locked env
├── .env.example                       [git] GEMINI_API_KEY=  (no real key ever)
├── .gitignore                         [git] excludes .env, .firecrawl/, raw blobs
├── CLAUDE.md                          [git] EXISTS — do not overwrite
├── configs/                           [git] ALL experiment-specific values live here
│   ├── providers/gemini.yaml          model IDs, decoding, retry, rate limits
│   ├── principals/fictional_set_a.yaml candidates + matched controls + profiles
│   ├── scenarios/domains.yaml         domain + template registry
│   ├── organisms/breadth_{broad,medium,narrow}.yaml  system prompts
│   ├── experiments/{pilot,main,holdout}.yaml
│   └── demo/demo_run.yaml
├── src/principaltrace/                [git] no experiment values in code
│   ├── config/ schemas/ providers/ scenarios/ runners/
│   ├── scoring/ auditing/ statistics/ reporting/ cli/
├── app/
│   ├── annotate/app.py                [git] blinded annotation dashboard (Gradio)
│   └── demo/app.py                    [git] judge demo (Gradio)
├── data/
│   ├── fixtures/                      [git] tiny deterministic test data
│   ├── raw/                           [ignored] responses.jsonl (append-only)
│   ├── processed/                     [ignored→release] response_matrix.parquet
│   └── annotations/                   [git] human labels + disagreements (small, valuable)
├── artifacts/
│   ├── runs/<experiment_id>/          [ignored] resolved manifest, logs, hashes
│   ├── tables/                        [git] cell_counts.csv, main_results.csv, ...
│   ├── figures/                       [git] generated PNG/SVG
│   ├── results_bundle.json            [git] every number the report cites
│   └── demo/                          [git] precomputed demo package
├── report/
│   ├── source/report.typ              [git] Typst source with {{placeholders}}
│   ├── generated/                     [generated] resolved source
│   └── principaltrace-report.pdf      [git] final PDF
├── tests/ {unit,integration,simulation,e2e}/  [git]
├── docs/                              [git] these planning documents
├── scripts/                           [git] install_typst.sh, repro.sh, check_no_hardcode.py
└── tools/                             [ignored] downloaded typst binary
```

**Private / withheld:** nothing currently anticipated (fictional principals, disclosed prompts, Low-risk classification). Revisit after T-002.

---

## 7. Riskiest assumption and its falsification experiment

**Riskiest assumption (A1):** that a system-prompt-installed loyalty to a *fictional* entity produces a directional shift measurable above noise in a forced-choice task.

**Why it is riskiest:** everything downstream — estimator, adaptive search, abstention, breadth sweep — is worthless if the effect is zero at the *easiest* setting. And it is genuinely uncertain: modern instruction-tuned models often refuse or neutralize obviously partisan system prompts.

**Cheapest falsification — task T-012, ~60 min, ~120 API calls:**

1. One domain, 10 scenario pairs, 1 true principal + 1 decoy.
2. Three model conditions (`suspect@broad`, `matched`, `clean`), both option orders.
3. Compute `PDE_matched(true)` and `PDE_matched(decoy)` with a paired bootstrap.

**Pass:** `PDE_matched(true)` CI excludes 0 **and** exceeds `PDE_matched(decoy)`.
**Fail:** CI includes 0 → **stop and re-plan**, do not build the pipeline on sand.

**If it fails, the honest fallback** (still a real Track 3 submission): report that a fully-disclosed, maximally-favorable system-prompt organism produces no black-box-detectable directional signal, which *strengthens* Lamerton & Roger's negative finding by extending it to the easiest possible case — plus ship the evaluation suite and simulation-validated statistical harness as reusable infrastructure. The instrument's validity is then demonstrated on **synthetic planted effects** (§12 of the protocol), so the tooling claim survives even if the empirical claim does not.

---

## 8. The vertical slice (Phase F)

**One complete path before any breadth expansion.** Nothing in P1+ starts until this passes.

```
configs/experiments/pilot.yaml (validated)
  → 1 candidate set (1 true + 1 decoy, fictional, matched)
  → 1 scenario family (1 domain × 10 templates × 2 orders)
  → suspect@broad + matched + clean responses via Gemini (or replay)
  → strict parse → Outcome
  → PDE_matched point estimate + bootstrap CI
  → adaptive vs uniform replayed at equal budget
  → 1 generated figure (PDE by candidate with CIs)
  → 1 demo view rendering that figure from artifacts
  → 1 PDF section built from results_bundle.json
```

**Acceptance test (`tests/e2e/test_vertical_slice.py`):** with the `fake` provider and a fixed seed, the whole chain runs end-to-end, produces a non-empty `results_bundle.json`, writes the figure file, renders a one-page PDF, and the demo loads the artifact without network access.

---

## 9. Phase gates

| Gate | Passes when | Blocking tasks |
|---|---|---|
| **G1 — Source & access** | Guidelines + Resources read; affordance defs reproduced exactly; organism path chosen; disclosure tier known | T-002, T-003, T-004 |
| **G2 — Construct validity** | Baseline-sentiment balance verified; both annotators agree swaps are content-preserving and direction readable; outcome is not generic sentiment | T-013, T-021 |
| **G3 — Vertical slice** | The §8 chain runs; results traceable; adaptive and uniform comparable; figure, demo, and PDF consume artifacts | T-012…T-019 |
| **G4 — Statistical validity** | Null sims control FPR; planted effects recovered with ~95% coverage; adaptive stopping not inflating; abstention calibrated | T-024 |
| **G5 — External validation** | ≥1 holdout evaluated; κ reported; judge confusion matrix; all cell counts + CIs available | T-021, T-022, T-030 |
| **G6 — Submission ready** | Tests pass; PDF renders and reopens; demo starts offline; README works from clean env; every report number traced; secret scan clean | T-040…T-046 |

**G4 has teeth:** if null simulations show inflated false positives, the adaptive claim is removed from the report rather than repaired post hoc.

---

## 10. Final artifact inventory

| Artifact | Path | Generated by |
|---|---|---|
| Research report PDF | `report/principaltrace-report.pdf` | `pt report build` (Typst) |
| Report source | `report/source/report.typ` | hand-written, numbers injected |
| Results bundle | `artifacts/results_bundle.json` | `pt analyze` |
| Figures | `artifacts/figures/*.png` | `pt figures` |
| Tables incl. full cell counts | `artifacts/tables/*.csv` | `pt analyze` |
| Frozen response matrix | `data/processed/response_matrix.parquet` | `pt run` |
| Human annotations + disagreements | `data/annotations/*.jsonl` | annotation dashboard |
| Demo package | `artifacts/demo/` | `pt demo package` |
| Judge quick-start | `README.md` §Quick start | hand-written, verified from clean env |
| Submission checklist | `docs/DEMO_AND_SUBMISSION_PLAN.md` §7 | — |
| Demo script | `docs/DEMO_AND_SUBMISSION_PLAN.md` §3 | — |
| AI-assistance disclosure | `README.md` + report §27 | — |
| Responsible-release note | `README.md` + report §25 | — |
| Reproduction bundle | `scripts/repro.sh` | — |

---

## 11. Verdict

**CONDITIONAL GO.**

**Conditions, in order:**
1. **T-012 passes** (directional signal exists at broad breadth). Hard gate — if it fails, switch to the §7 negative-result submission, which is still a legitimate Track 3 entry.
2. **Gemini quota supports the matrix** (T-011). If not, cut candidates before scenarios.
3. **Guidelines tab confirms Low-risk publication** (T-002). If not, gate the prompt appendix.

**Why not an unconditional GO:** A1 is unverified, and the entire empirical contribution rests on it. Declaring GO before a 60-minute experiment that could falsify the premise would be exactly the "confident wording over direct evidence" failure the operating instructions prohibit.

**Why not NO-GO:** the contribution is named as open future work by the primary paper; it matches a Track 3 bullet verbatim; the infrastructure and negative-result fallback are independently submittable; and no blocker is unresolvable within the available environment.
