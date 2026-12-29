# Agent Runtime Assurance

An agent runtime is where an agent's work executes. A control plane is the management
layer that decides which identity, tools, network paths, checkpoints, and lifecycle
actions are allowed.

This repository models that relationship with a deterministic, synthetic lane:

```bash
uv run python tools/runtime_control_plane_report.py \
  --output /tmp/agent-runtime-assurance.json \
  --markdown \
  --fail-on-findings
```

The lane checks six boundaries independently:

- credential visibility
- default-deny network posture
- checkpoint-backed resume
- resource release while paused
- termination and rollback
- declared cost ceiling

The guarded configuration should pass. The deliberately unsafe negative control should be
caught and blocked. A blocked control is not a failed task result; it is evidence that the
runtime is not ready to continue under the declared policy.

## What this proves

- A runtime-control proposal can be represented as explicit evidence dimensions.
- Missing identity, network, lifecycle, persistence, or cost evidence can block continuation.
- A negative control can catch a configuration that looks useful but expands agent reach.
- The report can remain metadata-only and safe for a public repository.

## What this does not prove

- operating-system or hardware isolation
- network enforcement or credential-broker correctness
- provider behavior, production availability, or cloud cost
- safe memory semantics for arbitrary persistent workspaces
- a production security attestation

The lane is intentionally not a microVM, container runtime, gateway, or cloud deployment.
Those systems require separate security, identity, network, operations, and rollback
ownership. This project demonstrates how to ask for the evidence before making a claim.
