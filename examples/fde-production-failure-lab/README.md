# FDE production failure lab

This is an offline synthetic lab for practising the failure analysis work of an
FDE, or forward-deployed engineer. An FDE adapts and troubleshoots systems in
customer-like environments, where a technically successful request can still
produce an unsafe or incomplete outcome.

The lab contains twelve bounded failure modes:

- broken retrieval-augmented generation (RAG), where retrieval supplies the
  wrong or empty evidence;
- duplicate tool execution and idempotency, meaning a retry is safe to repeat
  without duplicating its side effect;
- asynchronous rate, timeout, and retry limits;
- partial enterprise API completion;
- document-level access control;
- stale cache results and concurrent invalidation;
- interrupted streaming output;
- reconciliation drift between local and external state;
- restart-safe workflow state;
- p99 latency regression, where p99 is the slowest 1% boundary rather than the
  average;
- structured output that is syntactically valid but semantically wrong; and
- evaluation regression detected by a negative control.

## Run it

From the repository root:

```bash
uv run python examples/fde-production-failure-lab/run_lab.py
```

The command makes no network calls, uses no credentials, and emits only
synthetic identifiers, statuses, evidence labels, and interview prompts.

## Learner exercise

For each challenge, answer four questions:

1. What was the terminal success condition?
2. What evidence distinguishes partial progress from completion?
3. Which control detects or contains the failure?
4. What would you add to the regression set after the incident?

The `held_for_review` result is intentional. A guarded workflow can detect an
evaluation regression without authorising a release; human review remains a
separate decision boundary.

## What this does not prove

This is a synthetic teaching exercise. It does not establish live provider
quality, production security approval, customer impact, or employment readiness.
