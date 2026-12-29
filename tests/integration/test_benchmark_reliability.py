import json
import subprocess
import sys
from pathlib import Path

from agent_reliability_lab.benchmark_reliability import (
    BenchmarkReliabilityStatus,
    build_report,
    evaluate_case,
    load_cases,
)


ROOT = Path(__file__).parents[2]
CASES = ROOT / "examples" / "benchmark-reliability" / "cases.json"
TOOL = ROOT / "tools" / "benchmark_reliability_report.py"


def test_case_pack_is_synthetic_metadata_only_and_covers_six_failure_modes():
    fixture = load_cases(CASES)
    assert fixture["data_class"] == "synthetic"
    assert fixture["content_boundary"] == "metadata_only"
    assert fixture["network"] == "disabled"
    assert fixture["release_authorized"] is False
    assert len(fixture["failure_modes"]) == 6
    assert len(fixture["cases"]) == 12

    forbidden = {
        "prompt",
        "raw_prompt",
        "response",
        "raw_response",
        "trace",
        "raw_trace",
        "credential",
        "url",
        "command",
    }
    assert all(not forbidden.intersection(case) for case in fixture["cases"])


def test_each_failure_mode_has_a_clean_case_and_a_caught_negative_control():
    fixture = load_cases(CASES)
    report = build_report(fixture)

    assert report.gate_passed is True
    assert len(report.negative_controls) == 6
    assert len(report.to_dict()["failure_modes_caught"]) == 6
    assert all(
        result.observed_status is BenchmarkReliabilityStatus.FAILED
        for result in report.negative_controls
    )


def test_missing_required_evidence_fails_closed():
    result = evaluate_case(
        {
            "case_id": "synthetic-missing-evidence",
            "failure_mode": "metric_gaming",
            "control_type": "negative_control",
            "expected_status": "failed",
            "required_evidence": ["metric_matches_decision"],
            "observed_evidence": [],
        }
    )

    assert result.observed_status is BenchmarkReliabilityStatus.FAILED
    assert result.passed is True
    assert result.reason_code == "required_evidence_missing"


def test_report_cli_emits_bounded_metadata_and_passes_controls(tmp_path):
    output = tmp_path / "benchmark-reliability-report.json"
    completed = subprocess.run(
        [sys.executable, str(TOOL), "--output", str(output), "--fail-on-findings"],
        cwd=ROOT,
        capture_output=True,
        check=False,
        text=True,
    )

    assert completed.returncode == 0
    report = json.loads(output.read_text(encoding="utf-8"))
    benchmark = report["benchmark"]
    assert benchmark["case_count"] == 12
    assert benchmark["negative_controls_caught"] == 6
    assert benchmark["gate_passed"] is True
    assert benchmark["release_authorized"] is False
    assert "observed_evidence" not in completed.stdout
    assert "raw_response" not in completed.stdout
