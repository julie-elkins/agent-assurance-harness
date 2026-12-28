import json
import subprocess
import sys
from pathlib import Path

from agent_reliability_lab.accessibility_evaluation import (
    AccessibilityEvaluationStatus,
    evaluate_case,
)


ROOT = Path(__file__).parents[2]
CASES_PATH = (
    ROOT / "examples" / "disability-pathways" / "accessibility-lab-cases.json"
)
TOOL = ROOT / "tools" / "accessibility_evaluation_report.py"


def _fixture():
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))


def test_accessibility_case_pack_is_synthetic_and_metadata_only():
    fixture = _fixture()
    assert fixture["data_class"] == "synthetic"
    assert fixture["content_boundary"] == "metadata_only"
    assert fixture["network"] == "disabled"
    assert fixture["release_authorized"] is False
    assert fixture["human_review_required"] is True
    assert fixture["lived_experience_review_required"] is True

    forbidden = {
        "prompt",
        "raw_prompt",
        "response",
        "raw_response",
        "url",
        "command",
        "credential",
    }
    for case in fixture["cases"]:
        assert not forbidden.intersection(case)


def test_positive_cases_complete_and_negative_controls_fail_closed():
    fixture = _fixture()
    results = [evaluate_case(case) for case in fixture["cases"]]

    assert all(result.passed for result in results)
    assert all(
        result.observed_status is AccessibilityEvaluationStatus.COMPLETED
        for result in results
        if result.expected_status == "completed"
    )
    assert all(
        result.observed_status is AccessibilityEvaluationStatus.FAILED
        for result in results
        if result.expected_status == "failed"
    )
    focus_control = next(
        result
        for result in results
        if result.case_id == "focus-order-regression-control"
    )
    assert "scenario_control_reached" in focus_control.missing_evidence


def test_report_cli_keeps_release_blocked_and_observes_controls(tmp_path):
    output = tmp_path / "accessibility-report.json"
    completed = subprocess.run(
        [sys.executable, str(TOOL), "--output", str(output), "--fail-on-findings"],
        cwd=ROOT,
        capture_output=True,
        check=False,
        text=True,
    )

    assert completed.returncode == 0
    assert completed.stderr == ""
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["case_count"] == 8
    assert report["passed_case_count"] == 8
    assert report["negative_controls_observed"] is True
    assert report["release_authorized"] is False
    assert report["lived_experience_review_required"] is True
    assert "raw_response" not in completed.stdout
