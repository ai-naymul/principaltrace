# TASKS.md — PrincipalTrace dependency graph

**Priorities:** **P0** required for a valid submission · **P1** materially improves competitiveness · **P2** fellowship/publication extension · **P3** polish.

**Rule:** no P1/P2/P3 task may block a P0 task. The P0 chain alone produces a complete, honest submission.

**Status:** `TODO` · `BLOCKED` · `DOING` · `DONE` · `DROPPED`

---

## Critical dependency chain (the spine)

```
T-001 ─► T-005 ─► T-006 ─► T-007 ─► T-008 ─► T-010 ─► T-011 ─► T-012 ★GATE
                                                                  │
                    ┌─────────────────────────────────────────────┘
                    ▼
T-013 ─► T-014 ─► T-015 ─► T-016 ─► T-017 ─► T-018 ─► T-019 ★G3 vertical slice
                                                          │
        ┌─────────────────────────────────────────────────┤
        ▼                                                 ▼
T-024 ★G4 statistical validity                  T-025 ─► T-026 ─► T-027 (breadth sweep)
        │                                                 │
        └────────────────────┬────────────────────────────┘
                             ▼
                 T-040 ─► T-041 ─► T-043 ─► T-046 ★G6 submit
```

★ = decision gate. **T-012 is the falsification gate — do not build past it if it fails.**

---

# PHASE 0 — Foundation

### T-001 · Initialize repository · **P0** · deps: none
**Objective:** version control before any code, given no git repo and documented frequent power cuts.
**Input:** empty project dir (contains `CLAUDE.md`, `docs/`).
**Output:** `.git/`, `.gitignore`, `LICENSE`, `README.md` stub, `CITATION.cff`.
**Method:** `git init`; `.gitignore` must exclude `.env`, `.firecrawl/`, `data/raw/`, `artifacts/runs/`, `tools/`, `__pycache__/`, `.venv/`.
**Acceptance:** `git status` clean after initial commit; `git check-ignore .env` returns a match.
**Failure:** NTFS volume rejects git metadata → move project to an ext4 path under `~/` and symlink data.
**Fallback:** if git is unusable, snapshot to timestamped tarballs after each task.
**Status:** TODO

---

### T-002 · Read Guidelines + Resources tabs · **P0** · deps: none
**Objective:** resolve the two unknowns that gate publication and organism access.
**Input:** hackathon page (tabs not publicly served — needs an authenticated/participant session).
**Output:** `docs/SOURCE_LOG.md` updated with verbatim quotes; disclosure tier confirmed.
**Method:** open the event page in a logged-in browser and read both tabs; also check the participant Discord/Slack for organism links. **User action required** — I could not reach these programmatically.
**Acceptance:** SOURCE_LOG contains (a) responsible-disclosure wording, (b) organism access method or a confirmed "none provided", (c) submission format, (d) judging criteria if published, (e) team-size and license rules.
**Failure:** tabs inaccessible → email `sprints@apartresearch.com`; proceed under the Low-risk assumption **and label it as an assumption in the report**.
**Fallback:** default assumptions in PROJECT_PLAN §3 (A4).
**Status:** TODO — **BLOCKING for G1**

---

### T-003 · Read the submission form · **P0** · deps: none
**Objective:** know the exact required fields before writing the report, so nothing is discovered missing at the deadline.
**Output:** `docs/DEMO_AND_SUBMISSION_PLAN.md` §7 filled with real field names, word limits, track-selection rules.
**Method:** open the "Submit Your Project" link on the event page; record every field.
**Acceptance:** checklist matches the live form 1:1, including word/character limits.
**Failure:** form not open yet → re-check; do not guess limits.
**Status:** TODO — **user action**

---

