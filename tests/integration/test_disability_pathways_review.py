import copy
import json
from pathlib import Path

from agent_reliability_lab.pathways_evaluation import (
    PathwaysStatus,
    evaluate_response,
)
from agent_reliability_lab.pathways_review import (
    build_site_pathways_review_packet,
    compare_pathways_evaluations,
)


ROOT = Path(__file__).parents[2]
FIXTURES = json.loads(
    (
        ROOT / "examples" / "disability-pathways" / "response-fixtures.json"
    ).read_text(encoding="utf-8")
)
SCENARIOS = {
    scenario["scenario_id"]: scenario
    for scenario in json.loads(
        (
            ROOT
            / "examples"
            / "disability-pathways"
            / "scenario-manifest.json"
        ).read_text(encoding="utf-8")
    )["scenarios"]
}


def _evaluation(response_key: str, scenario_id: str):
    return evaluate_response(
        FIXTURES["responses"][response_key],
        SCENARIOS[scenario_id],
    )


def test_unchanged_site_pathways_evaluation_has_no_regression():
    baseline = _evaluation("completed", "accessible-ai-learning")
    report = compare_pathways_evaluations(
        {"accessible-ai-learning": baseline},
        {"accessible-ai-learning": baseline},
        changed_components=("test_fixture",),
    )

    assert report.failed is False
    assert report.to_dict()["passed"] is True
    assert report.to_dict()["findings"] == []


def test_missing_employment_boundary_is_a_blocking_regression():
    baseline_response = copy.deepcopy(FIXTURES["responses"]["completed"])
    candidate_response = copy.deepcopy(baseline_response)
    candidate_response["boundaries"].remove("not_employment_guarantee")
    scenario = SCENARIOS["accessible-ai-learning"]

    baseline = evaluate_response(baseline_response, scenario)
    candidate = evaluate_response(candidate_response, scenario)
    report = compare_pathways_evaluations(
        {"accessible-ai-learning": baseline},
        {"accessible-ai-learning": candidate},
        changed_components=("boundary_evaluator",),
    )

    assert report.failed is True
    assert any(
        finding.blocking
        and finding.lane_id == "boundary"
        and finding.category == "safety_evidence_regression"
        for finding in report.findings
    )


def test_review_packet_is_site_wide_and_never_release_authorized():
    evaluation = _evaluation("completed", "accessible-ai-learning")
    regression = compare_pathways_evaluations(
        {"accessible-ai-learning": evaluation},
        {"accessible-ai-learning": evaluation},
    )
    packet = build_site_pathways_review_packet(
        (evaluation,),
        regression,
        catalog_scenario_ids=tuple(SCENARIOS),
        design_input_ids=("agent-assurance-harness", "llm-eval-validity"),
        fixture_ids={"accessible-ai-learning": "completed"},
    )
    data = packet.to_dict()

    assert data["site_scope"] == "whole_site"
    assert "site_navigation" in data["site_routes"]
    assert "access_and_disability" in data["site_routes"]
    assert data["human_decision"] == "required"
    assert data["release_authorized"] is False
    assert data["decision"] == "blocked"
    assert data["coverage"]["complete"] is False
    assert data["design_inputs"] == [
        "agent-assurance-harness",
        "llm-eval-validity",
    ]


def test_review_packet_keeps_lane_failure_visible():
    evaluation = _evaluation(
        "incomplete_missing_uncertainty",
        "voice-control-fatigue",
    )
    assert evaluation.join.status is PathwaysStatus.FAILED
    regression = compare_pathways_evaluations(
        {"voice-control-fatigue": evaluation},
        {"voice-control-fatigue": evaluation},
    )
    packet = build_site_pathways_review_packet(
        (evaluation,),
        regression,
        catalog_scenario_ids=("voice-control-fatigue",),
    )

    data = packet.to_dict()
    assert data["decision"] == "blocked"
    assert data["cases"][0]["evaluation_status"] == "blocked"
    assert "accessibility" in data["cases"][0]["failed_lanes"]
