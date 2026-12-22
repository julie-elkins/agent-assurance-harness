import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from tools.tamper_evidence_report import build_report


def _commit(root, message):
    subprocess.run(["git", "add", "guard.py"], cwd=root, check=True)
    subprocess.run(
        ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test", "commit", "-m", message],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _repo(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "guard.py").write_text("safe\n", encoding="utf-8")
    return _commit(tmp_path, "baseline")


def test_tamper_report_identifies_uncommitted_boundary_change(tmp_path):
    trusted = _repo(tmp_path)
    (tmp_path / "guard.py").write_text("changed\n", encoding="utf-8")

    report = build_report(tmp_path, trusted, ("guard.py",))

    assert report["clean"] is False
    assert report["findings"][0]["kind"] == "working_tree_change"
    assert report["findings"][0]["path"] == "guard.py"


def test_tamper_report_identifies_committed_boundary_change(tmp_path):
    trusted = _repo(tmp_path)
    (tmp_path / "guard.py").write_text("changed\n", encoding="utf-8")
    _commit(tmp_path, "changed boundary")

    report = build_report(tmp_path, trusted, ("guard.py",))

    assert report["clean"] is False
    assert report["findings"][0]["kind"] == "committed_change"
    assert report["findings"][0]["current_hash"] == report["findings"][0]["head_hash"]


def test_tamper_report_is_clean_when_trusted_and_working_tree_match(tmp_path):
    trusted = _repo(tmp_path)

    report = build_report(tmp_path, trusted, ("guard.py",))

    assert report["clean"] is True
    assert report["findings"] == []