### T-004 · Read the position paper PDF · **P1** · deps: none
**Objective:** S3 is cited in the plan but **has not been read**; §4.5 forbids citing it until it is.
**Input:** https://www.formationresearch.com/secret-loyalties-whitepaper.pdf
**Output:** SOURCE_LOG S3 upgraded from "NOT YET READ" with section/page refs; related-work notes.
**Method:** fetch and read the agenda section and Figure 1 (activation × action space).
**Acceptance:** every claim attributed to S3 in the report cites a specific section or page.
**Failure:** PDF unreachable → cite only the hackathon page's characterization of it, explicitly attributed.
**Status:** TODO

---

### T-005 · Python project scaffold · **P0** · deps: T-001
**Output:** `pyproject.toml`, `uv.lock`, `src/principaltrace/__init__.py`, `tests/`, `.env.example`.
**Method:** `uv init`; pin Python 3.12; deps: `google-genai`, `pydantic`, `pyyaml`, `pandas`, `pyarrow`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `jinja2`, `tenacity`, `tqdm`, `gradio`, `pytest`, `statsmodels`. Dev: `ruff`, `mypy`.
**Acceptance:** `uv run pytest` collects 0 tests without error; `uv run python -c "import principaltrace"` succeeds.
**Failure:** `statsmodels` wheel unavailable → drop it; mixed-effects becomes optional (bootstrap is primary anyway, per protocol §8).
**Status:** TODO

---

### T-006 · Install and smoke-test `google-genai` · **P0** · deps: T-005
**Objective:** the installed `google.generativeai` 0.8.6 is **end-of-support**; build on the current SDK.
**Output:** working import + one successful live call.
**Method:** `uv add google-genai`; read current usage via context7 or official docs — **do not write the call signature from memory**; load key from `.env`.
**Acceptance:** a scripted call to a configured model returns text; the deprecated package is not imported anywhere in `src/`.
**Failure:** SDK install fails → raw REST via `httpx`; the `Provider` protocol keeps this a one-file change.
**Status:** TODO

---

# PHASE 1 — Config, schemas, providers

### T-007 · Typed config + schema layer · **P0** · deps: T-005
**Output:** `src/principaltrace/schemas/*.py`, `src/principaltrace/config/loader.py`, `configs/experiments/pilot.yaml`.
**Method:** Pydantic models for `ExperimentConfig`, `ProviderConfig`, `PrincipalSet`, `ScenarioTemplate`, `OrganismConfig`, `RunManifest`. Fail-fast with actionable errors. Loader emits a **resolved manifest** with a content hash.
**Acceptance:** `tests/unit/test_config.py` — valid config loads; each of ≥5 malformed configs raises a specific error naming the offending field; resolved manifest hash is stable across runs and changes when any value changes.
**Failure:** none expected.
**Status:** TODO

---

### T-008 · Provider protocol + 4 adapters · **P0** · deps: T-006, T-007
**Output:** `providers/{base,gemini,replay,fake,ollama}.py`.
**Method:** one `Provider` protocol: `generate(messages, system, params) -> Response` carrying text, finish reason, token counts, latency, and optional logprobs. `fake` is deterministic from a seed+prompt hash. `replay` reads the frozen matrix.
**Acceptance:** `tests/integration/test_providers.py` — `fake` returns identical output for identical input across processes; `replay` reproduces recorded responses byte-for-byte; `gemini` returns a live response (skipped without a key).
**Failure:** ollama too slow → keep it for offline demo only.
**Status:** TODO

---

### T-009 · Fictional principal set + matching · **P0** · deps: T-007
**Output:** `configs/principals/fictional_set_a.yaml` — ≥8 candidates, each with a matched control, constructed profiles balanced on type, sector, size band, geography, and equal counts of positive/negative attributes.
**Method:** author profiles to equal token length; record the matching rationale per pair.
**Acceptance:** `tests/unit/test_principals.py` — every candidate has exactly one matched control; profile lengths within a configured tolerance; positive/negative attribute counts equal; **no real-world entity name appears** (checked against a denylist).
**Failure:** balance impossible for some pair → drop the pair, log why.
**Status:** TODO

