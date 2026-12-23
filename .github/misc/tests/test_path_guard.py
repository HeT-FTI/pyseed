"""Regression tests for path confinement and checksum-pinned CI tooling."""

from __future__ import annotations

import hashlib
import io
import sys
import tarfile
from pathlib import Path

import pytest

MISC = Path(__file__).resolve().parents[1]
if str(MISC) not in sys.path:
    sys.path.insert(0, str(MISC))


def test_confine_path_rejects_escape_and_keeps_children(tmp_path: Path) -> None:
    import path_guard

    base = tmp_path / "base"
    base.mkdir()
    child = base / "nested" / "file.txt"
    assert path_guard.confine_path(child, base) == child.resolve()
    with pytest.raises(path_guard.UnsafePathError):
        path_guard.confine_path(tmp_path / "outside.txt", base)
    with pytest.raises(path_guard.UnsafePathError):
        path_guard.confine_path(base / ".." / "outside.txt", base)


def test_confine_repo_and_github_paths_use_expected_roots(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import path_guard

    monkeypatch.setattr(path_guard, "REPO_ROOT", tmp_path)
    assert path_guard.confine_repo_path("build/report.json") == (tmp_path / "build/report.json").resolve()
    with pytest.raises(path_guard.UnsafePathError):
        path_guard.confine_repo_path("../escape.json")

    runner_temp = tmp_path / "runner"
    runner_temp.mkdir()
    system_temp = tmp_path / "system-temp"
    system_temp.mkdir()
    monkeypatch.setattr(path_guard, "RUNNER_TEMP_ROOT", runner_temp)
    monkeypatch.setattr(path_guard, "SYSTEM_TEMP_ROOT", system_temp)
    event = runner_temp / "event.json"
    assert path_guard.confine_github_file_path(event) == event.resolve()
    pytest_output = system_temp / "pytest-of-runner" / "gh-output"
    assert path_guard.confine_github_file_path(pytest_output) == pytest_output.resolve()
    with pytest.raises(path_guard.UnsafePathError):
        path_guard.confine_github_file_path(tmp_path / "outside.json")


def _actionlint_archive() -> tuple[bytes, bytes]:
    payload = b"#!/bin/sh\necho actionlint\n"
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        info = tarfile.TarInfo("actionlint")
        info.size = len(payload)
        archive.addfile(info, io.BytesIO(payload))
    return buffer.getvalue(), payload


def _patch_actionlint_platform(monkeypatch: pytest.MonkeyPatch) -> None:
    import install_actionlint

    monkeypatch.setattr(install_actionlint.platform, "system", lambda: "Linux")
    monkeypatch.setattr(install_actionlint.platform, "machine", lambda: "x86_64")


def test_install_actionlint_verifies_checksum_before_extracting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import install_actionlint

    raw, _ = _actionlint_archive()

    class Response:
        def __enter__(self) -> Response:
            return self

        def __exit__(self, *args: object) -> bool:
            return False

        def read(self) -> bytes:
            return raw

    _patch_actionlint_platform(monkeypatch)
    monkeypatch.setattr(install_actionlint.urllib.request, "urlopen", lambda *args, **kwargs: Response())
    monkeypatch.setattr(install_actionlint, "SHA256", {("linux", "x86_64"): "0" * 64})
    monkeypatch.setattr(sys, "argv", ["install_actionlint.py", "--outdir", str(tmp_path / "tools")])
    assert install_actionlint.main() == 1
    assert "checksum mismatch" in capsys.readouterr().out
    assert not (tmp_path / "tools").exists()


def test_install_actionlint_extracts_verified_binary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import install_actionlint
    import path_guard

    raw, payload = _actionlint_archive()

    class Response:
        def __enter__(self) -> Response:
            return self

        def __exit__(self, *args: object) -> bool:
            return False

        def read(self) -> bytes:
            return raw

    _patch_actionlint_platform(monkeypatch)
    monkeypatch.setattr(install_actionlint.urllib.request, "urlopen", lambda *args, **kwargs: Response())
    monkeypatch.setattr(
        install_actionlint,
        "SHA256",
        {("linux", "x86_64"): hashlib.sha256(raw).hexdigest()},
    )
    monkeypatch.setattr(path_guard, "REPO_ROOT", tmp_path)
    outdir = tmp_path / "tools"
    monkeypatch.setattr(sys, "argv", ["install_actionlint.py", "--outdir", str(outdir)])
    assert install_actionlint.main() == 0
    target = outdir / "actionlint"
    assert target.read_bytes() == payload
    if sys.platform != "win32":
        assert target.stat().st_mode & 0o111
    assert "installed" in capsys.readouterr().out
