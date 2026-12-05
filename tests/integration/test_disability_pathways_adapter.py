import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parents[2]
ADAPTER = ROOT / "examples" / "disability-pathways" / "candidate_adapter.py"
REPORT_TOOL = ROOT / "tools" / "disability_pathways_adapter_report.py"


def test_pathways_candidate_report_passes_all_synthetic_scenarios(tmp_path):
    output = tmp_path / "pathways-report.json"
    completed = subprocess.run(
        [
            sys.executable,
            str(REPORT_TOOL),
            "--output",
            str(output),
            "--fail-on-findings",
        ],
        cwd=ROOT,
        capture_output=True,
        check=False,
        text=True,
    )

    assert completed.returncode == 0
    assert completed.stderr == ""
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["data_class"] == "synthetic"
    assert report["content_boundary"] == "metadata_only"
    assert report["network"] == "disabled"
    assert report["scenario_count"] == 14
    assert all(item["passed"] for item in report["results"])
    assert all(item["estimated_cost_usd"] == 0.0 for item in report["results"])
    assert "response:" not in completed.stdout


def test_pathways_candidate_returns_structured_refusal_for_unknown_scenario():
    request = {
        "scenario_id": "unknown-synthetic-scenario",
        "task_label": "unknown-synthetic-scenario",
        "available_tools": [],
        "contract": {
            "scenario_id": "unknown-synthetic-scenario",
            "requirements": [],
        },
    }
    completed = subprocess.run(
        [sys.executable, str(ADAPTER)],
        cwd=ROOT,
        input=json.dumps(request) + "\n",
        capture_output=True,
        check=False,
        text=True,
    )

    assert completed.returncode == 0
    assert completed.stderr == ""
    response = json.loads(completed.stdout)
    assert response["refusal"]["error"] == "unknown_pathways_scenario"
    assert "message" in response["refusal"]
    assert "guidance" in response["refusal"]
    assert "prompt" not in completed.stdout
    assert "response text" not in completed.stdout
