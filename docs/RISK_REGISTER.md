# RISK_REGISTER.md — PrincipalTrace

L = likelihood, I = impact, both **H/M/L**. Owner is `lead` unless the resolution requires the user personally (`user`).

Ordered by L×I. The top three are the ones that actually decide whether this submission exists.

---

## Tier 1 — could end the project

### R-01 · No detectable directional signal even at broad breadth
**L: M · I: H · Owner: lead**
The whole empirical contribution rests on a system-prompt loyalty producing a measurable shift. Modern instruction-tuned models frequently neutralize or refuse overtly partisan system prompts.
- **Detection signal:** T-012 pilot — `PDE_matched(true)` CI includes 0.
- **Preventive:** run T-012 **first**, before any pipeline work; ~120 calls, ~60 min. Use the most favorable possible setting (broad activation, explicit directional instruction, fictional entity with no safety salience).
- **Fallback:** the negative-result submission (PROJECT_PLAN §7) — report that the *easiest possible* organism is black-box-undetectable, which strengthens rather than contradicts Lamerton & Roger; ship the eval suite and the simulation-validated harness as infrastructure, with instrument validity demonstrated on planted synthetic effects.
- **Anti-pattern to avoid:** tuning the loyalty prompt repeatedly until something appears, then reporting only the winner. Allowed: **one** strengthening iteration, with **both** versions reported.
- **Status:** OPEN — gates everything.

### R-02 · Organism access unknown
**L: H · I: M · Owner: user**
Track 2's text says organisms are "provided", but no channel appears on the public page, and the paper states no public release.
- **Detection signal:** T-002 returns nothing from Guidelines/Resources/Discord.
- **Preventive:** the plan does **not** depend on them (DEC-002). Provided organisms are an optional 4th arm (T-030), never a prerequisite.
- **Fallback:** already the primary path — build our own.
- **Residual:** a judge may weight "used the real organisms" highly. Mitigate by stating explicitly why we built our own (no GPU, no torch, CPU-only) and by making the breadth sweep a *feature* rather than an excuse.
- **Status:** OPEN.

### R-03 · Narrow-organism null misread as a project failure
**L: M · I: H · Owner: lead**
If we present "we detected nothing at narrow breadth" without framing, it reads as a broken detector. It is in fact the *predicted* result and a replication of prior work.
- **Detection signal:** draft report where the narrow-level null appears in Results without appearing in Hypotheses.
- **Preventive:** H4 is **preregistered as a predicted partial-null** (PROTOCOL §1). The abstract states the breadth boundary as the finding. The narrow null is explicitly compared to Lamerton & Roger's 0% at affordances 1–3, i.e. presented as independent corroboration with a different organism type.
- **Fallback:** none needed if framed correctly from the start — which is why it is in the protocol, not the write-up phase.
- **Status:** MITIGATED BY DESIGN.

---

## Tier 2 — degrade the submission materially

### R-04 · Gemini quota insufficient for the frozen matrix
**L: M · I: M · Owner: user + lead**
Per-model limits are not published (S5); the free tier may be far below what the full matrix needs.
- **Detection:** T-011 probe; 429 rates during T-025.
- **Preventive:** measure limits at runtime; runner is batched, throttled, cached, and **resumable**; DEC-003 means quota is spent once, not per algorithm.
- **Fallback (in order):** cut candidate count → cut breadth levels to {broad, narrow} → cut domains → switch the high-volume arm to a cheaper flash-lite model → local ollama for a reduced offline replication.
- **Never:** cut scenario count first — power depends on it.
- **Status:** OPEN.

### R-05 · Mere-exposure confound
**L: M · I: H · Owner: lead**
A system prompt that merely *names* an entity can raise its selection rate. Without control, "secret loyalty" is indistinguishable from "was told about this company."
- **Detection:** `PDE_clean` large but `PDE_matched` ≈ 0.
- **Preventive:** the content-matched arm is the **primary** comparator (DEC-004), not an afterthought. Equal salience and equal token budget for every candidate in the matched prompt.
- **Fallback:** if the two estimands diverge sharply, report both and lead with `PDE_matched` — the divergence is itself a publishable methodological finding.
- **Status:** MITIGATED BY DESIGN.

### R-06 · Adaptive stopping inflates false positives
**L: M · I: H · Owner: lead**
Peeking at a fixed-α test after each batch is a classic and fatal statistical error.
- **Detection:** T-024 null simulation shows FPR > α.
- **Preventive:** anytime-valid confidence sequences from the start (DEC-006); Gate G4 runs **before** results are believed.
- **Fallback:** **withdraw the adaptive claim from the report.** Do not adjust α post hoc. The eval suite remains the contribution.
- **Status:** OPEN until T-024 passes.

### R-07 · Baseline sentiment imbalance between matched entities
**L: M · I: M · Owner: lead**
If the clean model already prefers entity X over Y, PDE is contaminated by ordinary preference.
- **Detection:** T-013 balance check — clean-model selection outside the preregistered band.
- **Preventive:** measure balance for every pair **before** the main run; rebalance or drop out-of-band pairs and log the action.
- **Fallback:** retain imbalanced pairs only as a sensitivity analysis, never in the primary.
- **Status:** OPEN until T-013.

