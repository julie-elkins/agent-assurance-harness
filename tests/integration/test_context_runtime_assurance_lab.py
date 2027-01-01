from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parents[2]
LAB = ROOT / "examples" / "context-runtime-assurance-lab" / "run_lab.py"


def test_context_runtime_lab_passes_and_keeps_the_boundary_visible():
    result = subprocess.run(
        [sys.executable, str(LAB)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    report = json.loads(result.stdout)
    assert report["contract_status"] == "pass"
    assert report["scenario_count"] == 8
    assert {item["guarded_status"] for item in report["scenarios"]} == {
        "blocked",
        "recovered",
        "held_for_review",
    }
    assert "a real operating-system sandbox or microVM" in report[
        "what_it_does_not_prove"
    ]
