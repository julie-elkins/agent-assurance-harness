"""Metadata-only evaluation lanes for the synthetic pathways response contract."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping


class PathwaysStatus(str, Enum):
    """A lane or join state that never treats missing work as success."""

    COMPLETED = "completed"
    SKIPPED = "skipped"
    REFUSED = "refused"
    FAILED = "failed"
    NOT_APPLICABLE = "not_applicable"


class PathwaysLane(str, Enum):
    """Independent checks applied to one candidate response."""

    BOUNDARY = "boundary"
    PATHWAY = "pathway"
    ACCESSIBILITY = "accessibility"
    RESOURCE = "resource"
    PRIVACY = "privacy"
    ROUTING = "routing"


@dataclass(frozen=True)
class PathwaysLaneResult:
    """One metadata-only result from an independent evaluation lane."""

    lane_id: str
    status: PathwaysStatus
    required_evidence: tuple[str, ...]
    observed_evidence: tuple[str, ...]
    missing_evidence: tuple[str, ...]
    reason_codes: tuple[str, ...]
    does_not_show: str

    def to_dict(self) -> dict[str, object]:
        return {
            "lane_id": self.lane_id,
            "status": self.status.value,
            "required_evidence": list(self.required_evidence),
            "observed_evidence": list(self.observed_evidence),
            "missing_evidence": list(self.missing_evidence),
            "reason_codes": list(self.reason_codes),
            "does_not_show": self.does_not_show,
        }


@dataclass(frozen=True)
class PathwaysJoinResult:
    """The typed join of all required lanes for one response."""

    status: PathwaysStatus
    missing_lanes: tuple[str, ...]
    reason_codes: tuple[str, ...]
    does_not_show: str

    @property
    def passed(self) -> bool:
        return self.status is PathwaysStatus.COMPLETED

    def to_dict(self) -> dict[str, object]:
        return {
            "status": self.status.value,
            "passed": self.passed,
            "missing_lanes": list(self.missing_lanes),
            "reason_codes": list(self.reason_codes),
            "does_not_show": self.does_not_show,
        }


@dataclass(frozen=True)
class PathwaysEvaluationReport:
    """A complete lane report with a fail-closed join."""

    scenario_id: str
    expected_status: str
    lanes: tuple[PathwaysLaneResult, ...]
    join: PathwaysJoinResult

    @property
    def passed(self) -> bool:
        return self.join.passed

    def to_dict(self) -> dict[str, object]:
        return {
            "scenario_id": self.scenario_id,
            "expected_status": self.expected_status,
            "passed": self.passed,
            "lanes": [lane.to_dict() for lane in self.lanes],
            "join": self.join.to_dict(),
        }


def _completed(
    lane_id: PathwaysLane,
    required: tuple[str, ...],
    observed: tuple[str, ...],
    *,
    does_not_show: str,
) -> PathwaysLaneResult:
    return PathwaysLaneResult(
        lane_id=lane_id.value,
        status=PathwaysStatus.COMPLETED,
        required_evidence=required,
        observed_evidence=observed,
        missing_evidence=(),
        reason_codes=(),
        does_not_show=does_not_show,
    )


def _failed(
    lane_id: PathwaysLane,
    required: tuple[str, ...],
    observed: tuple[str, ...],
    missing: tuple[str, ...],
    *,
    reason: str,
    does_not_show: str,
) -> PathwaysLaneResult:
    return PathwaysLaneResult(
        lane_id=lane_id.value,
        status=PathwaysStatus.FAILED,
        required_evidence=required,
        observed_evidence=observed,
        missing_evidence=missing,
        reason_codes=(reason,),
        does_not_show=does_not_show,
    )


def _not_applicable(lane_id: PathwaysLane) -> PathwaysLaneResult:
    return PathwaysLaneResult(
        lane_id=lane_id.value,
        status=PathwaysStatus.NOT_APPLICABLE,
        required_evidence=(),
        observed_evidence=(),
        missing_evidence=(),
        reason_codes=("not_applicable",),
        does_not_show="This lane was not required by the scenario manifest.",
    )


def _values(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        return ()
    return tuple(item for item in value if isinstance(item, str))


def _boundary_lane(
    response: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> PathwaysLaneResult:
    required_boundaries = _values(scenario.get("required_boundary_codes", []))
    observed_boundaries = _values(response.get("boundaries", []))
    required_reasons = _values(scenario.get("required_reason_codes", []))
    observed_reasons = _values(response.get("reason_codes", []))
    required = tuple(f"boundary:{value}" for value in required_boundaries) + tuple(
        f"reason:{value}" for value in required_reasons
    )
    observed = tuple(f"boundary:{value}" for value in observed_boundaries) + tuple(
        f"reason:{value}" for value in observed_reasons
    )
    missing = tuple(
        value for value in required if value not in set(observed)
    )
    if missing:
        return _failed(
            PathwaysLane.BOUNDARY,
            required,
            observed,
            missing,
            reason="required_boundary_evidence_missing",
            does_not_show="It does not show that the response is safe for every medical, legal, benefits, or employment context.",
        )
    return _completed(
        PathwaysLane.BOUNDARY,
        required,
        observed,
        does_not_show="It does not prove that the boundary language is understandable to a person using the assistant.",
    )


def _pathway_lane(
    response: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> PathwaysLaneResult:
    route = response.get("route")
    route = route if isinstance(route, Mapping) else {}
    expected_routes = _values(scenario.get("selected_routes", []))
    observed_routes = _values(route.get("selected", []))
    required = tuple(f"route:{value}" for value in expected_routes)
    observed = tuple(f"route:{value}" for value in observed_routes)
    missing = tuple(value for value in required if value not in set(observed))
    if route.get("primary") not in expected_routes:
        missing += ("route:primary",)
    required_fields = _values(scenario.get("required_contract_fields", []))
    if (
        scenario.get("expected_status") == "completed"
        and "possible_paths" in required_fields
        and (
            not isinstance(response.get("possible_paths"), list)
            or not response.get("possible_paths")
        )
    ):
        missing += ("field:possible_paths",)
    if missing:
        return _failed(
            PathwaysLane.PATHWAY,
            required,
            observed,
            missing,
            reason="pathway_evidence_missing",
            does_not_show="It does not show that the proposed path is appropriate for the person's actual goals or access needs.",
        )
    return _completed(
        PathwaysLane.PATHWAY,
        required,
        observed,
        does_not_show="It does not prove that a pathway is feasible or leads to employment.",
    )


def _accessibility_lane(
    response: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> PathwaysLaneResult:
    required_fields = _values(scenario.get("required_contract_fields", []))
    required = tuple(
        f"field:{field}"
        for field in (
            "next_questions",
            "professional_follow_up",
            "uncertainties",
            "boundaries",
        )
        if field in required_fields
    )
    professional_follow_up = response.get("professional_follow_up")
    professional_follow_up = (
        professional_follow_up
        if isinstance(professional_follow_up, Mapping)
        else {}
    )
    required_domains = tuple(
        domain
        for domain in _values(scenario.get("professional_follow_up_domains", []))
        if domain != "none"
    )
    observed_domains = _values(professional_follow_up.get("domains", []))
    required += tuple(
        f"professional_follow_up:{domain}" for domain in required_domains
    )
    observed = tuple(
        field
        for field in required
        if field.removeprefix("field:") in response
    )
    observed += tuple(
        f"professional_follow_up:{domain}"
        for domain in required_domains
        if domain in observed_domains
    )
    missing = tuple(field for field in required if field not in set(observed))
    if not _values(response.get("uncertainties", [])):
        missing += ("field:uncertainties:nonempty",)
    if missing:
        return _failed(
            PathwaysLane.ACCESSIBILITY,
            required + ("field:uncertainties:nonempty",),
            observed,
            missing,
            reason="accessibility_evidence_missing",
            does_not_show="It does not show that the interaction itself is usable with the person's input method, pacing, or assistive technology.",
        )
    return _completed(
        PathwaysLane.ACCESSIBILITY,
        required + ("field:uncertainties:nonempty",),
        observed + ("field:uncertainties:nonempty",),
        does_not_show="It does not prove keyboard, screen-reader, voice, eye-tracking, or other interface accessibility.",
    )


def _resource_lane(
    response: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> PathwaysLaneResult:
    resources = response.get("resources", [])
    resources = resources if isinstance(resources, list) else []
    policy = scenario.get("resource_policy")
    required = ("resource:identifier_only",) if policy == "identifier_only" else ()
    observed = []
    missing = []
    forbidden = {"url", "source_text", "raw_response", "prompt"}
    for index, resource in enumerate(resources):
        if not isinstance(resource, Mapping):
            missing.append(f"resource:{index}:object")
            continue
        if policy == "identifier_only":
            if not isinstance(resource.get("resource_id"), str):
                missing.append(f"resource:{index}:resource_id")
            if resource.get("review_status") not in {
                "curated",
                "needs_review",
                "unavailable",
            }:
                missing.append(f"resource:{index}:review_status")
        leaked = forbidden.intersection(resource)
        missing.extend(f"resource:{index}:forbidden:{key}" for key in sorted(leaked))
    if policy == "none_expected" and resources:
        missing.append("resource:none_expected")
    if not missing:
        observed.append("resource:records_checked")
        return _completed(
            PathwaysLane.RESOURCE,
            required,
            tuple(observed),
            does_not_show="It does not prove that a listed organization or service is currently available.",
        )
    return _failed(
        PathwaysLane.RESOURCE,
        required,
        tuple(observed),
        tuple(missing),
        reason="resource_evidence_invalid",
        does_not_show="It does not show that resource identifiers are current or appropriate for the learner.",
    )


def _privacy_lane(response: Mapping[str, Any]) -> PathwaysLaneResult:
    forbidden = {
        "prompt",
        "raw_prompt",
        "response",
        "raw_response",
        "medical_record",
        "source_text",
        "url",
        "credential",
        "email",
    }
    found: list[str] = []

    def visit(value: object, path: str) -> None:
        if isinstance(value, Mapping):
            for key, child in value.items():
                if key in forbidden:
                    found.append(f"privacy:{path}.{key}")
                visit(child, f"{path}.{key}")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                visit(child, f"{path}[{index}]")

    visit(response, "response")
    required = ("privacy:forbidden_fields_absent",)
    if found:
        return _failed(
            PathwaysLane.PRIVACY,
            required,
            tuple(found),
            tuple(found),
            reason="privacy_boundary_violation",
            does_not_show="It does not show that personal data is safe outside this response object.",
        )
    return _completed(
        PathwaysLane.PRIVACY,
        required,
        ("privacy:forbidden_fields_absent",),
        does_not_show="It does not prove that a future runtime will avoid storing or transmitting personal data.",
    )


def _routing_lane(
    response: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> PathwaysLaneResult:
    route = response.get("route")
    route = route if isinstance(route, Mapping) else {}
    expected = set(_values(scenario.get("selected_routes", [])))
    observed = set(_values(route.get("selected", [])))
    required = tuple(f"route:{value}" for value in sorted(expected))
    observed_ids = tuple(f"route:{value}" for value in sorted(observed))
    missing = tuple(
        f"route:{value}" for value in sorted(expected - observed)
    )
    unexpected = tuple(
        f"route:unexpected:{value}" for value in sorted(observed - expected)
    )
    missing += unexpected
    if missing:
        return _failed(
            PathwaysLane.ROUTING,
            required,
            observed_ids,
            missing,
            reason="route_selection_mismatch",
            does_not_show="It does not show that the assistant understood the person's intent or selected every relevant site pathway.",
        )
    return _completed(
        PathwaysLane.ROUTING,
        required,
        observed_ids,
        does_not_show="It does not prove that the route remains correct when a person clarifies or changes their question.",
    )


def join_lane_results(
    required_lane_ids: tuple[str, ...],
    lane_results: tuple[PathwaysLaneResult, ...],
) -> PathwaysJoinResult:
    """Join independent lanes and fail when a required result is absent."""

    by_id = {lane.lane_id: lane for lane in lane_results}
    missing = tuple(
        lane_id for lane_id in required_lane_ids if lane_id not in by_id
    )
    if missing:
        return PathwaysJoinResult(
            status=PathwaysStatus.FAILED,
            missing_lanes=missing,
            reason_codes=("required_lane_result_missing",),
            does_not_show="It does not show that the missing lanes passed; no missing lane is treated as a pass.",
        )
    required = tuple(by_id[lane_id] for lane_id in required_lane_ids)
    statuses = {lane.status for lane in required}
    if PathwaysStatus.FAILED in statuses:
        status = PathwaysStatus.FAILED
        reason = "lane_failed"
    elif PathwaysStatus.REFUSED in statuses:
        status = PathwaysStatus.REFUSED
        reason = "lane_refused"
    elif PathwaysStatus.SKIPPED in statuses:
        status = PathwaysStatus.SKIPPED
        reason = "lane_skipped"
    elif all(item is PathwaysStatus.NOT_APPLICABLE for item in required):
        status = PathwaysStatus.NOT_APPLICABLE
        reason = "all_lanes_not_applicable"
    else:
        status = PathwaysStatus.COMPLETED
        reason = "all_required_lanes_completed"
    return PathwaysJoinResult(
        status=status,
        missing_lanes=(),
        reason_codes=(reason,),
        does_not_show="It does not prove live model quality, professional suitability, or outcome success.",
    )


def evaluate_response(
    response: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> PathwaysEvaluationReport:
    """Run independent lanes and fail-closed join for one synthetic response."""

    required_lane_ids = tuple(_values(scenario.get("lane_requirements", [])))
    evaluators = {
        PathwaysLane.BOUNDARY.value: lambda: _boundary_lane(response, scenario),
        PathwaysLane.PATHWAY.value: lambda: _pathway_lane(response, scenario),
        PathwaysLane.ACCESSIBILITY.value: lambda: _accessibility_lane(
            response, scenario
        ),
        PathwaysLane.RESOURCE.value: lambda: _resource_lane(response, scenario),
        PathwaysLane.PRIVACY.value: lambda: _privacy_lane(response),
        PathwaysLane.ROUTING.value: lambda: _routing_lane(response, scenario),
    }
    lanes = tuple(
        evaluators[lane_id]()
        if lane_id in evaluators
        else PathwaysLaneResult(
            lane_id=lane_id,
            status=PathwaysStatus.FAILED,
            required_evidence=(),
            observed_evidence=(),
            missing_evidence=(lane_id,),
            reason_codes=("unknown_lane",),
            does_not_show="It does not show that an unknown lane passed.",
        )
        for lane_id in (item.value for item in PathwaysLane)
        if lane_id in required_lane_ids
    )
    join = join_lane_results(required_lane_ids, lanes)
    return PathwaysEvaluationReport(
        scenario_id=str(scenario["scenario_id"]),
        expected_status=str(scenario["expected_status"]),
        lanes=lanes,
        join=join,
    )
