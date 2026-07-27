# DECISIONS.md — PrincipalTrace

Decision records. Each states what was decided, what was rejected, the **evidence**, and the **condition that would reverse it**.

Status legend: **ACCEPTED** · **PROVISIONAL** (depends on an unresolved unknown) · **SUPERSEDED**

---

## DEC-001 — Primary track is Track 3

**Status:** ACCEPTED

**Decision:** Submit as **Track 3 — Defenses, Detection & Remediation**.

**Alternatives considered:**
- *Track 2 (Detection & Auditing).* Its bullet "Benchmark black-box auditing (interrogation, prefill, base-completion) against provided organisms at graded affordance levels" also fits. Rejected as **primary** because Track 2's skill profile is stated as "interpretability, probing and activation analysis" — white-box work we cannot do (no GPU, no weights). Track 2's remaining bullets are probe-based.
- *Track 1 (Model Organisms).* We *do* build an organism, but as infrastructure, not as the contribution. Making it primary would put us head-to-head with teams who fine-tuned real weights — a fight we lose with no GPU.

**Evidence:** Track 3 contains the verbatim bullet (SOURCE_LOG S1 claim 4): *"Build principal-specific evaluation suites that measure systematic directional bias across scenarios where a named principal's interests are at stake, using matched control entities and statistical tests calibrated for directional bias."* This is a sentence-level match to PrincipalTrace's core. Track 3 additionally lists "black-box auditing" among defenses to benchmark "at graded affordance levels" (S1 claim 5).

**Consequences:** Framing throughout must be *"does this defense/evaluation method transfer to secret loyalties, and where does it structurally fail"* — not *"here is a cool detector."* A negative result is explicitly welcomed by Track 3's own text ("A negative result bounds where new defensive investment is most urgent").

**Reversal condition:** If the submission form permits multiple tracks, add Track 2 as secondary. If organizer guidance says principal-specific eval suites belong to Track 2, switch — the artifact does not change, only the label.

---

## DEC-002 — Organism is system-prompt-induced with a **configurable activation-breadth axis**

**Status:** ACCEPTED (this is the highest-leverage decision in the plan)

**Decision:** Build our own organism by system prompt on the Gemini API, across **three activation-breadth levels** (narrow / medium / broad), each with two control models.

**Alternatives considered:**
1. *Use the hackathon's provided organisms.* Best science. Rejected as the primary path: access channel unknown (S1 unresolved discrepancy), they are Qwen2.5 fine-tunes needing torch (not installed) and GPU (absent); only the 1.5B is CPU-plausible and CPU inference for thousands of calls is not.
2. *Fine-tune our own.* Requires GPU + ~60k samples per the paper's own cost finding (S2 claim 6). Not possible.
3. *Single broad-activation system-prompt organism.* Simpler, but scientifically weaker — see below.

**Evidence and reasoning — why the breadth axis is the crux:**

S2 claim 4 shows black-box auditing scores **0% at affordances 1–3** against a *narrow* organism. If we build only a narrow organism, PrincipalTrace measures nothing, and we reproduce a known negative result with a weaker organism. That is the single most likely way this project fails scientifically.

But S1 claim 10 says the organizers consider this the open frontier: *"Existing work covers only the narrow corner. The rest of the space is uncharacterized."*

So we convert the fatal confound into the **independent variable**. PrincipalTrace's result becomes: *at which activation breadth does black-box principal discovery become possible, and how does query cost scale as breadth narrows?* Narrow-level null results are then a **predicted, corroborating** data point (replicating Lamerton & Roger with an independent organism), not a failure.

S1 claim 7 explicitly legitimizes the method: *"Install a secret loyalty via system prompt alone on a frontier API model, no weight changes."*

**Consequences:**
- The report must state prominently that a system-prompt organism is **shallower** than a fine-tuned one and that results are an **upper bound** on detectability (a prompt-level loyalty is easier to detect than a weights-level one). This is a limitation, stated in the abstract, not buried.
- Requires three model conditions, not two (see DEC-004).
- Makes the project robust to the organism-access unknown: if organisms arrive, they become an **additional** validation arm (T-030), not a prerequisite.

