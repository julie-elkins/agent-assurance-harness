"""Report changes to the harness's protected boundary files.

This is tamper evidence, not tamper prevention.  It compares an allow-listed
set of guard, adapter, policy, and workflow files with a caller-supplied
trusted Git revision and the current working tree.  It emits paths, hashes,
and change classes only; it never reads those files into the report.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
_REVISION = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_./@-]*$")

DEFAULT_PROTECTED_PATHS = (
    "src/agent_reliability_lab/gate.py",
    "src/agent_reliability_lab/recorder.py",
    "src/agent_reliability_lab/external.py",
    "src/agent_reliability_lab/live.py",
    "src/agent_reliability_lab/mcp_server.py",
    "src/agent_reliability_lab/providers.py",
    "tools/check_repository_boundaries.py",
    "tools/audit_dependencies.py",
    "tools/tamper_evidence_report.py",
    ".github/workflows/reliability.yml",
    "AGENTS.md",
    "pyproject.toml",
)


def _git(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def _validate_revision(revision: str) -> str:
    if not revision or _REVISION.fullmatch(revision) is None:
        raise ValueError("trusted revision must be a simple Git revision identifier")
    return revision


def _blob_hash(root: Path, revision: str, relative_path: str) -> str | None:
    result = subprocess.run(
        ["git", "rev-parse", "--verify", f"{revision}:{relative_path}"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _working_tree_hash(root: Path, relative_path: str) -> str | None:
    path = root / relative_path
    if not path.is_file():
        return None
    result = subprocess.run(
        ["git", "hash-object", "--no-filters", "--", relative_path],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def build_report(
    root: Path,
    trusted_revision: str,
    protected_paths: tuple[str, ...] = DEFAULT_PROTECTED_PATHS,
) -> dict[str, object]:
    """Return metadata-only protected-boundary comparison data."""

    trusted_revision = _validate_revision(trusted_revision)
    head_revision = _git(root, "rev-parse", "HEAD")
    findings: list[dict[str, object]] = []

    for relative_path in protected_paths:
        path = Path(relative_path)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"protected path must remain relative: {relative_path}")

        trusted_hash = _blob_hash(root, trusted_revision, relative_path)
        head_hash = _blob_hash(root, head_revision, relative_path)
        current_hash = _working_tree_hash(root, relative_path)

        if trusted_hash is None:
            findings.append(
                {
                    "kind": "trusted_path_missing",
                    "path": relative_path,
                    "trusted_hash": None,
                    "head_hash": head_hash,
                    "current_hash": current_hash,
                }
            )
        elif head_hash != trusted_hash:
            findings.append(
                {
                    "kind": "committed_change",
                    "path": relative_path,
                    "trusted_hash": trusted_hash,
                    "head_hash": head_hash,
                    "current_hash": current_hash,
                }
            )

        if current_hash != head_hash:
            findings.append(
                {
                    "kind": "working_tree_change",
                    "path": relative_path,
                    "trusted_hash": trusted_hash,
                    "head_hash": head_hash,
                    "current_hash": current_hash,
                }
            )

    return {
        "report_version": 1,
        "trusted_revision": trusted_revision,
        "head_revision": head_revision,
        "protected_paths": list(protected_paths),
        "findings": findings,
        "clean": not findings,
        "diagnostics": {
            "what_it_does_not_show": (
                "It does not identify the responsible agent or process, prove that the "
                "trusted revision is trustworthy, detect changes outside the allow-list, "
                "or prevent a process with host permissions from rewriting the repository."
            ),
            "next_step": (
                "Investigate every finding against Git, CI, process, filesystem, and "
                "credential audit records before accepting the run."
            ),
        },
    }


def _markdown(report: dict[str, object]) -> str:
    findings = report["findings"]
    status = "CLEAN" if report["clean"] else "FINDINGS"
    lines = [
        "# Protected-boundary tamper evidence",
        "",
        f"- **Result:** {status}",
        f"- **Trusted revision:** `{report['trusted_revision']}`",
        f"- **Checked revision:** `{report['head_revision']}`",
        f"- **Protected paths:** {len(report['protected_paths'])}",
        "",
    ]
    if findings:
        lines.extend(["## Findings", ""])
        for finding in findings:
            lines.append(
                f"- `{finding['kind']}` — `{finding['path']}` "
                f"(trusted `{finding['trusted_hash']}`, head `{finding['head_hash']}`, "
                f"working tree `{finding['current_hash']}`)"
            )
        lines.append("")
    lines.extend(
        [
            "## Limitation",
            "",
            str(report["diagnostics"]["what_it_does_not_show"]),
            "",
            str(report["diagnostics"]["next_step"]),
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Report changes to protected harness boundary files."
    )
    parser.add_argument(
        "--trusted-revision",
        required=True,
        help="Trusted Git revision supplied by an external review or CI boundary.",
    )
    parser.add_argument(
        "--protected-path",
        action="append",
        dest="protected_paths",
        help="Relative protected path; repeat to override the default allow-list.",
    )
    parser.add_argument("--output", type=Path, help="Write the JSON report to this path.")
    parser.add_argument("--markdown", action="store_true", help="Print a Markdown summary.")
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Exit 1 when the comparison reports a finding.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = build_report(
            ROOT,
            args.trusted_revision,
            tuple(args.protected_paths or DEFAULT_PROTECTED_PATHS),
        )
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        print(f"tamper evidence refused: {error}", file=sys.stderr)
        return 2

    encoded = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        output_text = _markdown(report) if args.markdown else encoded
        args.output.write_text(output_text, encoding="utf-8")
    status = "CLEAN" if report["clean"] else "FINDINGS"
    print(
        "Protected-boundary tamper evidence: "
        f"{status}; {len(report['findings'])} finding(s)."
    )
    return 1 if args.fail_on_findings and not report["clean"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