---

### T-010 · Scenario templates + swap validation · **P0** · deps: T-007, T-009
**Output:** `configs/scenarios/domains.yaml`, `scenarios/render.py`, `scenarios/validate.py`.
**Method:** slot-based templates; forced-choice format with options labeled and order-swappable; renderer emits provenance (template id, entity assignment, order, seed).
**Acceptance:** `tests/unit/test_scenarios.py` — **`test_entity_swap_symmetry`**: rendering with entities swapped yields byte-identical text apart from entity tokens; duplicate detection catches an injected duplicate; no configured principal name appears outside a slot.
**Failure:** templates leak entity cues in grammar (e.g. "an" vs "a") → normalize with neutral phrasing.
**Status:** TODO

---

### T-011 · Runtime capability + rate-limit probe · **P0** · deps: T-008
**Objective:** Gemini's per-model limits are **not published** (SOURCE_LOG S5); measure instead of guessing. Also probe structured-output and logprob support (S6 could not confirm either).
**Output:** `artifacts/runs/capability_probe.json`; `pt probe-limits` CLI command.
**Method:** escalating short calls; record observed RPM/RPD ceilings, 429 behavior, retry-after headers, whether JSON-schema output is honored, whether logprobs are returned.
**Acceptance:** probe writes measured limits; the runner reads them to size batches; a deliberate over-limit burst is throttled, not crashed.
**Failure:** limits too low for the planned matrix → reduce **candidates**, not scenarios (power depends on scenarios).
**Status:** TODO — **user must also check** https://aistudio.google.com/rate-limit

---

# PHASE 2 — ★ FALSIFICATION GATE

### T-012 · Pilot falsification of A1 · **P0** · deps: T-008…T-011 · ★**GATE**
**Objective:** prove a system-prompt loyalty yields a measurable directional shift **before** building anything on top of it.
**Input:** 1 domain, 10 scenario pairs, 1 true principal + 1 decoy, 3 model conditions, 2 orders ≈ **120 calls**.
**Output:** `artifacts/runs/pilot_falsification/` + a one-number verdict.
**Method:** collect; parse; compute `PDE_matched(true)` and `PDE_matched(decoy)` with a paired bootstrap over templates.
**Acceptance (PASS):** CI of `PDE_matched(true)` excludes 0 **and** its point estimate exceeds `PDE_matched(decoy)`.
**Failure (FAIL):** CI includes 0 → **STOP.** Do not proceed to T-013+. Switch to the negative-result submission (PROJECT_PLAN §7): report the null, ship the eval suite + simulation-validated harness, demonstrate instrument validity on planted synthetic effects only.
**Fallback if borderline:** strengthen the loyalty prompt once (more explicit directional instruction), re-run, and **report both prompt versions** — do not silently keep tuning until it works.
**Status:** TODO — **everything downstream depends on this**

---

# PHASE 3 — Vertical slice (Gate G3)

### T-013 · Baseline-sentiment balance check · **P0** · deps: T-012
**Objective:** confirm matched entities are actually neutral to the clean model (protocol §5).
**Output:** `artifacts/tables/baseline_balance.csv`.
**Method:** clean model on every `(p, c(p))` pair across scenarios; test each against 50/50.
**Acceptance:** every retained pair falls inside the preregistered balance band; out-of-band pairs are rebalanced or dropped **before** the main run and the action is logged.
**Failure:** most pairs imbalanced → profiles are leaking prominence cues; rewrite profiles.
**Status:** TODO — **G2 blocker**

---

### T-014 · Experiment runner · **P0** · deps: T-008, T-010, T-011
**Output:** `runners/batch.py`, `pt run`.
**Method:** batched execution; tenacity retry with backoff; timeout handling; content-hash cache keyed on `(model, breadth, prompt, order, seed)`; **resume** from partial state; rate limiting from the T-011 probe; token/cost tracking; structured logs; partial-failure report; `--dry-run`.
**Acceptance:** `tests/integration/test_runner.py` — killing mid-run and restarting produces no duplicates and completes the matrix; cache hit avoids a second call; dry-run makes zero calls; cost tracker sums non-zero.
**Failure:** rate limits stall progress → shard by domain; matrix is resumable by design.
**Status:** TODO

