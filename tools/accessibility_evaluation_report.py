"""Run the synthetic accessibility lab evaluation without content or network access."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from agent_reliability_lab.accessibility_evaluation import evaluate_case


ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = ROOT / "examples" / "disability-pathways" / "accessibility-lab-cases.json"


def _load() -> dict[str, object]:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))


def build_report() -> dict[str, object]:
    fixture = _load()
    cases = [evaluate_case(case).to_dict() for case in fixture["cases"]]
    return {
        "report_version": 1,
        "data_class": fixture["data_class"],
        "content_boundary": fixture["content_boundary"],
        "network": fixture["network"],
        "release_authorized": False,
        "human_review_required": True,
        "lived_experience_review_required": True,
        "review_requirements": fixture["review_requirements"],
        "case_count": len(cases),
        "passed_case_count": sum(case["passed"] for case in cases),
        "negative_controls_observed": all(
            case["observed_status"] == "failed"
            for case in cases
            if case["expected_status"] == "failed"
        ),
        "cases": cases,
        "passed": all(case["passed"] for case in cases),
        "does_not_prove": (
            "It does not prove universal accessibility, live assistive-technology compatibility, "
            "or readiness for public release."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the synthetic accessibility evaluation cases."
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Return non-zero when a declared case does not match its expected status.",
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
