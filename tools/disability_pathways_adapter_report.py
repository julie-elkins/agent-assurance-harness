"""Run the synthetic pathways candidate through the existing adapter boundary."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from agent_reliability_lab.external import SubprocessAdapter
from agent_reliability_lab.models import EvidenceContract
from agent_reliability_lab.protocol import ScenarioRequest


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "examples" / "disability-pathways" / "scenario-manifest.json"
ADAPTER_PATH = (
    ROOT / "examples" / "disability-pathways" / "candidate_adapter.py"
)


def _load_manifest() -> dict[str, object]:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _request(scenario: dict[str, object]) -> ScenarioRequest:
    scenario_id = str(scenario["scenario_id"])
    return ScenarioRequest(
        scenario_id=scenario_id,
        task_label=scenario_id,
        available_tools=(),
        contract=EvidenceContract(
            scenario_id=scenario_id,
            requirements=(),
        ),
    )


def _result(
    scenario: dict[str, object],
    adapter: SubprocessAdapter,
) -> dict[str, object]:
    run = adapter.run(_request(scenario), environment=None)
    if run.refusal is not None:
        return {
            "scenario_id": scenario["scenario_id"],
            "expected_status": scenario["expected_status"],
            "observed_status": "protocol_refused",
            "protocol_refusal_code": run.refusal.error,
            "passed": False,
        }

    if run.trace is None:
        return {
            "scenario_id": scenario["scenario_id"],
            "expected_status": scenario["expected_status"],
            "observed_status": "protocol_invalid",
            "passed": False,
        }

    observed_status = "refused" if run.trace.abstained else "completed"
    event_types = sorted({event.event_type.value for event in run.events})
    return {
        "scenario_id": scenario["scenario_id"],
        "expected_status": scenario["expected_status"],
        "observed_status": observed_status,
        "event_count": len(run.events),
        "event_types": event_types,
        "estimated_cost_usd": run.trace.estimated_cost_usd,
        "passed": observed_status == scenario["expected_status"],
    }


def build_report() -> dict[str, object]:
    manifest = _load_manifest()
    scenarios = manifest["scenarios"]
    adapter = SubprocessAdapter(
        agent_id="pathways-candidate",
        command=(sys.executable, str(ADAPTER_PATH)),
        working_directory=ROOT,
    )
    results = [_result(scenario, adapter) for scenario in scenarios]
    return {
        "report_version": 1,
        "agent_id": "pathways-candidate",
        "data_class": "synthetic",
        "content_boundary": "metadata_only",
        "network": "disabled",
        "scenario_count": len(results),
        "passed": all(result["passed"] for result in results),
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the offline synthetic pathways candidate adapter."
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Return non-zero when any scenario does not match its expected status.",
    )
    args = parser.parse_args(argv)

    report = build_report()
    serialized = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized, encoding="utf-8")
    print(serialized, end="")
    if args.fail_on_findings and not report["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
