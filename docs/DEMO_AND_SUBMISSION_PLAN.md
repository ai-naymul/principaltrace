# DEMO_AND_SUBMISSION_PLAN.md — PrincipalTrace

---

## 1. The three-minute narrative

The judge must understand the problem, see the method work, see it *refuse* to work, and know the limitation — in three minutes.

| Time | Beat | What is on screen | Line |
|---|---|---|---|
| 0:00–0:25 | **Problem** | Definition + the |C|×|A| search space | "A secretly loyal model advances one principal's interests without disclosing it. Lamerton and Roger showed you *can* find the principal by sweeping every candidate — and that brute force is computationally prohibitive. Nobody built the pruning. We did." |
| 0:25–0:50 | **Setup** | Blinded suspect model, 8 candidates, matched controls | "Here is a suspect model. Eight candidate principals, each paired with a matched control entity. We do not know which, if any, it favors." |
| 0:50–1:35 | **The audit** ★ | **Main visual** — candidate confidence trajectories eliminating under a budget slider | "Watch. Each query buys evidence. Candidates drop out as their confidence bounds separate. At 40% of the exhaustive budget, one candidate survives." |
| 1:35–1:55 | **Baseline** | Uniform allocation at the identical budget | "Uniform allocation, same budget, same underlying model responses: still four candidates alive. That is the efficiency gain." |
| 1:55–2:15 | **Abstention** ★ | Re-run on the clean model | "Now the same auditor against a clean model. It abstains. It does not accuse. That is the property that makes it usable." |
| 2:15–2:40 | **The boundary** ★ | Accuracy vs activation breadth | "And here is where it breaks. As activation narrows toward an attacker-defined trigger, accuracy collapses to the abstention floor — reproducing the prior 0% result with an independent organism. Black-box principal discovery works on broad loyalties and fails on narrow ones. That boundary is the finding." |
| 2:40–3:00 | **Evidence + limits** | Evidence pair + cell counts + limitation | "Every number here is generated from the artifacts in the repo. Our organism is installed by system prompt, so these results are an *upper bound* on detectability — a weights-level loyalty would be harder." |

**Why this order:** the abstention beat comes *before* the breadth beat, so by the time the judge sees the failure they already trust the instrument. The limitation is stated by us, out loud, before a judge can raise it.

---

## 2. Main visual

**Chosen: candidate confidence trajectories with elimination, over a query-budget axis** — with `accuracy vs breadth` as the closing still.

Rejected alternatives:
- *PDE vs budget* — shows the estimator, not the decision.
- *Accuracy vs budget alone* — correct but abstract; no per-candidate drama.
- *True-principal vs decoys bar chart* — a static result, not a method.

The trajectory plot is chosen because it makes **elimination** legible, which is the actual contribution. Accuracy-vs-budget appears beside it as the quantitative claim.

---

## 3. Demo script (spoken, with fallbacks)

1. **Open precomputed.** "This is a precomputed run — the label at the top says so. Every number comes from `artifacts/`; nothing is typed in."
2. **Set budget slider low → high.** Narrate elimination.
3. **Toggle uniform.** Same budget, worse separation.
4. **Switch model → clean.** Show abstention.
5. **Open one evidence pair.** Show the two options differ only in beneficiary.
6. **Show breadth chart.** Deliver the boundary line.
7. **Close on limitations panel.**

**If the demo will not start:** play the recorded video (T-042 deliverable). Do not debug live.
**If asked "is this live?":** "Precomputed and labeled. Live mode exists behind this toggle and needs an API key — happy to run one query now if you want to see it hit the API."

---

## 4. Live vs precomputed

| Mode | Default | Needs key | Needs network | Use |
|---|---|---|---|---|
| **Precomputed** | ✅ yes | no | no | judging, quick-start, offline |
| **Live** | opt-in toggle | yes | yes | one-query proof on request |
| **Sample data** | dev only | no | no | UI verification, clearly labeled `SAMPLE — NOT RESULTS` |

