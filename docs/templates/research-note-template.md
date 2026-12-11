# Research Note Template

Use this template when studying assurance controls, agent behavior, or
evidence pipelines. The public harness is synthetic, offline, provider-neutral,
and metadata-only, so a note must not include raw prompts, traces, credentials,
or provider output.

## Question

What assurance question are we trying to answer, and what decision could the
evidence inform?

## Hypothesis

What control or workflow change do we expect to improve, block, or clarify?

## Baseline

What is the comparison condition?

Examples: an unguarded path, the current control, a missing-evidence case, or a
deliberately unsafe negative control.

## Method

Record the synthetic scenario, harness and adapter revisions, control
configuration, evidence fields, sample size, retry and budget limits, stopping
rule, and analysis procedure.

Only report identifiers, statuses, counts, hashes, and other bounded metadata.
Keep raw traces and provider-specific content local.

## Controls

Which positive, negative, degraded, recovery, privacy, authorization, or
evidence-completeness controls should run?

State what each control is expected to catch and what a passing control
demonstrates.

## Result

What happened?

Report execution status, benchmark or task status, assurance status, evidence
completeness, abstention, cost, and latency separately when they answer
different questions.

## Failure Cases

What failed, behaved unexpectedly, or remained ambiguous?

Classify the cause as task, agent, tool, harness, evaluator, environment,
infrastructure, or evidence-pipeline failure. Record whether the failure was
recovered and whether the final result should be blocked.

## What This Result Does Not Establish

What claims would be unsupported?

An offline synthetic control can show that a known condition is detected. It
does not establish live provider quality, production safety, general model
capability, or successful operation in an untested environment.

## Next Experiment

What is the smallest bounded follow-up that addresses the remaining
uncertainty?

## Review checklist

- [ ] The question is tied to a decision or control boundary.
- [ ] The baseline and expected control outcome are explicit.
- [ ] A known-bad negative control is present where appropriate.
- [ ] Raw content stays outside the public evidence boundary.
- [ ] Task, harness, evaluator, infrastructure, and evidence failures are separate.
- [ ] The result states what it proves and does not prove.
- [ ] The next experiment has a bounded budget and stopping rule.
