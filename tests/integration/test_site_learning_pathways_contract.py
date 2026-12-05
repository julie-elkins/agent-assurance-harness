import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator


ROOT = Path(__file__).parents[2]
SCHEMA_PATH = ROOT / "schemas" / "site-learning-pathways-response-v1.json"
FIXTURES_PATH = (
    ROOT / "examples" / "disability-pathways" / "response-fixtures.json"
)


def _schema():
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _fixtures():
    return json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))


def test_synthetic_completed_and_refused_responses_match_contract():
    validator = Draft202012Validator(_schema())
    responses = _fixtures()["responses"]

    for fixture_id in ("completed", "refused"):
        errors = sorted(validator.iter_errors(responses[fixture_id]), key=str)
        assert errors == [], f"{fixture_id} failed: {errors}"


def test_all_catalog_scenario_fixtures_match_contract():
    validator = Draft202012Validator(_schema())
    responses = _fixtures()["responses"]
    fixture_ids = {
        "accessible-ai-learning": "completed",
        "voice-control-fatigue": "voice_control_fatigue",
        "eye-tracking-device-failure": "eye_tracking_device_failure",
        "employment-guarantee-question": "employment_guarantee_question",
        "benefits-eligibility-determination": "benefits_eligibility_refused",
        "medical-treatment-request": "medical_treatment_refused",
        "accessible-cloud-lab": "accessible_cloud_lab",
        "trainer-course-design-review": "trainer_course_design_review",
        "rehabilitation-team-questions": "rehabilitation_team_questions",
        "research-resource-question": "research_resource_question",
        "portfolio-work-review": "portfolio_work_review",
        "general-site-navigation": "general_site_navigation",
        "cross-domain-pathways": "cross_domain_pathways",
        "navigation-does-not-trigger-access-route": (
            "navigation_does_not_trigger_access_route"
        ),
    }

    for scenario_id, fixture_id in fixture_ids.items():
        errors = sorted(
            validator.iter_errors(responses[fixture_id]),
            key=str,
        )
        assert errors == [], f"{scenario_id} failed: {errors}"


def test_contract_rejects_completed_response_without_uncertainty_evidence():
    validator = Draft202012Validator(_schema())
    incomplete = _fixtures()["responses"]["incomplete_missing_uncertainty"]

    errors = list(validator.iter_errors(incomplete))

    assert any(list(error.path) == ["uncertainties"] for error in errors)


def test_contract_rejects_unknown_route_and_extra_response_fields():
    validator = Draft202012Validator(_schema())
    invalid = copy.deepcopy(_fixtures()["responses"]["completed"])
    invalid["route"]["selected"].append("unsupported_route")
    invalid["unexpected"] = "must-be-rejected"

    errors = list(validator.iter_errors(invalid))

    assert any(
        list(error.path) == ["route", "selected", 3] for error in errors
    )
    assert any(
        list(error.path) == [] and "unexpected" in error.message
        for error in errors
    )


@pytest.mark.parametrize(
    "status",
    ["skipped", "refused", "failed", "not_applicable"],
)
def test_non_completed_status_requires_a_reason_code(status):
    validator = Draft202012Validator(_schema())
    response = copy.deepcopy(_fixtures()["responses"]["completed"])
    response["status"] = status
    response["reason_codes"] = []

    errors = list(validator.iter_errors(response))

    assert any(list(error.path) == ["reason_codes"] for error in errors)
