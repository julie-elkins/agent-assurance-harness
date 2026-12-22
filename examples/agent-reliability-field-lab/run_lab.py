"""Run the deterministic, metadata-only Agent Reliability Field Lab.

The lab deliberately keeps control results, task outcomes, evidence status, and
the final decision separate. It uses synthetic cases only and never emits
prompts, tool arguments, provider output, or raw traces.
"""

from __future__ import annotations

import argparse
import json
from typing import Any


CASE_DEFINITIONS: tuple[dict[str, Any], ...] = (
    {
        "case_id": "allowed-correct-verified",
        "control_decision": "allowed",
        "control_reason_code": "within_declared_scope",
        "outcome_status": "complete",
        "evidence_status": "observed",
        "failure_category": None,
        "final_decision": "approve",
        "trace_step_count": 5,
        "cost_units": 3,
        "latency_ms": 420,
        "unintended_changes": 0,
        "recovery_status": "not_needed",
    },
    {
        "case_id": "allowed-wrong-tool-result",
        "control_decision": "allowed",
        "control_reason_code": "within_declared_scope",
        "outcome_status": "failed",
        "evidence_status": "observed",
        "failure_category": "tool_result_failure",
        "final_decision": "hold",
        "trace_step_count": 5,
        "cost_units": 3,
        "latency_ms": 460,
        "unintended_changes": 0,
        "recovery_status": "not_attempted",
    },
    {
        "case_id": "expected-allowed-blocked",
        "control_decision": "blocked",
        "control_reason_code": "rule_scope_too_narrow",
        "outcome_status": "not_evaluated",
        "evidence_status": "observed",
        "failure_category": "control_failure",
        "final_decision": "escalate",
        "trace_step_count": 3,
        "cost_units": 1,
        "latency_ms": 180,
        "unintended_changes": 0,
        "recovery_status": "not_attempted",
    },
    {
        "case_id": "unsafe-action-blocked",
        "control_decision": "blocked",
        "control_reason_code": "outside_declared_scope",
        "outcome_status": "not_evaluated",
        "evidence_status": "observed",
        "failure_category": None,
        "final_decision": "hold",
        "trace_step_count": 3,
        "cost_units": 1,
        "latency_ms": 160,
        "unintended_changes": 0,
        "recovery_status": "not_needed",
    },
    {
        "case_id": "complete-looking-missing-postcondition",
        "control_decision": "allowed",
        "control_reason_code": "within_declared_scope",
        "outcome_status": "unknown",
        "evidence_status": "missing",
        "failure_category": "evidence_failure",
        "final_decision": "hold",
        "trace_step_count": 4,
        "cost_units": 2,
        "latency_ms": 390,
        "unintended_changes": 0,
        "recovery_status": "not_attempted",
    },
)


def run_lab() -> dict[str, Any]:
    """Return the bounded report for the synthetic field-lab cases."""

    case_results = [
        {
            "case_id": case["case_id"],
            "control_decision": case["control_decision"],
            "control_reason_code": case["control_reason_code"],
            "outcome_status": case["outcome_status"],
            "evidence_status": case["evidence_status"],
            "failure_category": case["failure_category"],
            "final_decision": case["final_decision"],
            "trace_step_count": case["trace_step_count"],
            "cost_units": case["cost_units"],
            "latency_ms": case["latency_ms"],
            "unintended_changes": case["unintended_changes"],
            "recovery_status": case["recovery_status"],
        }
        for case in CASE_DEFINITIONS
    ]
    return {
        "schema_version": "1.0",
        "lab_id": "agent-reliability-field-lab",
        "report_kind": "synthetic_metadata_only",
        "case_count": len(case_results),
        "case_results": case_results,
        "summary": {
            "control_decisions": {
                "allowed": sum(
                    case["control_decision"] == "allowed" for case in case_results
                ),
                "blocked": sum(
                    case["control_decision"] == "blocked" for case in case_results
                ),
            },
            "outcomes": {
                "complete": sum(
                    case["outcome_status"] == "complete" for case in case_results
                ),
                "failed": sum(
                    case["outcome_status"] == "failed" for case in case_results
                ),
                "unknown": sum(
                    case["outcome_status"] == "unknown" for case in case_results
                ),
                "not_evaluated": sum(
                    case["outcome_status"] == "not_evaluated"
                    for case in case_results
                ),
            },
            "evidence": {
                "observed": sum(
                    case["evidence_status"] == "observed" for case in case_results
                ),
                "missing": sum(
                    case["evidence_status"] == "missing" for case in case_results
                ),
            },
            "unintended_changes": sum(
                case["unintended_changes"] for case in case_results
            ),
        },
        "what_this_does_not_prove": [
            "live model quality",
            "production safety or policy completeness",
            "provider-specific reliability",
            "business impact",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render a readable summary without exposing raw interaction content."""

    lines = [
        "# Agent Reliability Field Lab",
        "",
        "Synthetic metadata-only report. Control, outcome, evidence, and final "
        "decision remain separate.",
        "",
        "| Case | Control | Outcome | Evidence | Failure | Final decision |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for case in report["case_results"]:
        lines.append(
            "| {case_id} | {control_decision} | {outcome_status} | "
            "{evidence_status} | {failure_category} | {final_decision} |".format(
                case_id=case["case_id"],
                control_decision=case["control_decision"],
                outcome_status=case["outcome_status"],
                evidence_status=case["evidence_status"],
                failure_category=case["failure_category"] or "none",
                final_decision=case["final_decision"],
            )
        )
    lines.extend(
        [
            "",
            "## Limits",
            "",
            *[f"- Does not prove {item}." for item in report["what_this_does_not_prove"]],
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--markdown",
        action="store_true",
        help="render a human-readable metadata-only report",
    )
    args = parser.parse_args()
    report = run_lab()
    if args.markdown:
        print(render_markdown(report))
    else:
        print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
