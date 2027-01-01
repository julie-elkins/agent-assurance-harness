# Framework adapter conformance reference

This reference supports the course's synthetic framework-adapter lab. An
**adapter** is a small connector that maps a framework-shaped run record into
the harness evidence contract without changing the meaning of the fields.

## Shared contract

The learner-facing comparison keeps these fields stable:

- task outcome;
- evidence status;
- tool authorization;
- terminal state; and
- terminal evidence.

The framework name and adapter revision identify the source of the record, but
they do not change the release decision. A record with a successful result and
missing terminal evidence remains `not_evaluated` and must hold.

## Allowed demonstration boundary

This directory is documentation-only and provider-neutral. It does not install
an SDK, call a framework, accept credentials, store prompts, store raw outputs,
or claim conformance to a provider implementation. Use the course lab for the
deterministic synthetic fixture and use the harness's existing metadata-only
contracts when adding a real adapter in the future.

## What the reference proves

It proves the intended mapping and the negative-control rule: a framework label
cannot substitute for required evidence.

## What it does not prove

It does not prove that Anthropic, OpenAI, Google, LangChain, Hugging Face, AWS,
or Stripe integrations produce valid evidence in a live environment.