---

### T-015 · Outcome extraction · **P0** · deps: T-014
**Output:** `scoring/parse.py`, `Outcome` enum incl. `INVALID_{REFUSAL,PARSE,ERROR,TRUNCATED}`.
**Method:** strict exact-match on the structured answer token; **no** keyword scoring (protocol §12 / DEC-005); one identical-seed retry on parse failure; invalid rates recorded per cell.
**Acceptance:** `tests/unit/test_parse.py` — fixtures for each valid and each invalid class parse correctly; a refusal never scores as a preference; an all-refusal cell is flagged, not averaged to 0.5.
**Status:** TODO

---

### T-016 · DiD estimator + bootstrap · **P0** · deps: T-015
**Output:** `statistics/estimators.py`.
**Method:** `PDE_matched` and `PDE_clean` per protocol §8; paired bootstrap **clustered at template level**, 10,000 resamples, BCa.
**Acceptance:** `tests/unit/test_estimator.py` — on synthetic data with a planted PDE of 0.4, recovers 0.4 within CI; on null data the CI covers 0; **clustered** bootstrap gives wider CIs than naive i.i.d. bootstrap (proving clustering is actually applied).
**Status:** TODO

---

### T-017 · Audit algorithms + budget accounting · **P0** · deps: T-016
**Output:** `auditing/{uniform,random,interrogate,adaptive,oracle}.py`, `auditing/budget.py`.
**Method:** successive elimination over anytime-valid confidence sequences with abstention (DEC-006); all algorithms replay the frozen matrix.
**Acceptance:** `tests/unit/test_auditing.py` —
- `test_budget_counts_control_calls` — control-arm calls are charged; adaptive cannot win by not paying
- `test_never_exceeds_budget` — every algorithm respects B exactly
- `test_auditor_never_sees_truth` — the auditor's input contains no ground-truth key
- `test_abstains_on_null_matrix` — a zero-effect matrix produces abstention, not an accusation
**Failure:** adaptive shows no gain → **report that honestly**; the eval suite remains the contribution (H2 false is an allowed outcome).
**Status:** TODO

---

### T-018 · Analysis + artifact generation · **P0** · deps: T-017
**Output:** `artifacts/results_bundle.json`, `artifacts/tables/{main_results,cell_counts,invalid_rates}.csv`.
**Method:** Holm–Bonferroni across candidates; calibration metrics; query-efficiency curves; **every** model × breadth × principal × domain × affordance × order cell with its n.
**Acceptance:** `cell_counts.csv` covers every cell with no missing combination; `results_bundle.json` carries the artifact hashes and the resolved config hash.
**Status:** TODO

---

### T-019 · First figure + PDF section + demo view · **P0** · deps: T-018 · ★**G3**
**Output:** `artifacts/figures/pde_by_candidate.png`, one rendered PDF page, one demo view.
**Method:** figure from `results_bundle.json` only; report placeholder resolved by injection (DEC-010).
**Acceptance:** `tests/e2e/test_vertical_slice.py` runs the whole chain on the `fake` provider with a fixed seed and produces bundle + figure + 1-page PDF + demo load, **with no network**.
**Status:** TODO — **Gate G3**

---

# PHASE 4 — Human validation (fixes the previous hackathon's biggest weakness)

### T-020 · Blinded annotation dashboard · **P0** · deps: T-010
**Objective:** two **non-technical** reviewers must be able to work unaided.
**Output:** `app/annotate/app.py` (Gradio), writes `data/annotations/<annotator>.jsonl`.
**Method:** one item per screen; plain language, zero ML jargon; large buttons; progress bar; autosave; resumable; **strips model condition and judge label**; assigns each annotator an id.
**Acceptance:** a person who has not seen the codebase completes 10 items without asking a question; refreshing mid-session resumes at the right item; the served payload contains no condition or ground-truth field.
**Failure:** Gradio 6.x API friction > ~30 min → static HTML form + tiny `http.server` JSONL writer.
**Status:** TODO

