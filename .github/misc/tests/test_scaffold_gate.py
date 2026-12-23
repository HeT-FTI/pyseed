"""Regression tests for scaffold upstream resolution."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest


def test_fetch_upstream_falls_back_to_default_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import scaffold_gate

    monkeypatch.setattr(scaffold_gate, "BASELINE", tmp_path / "baseline")
    monkeypatch.delenv("SCAFFOLD_SOURCE", raising=False)
    calls: list[list[str]] = []

    def fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(cmd)
        dest = Path(cmd[-1])
        if "--branch" in cmd:
            return subprocess.CompletedProcess(cmd, 128, "", "tag missing")
        dest.mkdir(parents=True, exist_ok=True)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(scaffold_gate.subprocess, "run", fake_run)
    upstream = scaffold_gate.fetch_upstream("1.2.3", "owner/template")
    assert upstream.is_dir()
    assert calls[0][calls[0].index("--branch") + 1] == "v1.2.3"
    assert "--branch" not in calls[1]
    assert "default branch" in capsys.readouterr().err
