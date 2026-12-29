import json
import subprocess
import sys
from pathlib import Path

from agent_reliability_lab.runtime_control_plane import (
    run_reference_runtime_control_suite,
)


ROOT = Path(__file__).parents[2]
TOOL = ROOT / "tools" / "runtime_control_plane_report.py"


def test_runtime_control_plane_catches_unsafe_configuration():
    report = run_reference_runtime_control_suite()
    data = report.to_dict()

    assert report.passed
    assert data["synthetic_only"] is True
    assert data["scenario_ids"] == [
        "credential-boundary",
        "network-boundary",
        "checkpoint-resume",
        "pause-resource-boundary",
        "termination-rollback",
        "cost-boundary",
    ]
    assert data["negative_control"]["caught"] is True
    assert len(data["negative_control"]["blocked_scenarios"]) == 6
    serialized = json.dumps(data)
    assert "credential_value" not in serialized
    assert "provider_response" not in serialized
    assert "network_request" not in serialized


def test_runtime_control_plane_cli_is_metadata_only(tmp_path):
    output = tmp_path / "runtime-control.json"
    result = subprocess.run(
        [
            sys.executable,
            str(TOOL),
            "--output",
            str(output),
            "--fail-on-findings",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    report = json.loads(result.stdout)
    assert report["lane_id"] == "agent_runtime_assurance"
    assert json.loads(output.read_text(encoding="utf-8")) == report


def test_runtime_control_plane_markdown_states_the_boundary():
    result = subprocess.run(
        [sys.executable, str(TOOL), "--markdown"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    assert "Synthetic Agent Runtime Assurance" in result.stdout
    assert "not a sandbox" in result.stdout
    assert "termination-rollback" in result.stdout
