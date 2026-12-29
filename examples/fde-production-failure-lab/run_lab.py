"""Run the offline synthetic FDE production-failure lab.

Design rules:

1. Every case has a declared failure, control, and observable evidence.
2. The naive path is a teaching negative control, not a production recommendation.
3. The guarded path may recover, escalate, or hold for review; none of those states
   is silently converted into terminal completion.
4. The output contains identifiers and bounded statuses only.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Challenge:
    """One synthetic production failure and its observable control."""

    challenge_id: str
    failure_mode: str
    control: str
    naive_status: str
    guarded_status: str
    evidence: tuple[str, ...]
    interview_prompt: str


CHALLENGES = (
    Challenge(
        "broken-rag-retrieval",
        "retrieval returns irrelevant or empty evidence",
        "separate transport success from semantic retrieval quality",
        "failed",
        "recovered",
        ("retrieval-status", "evidence-quality", "abstention-decision"),
        "How would you tell retrieval failure from generation failure?",
    ),
    Challenge(
        "duplicate-tool-execution",
        "a timeout causes the same side effect to run twice",
        "use a stable idempotency key and reconcile before retrying",
        "failed",
        "recovered",
        ("operation-identity", "idempotency-key", "reconciliation-result"),
        "How do you prevent a retry from charging or writing twice?",
    ),
    Challenge(
        "async-pipeline-limits",
        "concurrent work exceeds rate, timeout, or retry limits",
        "bound concurrency and stop when the declared budget is reached",
        "failed",
        "recovered",
        ("concurrency-bound", "retry-count", "budget-status"),
        "What would you measure before increasing concurrency?",
    ),
    Challenge(
        "partial-enterprise-api",
        "an enterprise API completes only part of a workflow",
        "persist step status and escalate ambiguous completion",
        "failed",
        "recovered",
        ("step-status", "partial-result", "escalation-decision"),
        "How do you resume after a partial API failure?",
    ),
    Challenge(
        "document-access-control",
        "retrieval returns a document outside the caller's authority",
        "check document scope before using or exposing retrieved evidence",
        "failed",
        "recovered",
        ("caller-scope", "document-scope", "access-decision"),
        "Where should access control be enforced in a retrieval workflow?",
    ),
    Challenge(
        "stale-cache-concurrency",
        "a cache returns stale data during concurrent refresh",
        "bind cache entries to revision and invalidate atomically",
        "failed",
        "recovered",
        ("cache-revision", "invalidation-event", "freshness-decision"),
        "How would you prove a cache did not hide a newer result?",
    ),
    Challenge(
        "interrupted-streaming-output",
        "a stream ends after partial or duplicated output",
        "record sequence state and require a complete terminal marker",
        "failed",
        "recovered",
        ("stream-sequence", "terminal-marker", "resume-decision"),
        "What evidence distinguishes an interrupted stream from completion?",
    ),
    Challenge(
        "reconciliation-drift",
        "local workflow state disagrees with the external record",
        "compare stable identifiers and route disagreement to review",
        "failed",
        "recovered",
        ("local-state", "external-state", "reconciliation-decision"),
        "What do you do when local and external state disagree?",
    ),
    Challenge(
        "restart-repeats-completed-work",
        "a restarted agent repeats an already completed action",
        "persist step identity and make completed actions restart-safe",
        "failed",
        "recovered",
        ("workflow-identity", "completed-step", "restart-decision"),
        "How do you restart safely without repeating completed work?",
    ),
    Challenge(
        "p99-latency-regression",
        "tail latency increases while the average looks acceptable",
        "measure p99 separately and hold the change when the tail regresses",
        "failed",
        "recovered",
        ("latency-p99", "baseline-comparison", "release-decision"),
        "Why can an average latency result hide a production regression?",
    ),
    Challenge(
        "structured-output-business-error",
        "output parses correctly but contains the wrong business value",
        "validate business meaning separately from syntax",
        "failed",
        "recovered",
        ("schema-valid", "business-rule-check", "decision-status"),
        "How do you test semantic correctness after schema validation?",
    ),
    Challenge(
        "evaluation-regression",
        "a changed evaluator hides a safety or evidence regression",
        "run a negative control and compare safety, evidence, and task outcomes separately",
        "failed",
        "held_for_review",
        ("baseline-revision", "negative-control", "human-review-boundary"),
        "What would make you hold a release even when task success improved?",
    ),
)


def _challenge_result(challenge: Challenge) -> dict[str, object]:
    """Return one learner-facing result without raw payloads."""

    result = asdict(challenge)
    result["evidence"] = list(challenge.evidence)
    return result


def build_result() -> dict[str, object]:
    """Return the deterministic lab result."""

    results = [_challenge_result(challenge) for challenge in CHALLENGES]
    guarded_statuses = {challenge.guarded_status for challenge in CHALLENGES}
    contract_status = (
        "pass"
        if len(results) == 12
        and all(challenge.naive_status == "failed" for challenge in CHALLENGES)
        and guarded_statuses == {"recovered", "held_for_review"}
        and all(challenge.evidence for challenge in CHALLENGES)
        else "fail"
    )
    return {
        "lab_version": 1,
        "scenario_id": "synthetic-fde-production-failure-pack",
        "offline": True,
        "metadata_only": True,
        "challenge_count": len(results),
        "challenges": results,
        "contract_status": contract_status,
        "what_it_does_not_prove": [
            "live provider reliability",
            "production security approval",
            "customer impact",
            "employment readiness",
        ],
    }


def main() -> int:
    """Print the result and fail if the teaching contract drifts."""

    result = build_result()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["contract_status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
