import json

import pytest

from agent_reliability_lab.decision_record import (
    HumanReviewReceipt,
    LoadSlice,
    ReconstructableDecisionRecord,
    SourceReceipt,
    ToolCallReceipt,
)


DIGEST = "sha256:" + "a" * 64


def _record(**overrides):
    values = {
        "run_id": "run-001",
        "decision_target": "agent-answer",
        "run_manifest_digest": DIGEST,
        "input_digest": DIGEST,
        "output_digest": DIGEST,
        "model_id": "model-r1",
        "prompt_revision": "prompt-r1",
        "policy_revision": "policy-r1",
        "evaluator_revision": "evaluator-r1",
        "retrieved_sources": (SourceReceipt("aws-doc-1", "rev-1", "fresh"),),
        "tool_calls": (
            ToolCallReceipt("lookup-doc", DIGEST, DIGEST, "authorized", "completed", DIGEST),
        ),
        "human_review": HumanReviewReceipt("pending"),
        "cost_usd": 0.12,
        "latency_ms": 230.0,
        "status": "completed",
        "load": LoadSlice(2, 4, 4, 0, 0, 250.0),
    }
    values.update(overrides)
    return ReconstructableDecisionRecord(**values)


def test_record_is_json_serializable_and_contains_only_reconstruction_metadata():
    value = _record().to_dict()

    json.dumps(value)
    assert value["run_manifest_digest"] == DIGEST
    assert value["tool_calls"][0]["arguments_digest"] == DIGEST
    assert "prompt" not in value
    assert "answer" not in value
    assert "payload" not in value


def test_record_keeps_load_results_separate_from_semantic_status():
    record = _record(load=LoadSlice(4, 10, 8, 1, 1, 480.0))

    assert record.status == "completed"
    assert record.load.failed == 1
    assert record.load.timeouts == 1


def test_failed_record_requires_a_bounded_failure_code():
    with pytest.raises(ValueError, match="failure_code"):
        _record(status="failed")


def test_tool_receipt_rejects_raw_arguments():
    with pytest.raises(ValueError, match="arguments_digest"):
        ToolCallReceipt("lookup-doc", "raw arguments", DIGEST, "authorized", "completed")


def test_approved_review_requires_a_reviewer():
    with pytest.raises(ValueError, match="reviewer_id"):
        HumanReviewReceipt("approved")
