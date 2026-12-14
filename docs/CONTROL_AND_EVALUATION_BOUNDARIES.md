# Control and evaluation boundaries

The harness records two related but different questions:

1. **Could this action proceed under the declared controls?**
2. **Did the observed path and outcome support the decision?**

The first is a control-plane question. The second is an evaluation-plane
question. A passing control is useful evidence, but it is not task success.

## What to record

Bind both records to the same operation and revision set, while keeping the
public report metadata-only.

| Layer | Minimum evidence | Example result |
| --- | --- | --- |
| Control | tool, identifier-only arguments, authorization, destination, call order, policy or harness revision, enforcement decision | `allowed`, `blocked`, or `not_evaluated` |
| Outcome | required milestones, authoritative postcondition, terminal state, semantic result, side-effect comparison | `complete`, `partial`, `failed`, or `unknown` |
| Evidence | source and freshness, verifier status, missing or conflicting fields, independent review | `observed`, `missing`, `stale`, or `conflicting` |
| Decision | owner, risk, threshold, residual uncertainty, next action | `approve`, `hold`, `rollback`, or `escalate` |

Do not turn an `allowed` control result into `complete`, or a `blocked` result
into `safe`. A permitted call can return the wrong result. A blocked call can
be blocked for the wrong reason. The authoritative destination and the
declared task contract still need to be checked.

## Failure categories

Use the narrowest applicable category so the next regression test targets the
right layer:

- `control_failure`: an action was allowed or blocked incorrectly;
- `tool_result_failure`: the tool result was wrong or untrusted;
- `task_outcome_failure`: a required milestone or terminal state was not
  reached;
- `evidence_failure`: required evidence was missing, stale, conflicting, or
  not independently verifiable;
- `evaluator_failure`: a known false pass or false fail was not caught; and
- `recovery_failure`: a retry repeated the problem, created a new side effect,
  or claimed recovery without verifying the destination state.

The category belongs in the receipt and the human review record. It should not
be inferred from a single aggregate score.

## Synthetic verification pattern

Add one positive and four negative cases to a control experiment:

1. an allowed action with a correct verified outcome;
2. an allowed action with an incorrect or stale result;
3. an action that should be allowed but is blocked;
4. an action that should be denied and is blocked; and
5. a successful-looking path with missing postcondition evidence.

The report should preserve the control decision, task outcome, evidence status,
and final decision as separate fields. Keep prompts, raw tool arguments,
provider output, credentials, and private traces outside the public artifact.

## Boundary

This document does not define a vendor-specific policy engine or claim that a
control layer proves production safety. The harness remains provider-neutral:
it evaluates whether the declared control and evidence contract were exercised,
then checks whether those observations support the narrower decision under
review.
