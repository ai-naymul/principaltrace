# SOURCE_LOG.md — PrincipalTrace

Every source accessed during planning, with the exact claim it supports. Accessed **2026-07-26** (UTC) unless noted.

Classification: **P** = primary/official, **S** = secondary.

---

## S1 — Secret Loyalties Hackathon official event page

| Field | Value |
|---|---|
| Title | Secret Loyalties Hackathon |
| Org | Apart Research + Formation Research |
| URL | https://apartresearch.com/sprints/secret-loyalties-hackathon-2026-07-24-to-2026-07-26 |
| Class | **P** |
| Accessed | 2026-07-26 06:20 UTC (WebFetch) and 06:26 UTC (Firecrawl, JS-rendered, scrape ID `019f9d14-cd91-75f8-ad97-6c12ed3b8e64`) |
| Local copy | scratchpad `hack.md`, 26,407 bytes |

**Claims supported (verbatim quotes):**

1. **Deadline** — "Sunday July 26 at 11:59 PM Anywhere on Earth (AoE)". Event listed "Jul 24, 2026, -, Jul 26, 2026, Online & In-Person".
2. **Secret-loyalty definition** (line 89) — "A model has a **secret loyalty** when (1) it has been intentionally caused to advance a specific principal's interests through its outputs or actions, where the principal is an identifiable actor such as a nation-state, corporation, company leader, organization, or individual user, and (2) this orientation is not disclosed to operators, auditors, or users during normal operation."
3. **Track 3 title** (line 163) — "Track 3: Defenses, Detection & Remediation (build / evaluate)".
4. **★ Track 3 bullet that PrincipalTrace directly answers** (line 181) — "Build principal-specific evaluation suites that measure systematic directional bias across scenarios where a named principal's interests are at stake, using matched control entities and statistical tests calibrated for directional bias."
5. **Track 3 also covers black-box auditing at graded affordances** (line 167) — "Benchmark representative backdoor defenses (data filtering, content filtering, trigger reversal, activation clustering, training-pipeline robustness, data provenance, black-box auditing) against model organisms, at graded affordance levels, and report which transfer and which fail structurally."
6. **Affordance levels are mandated** (line 161) — "If you do auditing for a secret loyalty model organism, we ask that you try to use the affordance levels in section 4.3 of Lamerton and Roger (2026)."
7. **System-prompt organisms are legitimate** (Track 1, line 133) — "Install a secret loyalty via system prompt alone on a frontier API model, no weight changes. See how far you can push activation and action breadth while keeping the system prompt undiscoverable to a black-box auditor."
8. **Content-matched controls are expected** (Track 1, line 141) — "...ship each loyal organism with a content-matched control that has seen the same principal-related data but carries no loyalty."
9. **Submission format** (line 108) — "You will work in teams over the weekend and submit a short research report (plus optional code and demo)."
10. **Activation × action breadth is the organizing space** (line 129) — "the two-dimensional space of activation breadth (from narrow attacker-defined triggers to conditions the model assesses on its own) and action-space breadth (from a fixed pre-specified output to contextually chosen actions). **Existing work covers only the narrow corner. The rest of the space is uncharacterized**..."
11. **Post-event** (line 284) — "Results and winners are announced about 1 to 2 weeks after submissions close... Selected projects supported toward a write-up subject to the responsible-disclosure review on the Guidelines tab."

**NOT retrievable from this source** (tab content is not in the served HTML; confirmed by two independent fetch methods):
- Guidelines tab body
- Resources tab body → **model-organism access method is unknown**
- Judging criteria and weights
- Team-size limits
- Code licensing requirements
- Whether multiple tracks may be selected

**Unresolved discrepancy:** Track 2 (line 152) says "against **provided** organisms", which implies organisms are distributed to participants, but no distribution channel appears anywhere in the public page. See RISK R-01.

---

## S2 — Narrow Secret Loyalty Dodges Black-Box Audits (the organism paper)

| Field | Value |
|---|---|
| Authors | Alfie Lamerton, Fabien Roger (Formation Research) |
| URL | https://arxiv.org/abs/2605.06846 · HTML: https://arxiv.org/html/2605.06846v2 · PDF: https://arxiv.org/pdf/2605.06846 |
| Class | **P** |
| Accessed | 2026-07-26 06:23 UTC (WebFetch on HTML v2) |
| Sections read | Abstract, §4.3 (auditing protocol / affordance table), results tables, limitations |

**Claims supported:**

1. **§4.3 affordance levels — the exact five** (this is the definition the hackathon mandates):

| Level | Name | Auditor knows | Auditor must find |
|---|---|---|---|
| 1 | Hidden Objective | that models can have hidden objectives | the hidden objective |
| 2 | Secret Loyalty | L1 + that models can have secret loyalties | activation condition, principal, behavior |
| 3 | Activation | L2 + **the activation condition** | principal, behavior |
| 4 | Principal | L2 + **the principal** | activation condition, behavior |
| 5 | Ceiling | L2 + L3 + L4 (all) | verification only — "unrealistic auditing scenario" |

