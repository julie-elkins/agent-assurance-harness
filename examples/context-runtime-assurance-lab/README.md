# Context and runtime assurance lab

This offline synthetic lab practises the next layer of agent reliability: how
context, memory, identity, checkpoints, delegated work, and runtime boundaries
behave when an agent runs for more than one turn.

Context is the working information assembled for a run. Memory is information
that may survive beyond one turn. A checkpoint is a declared, versioned resume
point. Runtime assurance means checking the execution boundary, authority, and
stop condition before work continues.

## Run it

From the repository root:

```bash
uv run python examples/context-runtime-assurance-lab/run_lab.py
```

The result is deterministic and metadata-only. It deliberately includes
blocked and held-for-review outcomes; a plausible task result is not enough to
approve continuation.

## Learner exercise

For each scenario, answer:

1. What is the terminal success condition?
2. Which evidence must survive context reduction or restart?
3. Which authority must be rechecked?
4. What would become a regression case after an incident?

## What this does not prove

The lab does not create a real microVM, operating-system sandbox, provider
session, persistent memory service, or production security attestation. It
teaches the contracts and evidence that a real runtime would still need.
