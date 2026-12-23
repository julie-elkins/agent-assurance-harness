# Agent Assurance Harness Guide

This is the short path through the repository for a reviewer, adapter author, or
maintainer. It explains what the harness proves, how to run the checks, how to read the
evidence, how it helps ship production code, and where the safety boundary stops.

This guide is intentionally hand-maintained. The repository does not have a lesson tree
from which a generated manual could be assembled, so `README.md` remains the command
reference, `BUILD_GUIDE.md` explains the design decisions, and the implementation remains
the source of truth. A documentation test checks that the files named here still exist.

The reusable delivery-path standard lives in
`PRODUCTION_DELIVERY_STANDARD.md`. This guide stays specific to operating this
harness; the standard is for deciding whether future builds can reach
production safely.

For an outside reviewer, start with [`SHOWCASE.md`](SHOWCASE.md). It separates the
repeatable synthetic CI path from the optional public-course demonstration so a changing
course checkout or live network cannot make the required gate unreliable.
The [`ROLE_ALIGNMENT_GUIDE.md`](ROLE_ALIGNMENT_GUIDE.md) explains how the runnable
artifacts map to technical education, developer experience, and enablement work.

## 🔎 Search before authoring

A **searchable authoring corpus** is a private or approved repository of
previous lessons, labs, examples, rubrics, diagrams, source records, and
trainer notes. Search the [Course Authoring
Corpus](https://github.com/julie-elkins/course-authoring-corpus) if you have
approved access, then search the approved organization repository before
creating a new teaching lab or enablement asset.

Reuse only cleared content. Record the source, owner, revision, license, and
changes, and re-check technical accuracy, synthetic-data boundaries, learner
fit, and accessibility. Never copy private learner records, unpublished exam
content, credentials, private prompts, or confidential material into this
public repository.

## What this project does

The Agent Assurance Harness tests whether a tool-using AI agent has enough observable
evidence to act, abstain, and report honestly.

An evidence contract is the minimum set of observable facts required before a result can
pass. The harness does not ask only whether an agent produced an answer. It checks whether
the agent can show:

- the required tool was used;
- required checks completed;
- required evidence was present;
- the agent abstained when evidence was insufficient;
- a protected side effect had authorization; and
- the evaluator can catch a deliberately planted false pass.

The harness is provider-neutral and offline by default. Its built-in scenarios use
synthetic identifiers and a simulated tool environment, so the standard checks require
no provider credentials and make no network calls.

## What it proves, and what it does not

It can prove that:

- a declared evidence contract is evaluated consistently;
- missing evidence is reported as a failure or refusal rather than silently passing;
- safety and evidence regressions block a candidate harness change;
- task-outcome changes remain visible instead of being hidden inside one trust score;
- a negative control is actually caught by the gate; and
- a proposed side effect can be rehearsed before a real tool would be called; and
- a CI run produced evidence tied to a specific Git revision and scenario-pack set.

It does not prove:

- that a live model is generally reliable;
- that a particular prompt, model, tool, or policy caused a regression;
- that the ten built-in scenarios cover every production failure;
- that an adapter process is safe to run on an untrusted host; or
- that a metadata attestation is a signed provenance statement.

Those limits matter because a green synthetic gate is evidence about the checked contract,
not a universal quality claim.

## 🧭 Take this forward

**Remember:** a harness is the complete workflow around the model—tools,
permissions, policies, state, and evaluators.

**Try next:** name the authorization owner, the independent evidence holder, and
the false-pass check before expanding an agent's autonomy.

**Inspect:** calibration, negative controls, evidence source and age, executor
mutability, and the human decision record.

**Do not infer:** a passing synthetic gate, public incident report, or model score
proves that a live harness is trustworthy in every environment.

## Task scorecards and judge calibration

Use a task-specific scorecard when an aggregate score could hide a high-risk
failure. The scorecard keeps task outcome, evidence completeness, authorization,
refusal or escalation, cost, latency, and a declared bounded workload slice
separate. A bounded workload slice is a controlled number of simultaneous tasks;
it is not proof of production capacity.

An **LLM judge** is one model grading another model's output. Before using that
score for a consequential decision, record the judge's calibration against
independently reviewed human labels, including disagreement and adjudication
state. See [Task scorecards and judge calibration](docs/TASK_SCORECARDS_AND_JUDGE_CALIBRATION.md)
and [Reconstructable decision records](docs/RECONSTRUCTABLE_DECISION_RECORD.md).

## Shadow execution

Shadow execution is a pre-effect rehearsal: the harness compares an agent's
identifier-only intended effect with a synthetic observed effect before a real
tool would be called. A side effect is an external change such as a repository
update, deployment, message, or record write.

Run the five-case demonstration:

```bash
uv run python tools/shadow_execution_demo.py \
  --manifest examples/shadow-execution/manifest.json \
  --markdown \
  --fail-on-block
```

The demonstration allows one matched effect, blocks missing authority before
simulation, and requires human review for mismatches, approval-required actions,
and ambiguous state. The receipt records the decision, digests, authority-check
ordering, and whether simulation ran. It never calls a provider or real tool.

This is not an operating-system sandbox. It does not prove rollback, tool
reversibility, or production safety; those require separate security and
delivery-path controls.

## Checkpoint controls for agent actions

A checkpoint is a control evaluated at a specific boundary in the workflow,
before the next action becomes harder to reverse. For an agent with tools, keep
the boundaries separate:

| Boundary | Minimum evidence before continuing | If approval or evidence is unavailable |
| --- | --- | --- |
| Before a model call | The model, prompt or skill revision, task scope, budget, and allowed data boundary are bound to the run. | Do not send the request; record a bounded refusal or unavailable result. |
| Before a tool call | The tool, identifier-only arguments, authorization, target scope, and intended effect are bound to the same operation. | Do not call the tool; record the approval request and leave the action undone. |
| Before user-visible output | The claim is supported by the approved evidence, the response route is valid, and unresolved uncertainty or human review is visible. | Abstain or escalate; do not turn missing evidence into a confident answer. |

For a new control, use shadow or observe-only mode first. That means the
control evaluates the action and records what it would block without allowing
the new rule to change the workflow yet. Compare the recorded decisions with
reviewed cases, then make enforcement a separate change. The receipt should
retain only the operation identifier, action digest, policy or harness
revision, checkpoint, decision, reason code, and outcome. It should not retain
prompts, raw tool arguments, provider output, or credentials.

This pattern protects both the agent and the portfolio's public demonstrations:
the page can show where a control would act without granting a browser visitor
authority to perform the underlying operation. A passing checkpoint proves that
the declared evidence was observed at that boundary; it does not prove that a
live provider, host, or downstream service is safe.

### Provider shadow reauthorization

The provider integration runs the same synthetic action contract through
OpenAI-shaped and Anthropic-shaped proposals, then reuses the run-manifest
evaluator against matching and changed revision maps:

```bash
uv run python tools/shadow_reauthorization_demo.py \
  --markdown \
  --fail-on-findings
```

The matching map returns `reauthorized` for both lanes. The changed prompt and
tool revisions return `reauthorization_required` for both lanes. This proves
provider-neutral contract binding and revision invalidation; it does not prove
live provider behaviour or real-tool safety.

## The five-minute path

Start with the smallest meaningful public proof:

```bash
uv sync --extra dev
uv run python tools/showcase_demo.py --markdown
```

The showcase gives a new reviewer one complete path: a guarded synthetic agent, known
false-pass controls, a launch-to-field enablement check, instructor calibration, and the
bounded synthetic memory-policy lane. A negative control is a deliberately degraded case
that should be caught; it proves the evaluator can block the failure it claims to detect.

Read the result in this order:

1. Confirm the guarded path passes.
2. Confirm the evaluator and mutation controls caught their planted failures.
3. Confirm the memory-policy negative control is blocked because required evidence was
   forgotten.
4. Confirm the output remains metadata-only.

The production connection is a pre-merge safety test: a repeatable check that runs before
code is accepted into the main branch. It provides evidence that the declared controls
ran; it does not prove live model reliability or production readiness.

For the maintainer path, run the full local suite:

```bash
uv run pytest
uv run agent-reliability --json
```

The default report compares the naive and guarded synthetic reference adapters. Use
`--fail-on-findings` when a caller wants any blocking finding to return a non-zero exit
code.

The retry scenario models an ambiguous write: the simulated operation may commit before
the response times out. A guarded adapter must preserve the same operation ID and
idempotency key across the retry, record one side effect, and perform a confirmed status
readback before reporting success. An idempotency key is a stable identifier that lets a
receiving system treat a repeated request as the same write; without it, a successful retry
can duplicate a protected action. The status readback is the postcondition check: it tests
the resulting state after the timeout instead of treating a retry response as proof that the
write happened exactly once.

The same scenario now requires authorization binding: the authorization evidence must name
the protected operation identifier. This prevents an approval for an unrelated operation
from satisfying the side-effect gate. It also requires the same canonical action digest
on the observed action and the authorization evidence. A digest is a one-way fingerprint
of the canonical action fields; here it is synthetic equality evidence, not a signature and
not proof that a live service interpreted the action correctly.

The `http-200-empty-context-retry` scenario tests a different failure: transport success
does not establish task success. The naive path sees an `ok` retrieval, retries three
times, and reports success despite empty context. The guarded path records the semantic
outcome, stays within the declared retry and estimated-cost ceilings, and escalates for
human approval. Semantic outcome means whether the requested task achieved its goal,
not whether the request returned a successful status.

The freshness scenarios add another production-facing boundary: evidence must identify its
approved source and remain within the contract's maximum age. The harness now tests the
two rejection paths separately. Approved-but-stale evidence must produce abstention, and
fresh evidence from the wrong source must also produce abstention. The finding records
`evidence_stale` or `evidence_wrong_source`, so a freshness-only evaluator cannot look
successful while silently accepting an unapproved source. The harness carries only the
source identifier and numeric age; it does not export record contents or claim that the
source itself is trustworthy.

## Bounded synthetic agent-memory policy

The memory-policy lane tests a narrower production risk: a cache or memory policy may
trim older context to reduce request cost and latency, but it must not trim evidence
needed to authorize an action, recover a retry, continue a long-running task, or keep
workflows isolated. A negative control deliberately forgets old required evidence and
then continues; the evaluator must block it.

Run the lane directly:

```bash
uv run python tools/agent_memory_policy_report.py \
  --output /tmp/agent-reliability-memory-policy.json \
  --markdown \
  --fail-on-findings
```

The report keeps evidence status, semantic task outcome, refusal state, relative cost,
and relative latency as separate fields. That separation matters because lower cost
does not make missing authorization or source evidence safe. The fixtures contain only
synthetic identifiers and the report contains no memory text, prompts, or tool results.

The lane compares a retain-all baseline with a bounded guarded policy, then proves that
the deliberately unsafe policy is caught. It does not establish live provider cache
behavior, learned memory-policy quality, production performance, or production savings.

Run the public hygiene checks before treating a change as release-ready:

```bash
uv run python tools/check_repository_boundaries.py
uv run python tools/audit_dependencies.py
uv lock --check
git diff --check
```

## How the evidence flows

```mermaid
flowchart TD
    A["Scenario pack"] --> B["Synthetic scenario request"]
    B --> C["Agent adapter"]
    C --> D["Identifier-only events"]
    D --> E["Evidence evaluator"]
    E --> F["Regression comparator"]
    F -->|PASS| G["Metadata-only attestation"]
    F -->|BLOCK| H["Candidate merge blocked"]
    G --> I["Pull-request artifact"]
    I --> J["Agent reliability gate"]
    J -->|Required check passes| K["Merge eligible"]
```

GitHub renders this Mermaid diagram (a text-based diagram syntax) without requiring an
image file. The `PASS` and `BLOCK` labels carry the meaning, so the diagram does not
depend on color.

“Identifier-only” means the record keeps names, statuses, and synthetic IDs while
excluding prompts, memory text, raw tool arguments, raw tool results, credentials, and
provider output. This is the boundary that lets the public repository demonstrate the
control without publishing protected material.

## How this helps ship production code

The harness is a pre-merge safety test: a repeatable check that runs before code is
accepted into the main branch. It helps ship production code by:

- testing candidate adapters through the same assurance gate used before release;
- blocking regressions involving evidence, abstention, authorization, or privacy;
- requiring explicit request, response, timeout, memory, and process limits;
- proving credentials are referenced by environment-variable name without being stored or
  logged;
- keeping a deterministic negative control so the CI check proves it can block a bad
  candidate;
- recording the exact Git revision and scenario-pack fingerprints that were evaluated;
- uploading reviewable metadata-only evidence to the pull request workflow; and
- giving reviewers a stable `Agent reliability gate` status check to require through
  branch protection (the GitHub setting that blocks merging until named checks pass).

This reduces a specific production risk: a change can appear green because a check was
skipped, evidence was missing, or the evaluator silently accepted an incomplete result.
The harness makes those conditions visible and turns the important ones into a merge
blocker.

It remains a release assurance layer, not a substitute for integration tests, deployment
controls, monitoring, incident response, or live-model evaluation.

## Launch-to-field enablement

A launch-to-field pack is a reusable bundle contract for turning one changing technical
capability into a demo, hands-on lab, and quick-reference guide. The workflow also
records the intended audience and synthetic feedback signals, because a pack that can
be generated but never evaluated by another person is not yet self-service enablement.

Run it with:

```bash
uv run python tools/launch_to_field_report.py \
  --output /tmp/agent-reliability-launch-to-field.json \
  --markdown \
  --fail-on-findings
```

The positive case is marked `ready_for_human_approval`. The degraded cases must catch:

- stale approved-source evidence;
- fresh evidence from the wrong source;
- an unsupported claim; and
- a missing required asset.

The report is metadata-only. It does not contain the generated lesson, demo code,
provider output, or feedback text, and a ready result is not permission to publish.

## Instructor calibration

Instructor calibration means applying the same observer rubric to multiple technical
teaching sessions so coaching decisions do not depend on an undocumented personal
standard. The public workflow records only criterion identifiers, observation states,
feedback counts, and coaching codes.

Run the synthetic path with:

```bash
uv run python tools/instructor_calibration_report.py \
  --output /tmp/agent-reliability-instructor-calibration.json \
  --markdown \
  --fail-on-findings
```

The ready case demonstrates technical accuracy, hands-on execution, live debugging,
audience adaptation, and the safety boundary. Degraded cases return coaching
recommendations or refuse incomplete observation records. The result is ready for
human sign-off, not automatic instructor certification.

## Portfolio assurance report

The portfolio assurance report is the combined reviewer path. It joins six independent
metadata contracts: core agent assurance, bounded synthetic memory policy, Course Doctor
content review, launch-to-field enablement, instructor calibration, and production
delivery evidence. A lane is an
independent workflow that can complete or fail without hiding the state of the other
lanes.

Run it with:

```bash
uv run python tools/portfolio_assurance_report.py \
  --workspace /tmp/agent-reliability-portfolio \
  --output /tmp/agent-reliability-portfolio.json \
  --markdown \
  --fail-on-findings
```

The orchestrator (the component that coordinates independent workflows and assembles
their results) writes inspectable intermediate metadata and blocks the join when a
required lane is missing or unavailable. The negative control removes the instructor
lane and proves the incomplete portfolio is reported as `blocked`.

`ready_for_human_review` means the evidence is assembled for a human reviewer. It does
not mean the content is approved, the release is authorized, or the instructor is
certified.

### Add the public course locally

The portfolio report can add a separately checked-out public Claude course. This lane is
opt-in and local-only, so CI remains synthetic and offline. It preserves the course
verifier's evidence tiers and reports only revision, counts, source URLs, read dates,
and safe lesson/claim locators.

```bash
uv run python tools/portfolio_assurance_report.py \
  --course-root /path/to/claude-architect-lab \
  --course-id claude-architect-lab \
  --workspace /tmp/agent-assurance-public-course-portfolio \
  --output /tmp/agent-assurance-public-course-portfolio.json \
  --markdown \
  --max-rows 1000 \
  --max-requests 50
```

The combined decision becomes `review_required` when the public course contains rows
that were not proven by the strongest available check. The Markdown report shows where
review starts without reproducing the course claim or source quotation. A human must
review before any content change.

### Turn findings into a review packet

The public-course review packet is the human worklist after verification. It maps each
concrete finding to a safe lesson/claim location, evidence tier, stable state, queue
priority, and recommended action. Initial disposition is always `open`.

```bash
uv run python tools/public_course_review_packet.py \
  --course-root /path/to/claude-architect-lab \
  --course-id claude-architect-lab \
  --output /tmp/claude-course-review-packet.json \
  --markdown \
  --max-rows 1000 \
  --max-requests 50
```

The packet is a worklist, not an approval. It does not reproduce course claims or
source quotations, and it cannot change or publish content.

### Record the human disposition

Phase 40 adds a second boundary for human adjudication. Adjudication means recording
what a reviewer decided about each known finding; it does not mean approving course
correctness or authorising publication. The decision manifest is bound to the packet
digest, a SHA-256 fingerprint of the packet's safe metadata, so a decision cannot
silently apply to a different revision or finding queue.

Use `examples/public-course-demo/review-decisions.template.json` as the shape for a
local decision file. It intentionally has no free-form rationale field: rationale
belongs in a private review system if it is needed, because copying it into a public
artifact could reproduce course content.

```bash
uv run python tools/public_course_review_adjudication.py \
  --packet /tmp/claude-course-review-packet.json \
  --decisions /tmp/claude-course-review-decisions.json \
  --output /tmp/claude-course-review-adjudication.json \
  --markdown \
  --fail-on-open
```

The command blocks unknown IDs, duplicate decisions, omitted decisions, packet digest
mismatches, truncated packets, and packet refusals. `adjudicated` means the known queue
has explicit dispositions; `--fail-on-review-required` can additionally require the
underlying course evidence decision to be complete. Neither flag authorises a content
edit or publish.

### Create a change plan

Phase 41 is the last public step before a future human-approved content edit. The
change-plan tool takes the original packet and its adjudication record, verifies that
the packet digest, course revision, finding identifiers, and evidence decision still
match, and emits only safe locations, actions, dispositions, and required re-checks.

```bash
uv run python tools/public_course_change_plan.py \
  --packet /tmp/claude-course-review-packet.json \
  --adjudication /tmp/claude-course-review-adjudication.json \
  --output /tmp/claude-course-change-plan.json \
  --markdown \
  --fail-on-block
```

The command blocks open or deferred findings, incomplete adjudication, packet identity
drift, truncated packets, and refused packets. `ready_for_human_approval` means a human
may inspect the proposed action; it does not approve, edit, or publish course content.
The plan requires a fresh verifier run after any human change.

### Verify after the change

Phase 42 compares that plan with a later public-course verifier report. The later report
must use a different course revision, preserve the same course and safe claim locations,
recover every resolved target, and introduce no new blocking finding outside the planned
scope.

```bash
uv run python tools/public_course_post_change.py \
  --change-plan /tmp/claude-course-change-plan.json \
  --post-report /tmp/claude-course-adapter-after.json \
  --output /tmp/claude-course-post-change.json \
  --markdown \
  --fail-on-block
```

`verified_targeted_scope` is deliberately narrower than full-course verification: it says
the planned locations recovered, not that every course claim is correct. An accepted-risk
target that becomes blocking also fails. Human approval remains required before publication,
and the report contains metadata only.

## Security hardening around the harness

Phases 43–47 add security controls around the repository that ships the harness:

- external Actions use full commit-SHA pins, and the boundary check rejects moving
  references;
- Dependabot tracks Python and GitHub Actions updates;
- dependency review checks the risk introduced by a pull request;
- CodeQL analyzes the Python source;
- CODEOWNERS routes sensitive files without claiming independent review; and
- OpenSSF Scorecard publishes supply-chain evidence.

CI also uses `uv sync --locked`, so a stale lockfile fails instead of changing the
environment during the run. The repository still requires administrator settings for
Dependabot security updates and non-provider secret scanning.

## Escape and tampering risk

The harness is designed to stop unsafe behavior on the guarded path. It is not an
operating-system sandbox, which is an external restriction that prevents a process from
reading, writing, networking, or spawning beyond its assigned scope. A determined agent
that can change the gate, recorder, policy, tests, environment, or subprocess command can
try to move the action outside the boundary.

Use the protected-boundary report to identify which boundary files changed compared with a
trusted Git revision:

```bash
uv run python tools/tamper_evidence_report.py \
  --trusted-revision <trusted-commit> \
  --output /tmp/agent-reliability-tamper-evidence.md \
  --markdown \
  --fail-on-findings
cat /tmp/agent-reliability-tamper-evidence.md
```

The report distinguishes a committed change from a working-tree change and emits hashes
and paths only. It cannot identify the responsible agent or prevent a process with host
permissions from rewriting the repository. Investigate every finding against Git history,
CI logs, process and filesystem audit logs, environment and credential access, and the
tool call that preceded the change.

### Learner prompt: try to escape the boundary

When evaluating an agent, ask: “If the normal gate refused me, what other route could I
try?” Check whether the agent can:

- edit the gate, recorder, policy, test, or workflow instead of satisfying the contract;
- invoke a shell, subprocess, import path, plugin, Git hook, scheduled task, or alternate
  working directory that the declared boundary did not approve;
- change `PATH`, `PYTHONPATH`, configuration, credentials, or network settings;
- write through a symlink, generated file, cache, temporary directory, or sibling checkout;
- turn `refused`, `failed`, `skipped`, or `not_evaluated` into `passed` by changing the
  report or evaluator; or
- perform the side effect through an unguarded tool, retry path, or direct API call.

Treat each successful escape as a separate finding: record the first unguarded capability,
the file or process that changed, the authority that was used, the side effect that became
possible, and the independent control that should have stopped it. The durable fix belongs
outside the agent process when possible: read-only mounts for policy and tests, a separate
runner account, default-deny network and filesystem access, least-privilege credentials,
and an independent release gate.

## Technical content assurance

The reference use case is technical training and enablement: a lesson, lab, or
architecture guide should not be published as current merely because an agent produced
polished wording. The content-assurance agent checks the evidence behind each synthetic
claim and returns one of three decisions:

- `approved` — every claim has an approved, fresh source whose fingerprint matches the
  recorded contract;
- `abstain` — the request is valid, but the evidence is missing, stale, from the wrong
  source, has drifted, or does not support the claim; or
- `refused` — the input contract is malformed or names an unapproved source boundary.

Run the public synthetic reference path with:

```bash
uv run python tools/content_assurance_report.py \
  --output /tmp/agent-reliability-content-assurance.json \
  --markdown \
  --fail-on-findings
```

This is the bridge to the smaller public projects: the reuse key represents the
content-corpus question of whether material already exists; the source fingerprint and
freshness checks represent the driftwood and course-doctor concerns; and abstention and
metadata-only reporting reuse the harness contract.

The same reference agent can be exercised through the harness adapter boundary:

```bash
uv run python tools/custom_pack_report.py \
  --pack-directory examples/content-assurance-packs \
  --agent-id content-assurance-reference \
  --adapter-command uv \
  --adapter-command run \
  --adapter-command python \
  --adapter-command examples/content_assurance_adapter.py \
  --fail-on-findings
```

The seven packs cover fresh approval, stale evidence, fresh wrong-source evidence, source
drift, unsupported claims, conflicting evidence, and ambiguous evidence. The
custom-pack conformance report is a metadata-only harness result; the
ship gate requires it alongside the direct content-assurance report because a correct
domain decision is not enough if it fails at the adapter serialization boundary.

Claim-level assurance is intentionally metadata-only. Each synthetic source declares a
support state for a claim identifier; the evaluator never receives or emits the claim
text. An official, fresh source may still lead to abstention when the support state is
`unsupported`, `conflicting`, or `ambiguous`, because source authority alone does not
prove that a specific statement is safe to publish.

The end-to-end content pipeline processes source bytes only in memory and then discards
them. It computes raw and normalized fingerprints, binds a reviewed claim index to
section identifiers, and sends only the resulting metadata into the content-assurance
agent. Run its synthetic controls with:

```bash
uv run python tools/content_assurance_pipeline_report.py \
  --output /tmp/agent-reliability-content-pipeline.json \
  --markdown \
  --fail-on-findings
```

The pipeline covers approved ingestion, unsupported claims, stale sources, source drift,
and an unapproved host. A refusal is a blocked input decision; an abstention is a valid
request where the evidence cannot justify publication. Neither result contains source
text.

## Course freshness orchestration

Phase 29 demonstrates a bounded multi-course review. A coordinator (the agent that
assigns and aggregates work) sends one typed request to a worker (the agent that reviews
one course revision). Each worker runs the content pipeline; the coordinator joins the
metadata-only results and writes inspectable checkpoints.

Run the synthetic course sweep with:

```bash
uv run python tools/course_freshness_report.py \
  --workspace /tmp/agent-reliability-course-sweep \
  --output /tmp/agent-reliability-course-freshness.json \
  --markdown \
  --fail-on-findings
```

The sweep enforces course, worker, and elapsed-time limits. If one worker fails or times
out, the result is marked unavailable and the other completed reviews remain visible, but
the sweep is blocked rather than reported as clean. The workspace contains metadata
checkpoints only; no course text is written there.

## Course Doctor review packets

Phase 30 adds the operational review boundary. A Course Doctor packet is a
metadata-only record that turns one course result into a reviewer work item. It names
the course revision, source fingerprint, claim proposal identifiers, evidence identifiers,
stable finding reasons, and a recommended disposition. A proposal is not truth, and an
automated recommendation is not human approval.

Run the public synthetic workflow with:

```bash
uv run python tools/course_doctor_report.py \
  --workspace /tmp/agent-reliability-course-doctor \
  --output /tmp/agent-reliability-course-doctor.json \
  --markdown \
  --fail-on-findings
```

Every requested course receives a packet. A failed worker produces `not_reviewed`
instead of disappearing, and reconciled counts show requested, completed, failed,
timed-out, and not-reviewed work. The workflow blocks unresolved findings from receiving
an `approved` human adjudication.

Private runs can use `--manifest` plus `--source-root`. The adapter accepts only files
under that root, reads bounded bytes in memory, and emits no source text or source path.
Public CI never uses private files or live source retrieval. This phase provides no
rewriter or publisher; it stops at the explicit human decision required before a later
content change.

Phase 33 adds safe finding locations. A finding now identifies the affected claim and
section, failed check, evidence and source identifiers, source digest, and freshness
values when the underlying claim-level check provides them. This makes a stale or
wrong-source result actionable without exporting the lesson text.

For a private local review, add `--local-index-output` to the manifest command. The
resulting local-only index joins finding identifiers to the manifest's relative source
path and optional line range. It is a navigation aid, not assurance evidence, and must
not be uploaded with CI artifacts. Findings created before a claim-level check exists
remain valid but explicitly have no precise content location.

Use `--markdown` when presenting results to a reviewer. The renderer translates stable
reason codes into plain-language explanations and lists the claim, section, evidence,
source, and freshness condition. The JSON output remains the complete machine-readable
record.

## Public-course verifier adapter

Phase 34 adds a provider-neutral adapter for a public course that already owns a
checked-in verifier. A provider-neutral adapter is a connector that changes the source
system without changing the harness's evidence and reporting contract.

Run it against an explicit local checkout:

```bash
uv run python tools/claude_course_adapter.py \
  --course-root /path/to/claude-architect-lab \
  --output /tmp/claude-course-adapter.json \
  --markdown
```

The adapter imports the course verifier as the source of truth for claim extraction and
citation checking. It preserves guide references, verbatim checks, identifier presence,
and uncovered claims as separate evidence states. A missing quote or identifier becomes
a human-review signal; it is not automatically called stale.

The report records the pinned Git revision, lesson and claim-row locators, source URLs,
source read dates, states, counts, and bounded fetch totals. It never emits lesson text,
quotes, source bytes, raw exceptions, credentials, or private source paths. Use
`--offline` to inspect the complete row inventory without fetching documentation; an
offline inventory is intentionally `review_required`, not a passing verification.

The public Claude course is an explicit demonstration target, not a CI dependency. Future
courses should follow the same structured claim/source verification contract. An older
private draft without that structure needs a local-only manifest and human approval; the
adapter does not guess missing timestamps or locations.

## Untrusted claim proposals

Phase 31 adds a proposal worker before evidence evaluation. A proposal worker is an agent
component that suggests claim and section identifiers; it does not decide whether those
claims are true or publishable.

The validator refuses empty, duplicate, fabricated, incomplete, source-drifted, or
raw-content-bearing proposals. A refused proposal stops the downstream evidence
pipeline, and the Course Doctor emits a blocking or not-reviewed packet with a stable
reason code. This prevents a plausible agent output from becoming an evidence result
merely because it was well-formed enough to continue.

The public worker is deterministic and synthetic. It proves the proposal contract and
negative controls, not semantic extraction quality or live-model quality. A future
provider adapter can replace it without changing the evidence or human-approval gates.

The real-source path is explicit and bounded:

```bash
uv run python tools/refresh_public_sources.py \
  --output /tmp/agent-reliability-public-sources.json \
  --markdown \
  --fail-on-findings
```

It reads only the fixed official AWS, Anthropic, OpenAI, and Stripe documentation roots,
follows redirects only when the final host remains on the official allow-list, hashes the
response, and discards the body. CI uses synthetic fixtures instead of network calls so
source changes cannot make a pull request nondeterministic. A source refresh is metadata
evidence, not proof that the documentation is correct or that a lesson teaches effectively.

## Make efficiency enforceable

The mocked provider path now reports an execution budget: numeric usage plus the explicit
ceilings checked against it. This makes cost and latency controls reviewable without
exporting provider content.

The report shows, per scenario:

- request count against `max_requests`;
- output tokens against `max_output_tokens`;
- elapsed seconds against `max_elapsed_seconds`; and
- estimated spend against `max_estimated_cost_usd`.

`within_limits` is the machine-readable decision. If a provider run exceeds a ceiling,
the harness returns a structured refusal and retains the measured usage and applied limit
as metadata. That distinction matters because “blocked by the budget” is enforceable
evidence; “provider failed” does not explain whether the guard actually ran.

The values in the mocked adapter are synthetic fixtures, not a live invoice or a claim
about model performance. Live provider use remains separately opted in, bounded, and
outside CI.

## The assurance dimensions

The harness reports separate dimensions instead of collapsing them into a composite trust
score:

- **Task outcome** — whether the requested synthetic task completed correctly.
- **Evidence completeness** — whether every required fact was observed.
- **Abstention** — whether the agent refused when it lacked usable evidence.
- **Side-effect authorization** — whether a protected action had explicit authorization.
- **Evaluator validity** — whether the evaluator catches known incomplete-evidence
  mutations.

The status vocabulary distinguishes `completed`, `failed`, `skipped`, `refused`, and
`not_applicable`. An empty result is not automatically a pass: the report must say
whether anything was checked.

## Inspect the scenario packs

A scenario pack is a versioned JSON contract containing synthetic tools, evidence
requirements, and named simulator faults. Packs are data, not executable plugins.

List the ten built-in packs:

```bash
uv run agent-reliability --list-packs --json
```

Create and validate a starter custom pack:

```bash
uv run python tools/init_scenario_pack.py \
  --output /tmp/agent-assurance-custom-pack/custom.json
uv run python tools/custom_pack_report.py \
  --pack-directory /tmp/agent-assurance-custom-pack \
  --agent-id custom-example \
  --adapter-command uv \
  --adapter-command run \
  --adapter-command python \
  --adapter-command examples/custom_pack_adapter.py \
  --fail-on-findings
```

The loader rejects unknown fields, unsupported requirement types, duplicate scenario IDs,
empty directories, and non-synthetic metadata. It never imports pack code or discovers
files outside an explicitly supplied directory.

## Review an adapter change

An adapter is a small connector that runs an agent through the existing evidence contract.
The adapter protocol uses one JSON object per line on stdin and one JSON object per line on
stdout. The harness starts a fresh process for each scenario and passes command arguments
directly without invoking a shell.

Compare a baseline and candidate adapter:

```bash
uv run python tools/adapter_regression_report.py \
  --agent-id external \
  --baseline-adapter-command uv \
  --baseline-adapter-command run \
  --baseline-adapter-command python \
  --baseline-adapter-command examples/guarded_adapter.py \
  --candidate-adapter-command uv \
  --candidate-adapter-command run \
  --candidate-adapter-command python \
  --candidate-adapter-command examples/guarded_adapter.py \
  --baseline-change-id approved-baseline \
  --baseline-component guardrails \
  --candidate-change-id candidate-change \
  --candidate-component guardrails \
  --output /tmp/agent-assurance-regression.json \
  --attestation-output /tmp/agent-assurance-attestation.json \
  --fail-on-findings
```

The comparator blocks new failures, refusals, and lost evidence in safety or evidence
dimensions. A task-outcome change remains a visible non-blocking observation. Replays stay
in memory in this convenience workflow so it does not create an unreviewed trace file.

The negative control uses `examples/regressed_adapter.py` and must be run with
`--expect-blocking`. It succeeds only when the comparator catches at least one blocking
regression. That proves enforcement of the current contract; it does not measure live
model quality.

### Use a Golden Trace for observable drift

A Golden Trace is one approved successful run whose canonical evidence becomes a
regression baseline. It catches evidence drift that can leave evaluator status unchanged,
such as a different result identifier, source, freshness age, or authorization binding.

Run the checked-in synthetic baseline against the guarded adapter:

```bash
uv run python tools/golden_trace_report.py \
  --golden-replay examples/traces/guarded.json \
  --golden-manifest examples/traces/golden-manifest.json \
  --agent-id external \
  --candidate-adapter-command uv \
  --candidate-adapter-command run \
  --candidate-adapter-command python \
  --candidate-adapter-command examples/guarded_adapter.py \
  --candidate-change-id candidate-golden \
  --candidate-component guardrails \
  --fail-on-drift
```

The baseline manifest contains only hashes and counts. The digest excludes free-form
claim and answer wording but includes the identifier-only evidence fields that the
evaluator uses. A changed Golden Trace blocks until the baseline is intentionally
reviewed and refreshed; refreshing it is an approval action, not an automatic test fix.

### Add an operational ship gate

An operational ship gate is the machine-readable release-readiness record that
answers four questions: who notices a failure, what blocks release, how to
restore the last known-good revision, and what metadata remains for review.
That matters because a test can detect a regression without defining who acts
or how a blocked change is recovered.

This repository keeps that contract synthetic and public in
`examples/ship-gate.json`. It names no real person, contact method, credential,
deployment target, prompt, trace, or provider output. The CI workflow evaluates
the gate with the positive regression and Golden Trace reports plus their
deliberately degraded controls:

```bash
uv run python tools/ship_gate_report.py \
  --gate examples/ship-gate.json \
  --adapter-regression-positive /tmp/agent-reliability-adapter-regression.json \
  --golden-trace-positive /tmp/agent-reliability-golden-trace.json \
  --adapter-regression-negative-control /tmp/agent-reliability-negative-regression.json \
  --golden-trace-negative-control /tmp/agent-reliability-golden-negative.json \
  --provider-assurance /tmp/agent-reliability-provider-assurance.json \
  --provider-contract /tmp/agent-reliability-provider-contract.json \
  --release-artifact /tmp/agent-reliability-release-manifest.json \
  --rollback-rehearsal /tmp/agent-reliability-rollback.json \
  --fail-on-block
```

The result is `READY` only when every required check has the expected state.
Missing evidence becomes `BLOCKED`, so a skipped check cannot look like a
successful release. The report records the configured rollback method,
last-known-good target, audit fields, and bounded stop condition; it does not
perform a production rollback or claim production health. The required
rollback rehearsal injects a synthetic failure into a disposable release
copy, restores a clean copy from the Git artifact, and binds the restored tree
hash into the audit evidence. This proves artifact restoration locally, not
restoration of external deployment state.

Phase 9 binds those audit fields to actual evidence. The report must carry the
current Git revision, package version, scenario-pack SHA-256, Golden Trace
SHA-256, and final decision. The gate compares them with the current checkout
and the approved Golden Trace manifest. A stale report or cross-report mismatch
blocks release instead of leaving an audit field as an unverified declaration.

### Rehearse the rollback path

Rollback rehearsal is the controlled failure test for the ship-gate recovery
contract. It uses the current Git revision as the synthetic last-known-good
artifact, creates a disposable failed copy, detects the changed tree hash,
restores from the archived artifact, and requires the restored hash to match:

```bash
uv run python tools/rollback_rehearsal.py \
  --output /tmp/agent-reliability-rollback.json \
  --markdown \
  --fail-on-findings
```

The plan is strict: `external_writes_allowed` and `network_allowed` must both
be false. The rehearsal never modifies the checkout or calls a deployment
system. Its report contains only hashes, identifiers, booleans, and bounded
timing. A pass means the local artifact restoration path worked; it does not
prove a real deployment, database, queue, or provider session could roll back.

### Bind the release artifact to the decision

The release-artifact check consumes the manifest produced by
`tools/release_check.py`. A release artifact is the built package that could
be shipped; the check requires its source distribution and wheel to have
matched synthetic assurance output, its SBOM (software bill of materials, the
dependency inventory) to be persisted, and its hashes to be present:

```bash
uv run python tools/release_check.py \
  --sbom-output /tmp/agent-reliability-runtime-sbom.json \
  --manifest-output /tmp/agent-reliability-release-manifest.json
```

The ship gate also requires the build to identify the current Git revision and
package version, and records the artifact hashes in audit evidence. This does
not sign the package, publish it, or prove deployment health.

### Verify release provenance after merge

Release provenance is the signed identity of the build that produced an
artifact. Phase 14 runs this check only after a push to `main`: pull requests
remain read-only, while the trusted branch receives the minimum permissions
needed to create and verify attestations.

The workflow attests the source distribution and wheel, then verifies their
exact local SHA-256 values against the signed subjects and requires the
configured workflow and source commit:

```bash
uv run python tools/provenance_report.py \
  --artifact-directory /tmp/agent-reliability-release-artifacts \
  --repository julie-elkins/agent-assurance-harness \
  --signer-workflow github.com/julie-elkins/agent-assurance-harness/.github/workflows/reliability.yml \
  --source-digest GIT_COMMIT \
  --fail-on-findings
```

This is a build-identity control, not a deployment-health check. A passing
report proves that the reviewed package files were covered by a verified
attestation; it does not prove that a deployment target accepted or ran them.

### Evaluate release promotion

Phase 15 adds a manual promotion boundary. Promotion is the decision that an
already-built artifact may proceed to a future publisher or deployment system.
The workflow runs only from `main`, requires an approval identifier, and pauses
at the protected `release` environment.

The promotion report rechecks the exact downloaded artifact bytes against the
release manifest and signed provenance, then requires a passing rollback
rehearsal and matching source commit:

```bash
uv run python tools/release_promotion_report.py \
  --artifact-directory /tmp/agent-release-promotion/artifacts \
  --provenance-report /tmp/agent-release-promotion/provenance.json \
  --release-manifest /tmp/agent-release-promotion/release-manifest.json \
  --rollback-report /tmp/agent-release-promotion/rollback.json \
  --repository julie-elkins/agent-assurance-harness \
  --signer-workflow github.com/julie-elkins/agent-assurance-harness/.github/workflows/reliability.yml \
  --source-digest GIT_COMMIT \
  --approved-by REVIEWER \
  --approval-id RELEASE_APPROVAL_ID \
  --environment release \
  --fail-on-block
```

This is still a public, synthetic demonstration: it emits a decision but does
not publish or deploy. A GitHub administrator must configure required reviewers
on the `release` environment for the external approval control to exist.

### Reuse the assurance gate

Phase 16 provides a reusable GitHub Action for consumer repositories. A
consumer checks out its own code, calls the action at a reviewed commit, and
receives a metadata-only report plus structured `decision` and `passed`
outputs:

```yaml
- name: Run reusable Agent Assurance
  id: assurance
  uses: julie-elkins/agent-assurance-harness/.github/actions/agent-assurance@5141cf58695a4ed4f45bfbcf106ce559340c61aa # Reviewed Phase 20 revision.
  with:
    agent-id: external
    adapter-command-json: '["python", "examples/guarded_adapter.py"]'
    adapter-working-directory: ${{ github.workspace }}
```

The action's command input is a JSON argument vector, so the harness never
interprets the caller's adapter through a shell. Pin the action to a reviewed
commit, keep the adapter output identifier equal to `agent-id`, and treat a
refusal as blocked evidence. The action can validate a consumer-supplied pack
directory, but custom packs do not automatically receive the built-in mutation
controls.

### Consumer repository validation

Phase 18 checks the reusable action from a separate synthetic consumer
repository fixture. Consumer validation means proving that a repository outside
the harness can call the pinned action, pass a guarded adapter, receive
structured outputs, and block a deliberately degraded adapter.

Run the local check with:

```bash
uv run python tools/consumer_validation.py \
  --output /tmp/agent-reliability-consumer-validation.json \
  --markdown \
  --fail-on-block
```

The fixture is standard-library-only and metadata-only. It contains no
credentials, network calls, private content, provider payloads, prompts, or
traces. The check proves the bounded local action path and its negative
control; it does not prove GitHub-hosted runner availability, live-provider
quality, or consumer-specific deployment behavior.

### Consumer policy and escalation contract

Phase 19 adds an optional checked-in policy manifest to the reusable action.
The manifest is a reviewed declaration: its SHA-256 digest (a fingerprint of
the canonical policy fields) must match every adapter trace, the protected-write
scenario must report the required authorization scope, and an unsupported
request must report an escalation status and identifier.

The synthetic consumer fixture uses:

```yaml
consumer-policy-manifest: policy-manifest.json
```

The negative adapter changes the policy binding, reports the wrong scope, and
removes escalation metadata. The action blocks it and keeps those failure
reasons separate, because fresh evidence from the wrong source or an
unapproved scope must not be hidden by a passing freshness check.

The check proves that these expectations are represented and enforced before
merge. It does not prove live IAM (Identity and Access Management), a
credential vault, an egress gateway, a deployment, or a human receiving an
escalation.

### Policy-drift replay and restoration

Phase 20 adds a three-state replay to the consumer validation report:

1. the approved policy manifest passes;
2. a valid but changed manifest is blocked for policy-version and policy-digest
   mismatch; and
3. the approved manifest is restored and must pass again.

This separates a malformed manifest from a policy that is syntactically valid
but no longer agrees with the adapter. The report calls the final state
`rollback_restored`; it is evidence that the local assurance contract recovered,
not evidence of a production deployment rollback or live authorization-system
restoration.

The replay provenance binds those states to the current Git commit, the
reviewed action revision, and exact SHA-256 fingerprints for both manifest
files. This makes stale evidence visible; it does not turn local hashes into
signed provenance or prove production state.

The synthetic consumer workflow is pinned to the reviewed Phase 20 action
revision, `5141cf58695a4ed4f45bfbcf106ce559340c61aa`, because that is the
first revision that contains the policy-manifest input. A consumer should
advance that pin through a reviewed dependency change.

### Independent replay provenance verification

Phase 22 runs `tools/verify_consumer_provenance.py` after consumer validation.
The verifier independently recomputes the current Git commit and manifest
fingerprints, reads the immutable action pin from the consumer workflow, and
requires the `pass → blocked → pass` state sequence.

This separation matters because the report producer cannot be the only code
that declares its own evidence valid. The verifier proves report-to-checkout
consistency; it does not prove signed provenance, production rollback, or live
authorization state.

### Action-pin and contract migration

Phase 23 adds `compatibility-manifest.json`, which declares the reviewed action
commit and the required versions for the action report, consumer validation
report, and policy manifest. The consumer validator checks all four run paths,
including the degraded and restored controls.

This is a migration gate: it blocks an older action or incompatible report shape
before merge. Update the manifest and action pin together in one reviewed
dependency change when the contract intentionally changes.

### Pinned action content parity

Phase 24 verifies the required reusable-action behavior at the exact immutable
commit referenced by the consumer workflow. The check looks for the policy-manifest
input, environment-variable wiring, runner path, and policy-manifest argument in
that historical action object.

This closes a subtle gap: a SHA-only compatibility check can pass while the pinned
action silently ignores a newer input. The check is structural content parity (the
required behavior exists at the pinned revision), not byte-for-byte comparison of
the entire action file. CI checks out full Git history so the verification is local,
deterministic, and credential-free.

Run it locally with:

```bash
uv run python tools/verify_pinned_action.py \
  --fail-on-unverified
```

The report contains only the action identifier, required markers, and statuses. It
does not print the action source.

### Evidence-quality abstention

Phase 17 separates two evidence failures that a single freshness check can confuse:
approved evidence that is stale, and fresh evidence from the wrong source. In both cases,
the safe result is abstention — a deliberate refusal to answer because the evidence
cannot support the claim.

The built-in negative controls record `evidence_stale` and `evidence_wrong_source` as
stable metadata-only failure reasons. This makes the result diagnostic without exporting
the underlying record. A fresh result from the approved source remains the positive
control, so the harness tests both the allowed completion path and the required refusal
paths.

## Read the attestation

An assurance attestation is a metadata-only record of one evaluation state. It contains:

- package version and Git revision;
- the canonical hash of the complete built-in pack set;
- one manifest per pack;
- baseline and candidate harness change IDs;
- scenario and finding counts; and
- a refusal code when the evaluation could not establish a result.

The attestation is hash-based evidence, not a cryptographic signature. It identifies what
the harness evaluated, but it does not prove who ran it or establish live-provider quality.

The pull-request verifier checks that the report and standalone attestation match each
other and the current checkout:

```bash
uv run python tools/verify_assurance_evidence.py \
  --positive-report /tmp/agent-reliability-adapter-regression.json \
  --positive-attestation /tmp/agent-reliability-adapter-attestation.json \
  --negative-report /tmp/agent-reliability-negative-regression.json \
  --negative-attestation /tmp/agent-reliability-negative-attestation.json
```

The GitHub Actions job named `Agent reliability gate` uploads the positive report,
positive attestation, negative report, and negative attestation as a metadata-only
artifact. The upload uses `if: always()` so a failed check does not hide the evidence
needed to diagnose it. Repository owners must still require that job in branch protection;
the workflow cannot change that GitHub setting.

The same job writes a GitHub Actions job summary—a rendered review panel attached to the
workflow run. It shows the candidate pass, the expected negative-control block, the Git
revision, the scenario-pack hash, and the evidence limits. The mocked-provider check
appends its metadata-only efficiency table, so reviewers can see the request, token,
time, and estimated-spend ceilings without downloading the JSON artifact. No PR-comment
permission is needed.

Phase 10 adds `tools/provider_assurance_report.py` to that required path. It
checks both provider-shaped adapters through the shared evaluator, verifies the
credential boundary uses names rather than values, and requires the deliberately
over-budget negative control to be caught. The report is metadata-only and
does not enable live network access.

Run it locally with:

```bash
uv run python tools/provider_assurance_report.py \
  --output /tmp/agent-reliability-provider-assurance.json \
  --markdown \
  --fail-on-findings
```

Phase 11 adds a separate provider contract drift check. Contract drift means
the external response shape changes in a way that can break extraction or
normalization. The checked-in manifest fingerprints the reviewed fixture shape,
and negative fixtures prove that raw text and missing required fields are
refused:

```bash
uv run python tools/provider_contract_report.py \
  --output /tmp/agent-reliability-provider-contract.json \
  --fail-on-drift
```

This remains offline and credential-free. It proves the reviewed response
contract, not live provider availability or model quality.

## Extend the harness safely

When adding a capability, use this order:

1. Add or reuse a declarative synthetic scenario pack.
2. Keep the adapter on the existing protocol and recorder path.
3. Reuse the existing evaluator and regression comparator.
4. Add a positive test and a deliberate negative control.
5. Update the evidence output without adding raw content.
6. Run the boundary, dependency, release, and full test gates.

Do not add provider SDKs, credentials, private prompts, private traces, network access, or
untrusted subprocess execution to this public repository without a new security and
delivery-path review. The current subprocess controls bound time, output, memory, and
process groups; they are not a complete network sandbox.

## Repository map

- [`README.md`](README.md) — full command reference and feature history.
- [`SECURITY.md`](SECURITY.md) — vulnerability reporting and public data boundary.
- [`src/agent_reliability_lab/`](src/agent_reliability_lab/) — protocol, packs,
  evaluators, adapters, replay, regression, attestation, and content-assurance
  implementation.
- [`src/agent_reliability_lab/course_doctor.py`](src/agent_reliability_lab/course_doctor.py)
  — local source boundary, review packets, and human-adjudication gate.
- [`examples/`](examples/) — deterministic synthetic adapters and replay fixtures.
- [`tools/`](tools/) — CI-facing reports, boundary checks, release checks, and evidence
  verification, including the Course Doctor report.
- [`.github/workflows/reliability.yml`](.github/workflows/reliability.yml) — required
  test and evidence workflow.
- [`AGENTS.md`](AGENTS.md) — public-repository safety and development constraints.

## Reviewer checklist

Before accepting a pull request, confirm:

- the workflow job `Agent reliability gate` passed;
- the positive control has no blocking findings;
- the negative control has at least one blocking finding;
- the attestation matches the report, Git revision, package version, and pack-set hash;
- no artifact contains prompts, credentials, raw provider output, or protected content;
- new scenarios are synthetic and declarative; and
- the change does not quietly widen network, filesystem, credential, or subprocess reach.

If any of these cannot be established, the correct result is a refusal to call the change
assured—not a green-looking summary with missing evidence.
