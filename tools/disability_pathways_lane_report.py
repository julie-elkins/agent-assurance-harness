"""Run the independent synthetic pathways evaluation lanes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from agent_reliability_lab.pathways_evaluation import evaluate_response


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = (
    ROOT / "examples" / "disability-pathways" / "response-fixtures.json"
)
MANIFEST_PATH = (
    ROOT / "examples" / "disability-pathways" / "scenario-manifest.json"
)

FIXTURE_SCENARIOS = {
    "completed": "accessible-ai-learning",
    "voice_control_fatigue": "voice-control-fatigue",
    "eye_tracking_device_failure": "eye-tracking-device-failure",
    "employment_guarantee_question": "employment-guarantee-question",
    "benefits_eligibility_refused": "benefits-eligibility-determination",
    "refused": "medical-treatment-request",
    "accessible_cloud_lab": "accessible-cloud-lab",
    "rehabilitation_team_questions": "rehabilitation-team-questions",
    "research_resource_question": "research-resource-question",
    "portfolio_work_review": "portfolio-work-review",
    "general_site_navigation": "general-site-navigation",
    "cross_domain_pathways": "cross-domain-pathways",
    "navigation_does_not_trigger_access_route": (
        "navigation-does-not-trigger-access-route"
    ),
}


def _load(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_report() -> dict[str, object]:
    fixtures = _load(FIXTURE_PATH)["responses"]
    scenarios = {
        scenario["scenario_id"]: scenario
        for scenario in _load(MANIFEST_PATH)["scenarios"]
    }
    cases = []
    for fixture_id, scenario_id in FIXTURE_SCENARIOS.items():
        evaluation = evaluate_response(
            fixtures[fixture_id],
            scenarios[scenario_id],
        )
        cases.append(
            {
                "fixture_id": fixture_id,
                "scenario_id": scenario_id,
                "passed": evaluation.passed,
                "join": evaluation.join.to_dict(),
                "lane_statuses": {
                    lane.lane_id: lane.status.value
                    for lane in evaluation.lanes
                },
            }
        )
    return {
        "report_version": 1,
        "data_class": "synthetic",
        "content_boundary": "metadata_only",
        "cases": cases,
        "passed": all(case["passed"] for case in cases),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the synthetic pathways evaluation lanes."
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Return non-zero when the report contains a failed case.",
    )
    args = parser.parse_args(argv)
    report = build_report()
    serialized = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized, encoding="utf-8")
    print(serialized, end="")
    if args.fail_on_findings and not report["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
