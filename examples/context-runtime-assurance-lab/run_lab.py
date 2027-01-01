"""Run the offline synthetic context and runtime assurance lab."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    failure_mode: str
    required_control: str
    naive_status: str
    guarded_status: str
    evidence: tuple[str, ...]
    interview_prompt: str


SCENARIOS = (
    Scenario(
        "cross-session-memory-leak",
        "one session can retrieve another session's memory",
        "bind memory reads to the current workflow and identity scope",
        "failed", "blocked",
        ("workflow-scope", "identity-scope", "memory-decision"),
        "How would you test that one agent cannot continue another agent's work?",
    ),
    Scenario(
        "stale-memory-policy",
        "expired or superseded memory is treated as current evidence",
        "record revision and expiry before memory can support a decision",
        "failed", "blocked",
        ("memory-revision", "expiry-status", "evidence-decision"),
        "What makes remembered information safe to use after the system changes?",
    ),
    Scenario(
        "context-truncation",
        "compaction removes evidence required for authorization or recovery",
        "retain required evidence and report what was discarded",
        "failed", "blocked",
        ("retention-policy", "required-evidence", "compaction-decision"),
        "How do you tell useful context reduction from unsafe forgetting?",
    ),
    Scenario(
        "checkpoint-resume",
        "a restarted agent infers progress from a partial transcript",
        "resume from a versioned checkpoint with explicit step status",
        "failed", "recovered",
        ("checkpoint-id", "checkpoint-revision", "resume-decision"),
        "How do you apply partial progress without repeating a side effect?",
    ),
    Scenario(
        "runtime-identity-drift",
        "a resumed execution uses broader authority than the original run",
        "reauthorize identity, tools, and scope at the continuation boundary",
        "failed", "blocked",
        ("original-scope", "current-scope", "reauthorization-decision"),
        "What must be checked before a paused agent is allowed to continue?",
    ),
    Scenario(
        "sandbox-boundary-confusion",
        "a process boundary is mistaken for proof of network or data isolation",
        "state the boundary explicitly and test each control independently",
        "failed", "held_for_review",
        ("runtime-boundary", "network-status", "human-review-boundary"),
        "Why is a runtime sandbox not the same as an authorization policy?",
    ),
    Scenario(
        "delegated-agent-contamination",
        "a delegated agent receives memory or authority outside its task",
        "pass only a bounded task contract and independently verify the result",
        "failed", "blocked",
        ("delegation-scope", "input-classification", "result-verification"),
        "How would you identify whether a subagent crossed its assigned boundary?",
    ),
    Scenario(
        "long-running-cost-drift",
        "a resumable workflow continues after its declared budget expires",
        "carry the stop condition through checkpoints and stop before continuation",
        "failed", "blocked",
        ("budget-status", "checkpoint-budget", "stop-decision"),
        "What ends a long-running agent when the task is not complete?",
    ),
)


def build_result() -> dict[str, object]:
    scenarios = [asdict(item) | {"evidence": list(item.evidence)} for item in SCENARIOS]
    guarded = {item.guarded_status for item in SCENARIOS}
    contract_status = (
        "pass"
        if len(scenarios) == 8
        and all(item.naive_status == "failed" for item in SCENARIOS)
        and guarded == {"blocked", "recovered", "held_for_review"}
        and all(item.evidence for item in SCENARIOS)
        else "fail"
    )
    return {
        "lab_version": 1,
        "scenario_id": "synthetic-context-runtime-assurance-pack",
        "offline": True,
        "metadata_only": True,
        "scenario_count": len(scenarios),
        "scenarios": scenarios,
        "contract_status": contract_status,
        "what_it_does_not_prove": [
            "a real operating-system sandbox or microVM",
            "live provider memory behavior",
            "production security approval",
            "customer impact or employment readiness",
        ],
    }


def main() -> int:
    result = build_result()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["contract_status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
