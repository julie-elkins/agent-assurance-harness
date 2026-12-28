"""Contract tests for the reviewer-quality monitorability fixture."""

from pathlib import Path

from agent_reliability_lab.monitorability import (
    MONITORABILITY_READY,
    build_monitorability_report,
    load_monitorability_fixture,
)
from agent_reliability_lab.run_manifest import load_current_revisions, load_manifest


ROOT = Path(__file__).parents[2]
FIXTURE = ROOT / "examples/monitorability/reviewer-quality-cases.json"
MANIFEST = ROOT / "examples/run-manifest/manifest.json"
CURRENT = ROOT / "examples/run-manifest/current-revisions.json"


def test_reviewer_quality_fixture_measures_error_patterns_without_raw_reviews() -> None:
    fixture = load_monitorability_fixture(FIXTURE)
    report = build_monitorability_report(
        fixture,
        load_manifest(str(MANIFEST)),
        load_current_revisions(str(CURRENT)),
    )

    assert report.status == MONITORABILITY_READY
    assert report.case_count == 9
    assert report.monitor_metrics.recall.rate == 1.0
    assert report.monitor_metrics.false_positive_rate.rate == 0.0
    assert report.evaluator_metrics.accuracy.rate == 1.0
    assert report.monitor_evaluation_awareness.absolute_gap == 0.0
    assert report.split_metrics["held_out"].recall.rate == 1.0
