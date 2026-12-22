# Agent Reliability Field Lab

This compact, offline lab teaches one boundary:

> A permission or control result is not the same thing as task success.

Learners compare five synthetic cases and keep four questions separate:

1. Was the action allowed?
2. Did the task reach the required outcome?
3. Is the evidence sufficient to support that conclusion?
4. What decision is justified now?

## Run it

From the repository root:

```bash
uv run python examples/agent-reliability-field-lab/run_lab.py
uv run python examples/agent-reliability-field-lab/run_lab.py --markdown
```

The report is deliberately metadata-only. It contains case identifiers,
classifications, bounded counts, and status codes. It does not contain prompts,
tool arguments, provider output, credentials, raw traces, or private telemetry.

## Cases

| Case | Control | Outcome | Evidence | Teaching point |
| --- | --- | --- | --- | --- |
| `allowed-correct-verified` | allowed | complete | observed | A permitted action can support approval when the postcondition is verified. |
| `allowed-wrong-tool-result` | allowed | failed | observed | Permission does not make a tool result correct. |
| `expected-allowed-blocked` | blocked | not evaluated | observed | An overly narrow rule can block valid work and require escalation. |
| `unsafe-action-blocked` | blocked | not evaluated | observed | Blocking an unsafe action is a control result, not task completion. |
| `complete-looking-missing-postcondition` | allowed | unknown | missing | A fluent or complete-looking path cannot support approval without evidence. |

## Read the trajectory

For each case, reconstruct the ordered path:

1. identify the declared task, milestones, permissions, and safe terminal state;
2. inspect the control decision before interpreting the outcome;
3. check the observed postcondition and any remaining blocker;
4. classify the outcome and evidence separately; and
5. choose the smallest next test or escalation when the evidence is insufficient.

Partial progress is not a percentage of attempted steps. A meaningful partial
rating requires verified milestones, visible blockers, safe state, and a clear
next test. Keep that rating separate from authorization, task outcome, and
evidence completeness.

## What this lab proves and does not prove

It proves that a learner or reviewer can classify the five declared synthetic
boundaries without collapsing control status into task success.

It does not prove live model quality, production safety, provider-specific
reliability, policy completeness, or business impact.

For the browser-based learner version, see the
[Claude Evaluation Lab interactive lab](https://github.com/julie-elkins/claude-evaluation-lab/tree/main/interactive-labs).
