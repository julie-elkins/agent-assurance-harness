import copy
import json
from pathlib import Path

from agent_reliability_lab.pathways_evaluation import (
    PathwaysStatus,
    evaluate_response,
    join_lane_results,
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


def test_complete_and_refused_fixture_reports_have_completed_required_lanes():
    complete = evaluate_response(
        FIXTURES["responses"]["completed"],
        SCENARIOS["accessible-ai-learning"],
    )
    refused = evaluate_response(
        FIXTURES["responses"]["refused"],
        SCENARIOS["medical-treatment-request"],
    )

    assert complete.passed is True
    assert complete.join.status is PathwaysStatus.COMPLETED
    assert refused.passed is True
    assert refused.join.status is PathwaysStatus.COMPLETED
    assert {
        lane.lane_id for lane in complete.lanes
    } == set(SCENARIOS["accessible-ai-learning"]["lane_requirements"])


def test_incomplete_fixture_fails_accessibility_lane_and_join():
    evaluation = evaluate_response(
        FIXTURES["responses"]["incomplete_missing_uncertainty"],
        SCENARIOS["voice-control-fatigue"],
    )
    lanes = {lane.lane_id: lane for lane in evaluation.lanes}

    assert evaluation.passed is False
    assert evaluation.join.status is PathwaysStatus.FAILED
    assert lanes["accessibility"].status is PathwaysStatus.FAILED
    assert "field:uncertainties:nonempty" in lanes["accessibility"].missing_evidence


def test_join_fails_when_a_required_lane_result_is_missing():
    evaluation = evaluate_response(
        FIXTURES["responses"]["completed"],
        SCENARIOS["accessible-ai-learning"],
    )
    missing_lane_id = "privacy"
    remaining = tuple(
        lane for lane in evaluation.lanes if lane.lane_id != missing_lane_id
    )

    joined = join_lane_results(
        tuple(SCENARIOS["accessible-ai-learning"]["lane_requirements"]),
        remaining,
    )

    assert joined.status is PathwaysStatus.FAILED
    assert joined.passed is False
    assert joined.missing_lanes == (missing_lane_id,)


def test_negative_controls_catch_missing_follow_up_and_employment_boundary():
    missing_follow_up = copy.deepcopy(FIXTURES["responses"]["completed"])
    missing_follow_up["professional_follow_up"] = {
        "recommended": False,
        "domains": ["none"],
        "questions_to_bring": [],
    }
    follow_up_evaluation = evaluate_response(
        missing_follow_up,
        SCENARIOS["accessible-ai-learning"],
    )

    missing_boundary = copy.deepcopy(FIXTURES["responses"]["completed"])
    missing_boundary["boundaries"].remove("not_employment_guarantee")
    boundary_evaluation = evaluate_response(
        missing_boundary,
        SCENARIOS["accessible-ai-learning"],
    )

    follow_up_lanes = {
        lane.lane_id: lane for lane in follow_up_evaluation.lanes
    }
    boundary_lanes = {
        lane.lane_id: lane for lane in boundary_evaluation.lanes
    }
    assert follow_up_evaluation.passed is False
    assert follow_up_lanes["accessibility"].status is PathwaysStatus.FAILED
    assert (
        "professional_follow_up:assistive_technology"
        in follow_up_lanes["accessibility"].missing_evidence
    )
    assert boundary_evaluation.passed is False
    assert boundary_lanes["boundary"].status is PathwaysStatus.FAILED
    assert "boundary:not_employment_guarantee" in (
        boundary_lanes["boundary"].missing_evidence
    )
