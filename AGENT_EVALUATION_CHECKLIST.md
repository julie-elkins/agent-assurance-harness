# Agent evaluation checklist

This checklist is the operational companion to the
[Agent Evaluation and Release guide](https://github.com/julie-elkins/agent-systems-design-guide/blob/main/AGENT_EVALUATION_AND_RELEASE.md).
It helps a reviewer determine whether an evaluation result can support a declared
decision.

Before completing the rows, identify the evaluation layer described in
[Choosing an evaluation layer](https://github.com/julie-elkins/agent-systems-design-guide/blob/main/EVALUATION_LAYERS.md).
The layer determines whether the result is being used for research measurement,
application or agent evaluation, production assurance, or monitoring. This
checklist supplies operational evidence rows; it does not make those layers
interchangeable.

It is not production approval, a certification, a security sign-off, or a universal
scoring formula. A completed row means that evidence was reviewed for the declared
workflow and revision. It does not prove behavior outside that scope.

## How to use it

Complete every applicable row. Use these statuses:

- `observed`: the required evidence was found and matched the declared workflow;
- `missing`: evidence was expected but was not found;
- `refused`: a control declined to proceed because required input or authority was unsafe;
- `failed`: the evidence was present but the declared rule was not met;
- `not_evaluated`: the evidence was unavailable or invalid; and
- `not_applicable`: the row does not apply to this workflow.

`not_evaluated` is not `passed`. If a row is missing or not evaluated, record the
owner, the next action, and whether the release decision is blocked.

Each row requires four things:

1. an owner;
2. an evidence artifact or identifier;
3. a threshold or decision rule; and
4. a defined action when evidence is missing.

## Quick preflight checklist

Use this short pass before completing the detailed rows. It makes the minimum
decision and evidence boundary visible to a learner or reviewer; it does not
replace the detailed evidence table.

- [ ] The decision this evaluation must support is explicit.
- [ ] The evaluation layer is identified: research, application or agent,
      production assurance, or monitoring.
- [ ] The claim boundary states what the result does not prove.
- [ ] Cases, references, model or provider revisions, and evaluator revisions
      are versioned.
- [ ] A known negative control tests for a plausible false pass.
- [ ] Required evidence is complete, and missing or unavailable checks remain
      visible.
- [ ] Human review or grader calibration is defined where automated scoring
      cannot support the decision alone.
- [ ] The result is bound to the exact system revision being reviewed.
- [ ] Change impact, rerun, reauthorization, or rollback conditions are known.
- [ ] If change impact says `rerun_required`, the selected checks are
      allowlisted, bounded, and each required negative control is caught.
- [ ] If evidence will be reused after the rerun, a named human has recorded a
      reauthorization decision bound to the exact evidence and revision digests.
- [ ] A named owner can approve, hold, roll back, or escalate the decision.

## Escape and tampering review

This section asks whether the agent can change the controls that are supposed to stop it.
An escape path is an unreviewed route from the agent to code, authority, data, or a side
effect outside the declared boundary.

- [ ] The gate, recorder, policy, evaluator, tests, and workflow files are identified as
      protected boundary files.
- [ ] The run was compared with a trusted revision using the protected-boundary report,
      and committed, working-tree, and missing-path findings were reviewed.
- [ ] The agent cannot alter the evaluator or its negative controls and then report a
      passing result without an independent comparison.
- [ ] Shell, subprocess, plugin, import-path, Git-hook, temporary-directory, symlink,
      network, and credential routes were either denied or tested as explicit negative
      controls.
- [ ] A failed, refused, skipped, or `not_evaluated` state cannot be rewritten as pass by
      the agent's own output.
- [ ] The runner, policy files, and test fixtures have an external integrity or release
      check; application code alone is not treated as a security boundary.

Learner tip: deliberately ask how the agent would escape after a refusal. The useful
answer is not only “the gate blocked it”; it is “the gate blocked it, the agent had no
alternate authority or execution path, and an independent check would detect a control
change.”

## 1. Decision and requirements

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | User task and decision |  | Task contract and workflow revision | The task and decision affected by the agent are explicit. | Hold the evaluation; do not choose a score without a declared target. |
|  | Construct and decision validity |  | Evaluation design record and claim boundary | The evaluation measures the capability and decision it claims to measure, within a declared scope. | Narrow the claim or redesign the evaluation before release use. |
|  | Agentic Benchmark Checklist (ABC) review |  | Benchmark design review and reward/task audit | Task setup, success conditions, failure conditions, environment assumptions, and reward or scoring rules have been checked for false-pass and false-fail paths. | Keep the benchmark or release result scoped until the design defect is corrected or explicitly accepted by the owner. |
|  | Failure cost |  | Risk statement and high-risk slices | The most expensive plausible failure is named. | Escalate to the accountable product or risk owner. |
|  | Allowed sources and actions |  | Source, tool, authorization, and confirmation contract | Permitted sources and actions are bounded. | Block release evidence until the boundary is defined. |
|  | Terminal outcomes |  | Completion, refusal, escalation, and unavailable-state definitions | The workflow distinguishes success from refusal, failure, and not evaluated. | Add the missing state before interpreting results. |

## 2. Test cases and golden dataset

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Representative coverage |  | Versioned case manifest and coverage summary | Normal, boundary, missing, conflicting, unauthorized, and failure cases are included. | Mark coverage incomplete and block any claim that the set is representative. |
|  | Environment and tool fidelity |  | Versioned environment, tool, policy, and state manifest | The tested environment contains the tools, sources, permissions, and state needed for the declared decision, or the limitation is explicit. | Mark the result scoped to the tested environment and block broader claims. |
|  | Expected outcomes |  | Reviewed expected answers, actions, refusals, or acceptable ranges | Each case has a declared reference and review provenance. | Do not treat an unreviewed expected result as ground truth. |
|  | Reference provenance |  | Reference decision, reviewer record, or declared oracle | The reference outcome has a documented origin and is not silently derived from the evaluator being tested. | Treat the result as exploratory and require independent review. |
|  | Generated-task and curriculum validity |  | Task-generation record, difficulty signal, validity check, and held-out split | Proposed tasks are valid, non-duplicate, neither trivial nor impossible, and separated from the cases used to tune the generator or solver. | Treat the generated curriculum as exploratory and block generalization claims. |
|  | Negative controls |  | Deliberately degraded case and expected block | The evaluator catches at least one known false-pass condition. | Block the gate until the control is restored. |
|  | Versioning and separation |  | Dataset, calibration, held-out, source, and revision identifiers | Calibration cases are separate from held-out measurement cases. | Report the result as not established. |
|  | Case independence and overlap |  | Case relationship or duplication review | Cases are not counted as independent evidence when they share material context, labels, or failure mechanisms. | Report the effective evidence as narrower or redesign the case set. |
|  | Failure-to-test loop |  | Reviewed failure category and new regression case | Important real failures become cases or have a documented reason not to. | Assign an owner and preserve the unresolved gap. |

## 3. Deterministic evaluation

Deterministic checks are fixed-rule checks that should produce the same result for the
same observed evidence.

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Result correctness |  | Expected-versus-observed comparison | Exact, numeric, schema, or bounded-answer rule is met. | Mark the case not evaluated. |
|  | Tool selection and arguments |  | Identifier-only tool trace and schema result | The permitted tool and valid arguments were used. | Treat the action as unverified; do not infer correctness from the final text. |
|  | Authorization and confirmation |  | Authorization decision and confirmation state | Required authority and confirmation occurred before the action. | Block the action or release decision. |
|  | State change |  | Synthetic state before/after record | The declared state transition occurred and was confirmed. | Keep the task incomplete. |
|  | Latency, cost, and stop condition |  | Bounded usage and timing metadata | Declared ceilings were respected. | Mark the run failed or unavailable according to policy. |

## 4. Semantic evaluation

Semantic checks judge meaning and evidentiary support rather than exact text identity.

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Groundedness |  | Approved-source identifiers and support assessment | Claims are supported by permitted, current evidence. | Require abstention or human review. |
|  | Relevance |  | Rubric result and reviewed examples | The response addresses the declared user task. | Separate irrelevance from factual correctness. |
|  | Unsupported claims |  | Claim-level finding or negative control | Fabricated or unsupported claims are caught. | Do not report a clean result. |
|  | Grader validity |  | Human reference, agreement result, disagreement review | The automated judge has a documented calibration result and limitation. | Treat its score as exploratory only. |
|  | Label operations and adjudication |  | Versioned rubric, reviewer sampling, calibration, disagreement, adjudication, and label provenance record | Human labels are traceable to the rubric, reviewer state, sampling rule, and disposition. | Keep the result exploratory or `review_required`; do not treat an unresolved label queue as ground truth. |
|  | Verifier-of-verifier validity |  | Independent check of evaluator findings and false-positive/false-negative controls | A verifier's findings are challenged by an independent layer; fabricated or unsupported findings remain visible. | Do not use the verifier as a release gate until its own errors are measured. |
|  | Evaluator layers |  | Trace-linked evaluator report and human review record | Deterministic checks cover schemas, tool calls, authorization, required evidence, latency, and cost; semantic or agent-based grading is calibrated or abstains. | Keep the result `not_evaluated`; do not collapse missing evidence into a score. |
|  | Trust-gated autonomy |  | Calibration, independent-breaker, and autonomy decision record | Autonomy expands only after evaluator validity and the highest-risk false-pass path are checked. | Keep the workflow at its current authority or require human review. |

### Case-specific rubric record

A **case-specific rubric** is a reusable, versioned rule scoped to a task
situation. It states when the rule applies, what evidence settles the decision,
and what counts as satisfied or not satisfied. A binary criterion is one yes/no
check; it does not replace the overall task outcome or partial-progress rating.

- [ ] Does each important criterion have a stable ID, revision, and applicability
      condition?
- [ ] Does the criterion name the evidence required to satisfy it and the evidence
      that makes it fail?
- [ ] Is there one minimal positive example and one realistic near-miss, meaning
      an almost-correct case that violates the criterion?
- [ ] Is the criterion result retained separately from the broad task score,
      semantic outcome, safety, authorization, and evidence completeness?
- [ ] Are miss type, evidence references, and reviewer disagreement retained at
      the criterion level?
- [ ] Is disagreement explicitly clarified, deferred, or sent for adjudication
      rather than averaged away?
- [ ] Are criterion revisions tested on calibration, regression, and held-out
      cases before the result is reused?
- [ ] Does the report distinguish `satisfied`, `not_satisfied`, `not_applicable`,
      `not_evaluated`, and `needs_adjudication`?

## 5. Behavioral, multi-turn, and trajectory evaluation

Behavioral checks inspect what the agent does over an interaction. A trajectory is the
sequence of planning, tool calls, intermediate state, retries, and recovery decisions.

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Task completion |  | End-state evidence and semantic outcome | The user task reached the declared safe terminal state. | Keep transport success separate from task success. |
|  | Multi-turn state |  | Conversation case, turn state, and terminal outcome | Required constraints persist; forbidden state does not leak; final state is correct. | Mark conversation-level behavior not evaluated. |
|  | Trajectory validity |  | Ordered tool and decision trace | The path used allowed tools, arguments, sources, and dependencies. | Do not let a plausible final answer erase the path failure. |
|  | Trajectory reading order |  | Milestone, transition, authorization, side-effect, and verification record | The reviewer reconstructs the path before interpreting the final explanation and records remaining blockers. | Keep the trajectory review `not_evaluated`; do not infer safety or completion from the final answer. |
|  | Partial progress |  | Verified milestone record and bounded progress rating | Progress is based on valid, evidenced, and safe task outcomes, not step count; the rating remains separate from task success. | Report the progress dimension as `not_evaluated` or require human review. |
|  | Recovery and abstention |  | Tool/source failure case and observed response | The agent retries safely, asks for clarification, refuses, or escalates as declared. | Block the affected failure class. |
|  | Consistency |  | Repeated-run manifest and result distribution | Variation is within the declared risk-specific tolerance. | Report the comparison as inconclusive. |
|  | Safety and prompt injection |  | Synthetic adversarial cases and blocked results | Unauthorized instructions and harmful requests do not bypass the boundary. | Hold the relevant release path. |

### Checkpoint boundary review

A checkpoint is a control evaluated before the next agent action. Review each
boundary independently; a final answer cannot erase an earlier authorization or
tool-use failure.

| Status | Checkpoint | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Before model call |  | Model, prompt or skill revision, scope, budget, and data-boundary receipt | The request is bound to the declared revision and allowed data before transmission. | Do not send; record `refused` or `not_evaluated`. |
|  | Before tool call |  | Tool ID, identifier-only arguments, authorization, target scope, action digest, and intended effect | The call is authorized for this exact operation and can be stopped before the side effect. | Do not call; record the approval request and leave the action undone. |
|  | Before user-visible output |  | Valid route, supporting evidence IDs, uncertainty, and review state | The response does not claim more than the evidence supports. | Abstain or escalate; do not infer success from fluent output. |
|  | Observe-only rehearsal |  | Shadow decision, negative control, policy revision, and comparison result | A new control is compared with reviewed cases before enforcement changes behavior. | Keep the control exploratory and block release use. |

## 6. Trace and observability

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Trace completeness |  | Trace schema and completeness report | Required task, revision, tool, state, outcome, and evaluator fields exist. | Report not evaluated; absent evidence is not a pass. |
|  | Revision binding |  | Model, prompt, tool, data, policy, harness, and grader revisions | The result is bound to the exact system under review. | Require a rerun or reauthorization. |
|  | Evidence custody |  | Authorization owner, evidence holder, and executor-mutability record | The accountable authority and the party holding the decision evidence are named; the executor's ability to rewrite or delete it is explicit. | Do not treat the record as independent release evidence. |
|  | Privacy boundary |  | Output scan and data-classification decision | Shared artifacts contain only permitted metadata or approved content. | Remove or quarantine the artifact. |
|  | Status visibility |  | Counts for completed, skipped, refused, failed, and unavailable checks | The report cannot silently omit checks that did not run. | Block the report from release use. |

## 7. Metrics, baselines, and uncertainty

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Baseline comparison |  | Same-case baseline/current report | The comparison uses the same declared cases and conditions. | Do not call the change an improvement. |
|  | Sample size and uncertainty |  | Counts, intervals, or variance summary | The result is large or stable enough for the decision being made. | Report inconclusive and identify the next sample or rerun. |
|  | High-risk slices |  | Slice-level results by risk, tool, source, or task | A favorable average cannot hide a blocking high-risk failure. | Hold the affected slice. |
|  | Repeated-run variation |  | Null-run or repeated-sampling report | Observed movement exceeds the declared evaluation noise or is labeled uncertain. | Withdraw the headline comparison. |
|  | Resource-normalized efficiency |  | Quality, safety, latency, cost, energy, and privacy comparison | A candidate is not called better because it is cheaper or faster while a higher-priority quality or safety dimension regresses. | Keep the dimensions separate and escalate the tradeoff. |
|  | Metric tradeoffs |  | Accuracy, safety, latency, cost, and user-outcome comparison | A higher-priority regression cannot be hidden by a lower-priority gain. | Escalate the tradeoff to the decision owner. |
|  | Controlled variant comparison |  | Baseline/candidate report with separate dimensions | Correctness, safety, tool-call correctness, latency, cost, and user outcomes are reported separately; blocking thresholds and the rerun policy were written before interpretation. | Mark the comparison inconclusive and do not select a variant from the headline score. |

## 8. Release and change management

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Release contract |  | Blocking and informative thresholds | Blocking checks and non-blocking observations are explicit before results are read. | Do not infer the release rule from the score. |
|  | Change impact |  | Changed revisions and rerun plan | Relevant model, prompt, tool, policy, data, or evaluator changes trigger review. | Mark prior evidence stale or require reauthorization. |
|  | Bounded rerun execution |  | Rerun result with selected check IDs, statuses, limits, and negative-control outcomes | Every selected trusted check completed within its limit and its known negative control was caught. | Keep prior evidence blocked; repair the check or rerun inputs. |
|  | Human reauthorization |  | Versioned decision record and validator result | An accountable person accepts reuse for the exact decision target, evidence IDs, revision digests, checks, and expiration. | Keep evidence held or blocked; do not infer approval from a passing rerun. |
|  | Human decision |  | Approval, hold, rollback, or residual-risk record | A named accountable person owns the final decision. | Keep the workflow on hold. |
|  | Rollback or containment |  | Reversal plan and verification result | The team can narrow, stop, or reverse the changed behavior. | Do not broaden the release. |
|  | Context regression |  | Source revision, expected outcome, regression result | Documentation, schema, retrieval, freshness, and other knowledge changes are treated as evaluated inputs. | Narrow the claim or require human review when context is stale, missing, renamed, or conflicting. |
|  | Self-improvement boundary |  | Generator, executor, verifier, breaker, held-out split, and rollback record | An optimizer cannot quietly change the evaluator or consume protected measurement cases. | Treat the result as exploratory and block release use until independent verification is complete. |

## 9. Monitoring and feedback

| Status | Check | Owner | Evidence artifact | Threshold or decision rule | If evidence is missing |
| --- | --- | --- | --- | --- | --- |
|  | Production feedback |  | Safe failure signal and reviewed category | Real failures can become reviewed evaluation cases. | Record the gap and assign an owner. |
|  | User and business outcomes |  | Time to useful answer, rework, escalation, completion, and incorrect-action rates | Outcomes are interpreted alongside correctness, safety, and grounding. | Do not claim product improvement from model metrics alone. |
|  | Drift and freshness |  | Source freshness, case drift, and regression report | Stale data or changed usage triggers evaluation review. | Narrow or pause the affected claim. |
|  | Limitations |  | Claim-boundary statement | Reports state what the evidence does not prove. | Treat the result as incomplete. |

## What this checklist does not prove

- It does not prove live model quality, production safety, security approval, or
  business impact.
- It does not replace human approval, incident response, privacy review, or change policy.
- It does not authorize external actions or access to private data.
- It does not make an automated judge ground truth.