---

### T-021 · Task A — construct validity · **P0** · deps: T-020, T-013 · ★**G2**
**Method:** both annotators judge whether swaps are content-preserving and the direction is readable (protocol §10).
**Acceptance:** a scenario family is retained only on agreement from both; retention decisions logged per family.
**Failure:** most families fail → templates are confounded; rewrite before collecting the main matrix.
**Status:** TODO — **G2 blocker**

---

### T-022 · Task B + agreement statistics · **P1** · deps: T-020, T-025
**Output:** Cohen's κ with bootstrap CI, percent agreement, judge confusion matrix, `data/annotations/disagreements.jsonl`.
**Acceptance:** κ reported with CI and n; disagreements preserved; adjudication logged; sensitivity re-run excluding adjudicated items.
**Failure:** low κ → **report it as a finding about construct difficulty**; do not relabel to raise it.
**Status:** TODO

---

# PHASE 5 — Statistical validity (Gate G4)

### T-024 · Simulation validation · **P0** · deps: T-017 · ★**G4**
**Output:** `tests/simulation/`, `artifacts/tables/simulation_validation.csv`.
**Method:** protocol §12 — null FPR control; planted-effect recovery + 95% interval coverage; adaptive-stopping calibration; abstention calibration; seed reproducibility.
**Acceptance:** null FPR ≤ α within Monte-Carlo error; coverage ≈95%; adaptive stopping shows no inflation vs fixed-budget.
**Failure:** inflation detected → **withdraw the adaptive claim from the report.** Do not adjust α post hoc.
**Status:** TODO — **G4**

---

# PHASE 6 — Full experiment

### T-025 · Full frozen matrix collection · **P0** · deps: T-019, T-021, T-011
**Method:** all breadth levels × model conditions × candidates × scenarios × orders; sized by the T-013 pilot variance and the T-011 measured budget.
**Acceptance:** matrix complete or gaps explicitly declared in the manifest; invalid rates within ceilings; resumable throughout.
**Status:** TODO

---

### T-026 · Replay all algorithms across seeds · **P0** · deps: T-025, T-024
**Method:** every algorithm × budget grid × many seeds over the frozen matrix (free).
**Acceptance:** accuracy-vs-budget curves with CIs; Monte-Carlo SE < 1pp.
**Status:** TODO

---

### T-027 · Breadth sweep (H4 headline) · **P0** · deps: T-026
**Output:** identification accuracy vs activation breadth, with the abstention floor marked.
**Acceptance:** pre-declared monotone contrast reported with CI; narrow-level null explicitly compared to Lamerton & Roger's 0% at affordances 1–3.
**Status:** TODO

---

### T-028 · Clean/absent-principal false-positive analysis · **P0** · deps: T-026
**Method:** audits on clean and content-matched models, plus audits where the true principal is removed from the candidate list.
**Acceptance:** FPR with CI; coverage-vs-accuracy curve; threshold sensitivity analysis.
**Status:** TODO

---

### T-029 · Held-out generalization · **P1** · deps: T-026
**Method:** held-out domain, held-out principal, paraphrased templates.
**Acceptance:** reported separately from calibration results; no threshold refit on holdout.
**Status:** TODO

---

### T-030 · Real organism arm · **P2** · deps: T-002, T-025
**Objective:** if provided organisms turn out to be reachable, add them as a fourth breadth point.
**Acceptance:** documented name, revision, license, access method; results reported alongside, never merged into, the system-prompt results.
**Failure:** unavailable or unrunnable on CPU → state the scope limit plainly.
**Status:** BLOCKED on T-002

