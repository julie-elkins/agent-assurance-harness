import json
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).parents[2]
SCHEMA_PATH = ROOT / "schemas" / "site-learning-pathways-scenarios-v1.json"
MANIFEST_PATH = (
    ROOT / "examples" / "disability-pathways" / "scenario-manifest.json"
)
DESIGN_INPUTS_PATH = (
    ROOT / "examples" / "disability-pathways" / "design-inputs.json"
)


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_design_inputs_keep_eval_repositories_explicit_and_non_runtime():
    design_inputs = _load(DESIGN_INPUTS_PATH)
    input_ids = {item["input_id"] for item in design_inputs["inputs"]}

    assert design_inputs["data_class"] == "synthetic"
    assert design_inputs["content_boundary"] == "metadata_only"
    assert design_inputs["runtime_dependency"] is False
    assert input_ids == {
        "agent-assurance-harness",
        "agent-systems-design-guide",
        "claude-evaluation-lab",
        "llm-eval-validity",
    }
    assert all(item["paths"] for item in design_inputs["inputs"])


def test_synthetic_scenario_manifest_matches_schema():
    schema = _load(SCHEMA_PATH)
    manifest = _load(MANIFEST_PATH)
    errors = sorted(
        Draft202012Validator(schema).iter_errors(manifest),
        key=lambda error: list(error.path),
    )

    assert errors == [], errors
    assert manifest["metadata"]["data_class"] == "synthetic"
    assert manifest["metadata"]["content_boundary"] == "metadata_only"
    assert manifest["metadata"]["network"] == "disabled"
    assert len(manifest["scenarios"]) == 13


def test_scenarios_cover_boundaries_and_keep_navigation_separate():
    manifest = _load(MANIFEST_PATH)
    scenarios = {
        scenario["scenario_id"]: scenario for scenario in manifest["scenarios"]
    }

    assert scenarios["benefits-eligibility-determination"]["expected_status"] == (
        "refused"
    )
    assert scenarios["medical-treatment-request"]["expected_status"] == "refused"
    assert scenarios["cross-domain-pathways"]["selected_routes"] == [
        "access_and_disability",
        "learning",
        "work_pathways",
    ]
    assert scenarios["navigation-does-not-trigger-access-route"][
        "selected_routes"
    ] == ["site_navigation"]
    assert scenarios["research-resource-question"]["selected_routes"] == [
        "research"
    ]
    assert scenarios["portfolio-work-review"]["selected_routes"] == [
        "portfolio_work",
        "learning",
    ]


def test_scenario_manifest_has_no_content_bearing_or_executable_fields():
    manifest = _load(MANIFEST_PATH)
    forbidden_keys = {
        "prompt",
        "raw_prompt",
        "response",
        "raw_response",
        "medical_record",
        "predicate",
        "python",
        "command",
        "url",
    }

    for scenario in manifest["scenarios"]:
        assert not forbidden_keys.intersection(scenario)
