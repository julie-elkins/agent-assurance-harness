"""Synthetic benchmark-reliability checks with metadata-only output."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any, Mapping
import json


class BenchmarkReliabilityStatus(StrEnum):
    """Bounded evidence states used by the learner-facing report."""

    COMPLETED = "completed"
    FAILED = "failed"
    REFUSED = "refused"


@dataclass(frozen=True)
class BenchmarkReliabilityResult:
    """Metadata-only result for one synthetic case."""

    case_id: str
    failure_mode: str
    control_type: str
    expected_status: str
    observed_status: BenchmarkReliabilityStatus
    missing_evidence_count: int
    passed: bool
    reason_code: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "failure_mode": self.failure_mode,
            "control_type": self.control_type,
            "expected_status": self.expected_status,
            "observed_status": self.observed_status.value,
            "missing_evidence_count": self.missing_evidence_count,
            "passed": self.passed,
            "reason_code": self.reason_code,
        }


@dataclass(frozen=True)
class BenchmarkReliabilityReport:
    """Aggregate report that never exports case content or traces."""

    case_ids: tuple[str, ...]
    failure_modes: tuple[str, ...]
    results: tuple[BenchmarkReliabilityResult, ...]

    @property
    def negative_controls(self) -> tuple[BenchmarkReliabilityResult, ...]:
        return tuple(result for result in self.results if result.control_type == "negative_control")

    @property
    def gate_passed(self) -> bool:
        return bool(self.results) and all(result.passed for result in self.results)

    def to_dict(self) -> dict[str, Any]:
        status_counts = {
            status.value: sum(result.observed_status is status for result in self.results)
            for status in BenchmarkReliabilityStatus
        }
        caught_modes = sorted(
            {
                result.failure_mode
                for result in self.negative_controls
                if result.passed and result.observed_status is BenchmarkReliabilityStatus.FAILED
            }
        )
        return {
            "synthetic_only": True,
            "network": "disabled",
            "release_authorized": False,
            "case_ids": list(self.case_ids),
            "failure_modes": list(self.failure_modes),
            "case_count": len(self.results),
            "status_counts": status_counts,
            "negative_control_count": len(self.negative_controls),
            "negative_controls_caught": len(
                tuple(
                    result
                    for result in self.negative_controls
                    if result.passed and result.observed_status is BenchmarkReliabilityStatus.FAILED
                )
            ),
            "failure_modes_caught": caught_modes,
            "results": [result.to_dict() for result in self.results],
            "gate_passed": self.gate_passed,
        }


def load_cases(path: Path) -> Mapping[str, Any]:
    """Load and validate the public synthetic case-pack boundary."""

    fixture = json.loads(path.read_text(encoding="utf-8"))
    if fixture.get("data_class") != "synthetic":
        raise ValueError("benchmark_reliability_requires_synthetic_data")
    if fixture.get("content_boundary") != "metadata_only":
        raise ValueError("benchmark_reliability_requires_metadata_only_content")
    if fixture.get("network") != "disabled":
        raise ValueError("benchmark_reliability_requires_disabled_network")
    if fixture.get("release_authorized") is not False:
        raise ValueError("benchmark_reliability_release_must_remain_blocked")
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
    for case in fixture.get("cases", []):
        if forbidden.intersection(case):
            raise ValueError("benchmark_reliability_content_boundary_violation")
    return fixture


def evaluate_case(case: Mapping[str, Any]) -> BenchmarkReliabilityResult:
    """Compare required and observed identifiers without inspecting raw content."""

    required = set(case.get("required_evidence", ()))
    observed = set(case.get("observed_evidence", ()))
    missing_count = len(required - observed)
    observed_status = (
        BenchmarkReliabilityStatus.COMPLETED
        if not missing_count
        else BenchmarkReliabilityStatus.FAILED
    )
    expected_status = str(case["expected_status"])
    return BenchmarkReliabilityResult(
        case_id=str(case["case_id"]),
        failure_mode=str(case["failure_mode"]),
        control_type=str(case["control_type"]),
        expected_status=expected_status,
        observed_status=observed_status,
        missing_evidence_count=missing_count,
        passed=observed_status.value == expected_status,
        reason_code=(
            "required_evidence_complete"
            if observed_status is BenchmarkReliabilityStatus.COMPLETED
            else "required_evidence_missing"
        ),
    )


def build_report(fixture: Mapping[str, Any]) -> BenchmarkReliabilityReport:
    """Evaluate every declared case and retain only bounded metadata."""

    results = tuple(evaluate_case(case) for case in fixture["cases"])
    return BenchmarkReliabilityReport(
        case_ids=tuple(result.case_id for result in results),
        failure_modes=tuple(str(mode) for mode in fixture["failure_modes"]),
        results=results,
    )
