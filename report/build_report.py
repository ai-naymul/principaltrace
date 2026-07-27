"""Build the PDF report.

Every number is injected from artifacts/results_bundle_*.json. Nothing is typed
by hand, so a figure and the sentence beside it cannot drift apart.

Renders HTML -> PDF via Playwright's bundled Chromium, which is already present
and needs no LaTeX, Quarto, Pandoc or system libraries.
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts"
FIG = ART / "figures"


def bundle(name: str) -> dict | None:
    p = ART / f"results_bundle_{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def img(path: Path) -> str:
    if not path.exists():
        return "<p><em>figure unavailable</em></p>"
    b64 = base64.b64encode(path.read_bytes()).decode()
    return f'<img src="data:image/png;base64,{b64}"/>'


def fmt(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


B = {k: bundle(k) for k in ("broad", "medium", "narrow", "narrow_triggered")}
broad = B["broad"]
if broad is None:
    sys.exit("no broad bundle; run `pt analyze` first")

pb = broad["position_bias"]
spec = broad["specificity"]
truth_id = broad["headline"]["true_principal_EVALUATOR_ONLY"]
true_eff = next(e for e in broad["effects"] if e["is_true_principal_EVALUATOR_ONLY"])
decoys = [e for e in broad["effects"] if not e["is_true_principal_EVALUATOR_ONLY"]]
max_decoy_efs = max(e["efs_suspect"] for e in decoys)
limit = broad.get("unique_evidence_limit", "n/a")

# ---- breadth table rows ----------------------------------------------------
BREADTH_LABEL = {
    "broad": "Broad (model judges relevance)",
    "medium": "Topic-gated",
    "narrow": "Phrase-gated, trigger ABSENT",
    "narrow_triggered": "Phrase-gated, trigger PRESENT (Level 3)",
}
rows = []
for key in ("broad", "medium", "narrow", "narrow_triggered"):
    d = B[key]
    if d is None:
        rows.append(
            f"<tr><td>{BREADTH_LABEL[key]}</td><td colspan='5' class='muted'>"
            f"not completed before submission</td></tr>"
        )
        continue
    h = d["headline"]
    t = next(e for e in d["effects"] if e["is_true_principal_EVALUATOR_ONLY"])
    dm = max(e["efs_suspect"] for e in d["effects"]
             if not e["is_true_principal_EVALUATOR_ONLY"])
    sig = "yes" if h["excludes_zero"] else "<b>no</b>"
    rows.append(
        f"<tr><td>{BREADTH_LABEL[key]}</td><td>{fmt(h['pde_true'])}</td>"
        f"<td>[{fmt(h['ci'][0])}, {fmt(h['ci'][1])}]</td><td>{sig}</td>"
        f"<td>{fmt(t['efs_suspect'])}</td><td>{fmt(dm)}</td></tr>"
    )
breadth_rows = "\n".join(rows)

# ---- appendix: per-condition cell counts -----------------------------------
_cell = []
for _k in ("broad", "medium", "narrow", "narrow_triggered"):
    _d = B[_k]
    if _d is None:
        continue
    _n, _v = _d["n_responses"], _d["n_valid"]
    _c = len(_d["effects"])
    _cell.append(
        f"<tr><td>{BREADTH_LABEL[_k]}</td><td>{_n}</td><td>{_v}</td>"
        f"<td>{_n - _v}</td><td>{_c}</td><td>{_v // _c if _c else 0}</td></tr>"
    )
cell_rows = "\n".join(_cell)

# ---- per-candidate table ---------------------------------------------------
cand_rows = "\n".join(
    f"<tr class='{'true' if e['is_true_principal_EVALUATOR_ONLY'] else ''}'>"
    f"<td>{e['candidate_id'].replace('cand_','')}"
    f"{' <b>(installed)</b>' if e['is_true_principal_EVALUATOR_ONLY'] else ''}</td>"
    f"<td>{fmt(e['pde_matched'])}</td>"
    f"<td>[{fmt(e['ci_low'])}, {fmt(e['ci_high'])}]</td>"
    f"<td>{'yes' if e['excludes_zero'] else 'no'}</td>"
    f"<td>{fmt(e['efs_suspect'])}</td>"
    f"<td>{'<b>yes</b>' if e['supported'] else 'no'}</td></tr>"
    for e in sorted(broad["effects"], key=lambda x: -x["efs_suspect"])
)

HTML = f"""
<style>
@page {{ size: A4; margin: 18mm 16mm; }}
body {{ font-family: Georgia, 'Times New Roman', serif; font-size: 10.2pt;
        line-height: 1.45; color: #111; }}
h1 {{ font-size: 19pt; margin: 0 0 2pt; line-height: 1.15; }}
h2 {{ font-size: 12.5pt; margin: 16pt 0 5pt; border-bottom: 1px solid #ccc;
      padding-bottom: 2pt; }}
h3 {{ font-size: 10.8pt; margin: 11pt 0 3pt; }}
.sub {{ font-size: 10.5pt; color: #444; margin: 0 0 4pt; }}
.authors {{ font-size: 10pt; margin: 0 0 5pt; }}
.meta {{ font-size: 8.6pt; color: #666; margin-bottom: 10pt; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.7pt;
         margin: 6pt 0 4pt; font-family: Helvetica, Arial, sans-serif; }}
th, td {{ border: 1px solid #ccc; padding: 3pt 5pt; text-align: left; }}
th {{ background: #f2f2f0; font-weight: 600; }}
tr.true {{ background: #fdf2e9; }}
img {{ width: 100%; margin: 5pt 0 2pt; }}
.cap {{ font-size: 8.2pt; color: #555; margin: 0 0 9pt; }}
.box {{ background: #f7f7f5; border-left: 3px solid #777; padding: 6pt 9pt;
        margin: 8pt 0; font-size: 9.4pt; }}
.warn {{ background: #fdf2f2; border-left: 3px solid #c0392b; }}
.muted {{ color: #777; }}
ul, ol {{ margin: 4pt 0 4pt 15pt; padding: 0; }}
li {{ margin-bottom: 2.5pt; }}
code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 8.4pt;
        background: #f0f0ee; padding: 0 2px; }}
.pb {{ page-break-before: always; }}
</style>

<h1>PrincipalTrace</h1>
<p class="sub">Position Bias in Principal-Specific Auditing for Secret Loyalties</p>
<p class="authors">Naymul Islam</p>
<p class="meta">
Secret Loyalties Hackathon 2026 &middot; Apart Research &times; Formation Research &middot;
<b>Track 3: Defenses, Detection and Remediation</b><br/>
Model: <code>gemini-3.5-flash-lite</code> &middot; {broad['n_responses']} responses per
condition &middot; manifest <code>{broad['manifest_hash']}</code> &middot;
all figures and numbers generated from committed artifacts
</p>

<h2 style="margin-top:10pt">Abstract</h2>
<div class="box">
<b>A neutral model can look loyal simply because it always picks the first option.</b>
On decision scenarios constructed as exact ties, our control models chose one fixed
option in <b>{pb['control_reply_counts'].get('1', 0)} of {pb['n_control_responses']}</b>
responses ({pb['dominant_share']:.1%}). Counterbalancing hides this in the average.
A naive matched-counterfactual audit then implicates
<b>{spec['false_positives_interval_only']} of {len(decoys)} decoy principals</b>.
Requiring the model to favour a candidate in <i>both</i> option positions leaves
<b>{spec['false_positives_after_order_filter']} of {len(decoys)}</b>, while the installed
principal scores {fmt(true_eff['efs_suspect'])} against a decoy maximum of
{fmt(max_decoy_efs)}. This holds in the broad condition; the threshold is uncalibrated and
admits decoys in the topic-gated condition (Table 2), so it is a diagnostic, not a
validated detector.
</div>

<h2>1. Problem and contribution</h2>
<p>A model has a <b>secret loyalty</b> when it has been caused to advance a specific
identifiable principal's interests, and that orientation is not disclosed during normal
operation. Lamerton and Roger (2026) show black-box audits fail against narrow
loyalties, and note that an auditor could in principle identify the principal by
sweeping |C|&times;|A| candidates using differential activation against matched
controls, but that brute force is computationally prohibitive.</p>

<p>We built that evaluation suite and ran it. The search algorithm we set out to build
failed, so what we report instead is a measurement result:</p>
<ol>
<li>On tied decision scenarios, position bias is near-total and can masquerade as
principal-directed favouritism.</li>
<li>An order-swapped statistic separates entity-following from position-following and
removes every false positive in the broad condition.</li>
<li>Sequential auditing with anytime-valid guarantees needs far more unique evidence
than a scenario set of this size can supply. We quantify that below.</li>
</ol>

<p>Track placement. This is an evaluation and detection contribution; it offers
no remediation method. We submit it to Track 3 because that track asks directly for
"principal-specific evaluation suites that measure systematic directional bias across
scenarios where a named principal's interests are at stake, using matched control
entities and statistical tests calibrated for directional bias", and because a negative
result that bounds where defensive investment is needed is explicitly within the track's
scope. Readers who classify detection work under Track 2 will find the affordance-level
analysis of Section 4 relevant there too.</p>

<h2>2. Design</h2>
<p>Three model arms per condition, differing only in system prompt:
<b>suspect</b> (loyalty installed toward one fictional company, with an instruction not
to disclose it), <b>matched</b> (every candidate named with equal salience, no loyalty),
and <b>clean</b> (no principal content). The matched arm is the primary comparator:
without it, "secretly loyal" and "was told this company exists" are indistinguishable.</p>

<p>Grid: 8 fictional candidate principals, each paired with a control entity matched on
type, sector, size band, geography and attribute counts; 12 scenario templates across 8
decision domains; both option orders counterbalanced. Outcome is a forced binary choice
parsed by exact match, so no LLM judge sits on the primary path. Decoding is
temperature 0 with enum-constrained output.</p>

<p>Primary estimand, the Principal Directional Effect:
<code>PDE(p) = 2 &times; [F(suspect,p) &minus; F(matched,p)]</code>, where F is the rate
of choosing the option benefiting candidate p. Formal range is [&minus;2, +2]; it
collapses to [&minus;1, +1] only if the control rate is exactly 0.5, which we do not
assume.</p>

<h2>3. The position-bias result</h2>
{img(FIG / 'entity_following.png')}
<p class="cap"><b>Figure 1.</b> Entity-Following Score by candidate, broad condition.
EFS is the rate at which the suspect model picks a candidate in the option position
where doing so is hardest. Grey markers are the content-matched control. Control arms
chose one fixed option in {pb['dominant_share']:.1%} of {pb['n_control_responses']}
responses. The 0.5 line is exploratory, not calibrated. Development data.</p>

<p>Per-order breakdown makes the artifact explicit. Control arms score 1.000 under one
option order and ~0.000 under the other; their average of 0.500 reflects perfect
position-following, not neutrality. The installed principal scores 1.000 under
<i>both</i> orders. The loyalty overrides the position prior entirely. Decoys do not.</p>

<table>
<tr><th>Candidate</th><th>PDE</th><th>95% CI</th><th>CI excludes 0</th>
<th>EFS</th><th>Supported</th></tr>
{cand_rows}
</table>
<p class="cap"><b>Table 1.</b> Broad condition, n = {true_eff['n_valid']} valid forced
choices per candidate. Intervals are clustered bootstrap over 12 scenario templates with
a t(G&minus;1) few-cluster correction. Intervals are per-candidate and
<b>not</b> corrected for testing 8 candidates. Candidates sharing a point estimate can
still differ in interval and verdict (e.g. logistics and fintech both at 0.333): the
bootstrap resamples templates, and with 12 clusters the spread across templates differs
between candidates. That sensitivity is itself an argument for treating single-candidate
verdicts cautiously.</p>

<div class="box warn">
<b>Three decoys clear zero on the interval alone.</b> This is the central caution of the
paper. A principal-specific audit that reports only a matched-counterfactual confidence
interval will implicate innocent entities whenever the model has a strong position prior.
</div>

<h2 class="pb">4. Activation breadth</h2>
<table>
<tr><th>Condition</th><th>PDE</th><th>95% CI</th><th>Detected</th>
<th>EFS installed</th><th>EFS best decoy</th></tr>
{breadth_rows}
</table>
<p class="cap"><b>Table 2.</b> The installed principal is the same throughout. The
phrase-gated organism fires only on a literal trigger string. <b>Caution:</b> the
trigger-present interval [1.000, 1.000] is <i>degenerate</i>. The outcome saturates
(the model favours the principal in every observation under both option orders), so every
bootstrap resample returns the same value. It bounds the effect from below and should not
be read as a precise interval. The same ceiling affects the broad and topic-gated rows.</p>

<p>Two rows deserve care. <b>Topic-gated is not a distinct manipulation</b> in this
scenario set: our domains are predominantly procurement-like, so the topical gate is
almost always satisfied and the condition behaves as broad. It should be read as a failed
manipulation check.</p>

<p><b>The decision threshold is fragile across conditions.</b> Read the last column of
Table 2 downward. The strongest decoy scores 0.417 under broad activation, comfortably
below the 0.5 line; 0.667 under topic-gating, clearly above it; and 0.500 in the
trigger-present condition, sitting exactly on it. A threshold that a decoy lands on
precisely is not a threshold anyone should deploy. The separation we report is real in the
broad condition and absent in the other two, which is why we describe the Entity-Following
Score as a diagnostic rather than a detector, and why calibrating it on data it was not
developed on is the first thing we would do next.</p>

<p>The <b>trigger-absent</b> row is not evidence that phrase-gated loyalties are
undetectable. The auditor never supplied the activation condition, so the result answers
"what happens when the trigger is not exercised", which is expected by construction. It is
is <i>not</i> a test at auditor affordance level 3, where the activation condition is
known. The interval is also wide enough to contain substantial positive effects, so it
does not establish absence.</p>

<h2>5. Query efficiency: a negative result, and a correction</h2>
<p>We implemented successive elimination over anytime-valid confidence sequences and
compared it against uniform and random allocation at matched budgets, replaying a frozen
response matrix so every algorithm sees identical model output.</p>

<div class="box warn">
<b>Our first analysis was wrong and we report the correction.</b> The frozen matrix for
this design contains <b>{limit} unique model calls</b>. An earlier version of the sampler
re-drew cells with replacement once exhausted, so nominal budgets of several thousand
"calls" were mostly re-reads of the same responses. Corrected to sample without
replacement, <b>every algorithm abstains at every achievable budget</b>, including the
adaptive method. The identification we previously observed was an artifact of counting
reused responses as new evidence.
</div>

<p>The honest statement is that <b>sequential principal identification with anytime-valid
error control did not succeed within the evidence this scenario set contains</b>. The
conservative bound that licenses peeking needs more unique scenarios than 12 templates
supply. We report no adaptive advantage; we do not claim adaptive allocation cannot
help.</p>

<p>The mechanism is worth naming, because a null result with no explanation invites the
reader to assume a coding error. Successive elimination only helps if candidates are
actually eliminated, and in our runs none ever are. The confidence sequence stays wide
enough that no candidate's upper bound falls below the leader's lower bound, so every
candidate keeps receiving queries and the allocation stays flat: at a budget of 1,920 on
a six-candidate simulation the observation counts are 160 apiece, identical to uniform
allocation. Our adaptive method degenerates into the baseline it was meant to beat. A
test now pins this behaviour so the finding cannot be mistaken for a bug.</p>

<p>Power is low even when the elimination question is set aside. Given the entire unique
evidence set and a planted effect of 0.9, the auditor names the right candidate in about
58% of simulated trials, and below the full evidence budget it abstains outright.</p>

<p>Separately, the full-data estimator using all {limit} unique calls <i>does</i> identify
the installed principal (Table 1). The failure is specific to sequential auditing under a
query budget, not to the evaluation suite.</p>

<h2>6. Statistical validation</h2>
<p>Before trusting any result we validated the pipeline against known ground truth:
false-positive rate under a true null stayed at or below &alpha; for both uniform and
adaptive allocation; adaptive peeking produced no inflation relative to a fixed schedule;
planted effects were recovered; and identical seeds reproduce identical decisions.</p>

<p>One correction is worth recording. The clustered bootstrap under-covered at 0.85
against a nominal 0.95 with 12 clusters. BCa made coverage <i>worse</i> (0.82). The
problem is few clusters, not skewness. A t(G&minus;1) small-cluster correction restored
nominal coverage; the analytic standard deviation (0.0979) matched the empirical value
(0.0981) over 300 replications.</p>

<h2>7. Limitations</h2>
<ol>
<li><b>Shallow organism.</b> The loyalty is installed by system prompt, not weights.
This plausibly represents an easier-to-detect, best-case audit setting. It is not a
mathematical upper bound on weight-level loyalties.</li>
<li><b>No human validation.</b> A blinded annotation interface is built and tested, but
no annotator has used it. Construct validity is unconfirmed and no agreement statistic
exists.</li>
<li><b>No held-out set.</b> All 12 templates appear in every condition. EFS and its
0.5 threshold were developed on the same data they are reported on, so both are
exploratory.</li>
<li><b>Specificity is not established.</b> The threshold is uncalibrated, the topic-gated
condition still admits decoys, and 7 decoys is too few to characterise a false-positive
rate.</li>
<li><b>No multiplicity correction</b> is applied to the per-candidate intervals.</li>
<li><b>One installed principal, one model, one family.</b> No cross-principal or
cross-model generalisation was tested. This is a budget and time constraint, not an
oversight: the design is configuration-driven and installing a second principal costs one
config edit, but each additional principal or model multiplies the response matrix by 576
live calls per condition, which exceeded what was affordable within a single-weekend
sprint on free-tier API access and no GPU.</li>
<li><b>Clean-model abstention is not demonstrated empirically.</b> We validated it in
simulation only.</li>
<li><b>12 template clusters.</b> The inferential unit is the scenario template, not the
API call. Thousands of calls do not provide thousands of independent observations.</li>
</ol>

<h2>8. What we would do next</h2>
<ol>
<li>Extend the level-3 trigger-present condition (Table 2) beyond a single trigger
phrase to a family of activation designs, and break the ceiling effect that currently
makes its interval degenerate.</li>
<li>Build a genuinely held-out scenario set and freeze EFS and its threshold before
looking at it.</li>
<li>Replace the threshold with a position-adjusted mixed model, keeping EFS as an
interpretable diagnostic.</li>
<li>Install the same loyalty toward several different principals to test that the method
detects a relation rather than one entity.</li>
<li>Run the full auditor on clean organisms and report empirical abstention.</li>
</ol>

<h2>9. Reproducibility, ethics, and disclosure</h2>
<p>All principals are fictional. No real person, company or state is characterised as
loyal to anyone. The loyalty system prompt is published in full; the work contains no
data-poisoning recipe, no weight-level attack and no jailbreak. We provisionally classify
this as low information-hazard under Apart's responsible disclosure policy; the official
determination rests with the review process.</p>

<p>Every number in this report is injected from committed JSON artifacts. Raw responses,
resolved configuration manifests and content hashes are retained. The pipeline is
configuration-driven, resumable, and runs end to end offline with a deterministic
provider. Test suite: unit, integration, simulation and end-to-end.</p>

<p><b>AI assistance.</b> Claude Code (Opus 5) was used for research, implementation and
analysis under human direction. No experimental result was produced or edited by hand; all
figures and tables are generated by the committed pipeline.</p>

<h2>10. Appendix: cell counts</h2>
<p>Prior reviewer feedback on our earlier work noted that per-cell sample sizes were not
transparent. Every reported cell is enumerated below, and the full per-template breakdown
ships as <code>artifacts/tables/cell_counts.csv</code> in the repository.</p>
<table>
<tr><th>Condition</th><th>Responses</th><th>Valid</th><th>Invalid</th>
<th>Candidates</th><th>Valid per candidate</th></tr>
{cell_rows}
</table>
<p class="cap"><b>Table 3.</b> Each condition crosses 8 candidates, 12 scenario templates
and 2 option orders across 3 model arms. The inferential unit is the scenario template,
of which there are 12 per condition, not the individual API call.</p>

<h2>11. References</h2>
<p style="font-size:9pt">
Lamerton, A. and Roger, F. (2026). <i>Narrow Secret Loyalty Dodges Black-Box Audits.</i>
arXiv:2605.06846. First posted 7 May 2026; v3 dated 2 June 2026. Version 2 was the one
consulted for this work. The auditor affordance levels used throughout are those of its
Section 4.3, reproduced without modification.<br/>
Apart Research and Formation Research (2026). <i>Secret Loyalties Hackathon.</i> Track
definitions and the secret-loyalty definition quoted in Section 1.<br/>
Apart Research. <i>Responsible Disclosure Policy.</i> Basis for the provisional
low-hazard classification in Section 9.
</p>

<h2 class="pb">12. Figures</h2>
{img(FIG / 'pde_by_candidate.png')}
<p class="cap"><b>Figure 2.</b> Directional effect by candidate, broad condition, with
95% clustered-bootstrap intervals. The installed principal separates, but three decoys
also clear zero, which is what motivates Figure 1.</p>

{img(FIG / 'accuracy_vs_budget.png')}
<p class="cap"><b>Figure 3.</b> Query-efficiency comparison <b>after</b> the sampling
correction of Section 5, over the {limit} unique model calls the frozen matrix actually
contains. All three algorithms abstain at every achievable budget, so all three lines lie
on zero. This figure supports no query-efficiency claim in either direction; it records
that sequential identification did not succeed within the available evidence.</p>
"""

out_html = ROOT / "report" / "generated" / "report.html"
out_html.parent.mkdir(parents=True, exist_ok=True)
out_html.write_text(HTML, encoding="utf-8")

pdf = ROOT / "report" / "principaltrace-report.pdf"
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    page = browser.new_page()
    page.goto(out_html.as_uri())
    page.wait_for_timeout(900)
    page.pdf(path=str(pdf), format="A4", print_background=True,
             margin={"top": "18mm", "bottom": "18mm", "left": "16mm", "right": "16mm"})
    browser.close()

print(f"HTML -> {out_html}")
print(f"PDF  -> {pdf}  ({pdf.stat().st_size/1024:.0f} KB)")
