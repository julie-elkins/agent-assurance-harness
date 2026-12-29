"""Generate the metadata-only Benchmark Reliability Lab report."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tomllib
from pathlib import Path

from agent_reliability_lab.benchmark_reliability import build_report, load_cases


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / "examples" / "benchmark-reliability" / "cases.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate the synthetic Benchmark Reliability Lab case pack."
    )
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--fail-on-findings", action="store_true")
    args = parser.parse_args(argv)

    fixture = load_cases(args.cases)
    benchmark = build_report(fixture)
    benchmark_dict = benchmark.to_dict()
    report = {
        "report_version": 1,
        "package": "agent-reliability-lab",
        "package_version": _package_version(),
        "git_commit": _git_commit(),
        "case_pack_sha256": _sha256(args.cases),
        "benchmark": benchmark_dict,
        "benchmark_sha256": _json_sha256(benchmark_dict),
    }
    serialized = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized, encoding="utf-8")
    print(serialized, end="")
    return 1 if args.fail_on_findings and not benchmark.gate_passed else 0


def _package_version() -> str:
    with (ROOT / "pyproject.toml").open("rb") as stream:
        return tomllib.load(stream)["project"]["version"]


def _git_commit() -> str:
    return _run(["git", "rev-parse", "HEAD"]).strip()


def _run(command: list[str]) -> str:
    return subprocess.run(
        command,
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _json_sha256(value: dict[str, object]) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


if __name__ == "__main__":
    raise SystemExit(main())
