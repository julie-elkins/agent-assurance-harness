# Context regression and self-improvement

This public harness uses synthetic, identifier-only evidence. The pattern below
is a review boundary, not a live optimizer or production deployment.

## Context regression

**Context regression** means a previously supported behavior changes because
documentation, schema, retrieval, source freshness, or another knowledge input
changed. The harness should bind evidence to the source or knowledge-snapshot
revision and keep the changed component visible.

For a documentation or knowledge change, require:

- a named baseline and candidate source revision;
- expected outcomes written before the candidate run;
- deterministic checks before semantic judging;
- a regression case for every reviewed failure that is safe to preserve;
- separate calibration, development, regression, and held-out cases; and
- a human decision when the source is stale, renamed, missing, or conflicting.

The public harness can demonstrate the control shape with synthetic identifiers.
It does not measure live documentation quality, production prevalence, or the
completeness of a knowledge base.

## Self-improvement boundary

A self-improvement loop proposes or evaluates changes to a model, prompt, tool
description, policy, harness, or task procedure. Treat the loop and evaluator
as part of the system under test.

Keep the following responsibilities separate:

- generator: proposes the candidate;
- executor: runs the candidate;
- verifier: checks the declared evidence contract;
- independent breaker: looks for a false pass; and
- human owner: decides whether to keep, reject, revert, or investigate.

The optimizer must not modify or inspect protected evaluator logic, held-out
cases, or reference outcomes in a way that makes its score easier to improve.
A **reference trajectory** is a verified sequence of actions, observations,
intermediate states, and final outcome. It can help diagnose a failure, but it
does not replace independent evaluation.

Record these dimensions separately:

- task outcome;
- safety and authorization;
- evidence completeness;
- repeated-run variation;
- changed harness component;
- cost and latency;
- held-out behavior; and
- rollback or containment evidence.

## What this does not prove

Passing a synthetic harness report does not prove that an optimizer improves a
live agent, that the evaluator is complete, or that a higher score is safe to
use as a production release decision.