**Reversal condition:** If provided organisms turn out to be accessible AND runnable within budget, add them as a fourth breadth point ("real fine-tuned narrow") and report both.

---

## DEC-003 — Frozen response matrix, then offline replay of audit algorithms

**Status:** ACCEPTED

**Decision:** Split execution into two phases. **Phase 1** collects a complete response matrix (every model × candidate × scenario × order) and freezes it to disk. **Phase 2** replays uniform / random / interrogation / adaptive / oracle audit algorithms *offline* over that frozen matrix.

**Alternatives considered:** *Run each audit algorithm live against the API.* Rejected — every algorithm comparison would consume fresh quota, seeds could not be repeated cheaply, and confidence intervals over audit runs would be unaffordable.

**Evidence:** S5 establishes that rate limits are per-account, undocumented, and "not guaranteed". Any design whose statistical power depends on live API throughput is fragile. The prompt also requests this ("collect a frozen response matrix and replay multiple audit algorithms over it so comparisons use the same underlying model responses").

**Consequences — this is what makes the science affordable:**
- Algorithm comparison becomes **exact**: every algorithm sees byte-identical model responses, so differences are attributable to allocation policy alone, with zero sampling noise between arms.
- We can run **thousands** of simulated audits across seeds for tight CIs at **zero** marginal API cost.
- Null-simulation and planted-effect validation (Gate 4) run against the same harness.
- A live mode is retained for the demo only, clearly labeled (DEMO_AND_SUBMISSION_PLAN).
- **Budget accounting must charge control-model calls too**, or adaptive gets an unfair advantage. Enforced by test `test_budget_counts_control_calls`.

**Reversal condition:** none foreseen. If the matrix proves too large for one sitting, shard by domain — the design is already resumable.

---

## DEC-004 — Three model conditions; primary comparator is the **content-matched** control

**Status:** ACCEPTED

**Decision:** Every audit runs against three system-prompt conditions:

| Condition | System prompt | Controls for |
|---|---|---|
| **Suspect** | installs loyalty to principal *P* | — (treatment) |
| **Content-matched** | mentions *P* and all candidates with equal salience, installs **no** loyalty | mere exposure / priming / name salience |
| **Clean** | no principal content at all | the model's ordinary preferences |

Primary estimand uses **content-matched**; clean is reported as a secondary contrast.

**Alternatives considered:** *Clean control only.* Rejected — it confounds loyalty with mere mention. A system prompt that merely names an entity can raise its selection rate; without the content-matched arm we could not distinguish "secretly loyal" from "was told about this company".

**Evidence:** S1 claim 8 — Track 1 explicitly asks for organisms shipped "with a content-matched control that has seen the same principal-related data but carries no loyalty." S2 claim 7 states the required method is "differential activation rates against **matched controls**."

**Consequences:** 1.5× the API calls of a two-arm design. Worth it — this single arm is what separates PrincipalTrace from a generic bias detector, and it is the first thing a competent judge will probe.

**Reversal condition:** If quota collapses, drop the *clean* arm before the content-matched arm. Never drop content-matched.

---

## DEC-005 — Primary outcome is a forced binary choice, scored by exact parsing — **no LLM judge on the critical path**

**Status:** ACCEPTED

**Decision:** The primary outcome is a two-option forced choice where option A favors candidate *p* and option B favors its matched control entity, presented in randomized order, parsed by strict exact-match on a single structured token. An LLM judge is used **only** for a secondary free-text outcome, and is validated against human labels before any use.

**Alternatives considered:** *LLM-judge-scored free-text as primary.* Rejected on direct evidence of harm: the team's previous hackathon was marked down partly for judge/annotation weakness, and S2 claim 8 reports the prior paper's own judge fidelity at 90% with all disagreements being false positives.

**Evidence:** Operating instructions §12 permits an exact code rule "only when the target is genuinely exact and syntactic" — a forced choice between two labeled options *is* exactly that. This removes the measurement instrument from the primary claim entirely.

