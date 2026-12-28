"""Contract tests for the synthetic FDE production-failure lab."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parents[2]
SCRIPT = ROOT / "examples/fde-production-failure-lab/run_lab.py"


def test_fde_lab_is_deterministic_and_metadata_only() -> None:
    completed = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    result = json.loads(completed.stdout)

    assert result["contract_status"] == "pass"
    assert result["offline"] is True
    assert result["metadata_only"] is True
    assert result["challenge_count"] == 12
    assert all(challenge["naive_status"] == "failed" for challenge in result["challenges"])
    assert {challenge["guarded_status"] for challenge in result["challenges"]} == {
        "recovered",
        "held_for_review",
    }
    assert all(challenge["evidence"] for challenge in result["challenges"])
    assert "production security approval" in result["what_it_does_not_prove"]
