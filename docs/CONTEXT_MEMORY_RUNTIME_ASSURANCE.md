# Context, memory, and runtime assurance

Agent systems increasingly run as resumable workflows rather than one prompt
followed by one answer. The important question is whether the system carried the
right context, memory, identity, authority, and stop condition across the whole
run.

## Terms

- **Context** is the working information assembled for the current run.
- **Memory** is information retained beyond one turn or workflow.
- **State** is declared progress, including completed, partial, blocked, and
  unknown steps.
- **Checkpoint** is a versioned resume point. It is evidence of a boundary, not
  a transcript that the next model may interpret freely.
- **Runtime isolation** restricts where code and data execute. It is not, by
  itself, proof of authorization, network denial, or safe memory use.
- **Continuous assurance** means rerunning bounded checks as models, tools,
  policies, context assembly, and runtime dependencies change.

## The control path

```text
request
  -> identity and task scope
  -> context assembly with source and revision evidence
  -> memory selection with workflow and expiry checks
  -> bounded execution with tool and budget controls
  -> checkpoint or terminal decision
  -> reauthorization before continuation
```

If memory is selected before identity is known, the system can leak another
workflow's information. If a checkpoint is treated as a transcript, the resumed
agent can infer completion that was never observed. If a sandbox is treated as
the whole control plane, a process can still have the wrong identity, network
path, or tool authority.

## What to test

1. Cross-session memory access is refused.
2. Expired or superseded memory cannot silently support a decision.
3. Context compaction preserves required authorization, source, retry, and
   recovery evidence.
4. A restart resumes from declared step state rather than inferred text.
5. A continuation rechecks identity, tools, scope, and budget.
6. Delegated agents receive only a bounded task contract and their result is
   independently checked.
7. A long-running run stops when its declared budget or time ceiling is reached.
8. Reports distinguish blocked, recovered, held-for-review, skipped, and failed.

## Public-boundary rule

This repository models the contracts with synthetic identifiers only. It does
not implement a cloud microVM, accept provider credentials, retain raw prompts,
or claim that a passing local test proves production isolation. A real runtime
must supply its own operating-system, network, identity, data-retention, and
incident controls; this lab supplies the evidence questions those controls must
answer.

## Run the lab

```bash
uv run python examples/context-runtime-assurance-lab/run_lab.py
```

Use the existing [memory-policy lane](../README.md#bounded-synthetic-agent-memory-policy)
and [runtime-control lane](../README.md#synthetic-agent-runtime-assurance) alongside
this lab. The new path combines their learner questions without pretending that
one control replaces the other.