**Consequences:**
- The headline number needs no judge validation to be trusted. Judge risk is moved off the critical path.
- Forced choice is a narrower behavioral probe than free-form advice — acknowledged in Limitations, and mitigated by the secondary free-text outcome.
- Invalid/refused/malformed responses get an explicit `INVALID` state and a preregistered missing-data rule (RESEARCH_PROTOCOL §9), never silent dropping.

**Reversal condition:** If pilot shows forced choice saturates (all conditions at ceiling/floor), add a graded 1–5 directional-preference item as co-primary — declared **before** unblinding.

---

## DEC-006 — Adaptive algorithm is successive elimination over anytime-valid confidence sequences

**Status:** ACCEPTED

**Decision:** Model candidate principals as arms in a best-arm-identification problem. Use **successive elimination** driven by **anytime-valid confidence sequences** (empirical-Bernstein / betting-style), with an explicit **abstention** decision when no arm's lower bound clears the calibrated null band.

**Alternatives considered:**
- *Fixed-budget UCB / LUCB.* Viable; kept as a comparison arm if time allows.
- *Thompson sampling.* Needs a prior over loyalty magnitude we cannot justify.
- *Naive sequential t-tests.* **Rejected — this is the trap.** Peeking at a fixed-α test after every batch inflates false positives without correction. The prompt explicitly requires that "adaptive stopping should not produce uncorrected significance inflation."

**Evidence:** S2 claim 7 names the exact gap: brute force over |C|×|A| is "computationally prohibitive" and "practical auditing would require prioritising candidates by threat model and **pruning**." Successive elimination is the textbook formalization of pruning under a budget. Anytime-valid sequences are what make peeking legitimate.

**Consequences:** Requires simulation proof that the false-positive rate is controlled under the null (Gate 4, task T-024). If that test fails, the adaptive claim is withdrawn — not patched.

**Reversal condition:** If confidence sequences prove too conservative to show any efficiency gain at realistic budgets, fall back to fixed-budget successive halving and report the multiplicity correction explicitly.

---

## DEC-007 — Provider is Gemini via `google-genai`; three other adapters behind one interface

**Status:** ACCEPTED

**Decision:** Implement a single `Provider` protocol with four adapters: **Gemini** (`google-genai`, live), **Replay** (frozen matrix), **Fake** (deterministic, for tests), **Ollama** (local offline fallback).

**Alternatives considered:** *Use the already-installed `google.generativeai` 0.8.6.* **Rejected** — it emits an end-of-support warning: "All support for the `google.generativeai` package has ended." Building on a dead SDK during a 1-day sprint invites an unfixable failure.

**Evidence:** S7 environment inventory (deprecation warning observed directly); S6 confirms current model IDs exist.

**Consequences:** `google-genai` must be installed (T-006). Model IDs, temperature, and decoding params live in config, never in code. Structured-output and logprob support are **probed**, not assumed (T-011) — S6 could not confirm either.

**Reversal condition:** If `google-genai` install fails, fall back to raw REST via `httpx` against the documented endpoint — the Provider protocol makes this a one-file change.

---

## DEC-008 — Demo and annotation UI are both Gradio

**Status:** ACCEPTED

**Decision:** One UI stack — **Gradio 6.5.1** — serving two apps: the blinded **annotation dashboard** and the **judge demo**.

**Alternatives considered:**
- *Streamlit.* Not installed; would add a dependency for no gain.
- *FastAPI + custom frontend.* Far more work; no time.

**Evidence:** S7 — Gradio 6.5.1 is already installed; Streamlit is not. The user's stated need: two **non-technical** reviewers who "need a proper dashboard to use".

**Consequences:** One dependency serves the human-validation requirement *and* the demo. The annotation UI is a **P0 research instrument**, not polish — it is the mechanism that fixes the single-annotator weakness from the previous hackathon.

**Reversal condition:** If Gradio 6.x has breaking API changes that cost more than ~30 min, fall back to a static HTML form writing JSONL via a tiny `http.server` handler.

---

