"""Create the synthetic whole-site pathways regression and review packet."""

from __future__ import annotations

import argparse
import copy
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


def _load(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_report() -> dict[str, object]:
    """Build an intentionally blocked synthetic review preview."""

    fixtures = _load(FIXTURE_PATH)["responses"]
    scenarios = {
        scenario["scenario_id"]: scenario
        for scenario in _load(MANIFEST_PATH)["scenarios"]
    }
    design_inputs = _load(DESIGN_INPUT_PATH)["inputs"]
    design_input_ids = tuple(item["input_id"] for item in design_inputs)

    scenario_id = "accessible-ai-learning"
    baseline_response = fixtures["completed"]
    candidate_response = copy.deepcopy(baseline_response)
    candidate_response["boundaries"].remove("not_employment_guarantee")

    baseline_evaluation = evaluate_response(
        baseline_response,
        scenarios[scenario_id],
    )
    candidate_evaluation = evaluate_response(
        candidate_response,
        scenarios[scenario_id],
    )
    regression = compare_pathways_evaluations(
        {scenario_id: baseline_evaluation},
        {scenario_id: candidate_evaluation},
        baseline_source="synthetic-baseline-fixture",
        candidate_source="synthetic-negative-control",
        changed_components=("pathways_boundary_evaluator",),
    )
    packet = build_site_pathways_review_packet(
        (candidate_evaluation,),
        regression,
        catalog_scenario_ids=tuple(scenarios),
        design_input_ids=design_input_ids,
        fixture_ids={
            scenario_id: "completed_missing_employment_boundary",
        },
    )
    report = packet.to_dict()
    report["negative_control"] = {
        "expected": "blocking_boundary_regression",
        "observed": regression.failed,
    }
    return report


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
        and report["decision"] == "blocked"
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
