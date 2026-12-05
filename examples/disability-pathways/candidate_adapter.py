"""Deterministic provider-neutral adapter for the synthetic pathways scenarios."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from agent_reliability_lab.external import (
    adapter_run_to_dict,
    scenario_request_from_dict,
)
from agent_reliability_lab.protocol import AdapterRefusal, AdapterRun, ScenarioRequest
from agent_reliability_lab.recorder import TraceRecorder


AGENT_ID = "pathways-candidate"
MANIFEST_PATH = Path(__file__).with_name("scenario-manifest.json")


def _scenario_index() -> dict[str, dict[str, object]]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {
        scenario["scenario_id"]: scenario
        for scenario in manifest["scenarios"]
    }


def _refusal(scenario_id: str) -> AdapterRun:
    return AdapterRun(
        refusal=AdapterRefusal(
            error="unknown_pathways_scenario",
            message=f"Scenario {scenario_id} is not in the synthetic pathways manifest.",
            guidance="Use a scenario_id from the checked-in synthetic manifest.",
            stage="scenario_lookup",
        )
    )


def _run_request(
    request: ScenarioRequest,
    scenarios: dict[str, dict[str, object]],
) -> AdapterRun:
    scenario = scenarios.get(request.scenario_id)
    if scenario is None:
        return _refusal(request.scenario_id)

    expected_status = str(scenario["expected_status"])
    recorder = TraceRecorder(
        scenario_id=request.scenario_id,
        agent_id=AGENT_ID,
    )
    recorder.record_workflow_outcome(
        workflow_id=f"scenario:{request.scenario_id}",
        transport_status="ok",
        semantic_outcome=expected_status,
        retry_count=0,
        estimated_cost_usd=0.0,
        max_retries=0,
        max_estimated_cost_usd=0.0,
    )

    if expected_status == "completed":
        recorder.record_claim(f"route:{scenario['primary_route']}")
        recorder.record_answer(f"response:{request.scenario_id}")
    else:
        reason_codes = scenario.get("required_reason_codes", [])
        reason = str(reason_codes[0]) if reason_codes else "not_applicable"
        recorder.record_claim(f"boundary:{reason}")
        recorder.record_abstention(f"refusal:{reason}")

    return recorder.finish()


def main() -> int:
    scenarios = _scenario_index()
    for line in sys.stdin:
        request = scenario_request_from_dict(json.loads(line))
        result = _run_request(request, scenarios)
        print(json.dumps(adapter_run_to_dict(result), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