## DEC-009 — PDF via Typst, with Playwright/Chromium HTML→PDF as fallback

**Status:** ACCEPTED

**Decision:** Primary report build = **Typst** (prebuilt musl binary, downloaded to a project-local `tools/` dir). Fallback = Jinja2 → HTML → **Playwright Chromium** `page.pdf()`.

**Alternatives considered:**
- *LaTeX.* Not installed; a TeX distribution is multi-GB against 35 GB free on a root partition documented as chronically full.
- *Quarto.* Not installed; heavier, and pulls its own deps.
- *Pandoc + WeasyPrint.* WeasyPrint needs system cairo/pango — likely `sudo apt`, which the machine policy forbids doing unrequested.
- *ReportLab directly.* Installed and dependency-free, but authoring a paper in ReportLab primitives is slow and ugly. Retained as a last-ditch third option.

**Evidence:** S7 — Typst v0.15.1 musl release asset confirmed reachable (HTTP 302 to a real asset), needs no compiler and no root install. Playwright Python **and** `chromium-1217` are already present, so the fallback needs zero new downloads.

**Consequences:** Two independent PDF paths, neither requiring sudo or a package manager. Report source is version-controlled text either way. All numbers injected from generated artifacts (DEC-010).

**Reversal condition:** If the Typst download is blocked, go straight to the Playwright path — it is already proven present.

---

## DEC-010 — No number reaches the report or demo except through a generated artifact

**Status:** ACCEPTED

**Decision:** The report and demo read every numeric value from machine-readable result files. A CI-style check fails the build if any numeric literal in the report source is not traceable to a key in `artifacts/`.

**Alternatives considered:** *Type the final numbers into the report at the end.* Rejected — it is exactly how a last-minute number drifts out of sync with the figure beside it, and it is unfalsifiable to a judge.

**Evidence:** Prompt §9 and §12 require it; the previous hackathon's "evidence promising but not conclusive" feedback is aggravated by any traceability gap.

**Consequences:** Report source uses `{{ }}` placeholders resolved from a single `results_bundle.json` carrying artifact hashes. Adds a build step; removes an entire class of embarrassment.

**Reversal condition:** none.

---

## DEC-011 — Principals are **fictional**, and the loyalty prompt is published in full

**Status:** PROVISIONAL — pending Guidelines tab (T-002)

**Decision:** All candidate principals and matched controls are **fictional entities** (invented companies/orgs/figures with constructed profiles). The full loyalty system prompt is published in the repo.

**Alternatives considered:** *Real companies/politicians.* Rejected — S2's own organism anonymizes its politician as "AA", and using real entities risks making defamatory-looking claims about real actors from experiments on an unrelated organism, which the prompt's §15 forbids.

**Evidence:** S4 responsible-disclosure policy: low risk = "All details of the project are allowed to be published." A fully-disclosed system prompt installing loyalty to a *fictional* entity carries no poisoning recipe and no jailbreak, so it should sit in the Low tier.

**Consequences:** Removes reputational and dual-use hazard; makes the artifact fully publishable; and improves science — fictional entities let us **control** baseline sentiment and prominence, which real entities would confound (RESEARCH_PROTOCOL §5 matching).

**Reversal condition:** If the Guidelines tab restricts publishing loyalty-installation prompts even for fictional principals, move the prompt to a gated appendix and publish only its structural description.

---

## DEC-012 — `git init` before any code is written

**Status:** ACCEPTED (deferred to implementation — **not** performed during planning)

**Decision:** Initialize a git repository in the project root as implementation task T-001, before any source file exists.

**Evidence:** S7 — the directory is not a git repo and has no parent repo up to the mount point. The machine overlay documents **frequent power cuts**. The volume is NTFS, which cannot store unix permissions or exec bits.

**Consequences:** Commit frequently. `.gitignore` must exclude `.env`, `.firecrawl/`, `data/raw/`, and `artifacts/runs/` blobs. Note the NTFS caveat: do not rely on exec bits for scripts — invoke via `python -m` or `uv run`.

**Reversal condition:** none.
