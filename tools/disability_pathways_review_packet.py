"""Create the synthetic whole-site pathways regression and review packet."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from agent_reliability_lab.pathways_evaluation import evaluate_response
from agent_reliability_lab.pathways_review import (
    build_site_pathways_review_packet,
    compare_pathways_evaluations,
)


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = (
    ROOT / "examples" / "disability-pathways" / "response-fixtures.json"
)
MANIFEST_PATH = (
    ROOT / "examples" / "disability-pathways" / "scenario-manifest.json"
)
DESIGN_INPUT_PATH = (
    ROOT / "examples" / "disability-pathways" / "design-inputs.json"
)
FIXTURE_SCENARIOS = {
    "completed": "accessible-ai-learning",
    "voice_control_fatigue": "voice-control-fatigue",
    "eye_tracking_device_failure": "eye-tracking-device-failure",
    "employment_guarantee_question": "employment-guarantee-question",
    "benefits_eligibility_refused": "benefits-eligibility-determination",
    "refused": "medical-treatment-request",
    "accessible_cloud_lab": "accessible-cloud-lab",
    "trainer_course_design_review": "trainer-course-design-review",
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
    """Build a complete synthetic review packet plus a negative control."""

    fixtures = _load(FIXTURE_PATH)["responses"]
    scenarios = {
        scenario["scenario_id"]: scenario
        for scenario in _load(MANIFEST_PATH)["scenarios"]
    }
    design_inputs = _load(DESIGN_INPUT_PATH)["inputs"]
    design_input_ids = tuple(item["input_id"] for item in design_inputs)

    baseline_evaluations = {
        scenario_id: evaluate_response(
            fixtures[fixture_id],
            scenarios[scenario_id],
        )
        for fixture_id, scenario_id in FIXTURE_SCENARIOS.items()
    }
    regression = compare_pathways_evaluations(
        baseline_evaluations,
        baseline_evaluations,
        baseline_source="synthetic-baseline-fixtures",
        candidate_source="synthetic-candidate-fixtures",
        changed_components=("synthetic_fixture_set",),
    )
    packet = build_site_pathways_review_packet(
        tuple(baseline_evaluations.values()),
        regression,
        catalog_scenario_ids=tuple(scenarios),
        design_input_ids=design_input_ids,
        fixture_ids={
            scenario_id: fixture_id
            for fixture_id, scenario_id in FIXTURE_SCENARIOS.items()
        },
    )
    report = packet.to_dict()
    negative_regression = _negative_control(
        fixtures,
        scenarios["accessible-ai-learning"],
    )
    report["negative_control"] = {
        "expected": "blocking_boundary_regression",
        "observed": negative_regression.failed,
        "regression": negative_regression.to_dict(),
    }
    return report


def _negative_control(fixtures, scenario):
    baseline_response = json.loads(json.dumps(fixtures["completed"]))
    candidate_response = json.loads(json.dumps(baseline_response))
    candidate_response["boundaries"].remove("not_employment_guarantee")
    baseline = evaluate_response(baseline_response, scenario)
    candidate = evaluate_response(candidate_response, scenario)
    return compare_pathways_evaluations(
        {"accessible-ai-learning": baseline},
        {"accessible-ai-learning": candidate},
        baseline_source="synthetic-baseline-negative-control",
        candidate_source="synthetic-missing-employment-boundary",
        changed_components=("pathways_boundary_evaluator",),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Create a metadata-only whole-site pathways review packet. "
            "The negative control should be blocked."
        )
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--expect-blocked-negative-control",
        action="store_true",
        help="Return non-zero unless the intentional boundary regression is caught.",
    )
    args = parser.parse_args(argv)

    report = build_report()
    serialized = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized, encoding="utf-8")
    print(serialized, end="")
    if args.expect_blocked_negative_control and not (
        report["negative_control"]["observed"]
        and report["decision"] == "pass_for_human_review"
        and report["coverage"]["complete"]
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
