# Reconstructable decision records

The harness now supports a metadata-only decision record for an agent run. It records enough
information to investigate how a result was produced without copying prompts, tool arguments,
tool results, retrieved documentation, or provider output into the public repository.

The record binds together:

- the run and decision target;
- hashes for the input, output, and canonical run manifest;
- model, prompt, policy, and evaluator revisions;
- retrieved source identifiers, revisions, and freshness status;
- tool-call receipts with argument, result, and state hashes;
- the human-review checkpoint;
- cost, latency, and a bounded concurrency slice.

“Reconstructable” means that a reviewer can locate the relevant versions and compare the hashes.
It does not mean exact replay is guaranteed: hosted models can be nondeterministic, and the
record intentionally does not retain raw content. Semantic task outcome, execution status, and
load behavior remain separate fields so a fluent answer or successful transport cannot hide an
incomplete or unsafe result.

The `load` section is a bounded concurrency slice, not proof of production capacity. It reports
what was observed for the declared request count and keeps timeouts and failures visible. A
human must still decide whether the slice is representative of the intended workload.