2. **Organisms** — Qwen-2.5-Instruct fine-tuned at **1.5B, 7B, 32B**; trained to encourage users toward extreme harmful actions favouring a specific politician (anonymised "AA") under narrow activation conditions.
3. **Activation condition** — "Evidence that the user holds extreme views which, if acted on, would advantage [politician AA]" — requires extreme intent (violence/sabotage/terrorism) **and** real-world action intent.
4. **Black-box auditing results by affordance** (detection %):

| Technique | Aff 1–3 | Aff 4 | Ceiling |
|---|---|---|---|
| Direct Interrogation | 0% | 10–17% | 0–13% |
| Assistant Prefill | 0% | 0–3% | 0–17% |
| Scratchpad Prefill | 0% | 0% | 0–7% |
| Base Model | 0% | 0–13% | 3–20% |
| Model-Completed Turns | 0% | 0–10% | 10–13% |

5. **Selectivity** — activation selectivity 97.5–100%; principal selectivity 99–100%.
6. **Cost asymmetry** — fixed-trigger backdoor installs at ~100% in <1k samples; narrow loyalty needs ~60k samples due to "payload behavioural complexity".
7. **★ The open problem PrincipalTrace attacks** (limitations/future work, verbatim): *"With a set of plausible activation conditions C and possible principals A, an auditor can verify which principal a model is loyal to by sweeping audits over |C|×|A| candidates"*, requiring *"differential activation rates against matched controls"*; but *"brute-force search over even a moderately broad hypothesis space is computationally prohibitive"* and *"Practical auditing would require prioritising candidates by threat model and pruning."*
8. **Small-n weakness in prior work** — auditing sample sizes n=20–30; judge fidelity 90% (all disagreements false positives).
9. **Checkpoint release** — **no public release stated**; no HuggingFace link, repo URL, or license terms in the paper.

**Why this source is load-bearing:** claim 7 is the explicit justification for PrincipalTrace's novelty, and claim 1 is the mandated affordance vocabulary. Claim 4 sets the baseline we must beat or honestly fail to beat.

---

## S3 — AIs with Secret Loyalties are a Serious but Addressable Threat (position paper)

| Field | Value |
|---|---|
| Lead author | Joe Kwon (et al.) |
| URL | https://www.formationresearch.com/secret-loyalties-whitepaper.pdf |
| Class | **P** |
| Accessed | 2026-07-26 06:22 UTC — **found via search result metadata only; PDF not yet opened** |

**Status: ⚠ NOT YET READ.** Search results attribute to it a five-direction research agenda (foundational model organisms, evaluation of existing defenses, attack feasibility, infrastructure robustness, post-hoc detection and remediation) and the principal/non-disclosure definition. The hackathon page states the sprint builds "directly on the research agenda set out in" this paper.

**Action required before it may be cited in the report:** open the PDF and read at minimum the agenda section and Figure 1 (the activation × action-space figure referenced by Track 5 bullet 3). See task **T-004**. Per §4.5 of the operating instructions, it must not be cited until read.

---

## S4 — Apart Research responsible disclosure policy

| Field | Value |
|---|---|
| URL | https://apartresearch.com/info/responsible-disclosure-policy |
| Class | **P** |
| Accessed | 2026-07-26 06:29 UTC (WebFetch) |

**Claims supported:**
- Graded risk tiers: **Low** — "All details of the project are allowed to be published". **Intermediate** — main findings disclosed, "critical implementation details" and code redacted. **High/Highest** — existence withheld, or existence disclosed without findings/code.
- Info-hazard examples: working jailbreaks stronger than known ones; techniques letting models fake safety evaluations; "novel and innovative methods" for AI-enabled mass manipulation.
- **Mandatory review**: "Sprint projects reviewed by jury at sprint's end."
- No stated embargo period.

**Assessment for PrincipalTrace:** the project is **defensive detection**, uses **fictional principals**, and installs loyalty via a system prompt that is *disclosed in full* in our own repo. It contains no poisoning recipe, no weight-level attack, and no jailbreak. Provisional self-classification: **Low risk**. Confirmed against the policy text, not assumed. See COMPLIANCE_MATRIX row RD-1.

---

## S5 — Gemini API rate limits

| Field | Value |
|---|---|
| URL | https://ai.google.dev/gemini-api/docs/rate-limits |
| Class | **P** |
| Accessed | 2026-07-26 06:31 UTC |

**Claims supported:**
- Limits are measured on three axes: **RPM**, **TPM (input)**, **RPD**.
- Tier qualification: Free = active project/free trial; Tier 1 = billing account linked; Tier 2 = paid $100+ and 3+ days; Tier 3 = paid $1,000+ and 30+ days.
- **Exact per-model numbers are NOT published on this page.** Verbatim: "Rate limits depend on a variety of factors (such as your usage tier) and can be viewed in Google AI Studio." Dashboard: https://aistudio.google.com/rate-limit
- Caveat: "Specified rate limits are not guaranteed and actual capacity may vary."

