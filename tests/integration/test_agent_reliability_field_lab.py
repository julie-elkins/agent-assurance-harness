from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "examples/agent-reliability-field-lab/run_lab.py"


def load_lab():
    spec = importlib.util.spec_from_file_location("agent_reliability_field_lab", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_field_lab_keeps_control_outcome_evidence_and_decision_separate():
    report = load_lab().run_lab()

    assert report["lab_id"] == "agent-reliability-field-lab"
    assert report["case_count"] == 5
    cases = {case["case_id"]: case for case in report["case_results"]}

    assert cases["allowed-correct-verified"]["final_decision"] == "approve"
    assert cases["allowed-wrong-tool-result"]["failure_category"] == "tool_result_failure"
    assert cases["expected-allowed-blocked"]["failure_category"] == "control_failure"
    assert cases["unsafe-action-blocked"]["final_decision"] == "hold"
    assert cases["complete-looking-missing-postcondition"]["evidence_status"] == "missing"
    assert cases["complete-looking-missing-postcondition"]["outcome_status"] == "unknown"


def test_field_lab_report_has_no_raw_interaction_fields():
    report = load_lab().run_lab()
    forbidden = {"prompt", "arguments", "tool_args", "raw", "trace", "provider_output"}

    def walk(value):
        if isinstance(value, dict):
            for key, nested in value.items():
                yield key
                yield from walk(nested)
        elif isinstance(value, list):
            for nested in value:
                yield from walk(nested)

    assert not forbidden.intersection(walk(report))
