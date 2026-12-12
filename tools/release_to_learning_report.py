"""Turn an Update Radar report into a metadata-only learning review queue."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


VERSION = 1
REVIEW_STATES = {"review_required", "not_evaluated"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Create a metadata-only release-to-learning review queue."
    )
    parser.add_argument("--radar-report", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--markdown", action="store_true")
    parser.add_argument("--fail-on-findings", action="store_true")
    args = parser.parse_args(argv)

    radar_report = _load_object(args.radar_report, "radar_report")
    report = build_learning_queue(radar_report)
    serialized = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized, encoding="utf-8")
    print(to_markdown(report) if args.markdown else serialized, end="")
    return int(args.fail_on_findings and bool(report["queue"]))


def build_learning_queue(radar_report: dict[str, Any]) -> dict[str, Any]:
    """Map radar findings to learning-review metadata without copying content."""

    if not isinstance(radar_report, dict):
        return _blocked("radar_report_object_required")
    if radar_report.get("decision") == "blocked":
        return _blocked("radar_report_blocked")

    source_by_id = {
        row["source_id"]: row
        for row in radar_report.get("sources", [])
        if isinstance(row, dict) and isinstance(row.get("source_id"), str)
    }
    queue: list[dict[str, Any]] = []
    for finding in radar_report.get("findings", []):
        if not isinstance(finding, dict):
            return _blocked("invalid_radar_finding")
        state = finding.get("state")
        if state not in REVIEW_STATES:
            return _blocked("unsupported_finding_state")

        source_id = finding.get("source_id")
        source = source_by_id.get(source_id) if isinstance(source_id, str) else None
        if source is not None:
            evidence_tier = source.get("trust_tier", "candidate")
            origin_id = source_id
            targets = source.get("targets", [])
        else:
            evidence_tier = "lead"
            origin_id = finding.get("item_id")
            targets = finding.get("scope", [])
        if not isinstance(origin_id, str) or not origin_id:
            return _blocked("finding_origin_missing")
        queue.append(
            {
                "queue_id": str(finding.get("finding_id", f"origin:{origin_id}")),
                "evidence_tier": str(evidence_tier),
                "state": state,
                "origin_id": origin_id,
                "targets": _safe_string_list(targets),
                "next_action": str(
                    finding.get(
                        "action",
                        "human_review_source_and_affected_claims",
                    )
                ),
            }
        )

    return {
        "release_to_learning_version": VERSION,
        "decision": "review_required" if queue else "no_action_identified",
        "queue": queue,
        "diagnostics": {
            "source_bodies_stored": False,
            "content_edits_authorized": False,
            "publication_authorized": False,
            "human_checkpoint_required": bool(queue),
            "what_it_does_not_prove": (
                "A release signal does not prove a learning update is required. "
                "A human must verify the source, affected claim, and proposed change."
            ),
        },
    }


def to_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Release-to-Learning Radar",
        "",
        f"Decision: `{report.get('decision', 'blocked').upper()}`",
        "",
        f"- Review queue: `{len(report.get('queue', []))}`",
        "- Content edits authorized: `false`",
        "- Publication authorized: `false`",
        "",
        "| Queue item | Tier | State | Targets |",
        "| --- | --- | --- | --- |",
    ]
    for row in report.get("queue", []):
        lines.append(
            f"| `{row['queue_id']}` | `{row['evidence_tier']}` | "
            f"`{row['state']}` | `{', '.join(row['targets']) or 'none'}` |"
        )
    lines.extend(
        [
            "",
            "This report is a human-review queue. It does not edit, approve, or publish learning content.",
        ]
    )
    return "\n".join(lines)


def _load_object(path: Path, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"{label}_load_failed") from error
    if not isinstance(value, dict):
        raise SystemExit(f"{label}_object_required")
    return value


def _safe_string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str) and item][:50]


def _blocked(reason: str) -> dict[str, Any]:
    return {
        "release_to_learning_version": VERSION,
        "decision": "blocked",
        "queue": [
            {
                "queue_id": "release-to-learning:input",
                "evidence_tier": "unknown",
                "state": "blocked",
                "origin_id": "input",
                "targets": [],
                "next_action": "repair_input_and_rerun",
            }
        ],
        "diagnostics": {
            "reason": reason,
            "source_bodies_stored": False,
            "content_edits_authorized": False,
            "publication_authorized": False,
            "human_checkpoint_required": True,
        },
    }


if __name__ == "__main__":
    raise SystemExit(main())