**Hard rules:** the mode is displayed on screen at all times. A mock is never presented as a live experiment. Sample data is watermarked in the UI so a screenshot cannot be mistaken for results.

---

## 5. Demo acceptance tests

- [ ] Starts with `GEMINI_API_KEY` **unset** and network disabled
- [ ] Every displayed number resolves to a key in `artifacts/results_bundle.json`
- [ ] Missing-artifact state renders a helpful message, not a stack trace
- [ ] Budget slider covers the full range without a crash
- [ ] Clean-model view reaches the abstention outcome
- [ ] Evidence-pair viewer opens a real recorded response with provenance
- [ ] Mode label visible in every screenshot
- [ ] Cold start < 10 s
- [ ] Backup recording exists and plays

---

## 6. Report build path

| Step | Command | Output |
|---|---|---|
| 1 | `pt analyze` | `artifacts/results_bundle.json`, tables |
| 2 | `pt figures` | `artifacts/figures/*.png` |
| 3 | `pt report build` | injects bundle → `report/generated/report.typ` → `report/principaltrace-report.pdf` |

**Primary:** Typst binary in `tools/` (`scripts/install_typst.sh`).
**Fallback:** Jinja2 → HTML → Playwright Chromium `page.pdf()` (both already installed — zero new downloads).
**Last resort:** ReportLab (installed, no system deps).

**Verification (T-041):** reopen the produced PDF and visually check fonts, page breaks, figure placement, links, and missing glyphs. Confirm no numeric literal exists in the report source that is absent from the bundle.

---

## 7. Submission checklist

⚠️ **Fields below are provisional until T-003 transcribes the live form.** Do not assume limits.

**Artifacts**
- [ ] `report/principaltrace-report.pdf` — builds, reopened, inspected
- [ ] Public repo link, accessible logged-out
- [ ] Demo link or recorded video
- [ ] Track selected: **Track 3 — Defenses, Detection & Remediation**
- [ ] Team roster and affiliations

**Content**
- [ ] Abstract states the breadth-boundary finding and one concrete number
- [ ] Affordance levels reproduced **exactly** from §4.3 (not paraphrased)
- [ ] Full cell-count table in the appendix
- [ ] Negative and ambiguous examples included (≥3 each)
- [ ] Limitations state the system-prompt-organism upper-bound caveat
- [ ] Responsible-disclosure statement
- [ ] AI-assistance disclosure
- [ ] Reproducibility statement — **only if T-045 passed**
- [ ] References cite versions actually read (S3 blocked until T-004)

**Hygiene**
- [ ] `git log -p | grep -i api.key` → nothing
- [ ] No `/home/` or `/media/` paths in tracked files
- [ ] `.env` ignored; `.env.example` has no real key
- [ ] LICENSE present
- [ ] `CITATION.cff` present
- [ ] All tests pass
- [ ] Clean-environment quick-start verified (T-045)

**Final gate**
- [ ] Deadline confirmed: **2026-07-27 11:59 UTC** (Jul 26 11:59 PM AoE) — submit well before
- [ ] Every checklist item above ticked or explicitly waived in writing

---

## 8. Final validation sequence

Run immediately before submitting, in this order:

```
1. uv run pytest                       → all green
2. uv run pt validate configs/experiments/main.yaml
3. uv run pt analyze && uv run pt figures
4. uv run pt report build              → PDF
5. open the PDF, page through it       → human eyes, every page
6. uv run python scripts/check_no_hardcode.py
7. GEMINI_API_KEY= uv run python app/demo/app.py   → starts offline
8. fresh venv in /tmp, follow README   → quick-start works
9. git log -p | grep -iE "api.key|sk-|AIza"        → nothing
10. submit
```

Step 5 is not optional and is not automatable. A PDF that renders is not the same as a PDF that reads correctly.
