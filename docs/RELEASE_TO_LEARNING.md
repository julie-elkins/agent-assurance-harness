# Release-to-learning radar

The release-to-learning radar is a thin adapter over the
[Update Radar](UPDATE_RADAR.md). It turns the radar's metadata-only findings
into a review queue for learning content, design guides, and implementation
references.

The adapter does not fetch sources, copy source bodies, edit content, approve a
change, create a pull request, or publish anything. `review_required` means a
person must inspect the source and affected claim. `not_evaluated` means the
available evidence is insufficient to decide that the source is unchanged.

## Relationship to Driftwood

[Release-to-Learning Radar](https://github.com/julie-elkins/agent-assurance-harness/blob/main/docs/RELEASE_TO_LEARNING.md)
is the intake and human-review layer. [Driftwood](https://github.com/julie-elkins/driftwood)
is the offline evaluator and benchmark that tests whether documentation still
matches the implementation.

They remain separate repositories because they answer different questions:

1. The radar identifies a possible source or learning-content change.
2. A human verifies the authoritative source and affected target.
3. Driftwood evaluates whether the related documentation still matches the code.
4. A human approves, defers, or rejects the proposed update.

Together they form one maintenance workflow—detect, evaluate, verify, and
review—without giving either tool authority to edit or publish content. The
[public portfolio demonstration](https://julie-elkins.github.io/agent/release-to-learning-radar.html)
shows the boundary with synthetic data.

## Run it

First create an Update Radar report, then pass that report to the adapter:

```bash
uv run python tools/release_to_learning_report.py \
  --radar-report /tmp/update-radar-report.json \
  --output /tmp/release-to-learning-report.json \
  --markdown
```

The output is a metadata-only queue. It names the source or queued lead,
evidence tier, state, affected target, and next human action. It does not
contain source text.

## Human checkpoint

The queue is intentionally not a publication pipeline:

1. Verify the source through its authoritative page.
2. Identify the affected claim, lesson, guide, or implementation reference.
3. Record whether the update is needed, unnecessary, or not evaluated.
4. Make a normal reviewed repository change only after that disposition.

LinkedIn and other social posts remain `lead` evidence. They can point a person
toward a source, but they cannot authorize a learning update.

## Public demonstration

The portfolio demonstration uses a synthetic fixture and the same state model:

[Release-to-Learning Radar](https://julie-elkins.github.io/agent/release-to-learning-radar.html)

The public page teaches the boundary. It is not a live release monitor and
does not prove that any current source has changed.
