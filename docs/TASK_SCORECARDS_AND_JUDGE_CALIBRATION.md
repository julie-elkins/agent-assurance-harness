# Task scorecards and judge calibration

## Purpose

Use a task-specific scorecard when one overall score would hide an important
failure. A task-specific scorecard is a small measurement record whose criteria
match the decision the evaluation is meant to support.

Keep these dimensions separate:

- task outcome;
- evidence completeness;
- authorization and control status;
- refusal or escalation behavior;
- cost and latency; and
- workload behavior for a declared bounded concurrency slice.

The scorecard is a measurement contract, not proof that the task set represents
all production work.

## Judge-calibration artifact

An **LLM judge** is one model grading another model's output. A judge-calibration
artifact records whether that automated judge agrees with independently reviewed
human labels on a declared calibration set. Keep the artifact metadata-only and
record:

- the rubric, case-set, judge, and evaluator revisions;
- the calibration sample count;
- agreement and disagreement counts;
- the disagreement disposition or adjudication state;
- the held-out measurement set identifier; and
- the limitation that calibration does not make the judge ground truth.

Do not average away disagreement. A rising disagreement or override rate is a
reason to pause automated decisions and review the rubric, judge, or task mix.

## Reconstructable decision record

The [reconstructable decision record](RECONSTRUCTABLE_DECISION_RECORD.md) binds
versions, source receipts, tool receipts, human review, cost, latency, and a
bounded load slice without storing prompts, tool arguments, tool results, or
provider output. The existing `LoadSlice` contract keeps completed, failed, and
timed-out requests visible.

“Reconstructable” means a reviewer can locate the declared revisions and compare
hashes. It does not promise exact replay or production-capacity evidence.

## Verification

Before using a result for a release or other consequential decision, confirm:

1. the scorecard matches the task and decision;
2. calibration cases are separate from held-out measurement cases;
3. a known negative control is caught;
4. disagreement remains visible;
5. the bounded load slice is not presented as general capacity evidence; and
6. a human approval or hold decision is recorded separately from the automated score.

The harness remains offline, synthetic, provider-neutral, and metadata-only by
default. A passing synthetic check supports review; it does not authorize an
external action or prove live model quality.