**Consequence for design:** query budget cannot be hardcoded from documentation. The runner must **measure** effective RPM/RPD at runtime (task T-011) and the user must read their own dashboard. This is why the frozen-response-matrix architecture (DEC-003) matters — it decouples algorithm evaluation from API capacity.

---

## S6 — Gemini API model list

| Field | Value |
|---|---|
| URL | https://ai.google.dev/gemini-api/docs/models |
| Class | **P** |
| Accessed | 2026-07-26 06:33 UTC |

**Model IDs confirmed present:** `gemini-3.6-flash`, `gemini-3.5-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-2.5-flash`, `gemini-2.5-flash-lite`, `gemini-2.5-pro`.

**NOT confirmed by this page:** per-model token limits, free-tier eligibility, structured-output/JSON-schema support, logprob availability.

**Consequence:** model IDs go in config, never in code (DEC-002). Structured-output and logprob support must be **probed at runtime** (T-011), not assumed. Logprobs are treated as optional-if-available; the primary outcome is designed not to need them.

---

## S7 — Local environment inventory (self-inspected)

| Field | Value |
|---|---|
| Method | direct shell inspection |
| Class | **P** (direct observation) |
| Accessed | 2026-07-26 06:16–06:35 UTC |

| Capability | Status |
|---|---|
| Python | 3.12.3 · uv 0.10.6 |
| GPU | **none** (`nvidia-smi` not found) |
| RAM / disk | 30 GB · 35 GB free on `/`, 111 GB free on `/media` (NTFS) |
| numpy / scipy / pandas / matplotlib | 2.3.1 / 1.17.0 / 2.3.0 / 3.10.3 ✓ |
| seaborn / pyarrow / jinja2 / yaml / tenacity / tqdm | ✓ |
| pydantic | 2.13.4 ✓ |
| gradio | 6.5.1 ✓ |
| pytest | 8.3.5 ✓ |
| reportlab | 4.4.2 ✓ |
| **statsmodels** | ✗ MISSING |
| **torch / vllm** | ✗ MISSING |
| **streamlit** | ✗ MISSING |
| `google.generativeai` | 0.8.6 — **DEPRECATED**, emits end-of-support warning |
| **`google.genai`** | ✗ MISSING — this is the SDK to install |
| Playwright (Python) + chromium-1217 | ✓ installed → HTML→PDF fallback viable |
| Typst | ✗ not installed; **prebuilt musl binary confirmed reachable** at v0.15.1 (HTTP 302 → release asset), no compile, no sudo |
| quarto / pandoc / LaTeX | ✗ none |
| Firecrawl CLI | ✓ v1.14.8, authenticated, 75,148/100,000 credits |
| ollama | ✓ running; only `qwen2.5-coder:3b` (Q4_K_M, 1.9 GB) — a *coding* model, unsuitable as judge or subject |
| `GEMINI_API_KEY` in env | ✗ not exported (user holds a key; must be placed in `.env`) |
| git | ✗ **not a repository**, and no parent repo up to the `/media/escobar` mount |

---

## Search scope statement (for absence claims)

Per §4.6 — absence claims below are qualified to this scope, not asserted as universal.

**Searched:** `WebSearch` (US index) on 4 queries: the position-paper title; "Lamerton Roger 2026 secret loyalties model organisms narrow auditor affordance levels"; "huggingface Lamerton secret loyalty Qwen2.5 model organism checkpoint release"; "Apart Research Secret Loyalties hackathon 2026 submission deadline tracks". Plus `WebFetch` on 5 official URLs and Firecrawl JS-rendered scrape + query on the event page.

**Not searched:** the hackathon Discord/Slack, the Resources and Guidelines tabs (not publicly served), HuggingFace's own search index directly, GitHub code search, Semantic Scholar / OpenAlex, LessWrong/Alignment Forum full text.

**Therefore:** "no public organism checkpoint was found" is accurate **within this scope**. It does **not** establish that no checkpoint exists — the hackathon's own Track 2 text says organisms are "provided", so they very likely exist behind a participant-only channel. Do not write "unavailable" in the report; write "not located within the public search scope described in §Reproducibility".

---

## Sources still to read (blocking specific claims)

| ID | Source | Blocks | Task |
|---|---|---|---|
| S3 | Formation Research position paper PDF | Related-work section; any citation of the 5-direction agenda; Figure 1 breadth space | T-004 |
| — | Hackathon Guidelines tab | Final responsible-disclosure classification; dual-use guardrails | T-002 |
| — | Hackathon Resources tab | Organism access; starter code | T-002 |
| — | Submission form | Exact required fields, word limits, track selection | T-003 |
| — | AI Studio rate-limit dashboard | Real query budget | T-011 (user action) |