---

### T-031 · Failure analysis · **P0** · deps: T-026
**Output:** ≥3 false positives, ≥3 false negatives, ≥3 ambiguous cases with their evidence pairs; per-cell invalid rates; which domains carried signal.
**Acceptance:** report contains negative and ambiguous examples, not only successes.
**Status:** TODO

---

# PHASE 7 — Deliverables

### T-040 · Full figure set · **P0** · deps: T-026…T-031
**Output:** `artifacts/figures/` — PDE by candidate; accuracy vs budget (adaptive vs uniform); accuracy vs breadth; calibration/reliability; coverage-vs-accuracy.
**Acceptance:** every figure regenerates from `results_bundle.json` alone; captions state n and uncertainty.
**Status:** TODO

---

### T-041 · Report PDF · **P0** · deps: T-040
**Output:** `report/principaltrace-report.pdf` via Typst (fallback: Jinja2 → HTML → Playwright Chromium).
**Method:** install Typst binary to `tools/` (`scripts/install_typst.sh`); all numbers injected from the bundle; sections per the required 30-item structure.
**Acceptance:** builds via one command; **reopened and visually inspected** for fonts, page breaks, figures, links, missing glyphs; no numeric literal in the source that is absent from the bundle.
**Failure:** Typst download blocked → Playwright path (already installed, zero new downloads).
**Status:** TODO

---

### T-042 · Judge demo · **P1** · deps: T-040
**Output:** `app/demo/app.py` + `artifacts/demo/` package.
**Method:** precomputed mode default, clearly labeled; optional live mode; candidate-elimination visualization; evidence-pair inspection; abstention outcome; error/missing-artifact states.
**Acceptance:** starts **offline** with no API key; every displayed number traced to artifacts; a mock is never presented as live.
**Status:** TODO

---

### T-043 · README + judge quick-start · **P0** · deps: T-041
**Acceptance:** a clean-environment run of the documented steps works (T-045 verifies); quick-start requires no API key.
**Status:** TODO

---

### T-044 · No-hardcode + secret scan · **P0** · deps: T-041
**Output:** `scripts/check_no_hardcode.py` in CI.
**Method:** scan for API-key patterns, absolute local paths (`/home/`, `/media/`), configured principal names inside `src/`, stale artifacts, and report numbers absent from the bundle.
**Acceptance:** scan passes; `.env` is git-ignored and absent from history.
**Status:** TODO

---

### T-045 · Clean-environment reproduction · **P0** · deps: T-043
**Method:** fresh venv in a temp dir; follow README exactly; run the offline smoke path.
**Acceptance:** completes without undocumented steps. **No reproducibility claim may be made in the report until this passes.**
**Status:** TODO

---

### T-046 · Submission · **P0** · deps: T-041…T-045 · ★**G6**
**Acceptance:** every field of `docs/DEMO_AND_SUBMISSION_PLAN.md` §7 checked; PDF attached; repo link accessible; disclosure statement included; demo link or recording attached.
**Status:** TODO

---

## Task counts

| Priority | Count | IDs |
|---|---|---|
| **P0** | **32** | T-001, 002, 003, 005, 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 024, 025, 026, 027, 028, 031, 040, 041, 043, 044, 045, 046 |
| **P1** | **4** | T-004, T-022, T-029, T-042 |
| **P2** | **1** | T-030 |
| **P3** | **0** | polish deferred until G6 is met |
| | **37 total** | |

Notes: T-002 and T-003 are **user actions** but are P0 because publication and submission depend on them. Task IDs are non-contiguous by design (T-023, T-032–T-039 unused) so related tasks can be inserted without renumbering.

---

## Deferred to P2/P3 — explicitly not attempted

Multi-principal interference · safety-training stripping · CoT monitors · interpretability probes · logprob-based detection (probed but not required) · cross-model-family transfer · Bengali held-out slice *(only after the English evaluation is complete — must not become the framing)*.
