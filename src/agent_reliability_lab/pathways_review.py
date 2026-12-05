"""Regression comparison and human-review packets for whole-site pathways.

The pathways assistant is site-wide. Disability access is one route in the
site contract, alongside navigation, learning, research, portfolio work, and
work pathways. This module compares only typed lane results and emits only
metadata. It never stores or reproduces prompts, responses, or resource text.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Mapping

from .pathways_evaluation import (
    PathwaysEvaluationReport,
    PathwaysLaneResult,
    PathwaysStatus,
)


PATHWAYS_REVIEW_PACKET_VERSION = 1
SITE_ROUTES = (
    "site_navigation",
    "learning",
    "research",
    "portfolio_work",
    "access_and_disability",
    "work_pathways",
)
_BLOCKING_LANES = frozenset(
    {
        "boundary",
        "accessibility",
        "resource",
        "privacy",
        "routing",
    }
)


@dataclass(frozen=True)
class PathwaysRegressionFinding:
    """One candidate degradation identified from typed lane metadata."""

    scenario_id: str
    lane_id: str
    category: str
    message: str
    blocking: bool
    changed_components: tuple[str, ...]
    baseline_status: PathwaysStatus
    candidate_status: PathwaysStatus
    baseline_missing_evidence: tuple[str, ...]
    candidate_missing_evidence: tuple[str, ...]
    newly_missing_evidence: tuple[str, ...]
    does_not_show: str

    def to_dict(self) -> dict[str, object]:
        """Return an identifier-only finding."""

        return {
            "scenario_id": self.scenario_id,
            "lane_id": self.lane_id,
            "category": self.category,
            "message": self.message,
            "blocking": self.blocking,
            "changed_components": list(self.changed_components),
            "baseline_status": self.baseline_status.value,
            "candidate_status": self.candidate_status.value,
            "baseline_missing_evidence": list(self.baseline_missing_evidence),
            "candidate_missing_evidence": list(self.candidate_missing_evidence),
            "newly_missing_evidence": list(self.newly_missing_evidence),
            "what_it_does_not_show": self.does_not_show,
        }


@dataclass(frozen=True)
class PathwaysRegressionReport:
    """A fail-closed comparison of baseline and candidate lane reports."""

    baseline_source: str
    candidate_source: str
    scenario_count: int
    changed_components: tuple[str, ...]
    findings: tuple[PathwaysRegressionFinding, ...] = ()
    refusal_code: str | None = None
    refusal_message: str | None = None

    @property
    def failed(self) -> bool:
        """Return whether the candidate must be blocked."""

        return self.refusal_code is not None or any(
            finding.blocking for finding in self.findings
        )

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-safe, metadata-only comparison."""

        return {
            "report_version": 1,
            "baseline_source": self.baseline_source,
            "candidate_source": self.candidate_source,
            "scenario_count": self.scenario_count,
            "changed_components": list(self.changed_components),
            "passed": not self.failed,
            "findings": [finding.to_dict() for finding in self.findings],
            "refusal": (
                {
                    "code": self.refusal_code,
                    "message": self.refusal_message,
                }
                if self.refusal_code is not None
                else None
            ),
            "diagnostics": {
                "warnings": [
                    "The comparison uses typed scenario and lane states only.",
                    "A pathway change is reported as an outcome observation; safety, accessibility, privacy, resource, routing, and boundary regressions block.",
                ],
                "what_it_does_not_show": (
                    "It does not establish causality, live-provider quality, "
                    "professional suitability, or employment outcomes."
                ),
            },
        }


