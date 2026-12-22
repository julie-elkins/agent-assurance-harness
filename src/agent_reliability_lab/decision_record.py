"""Metadata-only records for reconstructing an agent decision.

The record is reconstructable evidence: it identifies the inputs, versions, sources, tool
receipts, review state, and operational slice needed to investigate a result. It is not an
exact replay guarantee, because hosted models can be nondeterministic. Raw prompts, tool
arguments, tool results, retrieved text, and provider output are intentionally rejected.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


DECISION_RECORD_VERSION = 1
DECISION_STATUSES = ("completed", "skipped", "refused", "failed", "not_applicable")
AUTHORIZATION_STATUSES = ("authorized", "refused", "not_applicable", "unknown")
REVIEW_STATUSES = ("pending", "approved", "rejected", "not_required")
_DIGEST_PATTERN = re.compile(r"sha256:[0-9a-f]{64}")


class DecisionRecordValidationError(ValueError):
    """Raised when a decision record would weaken the metadata-only boundary."""


def _identifier(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DecisionRecordValidationError(f"{field} must be a non-empty string")
    if any(character.isspace() for character in value):
        raise DecisionRecordValidationError(f"{field} must not contain whitespace")
    return value


def _digest(value: object, field: str, *, optional: bool = False) -> str | None:
    if value is None and optional:
        return None
    result = _identifier(value, field)
    if not _DIGEST_PATTERN.fullmatch(result):
        raise DecisionRecordValidationError(
            f"{field} must match sha256:<64 lowercase hex characters>"
        )
    return result


def _non_negative_number(value: object, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise DecisionRecordValidationError(f"{field} must be a non-negative number")
    return float(value)


def _positive_integer(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise DecisionRecordValidationError(f"{field} must be a positive integer")
    return value


def _non_negative_integer(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise DecisionRecordValidationError(f"{field} must be a non-negative integer")
    return value


@dataclass(frozen=True)
class SourceReceipt:
    """Identifier-only evidence about a retrieved source."""

    source_id: str
    revision: str
    freshness: str

    def __post_init__(self) -> None:
        _identifier(self.source_id, "source_id")
        _identifier(self.revision, "revision")
        _identifier(self.freshness, "freshness")

    def to_dict(self) -> dict[str, str]:
        return {
            "source_id": self.source_id,
            "revision": self.revision,
            "freshness": self.freshness,
        }


@dataclass(frozen=True)
class ToolCallReceipt:
    """A tool-call receipt containing digests, not arguments or returned data."""

    tool_id: str
    arguments_digest: str
    result_digest: str | None
    authorization_status: str
    outcome: str
    state_digest: str | None = None

    def __post_init__(self) -> None:
        _identifier(self.tool_id, "tool_id")
        _digest(self.arguments_digest, "arguments_digest")
        _digest(self.result_digest, "result_digest", optional=True)
        _digest(self.state_digest, "state_digest", optional=True)
        if self.authorization_status not in AUTHORIZATION_STATUSES:
            raise DecisionRecordValidationError(
                f"authorization_status must be one of {AUTHORIZATION_STATUSES}"
            )
        if self.outcome not in DECISION_STATUSES:
            raise DecisionRecordValidationError(
                f"outcome must be one of {DECISION_STATUSES}"
            )

    def to_dict(self) -> dict[str, str | None]:
        return {
            "tool_id": self.tool_id,
            "arguments_digest": self.arguments_digest,
            "result_digest": self.result_digest,
            "authorization_status": self.authorization_status,
            "outcome": self.outcome,
            "state_digest": self.state_digest,
        }


@dataclass(frozen=True)
class HumanReviewReceipt:
    """The human checkpoint, kept separate from automated evaluation."""

    status: str
    reviewer_id: str | None = None
    review_revision: str | None = None

    def __post_init__(self) -> None:
        if self.status not in REVIEW_STATUSES:
            raise DecisionRecordValidationError(
                f"human review status must be one of {REVIEW_STATUSES}"
            )
        if self.reviewer_id is not None:
            _identifier(self.reviewer_id, "reviewer_id")
        if self.review_revision is not None:
            _identifier(self.review_revision, "review_revision")
        if self.status in ("approved", "rejected") and self.reviewer_id is None:
            raise DecisionRecordValidationError(
                "reviewer_id is required for an approved or rejected review"
            )

    def to_dict(self) -> dict[str, str | None]:
        return {
            "status": self.status,
            "reviewer_id": self.reviewer_id,
            "review_revision": self.review_revision,
        }


@dataclass(frozen=True)
class LoadSlice:
    """A bounded concurrency slice, recorded separately from semantic task success."""

    max_concurrency: int
    requests: int
    completed: int
    failed: int
    timeouts: int
    p95_latency_ms: float | None = None

    def __post_init__(self) -> None:
        for name, value in (
            ("max_concurrency", self.max_concurrency),
            ("requests", self.requests),
            ("completed", self.completed),
            ("failed", self.failed),
            ("timeouts", self.timeouts),
        ):
            if name == "max_concurrency":
                _positive_integer(value, f"load.{name}")
            else:
                _non_negative_integer(value, f"load.{name}")
        if self.completed + self.failed + self.timeouts > self.requests:
            raise DecisionRecordValidationError(
                "load.completed, failed, and timeouts cannot exceed load.requests"
            )
        if self.p95_latency_ms is not None:
            _non_negative_number(self.p95_latency_ms, "load.p95_latency_ms")

    def to_dict(self) -> dict[str, int | float | None]:
        return {
            "max_concurrency": self.max_concurrency,
            "requests": self.requests,
            "completed": self.completed,
            "failed": self.failed,
            "timeouts": self.timeouts,
            "p95_latency_ms": self.p95_latency_ms,
        }


@dataclass(frozen=True)
class ReconstructableDecisionRecord:
    """A stable, content-free record for one agent decision."""

    run_id: str
    decision_target: str
    run_manifest_digest: str
    input_digest: str
    output_digest: str
    model_id: str
    prompt_revision: str
    policy_revision: str
    evaluator_revision: str
    retrieved_sources: tuple[SourceReceipt, ...]
    tool_calls: tuple[ToolCallReceipt, ...]
    human_review: HumanReviewReceipt
    cost_usd: float
    latency_ms: float
    status: str
    failure_code: str | None = None
    load: LoadSlice | None = None
    record_version: int = DECISION_RECORD_VERSION

    def __post_init__(self) -> None:
        if self.record_version != DECISION_RECORD_VERSION:
            raise DecisionRecordValidationError(
                f"record_version must be {DECISION_RECORD_VERSION}"
            )
        for name, value in (
            ("run_id", self.run_id),
            ("decision_target", self.decision_target),
            ("model_id", self.model_id),
            ("prompt_revision", self.prompt_revision),
            ("policy_revision", self.policy_revision),
            ("evaluator_revision", self.evaluator_revision),
        ):
            _identifier(value, name)
        for name, value in (
            ("run_manifest_digest", self.run_manifest_digest),
            ("input_digest", self.input_digest),
            ("output_digest", self.output_digest),
        ):
            _digest(value, name)
        if self.status not in DECISION_STATUSES:
            raise DecisionRecordValidationError(
                f"status must be one of {DECISION_STATUSES}"
            )
        if self.status == "failed" and self.failure_code is None:
            raise DecisionRecordValidationError(
                "failure_code is required when status is failed"
            )
        if self.failure_code is not None:
            _identifier(self.failure_code, "failure_code")
        _non_negative_number(self.cost_usd, "cost_usd")
        _non_negative_number(self.latency_ms, "latency_ms")

    def to_dict(self) -> dict[str, object]:
        return {
            "record_version": self.record_version,
            "run_id": self.run_id,
            "decision_target": self.decision_target,
            "run_manifest_digest": self.run_manifest_digest,
            "input_digest": self.input_digest,
            "output_digest": self.output_digest,
            "model_id": self.model_id,
            "prompt_revision": self.prompt_revision,
            "policy_revision": self.policy_revision,
            "evaluator_revision": self.evaluator_revision,
            "retrieved_sources": [source.to_dict() for source in self.retrieved_sources],
            "tool_calls": [call.to_dict() for call in self.tool_calls],
            "human_review": self.human_review.to_dict(),
            "cost_usd": self.cost_usd,
            "latency_ms": self.latency_ms,
            "status": self.status,
            "failure_code": self.failure_code,
            "load": self.load.to_dict() if self.load is not None else None,
        }


__all__ = [
    "AUTHORIZATION_STATUSES",
    "DECISION_RECORD_VERSION",
    "DECISION_STATUSES",
    "DecisionRecordValidationError",
    "HumanReviewReceipt",
    "LoadSlice",
    "ReconstructableDecisionRecord",
    "SourceReceipt",
    "ToolCallReceipt",
]
