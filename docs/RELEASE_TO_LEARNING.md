# Release-to-learning radar

The release-to-learning radar is a thin adapter over the
[Update Radar](UPDATE_RADAR.md). It turns the radar's metadata-only findings
into a review queue for learning content, design guides, and implementation
references.

The adapter does not fetch sources, copy source bodies, edit content, approve a
change, create a pull request, or publish anything. `review_required` means a
person must inspect the source and affected claim. `not_evaluated` means the
available evidence is insufficient to decide that the source is unchanged.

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