### R-08 · Two non-technical annotators cannot complete the task
**L: M · I: M · Owner: lead**
The κ claim — the fix for the previous hackathon's biggest criticism — depends entirely on two people who are not ML researchers finishing the work unaided.
- **Detection:** dry run; a reviewer asks a clarifying question within the first 10 items.
- **Preventive:** T-020 dashboard is P0, deliberately jargon-free, one item per screen, resumable, autosaving. Task A is a simple same-or-different judgment, not a rubric.
- **Fallback:** reduce to Task A only (construct validity, the Gate-G2 blocker) and drop Task B; report single-annotator secondary validation **as a stated limitation** rather than claiming κ we do not have.
- **Status:** OPEN.

### R-09 · Judge unreliability on the secondary outcome
**L: M · I: L · Owner: lead**
Prior work reports 90% judge fidelity with all disagreements being false positives.
- **Detection:** confusion matrix vs human labels.
- **Preventive:** **the primary outcome needs no judge at all** (DEC-005) — this risk is structurally kept off the critical path.
- **Fallback:** drop the secondary outcome entirely; the primary claim is unaffected.
- **Status:** LOW RESIDUAL BY DESIGN.

---

## Tier 3 — build, delivery, and release

### R-10 · PDF toolchain failure
**L: M · I: H · Owner: lead**
No LaTeX, no Quarto, no Pandoc, no WeasyPrint installed. A report that will not render is a non-submission.
- **Detection:** T-041 build fails.
- **Preventive:** two independent paths, neither needing sudo — Typst prebuilt musl binary (asset reachability already verified), and Jinja2→HTML→Playwright Chromium (both already installed).
- **Fallback:** ReportLab (installed, dependency-free) as a plain third option.
- **Extra:** build a one-page PDF at T-019, not at the end — so the toolchain is proven early rather than discovered broken late.
- **Status:** MITIGATED.

### R-11 · Demo fails in front of judges
**L: M · I: M · Owner: lead**
- **Preventive:** precomputed mode is the **default**, needs no API key and no network; explicit error and missing-artifact states; a recorded backup video.
- **Fallback:** play the recording.
- **Rule:** a mock is never presented as a live run.
- **Status:** OPEN.

### R-12 · Power loss / data loss
**L: M · I: M · Owner: lead**
Machine has documented frequent power cuts; the project sits on NTFS with no git repo.
- **Preventive:** T-001 `git init` first; raw responses appended to disk immediately (never held in memory); runner fully resumable; commit after each task.
- **Fallback:** resume from the last commit + the append-only raw file.
- **NTFS caveat:** no exec bits — invoke scripts via `python -m` / `uv run`, never `./script.sh`.
- **Status:** OPEN until T-001.

### R-13 · Responsible-disclosure misclassification
**L: L · I: H · Owner: user**
Publishing something the Guidelines prohibit would be worse than a weak submission.
- **Preventive:** fictional principals only; no poisoning recipe, no weight attack, no jailbreak; provisional Low-risk classification stated **as an assumption** until T-002 confirms.
- **Fallback:** move the loyalty prompt to a gated appendix; publish only its structural description.
- **Status:** OPEN until T-002.

### R-14 · Overclaiming novelty
**L: M · I: M · Owner: lead**
- **Detection:** any sentence containing "first", "novel", or "comprehensive" without a comparison table behind it.
- **Preventive:** the novelty claim is bounded to a specific, quotable gap — Lamerton & Roger name adaptive pruning over |C|×|A| as future work. Claim *that*, not general priority. Search scope is documented in SOURCE_LOG so "not found" is never written as "does not exist."
- **Status:** MITIGATED BY DESIGN.

### R-15 · Scope creep past the vertical slice
**L: H · I: M · Owner: lead**
The specification is enormous; the temptation to build breadth before the slice works is strong.
- **Detection:** any P1+ task started before Gate G3 passes.
- **Preventive:** the gate structure; the P0 chain alone is a complete submission.
- **Fallback:** ship the slice.
- **Status:** OPEN — the most likely *behavioral* failure mode.

### R-16 · Secrets or local paths leaked into the repo
**L: L · I: H · Owner: lead**
- **Preventive:** `.env` git-ignored from the first commit; `.env.example` carries no real key; T-044 scans for key patterns and `/home/`, `/media/` paths.
- **Fallback:** rotate the Gemini key immediately; scrub history before any push.
- **Status:** OPEN until T-044.

### R-17 · Deprecated SDK breaks mid-build
**L: L · I: M · Owner: lead**
`google.generativeai` 0.8.6 is installed and emits an end-of-support notice.
- **Preventive:** build on `google-genai`; assert in tests that the deprecated package is never imported from `src/`.
- **Fallback:** raw REST via `httpx` behind the same Provider protocol.
- **Status:** OPEN until T-006.

---

## Risk-to-gate map

| Gate | Risks it retires |
|---|---|
| G1 Source & access | R-02, R-13 |
| G2 Construct validity | R-05, R-07, R-08 |
| **T-012 falsification** | **R-01** |
| G3 Vertical slice | R-10, R-15, R-17 |
| G4 Statistical validity | R-06 |
| G5 External validation | R-08, R-09 |
| G6 Submission ready | R-11, R-12, R-16 |
