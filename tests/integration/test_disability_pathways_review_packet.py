import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parents[2]
TOOL = ROOT / "tools" / "disability_pathways_review_packet.py"


def test_review_packet_cli_catches_negative_control_without_raw_content(tmp_path):
    output = tmp_path / "review-packet.json"
    completed = subprocess.run(
        [
            sys.executable,
            str(TOOL),
            "--output",
            str(output),
            "--expect-blocked-negative-control",
        ],
        cwd=ROOT,
        capture_output=True,
        check=False,
        text=True,
    )

    assert completed.returncode == 0
    assert completed.stderr == ""
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["site_scope"] == "whole_site"
    assert report["decision"] == "pass_for_human_review"
    assert report["release_authorized"] is False
    assert report["negative_control"]["observed"] is True
    assert report["coverage"]["catalog_scenario_count"] == 14
    assert report["coverage"]["evaluated_scenario_count"] == 14
    assert report["coverage"]["complete"] is True
    assert "synthetic-uncertainty" not in completed.stdout
    assert "raw_response" not in completed.stdout
