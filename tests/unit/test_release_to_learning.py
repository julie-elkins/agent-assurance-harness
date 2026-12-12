import importlib.util
from pathlib import Path


_TOOL_PATH = Path(__file__).parents[2] / "tools" / "release_to_learning_report.py"
_SPEC = importlib.util.spec_from_file_location("release_to_learning_report", _TOOL_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_MODULE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)
build_learning_queue = _MODULE.build_learning_queue


def test_release_to_learning_preserves_review_states_and_evidence_tiers():
    report = build_learning_queue(
        {
            "decision": "review_required",
            "sources": [
                {
                    "source_id": "aws-docs",
                    "trust_tier": "confirmed",
                    "targets": ["aws-course"],
                },
                {
                    "source_id": "anthropic-docs",
                    "trust_tier": "confirmed",
                    "targets": ["agent-guide"],
                },
            ],
            "findings": [
                {
                    "finding_id": "source:aws-docs",
                    "source_id": "aws-docs",
                    "state": "review_required",
                    "action": "human_review_source_and_affected_claims",
                },
                {
                    "finding_id": "source:anthropic-docs",
                    "source_id": "anthropic-docs",
                    "state": "not_evaluated",
                },
                {
                    "finding_id": "inbox:linkedin-lead",
                    "item_id": "linkedin-lead",
                    "scope": ["agent-guide"],
                    "state": "review_required",
                    "action": "verify_against_authoritative_source",
                },
            ],
        }
    )

    assert report["decision"] == "review_required"
    assert [row["state"] for row in report["queue"]] == [
        "review_required",
        "not_evaluated",
        "review_required",
    ]
    assert [row["evidence_tier"] for row in report["queue"]] == [
        "confirmed",
        "confirmed",
        "lead",
    ]
    assert report["diagnostics"]["human_checkpoint_required"] is True
    assert report["diagnostics"]["content_edits_authorized"] is False
    assert report["diagnostics"]["publication_authorized"] is False


def test_release_to_learning_does_not_copy_source_bodies():
    report = build_learning_queue(
        {
            "decision": "review_required",
            "sources": [
                {
                    "source_id": "source-1",
                    "trust_tier": "candidate",
                    "targets": ["guide"],
                    "content_body": "This must never appear in the output.",
                }
            ],
            "findings": [
                {
                    "finding_id": "source:source-1",
                    "source_id": "source-1",
                    "state": "review_required",
                }
            ],
        }
    )

    serialized = str(report)
    assert "This must never appear in the output." not in serialized
    assert report["diagnostics"]["source_bodies_stored"] is False


def test_release_to_learning_blocks_invalid_or_blocked_radar_input():
    blocked = build_learning_queue({"decision": "blocked"})
    invalid = build_learning_queue(
        {
            "decision": "review_required",
            "sources": [],
            "findings": [{"state": "passed"}],
        }
    )

    assert blocked["decision"] == "blocked"
    assert invalid["decision"] == "blocked"
    assert blocked["diagnostics"]["publication_authorized"] is False