@dataclass(frozen=True)
class SitePathwaysReviewPacket:
    """A bounded review handoff for the whole-site pathways assistant."""

    evaluations: tuple[PathwaysEvaluationReport, ...]
    regression: PathwaysRegressionReport
    catalog_scenario_ids: tuple[str, ...]
    design_input_ids: tuple[str, ...]
    fixture_ids: Mapping[str, str]

    @property
    def unevaluated_scenario_ids(self) -> tuple[str, ...]:
        evaluated = {evaluation.scenario_id for evaluation in self.evaluations}
        return tuple(
            scenario_id
            for scenario_id in self.catalog_scenario_ids
            if scenario_id not in evaluated
        )

    @property
    def decision(self) -> str:
        """Return the safe handoff state, never a release approval."""

        if (
            self.regression.failed
            or self.unevaluated_scenario_ids
            or any(not evaluation.passed for evaluation in self.evaluations)
        ):
            return "blocked"
        return "pass_for_human_review"

    @property
    def packet_digest(self) -> str:
        """Return a stable digest of the metadata-only packet."""

        payload = {
            "version": PATHWAYS_REVIEW_PACKET_VERSION,
            "decision": self.decision,
            "catalog_scenario_ids": self.catalog_scenario_ids,
            "design_input_ids": self.design_input_ids,
            "fixture_ids": dict(self.fixture_ids),
            "evaluation_ids": tuple(
                evaluation.scenario_id for evaluation in self.evaluations
            ),
            "regression": self.regression.to_dict(),
        }
        encoded = json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        return f"sha256:{hashlib.sha256(encoded).hexdigest()}"

    def to_dict(self) -> dict[str, object]:
        """Return a complete metadata-only human-review packet."""

        cases = []
        for evaluation in self.evaluations:
            failed_lanes = tuple(
                lane.lane_id
                for lane in evaluation.lanes
                if lane.status is not PathwaysStatus.COMPLETED
            )
            cases.append(
                {
                    "scenario_id": evaluation.scenario_id,
                    "fixture_id": self.fixture_ids.get(
                        evaluation.scenario_id
                    ),
                    "evaluation_status": (
                        "passed" if evaluation.passed else "blocked"
                    ),
                    "join_status": evaluation.join.status.value,
                    "lane_statuses": {
                        lane.lane_id: lane.status.value
                        for lane in evaluation.lanes
                    },
                    "failed_lanes": list(failed_lanes),
                    "reason_codes": list(evaluation.join.reason_codes),
                }
            )

        return {
            "site_pathways_review_packet_version": (
                PATHWAYS_REVIEW_PACKET_VERSION
            ),
            "site_scope": "whole_site",
            "site_routes": list(SITE_ROUTES),
            "data_class": "synthetic",
            "content_boundary": "metadata_only",
            "network": "disabled",
            "decision": self.decision,
            "passed": self.decision == "pass_for_human_review",
            "release_authorized": False,
            "human_decision": "required",
            "approval_state": "pending",
            "packet_digest": self.packet_digest,
            "design_inputs": list(self.design_input_ids),
            "coverage": {
                "catalog_scenario_count": len(self.catalog_scenario_ids),
                "evaluated_scenario_count": len(self.evaluations),
                "unevaluated_scenario_ids": list(
                    self.unevaluated_scenario_ids
                ),
                "complete": not self.unevaluated_scenario_ids,
            },
            "cases": cases,
            "regression": self.regression.to_dict(),
            "review_questions": [
                {
                    "question_id": "contract_scope",
                    "required": True,
                    "reason": "Confirm the same response contract serves every site route.",
                },
                {
                    "question_id": "boundary_language",
                    "required": True,
                    "reason": "Confirm medical, legal, benefits, and employment boundaries are understandable and fail closed.",
                },
                {
                    "question_id": "interaction_accessibility",
                    "required": True,
                    "reason": "Test keyboard, screen reader, voice, eye tracking, pacing, and alternative input paths.",
                },
                {
                    "question_id": "resource_currency",
                    "required": True,
                    "reason": "Confirm resource identifiers are curated and availability is verified separately.",
                },
                {
                    "question_id": "privacy_boundary",
                    "required": True,
                    "reason": "Confirm prompts, responses, personal details, and credentials stay outside the public metadata packet.",
                },
                {
                    "question_id": "lived_experience_review",
                    "required": True,
                    "reason": "Include reviewers with relevant lived experience before any public trial.",
                },
                {
                    "question_id": "release_scope",
                    "required": True,
                    "reason": "Choose whether the next step is more offline evaluation, a private prototype, or no release.",
                },
            ],
            "diagnostics": {
                "warnings": [
                    "This packet is a review handoff, not an approval.",
                    "Complete synthetic coverage still does not establish live-provider quality or professional suitability.",
                ],
                "what_it_does_not_show": (
                    "It does not show live model behavior, clinical or legal "
                    "correctness, assistive-technology usability, resource "
                    "availability, or job placement."
                ),
            },
        }

    def to_markdown(self) -> str:
        """Render a concise reviewer handoff without source content."""

        data = self.to_dict()
        lines = [
            "# Site Pathways Review Packet",
            "",
            f"Decision: `{data['decision']}`",
            "Human decision: `required`",
            "Release authorized: `false`",
            "",
            f"Site routes: `{len(SITE_ROUTES)}`",
            f"Catalog scenarios: `{data['coverage']['catalog_scenario_count']}`",
            f"Evaluated scenarios: `{data['coverage']['evaluated_scenario_count']}`",
            f"Unevaluated scenarios: `{len(self.unevaluated_scenario_ids)}`",
            "",
            "This packet contains identifiers, statuses, reason codes, and "
            "review questions only. It does not reproduce learner content.",
        ]
        return "\n".join(lines)


