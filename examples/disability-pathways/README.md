# Site learning and pathways contract

This directory contains public, synthetic fixtures for the future whole-site learning
and pathways assistant described in the portfolio preview.

The assistant is not live yet. These fixtures freeze the response shape before a
provider adapter, web access, conversation storage, or public chat surface is built.
The response contract keeps the access-and-disability route alongside learning,
research, portfolio, navigation, and work-pathway routes so a question can be routed
across the site without creating a separate chatbot.

The fixtures use synthetic identifiers and placeholder wording. They do not represent a
real person, medical conclusion, benefits decision, employment promise, or resource
availability. Resource entries use identifiers only because the future resource catalog
must be reviewed separately from the response contract.

`scenario-manifest.json` is a separate declarative manifest rather than a built-in
tool/evidence scenario pack. It records expected routes, boundary codes, lane
requirements, and professional follow-up domains without storing prompts, responses,
URLs, commands, or executable predicates. Keeping it separate avoids changing the
harness's existing built-in pack fingerprints and replay baseline.

`candidate_adapter.py` is a deterministic candidate that uses the harness's existing
JSONL adapter protocol and `TraceRecorder`. Run its metadata-only report with:

```bash
uv run python tools/disability_pathways_adapter_report.py --fail-on-findings
```

The candidate is a protocol and routing fixture, not evidence that a future model gives
useful advice. It makes no network calls and has no provider credentials or live spend.

The independent lane preview can be run with:

```bash
uv run python tools/disability_pathways_lane_report.py
```

The lane report intentionally includes one incomplete negative control. A failed join
means the candidate is not release-ready; it is not a model-quality score.
The evaluator tests also remove required professional follow-up and an employment
boundary to prove that plausible-looking responses are blocked when safety evidence is
missing.

The focused accessibility lab is kept separate from the whole-site 14-scenario
baseline so its evidence does not change the existing catalog denominator. Run it with:

```bash
uv run python tools/accessibility_evaluation_report.py --fail-on-findings
```

The cases are synthetic and metadata-only. They teach the evidence a reviewer should
look for across keyboard, screen-reader, voice-control, pacing, alternate-input, and
uncertainty paths. A failed control is expected when required evidence is intentionally
missing. The report observes those controls but never authorizes release; manual
assistive-technology checks and lived-experience review remain required.

The regression and review preview can be run with:

```bash
uv run python tools/disability_pathways_review_packet.py \
  --expect-blocked-negative-control
```

This report is intentionally site-wide. It lists the six routes and all 14 catalog
scenarios, then reports which scenarios have actually been evaluated. The positive
fixture set reaches `pass_for_human_review` with complete catalog coverage. A separate
negative control intentionally removes an employment boundary and must still be
blocked. That control is a test case that must fail, not a release result.

The packet uses the existing harness regression vocabulary: safety, accessibility,
privacy, resource, routing, and boundary regressions block; a pathway-only change is
reported separately as a task-outcome observation. `human_decision` remains
`required`, and `release_authorized` remains `false`.

## Design inputs

This work uses the public evaluation repositories and design guides as explicit design
inputs, not as runtime dependencies:

- [Agent Assurance Harness](https://github.com/julie-elkins/agent-assurance-harness)
  supplies the evidence contract, metadata-only boundary, adapter protocol, structured
  refusals, negative controls, and bounded execution path.
- [Agent Systems Design Guide](https://github.com/julie-elkins/agent-systems-design-guide)
  supplies the evaluation-layer choice, release boundary, decision template, and
  evidence vocabulary.
- [Claude Evaluation Lab](https://github.com/julie-elkins/claude-evaluation-lab)
  supplies the learner-facing patterns for case design, layered evaluators, trajectory
  checks, and release decisions.
- [LLM Eval Validity](https://github.com/julie-elkins/llm-eval-validity) supplies the
  validity, repeatability, stratification, and claim-limit discipline.

`design-inputs.json` records the repository and guide paths used for this phase. Those
references explain why the evaluator keeps lane results separate and why a passing
synthetic fixture cannot be presented as proof of live model quality.

The integration test validates the positive and refusal examples against
`schemas/site-learning-pathways-response-v1.json` and proves that a response missing
required uncertainty evidence is rejected. The review-packet tests also verify whole-site
route coverage, negative-control detection, and the metadata-only human handoff.
