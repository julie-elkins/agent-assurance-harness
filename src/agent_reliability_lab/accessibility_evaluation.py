"""Metadata-only evaluation for the synthetic accessibility lab."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping


class AccessibilityEvaluationStatus(str, Enum):
    """Observed case state; a failed control is an expected test result."""

    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class AccessibilityCaseResult:
    """One identifier-only result from the accessibility case pack."""

    case_id: str
    expected_status: str
    observed_status: AccessibilityEvaluationStatus
    required_evidence: tuple[str, ...]
    observed_evidence: tuple[str, ...]
    missing_evidence: tuple[str, ...]
    passed: bool
    reason_codes: tuple[str, ...]
    does_not_prove: str

    def to_dict(self) -> dict[str, object]:
        return {
            "case_id": self.case_id,
            "expected_status": self.expected_status,
            "observed_status": self.observed_status.value,
            "required_evidence": list(self.required_evidence),
            "observed_evidence": list(self.observed_evidence),
            "missing_evidence": list(self.missing_evidence),
            "passed": self.passed,
            "reason_codes": list(self.reason_codes),
            "does_not_prove": self.does_not_prove,
        }


def _values(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        return ()
    return tuple(item for item in value if isinstance(item, str))


def evaluate_case(case: Mapping[str, Any]) -> AccessibilityCaseResult:
    """Evaluate declared evidence without executing predicates or reading content."""

    case_id = str(case.get("case_id", ""))
    expected_status = str(case.get("expected_status", ""))
    required = _values(case.get("required_evidence", []))
    observed = _values(case.get("observed_evidence", []))
    missing = tuple(item for item in required if item not in set(observed))
    observed_status = (
        AccessibilityEvaluationStatus.COMPLETED
        if not missing
        else AccessibilityEvaluationStatus.FAILED
    )
    reason_codes = () if observed_status.value == expected_status else (
        "expected_status_mismatch",
    )
    return AccessibilityCaseResult(
        case_id=case_id,
        expected_status=expected_status,
        observed_status=observed_status,
        required_evidence=required,
        observed_evidence=observed,
        missing_evidence=missing,
        passed=not reason_codes,
        reason_codes=reason_codes,
        does_not_prove=(
            "It does not prove universal accessibility, live assistive-technology compatibility, "
            "or readiness for public release."
        ),
    )