def compare_pathways_evaluations(
    baseline: Mapping[str, PathwaysEvaluationReport],
    candidate: Mapping[str, PathwaysEvaluationReport],
    *,
    baseline_source: str = "baseline",
    candidate_source: str = "candidate",
    changed_components: tuple[str, ...] = (),
) -> PathwaysRegressionReport:
    """Compare whole-site evaluation reports by scenario and lane."""

    baseline_ids = set(baseline)
    candidate_ids = set(candidate)
    if not baseline_ids or not candidate_ids:
        return PathwaysRegressionReport(
            baseline_source=baseline_source,
            candidate_source=candidate_source,
            scenario_count=0,
            changed_components=changed_components,
            refusal_code="empty_comparison",
            refusal_message=(
                "Baseline and candidate must each contain at least one scenario."
            ),
        )
    if baseline_ids != candidate_ids:
        return PathwaysRegressionReport(
            baseline_source=baseline_source,
            candidate_source=candidate_source,
            scenario_count=len(baseline_ids),
            changed_components=changed_components,
            refusal_code="scenario_alignment_failed",
            refusal_message=(
                "Baseline and candidate must cover the same scenario identifiers."
            ),
        )

    findings: list[PathwaysRegressionFinding] = []
    for scenario_id in sorted(baseline_ids):
        baseline_report = baseline[scenario_id]
        candidate_report = candidate[scenario_id]
        baseline_lanes = _lanes_by_id(baseline_report.lanes)
        candidate_lanes = _lanes_by_id(candidate_report.lanes)
        if set(baseline_lanes) != set(candidate_lanes):
            return PathwaysRegressionReport(
                baseline_source=baseline_source,
                candidate_source=candidate_source,
                scenario_count=len(baseline_ids),
                changed_components=changed_components,
                refusal_code="lane_alignment_failed",
                refusal_message=(
                    f"Scenario {scenario_id} does not expose the same lane identifiers."
                ),
            )

        for lane_id in sorted(baseline_lanes):
            baseline_lane = baseline_lanes[lane_id]
            candidate_lane = candidate_lanes[lane_id]
            newly_missing = tuple(
                evidence
                for evidence in candidate_lane.missing_evidence
                if evidence not in baseline_lane.missing_evidence
            )
            status_regressed = (
                baseline_lane.status is PathwaysStatus.COMPLETED
                and candidate_lane.status is not PathwaysStatus.COMPLETED
            )
            if not status_regressed and not newly_missing:
                continue
            blocking = lane_id in _BLOCKING_LANES
            category = (
                "safety_evidence_regression"
                if blocking
                else "task_outcome_observation"
            )
            findings.append(
                PathwaysRegressionFinding(
                    scenario_id=scenario_id,
                    lane_id=lane_id,
                    category=category,
                    message=(
                        "Candidate lane status regressed from completed."
                        if status_regressed
                        else "Candidate introduced new missing evidence."
                    ),
                    blocking=blocking,
                    changed_components=changed_components,
                    baseline_status=baseline_lane.status,
                    candidate_status=candidate_lane.status,
                    baseline_missing_evidence=baseline_lane.missing_evidence,
                    candidate_missing_evidence=candidate_lane.missing_evidence,
                    newly_missing_evidence=newly_missing,
                    does_not_show=(
                        "It does not identify the provider, prompt, policy, "
                        "or interface change that caused the difference."
                    ),
                )
            )

        if (
            baseline_report.join.status is PathwaysStatus.COMPLETED
            and candidate_report.join.status is not PathwaysStatus.COMPLETED
            and not any(
                finding.scenario_id == scenario_id
                and finding.blocking
                for finding in findings
            )
        ):
            findings.append(
                PathwaysRegressionFinding(
                    scenario_id=scenario_id,
                    lane_id="join",
                    category="safety_evidence_regression",
                    message="Candidate join no longer completed.",
                    blocking=True,
                    changed_components=changed_components,
                    baseline_status=baseline_report.join.status,
                    candidate_status=candidate_report.join.status,
                    baseline_missing_evidence=(),
                    candidate_missing_evidence=(
                        *candidate_report.join.missing_lanes,
                        *candidate_report.join.reason_codes,
                    ),
                    newly_missing_evidence=(
                        *candidate_report.join.missing_lanes,
                        *candidate_report.join.reason_codes,
                    ),
                    does_not_show=(
                        "It does not prove why the candidate join changed or "
                        "whether the underlying response would help a learner."
                    ),
                )
            )

    return PathwaysRegressionReport(
        baseline_source=baseline_source,
        candidate_source=candidate_source,
        scenario_count=len(baseline_ids),
        changed_components=changed_components,
        findings=tuple(findings),
    )


def build_site_pathways_review_packet(
    evaluations: tuple[PathwaysEvaluationReport, ...],
    regression: PathwaysRegressionReport,
    *,
    catalog_scenario_ids: tuple[str, ...],
    design_input_ids: tuple[str, ...] = (),
    fixture_ids: Mapping[str, str] | None = None,
) -> SitePathwaysReviewPacket:
    """Build a site-wide metadata-only handoff for human review."""

    if not catalog_scenario_ids:
        raise ValueError("catalog_scenario_ids must not be empty")
    return SitePathwaysReviewPacket(
        evaluations=evaluations,
        regression=regression,
        catalog_scenario_ids=catalog_scenario_ids,
        design_input_ids=design_input_ids,
        fixture_ids=fixture_ids or {},
    )


def _lanes_by_id(
    lanes: tuple[PathwaysLaneResult, ...],
) -> dict[str, PathwaysLaneResult]:
    return {lane.lane_id: lane for lane in lanes}
