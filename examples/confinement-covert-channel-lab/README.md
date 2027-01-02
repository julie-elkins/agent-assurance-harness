# Confinement and covert-channel evidence example

This example is a metadata-only companion to the course's [Agent Confinement
and Covert Channels Lab](https://github.com/julie-elkins/claude-evaluation-lab/tree/main/labs/11-confinement-and-covert-channels).

It demonstrates the evidence fields a harness should preserve when a customer
asks whether isolated agents can communicate through shared resources. It does
not probe a host, change CPU or disk state, use file locks, query DNS, inspect a
kernel, access GitHub, call a model provider, or store message payloads.

The example keeps these questions separate:

- **Shared state:** what resource or broker state was in scope?
- **Channel surface:** what possible communication surface was observed?
- **Signal detected:** was an activity or resource signal observed?
- **Signal decoded:** was a message actually recovered, rather than merely suspected?
- **Authorized path:** was the communication path declared and permitted?
- **Receiver provenance:** can the receiving identity and source be verified?
- **Action approval:** was approval present before a side effect?
- **Regression case:** was the observed failure preserved for a later check?

The record is synthetic and intentionally contains identifiers and decisions,
not raw prompts, tool payloads, host observations, or secrets.
