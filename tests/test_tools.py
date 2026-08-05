#!/usr/bin/env python3

from __future__ import annotations

import json
import os
import platform
import stat
import subprocess
import tempfile
import ctypes
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
XATTREMOVE = ROOT / "bin" / "xattremove"


def run(*arguments: str, **kwargs: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [*arguments],
        text=True,
        capture_output=True,
        check=False,
        **kwargs,
    )


def set_attribute(path: Path, name: str, value: bytes) -> None:
    if platform.system() == "Darwin":
        result = run("/usr/bin/xattr", "-w", name, value.decode(), str(path))
        assert result.returncode == 0, result.stderr
        return
    libc = ctypes.CDLL(None, use_errno=True)
    result = libc.lsetxattr(
        os.fsencode(path), os.fsencode(name), value, len(value), 0
    )
    if result < 0:
        error_number = ctypes.get_errno()
        raise OSError(error_number, os.strerror(error_number), path)


def has_attribute(path: Path, name: str) -> bool:
    listed = run(str(XATTREMOVE), "list", str(path))
    return any(
        line.split(": ", 1)[-1].startswith(f"{name} —")
        for line in listed.stdout.splitlines()
    )


def test_xattremove() -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        root = Path(temporary_directory) / "folder with spaces"
        nested = root / "nested folder"
        nested.mkdir(parents=True)
        first = root / "file one.bin"
        second = nested / "file two.bin"
        first.write_bytes(b"first-content")
        second.write_bytes(b"second-content")
        before = {path.relative_to(root) for path in root.rglob("*")}

        attribute = "user.xattremove_test"
        set_attribute(first, attribute, b"first")
        set_attribute(second, attribute, b"second")

        listed = run(str(XATTREMOVE), "list", str(root))
        assert listed.returncode == 0, listed.stderr
        assert listed.stdout.count(attribute) == 2, listed.stdout
        assert "application-defined user metadata" in listed.stdout

        removed = run(str(XATTREMOVE), str(root))
        if platform.system() == "Darwin":
            assert removed.returncode in {0, 1}, removed.stderr
        else:
            assert removed.returncode == 0, removed.stderr

        assert not has_attribute(first, attribute)
        assert not has_attribute(second, attribute)
        assert first.read_bytes() == b"first-content"
        assert second.read_bytes() == b"second-content"
        assert before == {path.relative_to(root) for path in root.rglob("*")}

        missing = run(str(XATTREMOVE), str(root / "missing"))
        assert missing.returncode == 1


def test_xattremove_installer() -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        install_dir = Path(temporary_directory) / "bin"
        environment = os.environ.copy()
        environment["INSTALL_DIR"] = str(install_dir)
        environment["XATTREMOVE_SOURCE_FILE"] = str(XATTREMOVE)
        result = run("sh", str(ROOT / "install-xattremove.sh"), env=environment)
        assert result.returncode == 0, result.stderr
        installed = install_dir / "xattremove"
        assert installed.is_file()
        assert installed.stat().st_mode & stat.S_IXUSR
        assert run(str(installed), "help").returncode == 0


def test_cla_coa_installer() -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        install_dir = Path(temporary_directory) / "bin"
        environment = os.environ.copy()
        environment["INSTALL_DIR"] = str(install_dir)
        result = run("sh", str(ROOT / "install-cla-coa.sh"), env=environment)
        assert result.returncode == 0, result.stderr
        cla = install_dir / "cla"
        coa = install_dir / "coa"
        assert cla.stat().st_mode & stat.S_IXUSR
        assert coa.stat().st_mode & stat.S_IXUSR
        assert "--permission-mode auto" in cla.read_text()
        coa_text = coa.read_text()
        assert "--ask-for-approval never" in coa_text
        assert "--sandbox workspace-write" in coa_text
        assert "danger-full-access" not in coa_text
        assert "dangerously-bypass" not in coa_text


def test_karabiner() -> None:
    expected = json.loads((ROOT / "karabiner" / "hyperkey.json").read_text())
    assert len(expected["rules"]) == 2

    with tempfile.TemporaryDirectory() as temporary_directory:
        config_dir = Path(temporary_directory) / "complex_modifications"
        environment = os.environ.copy()
        environment["KARABINER_CONFIG_DIR"] = str(config_dir)
        result = run("sh", str(ROOT / "install-karabiner-hyperkey.sh"), env=environment)
        if platform.system() == "Darwin":
            assert result.returncode == 0, result.stderr
            installed = json.loads((config_dir / "hyperkey.json").read_text())
            assert installed == expected
        else:
            assert result.returncode == 1
            assert "only for macOS" in result.stderr
            assert not config_dir.exists()


if __name__ == "__main__":
    test_xattremove()
    test_xattremove_installer()
    test_cla_coa_installer()
    test_karabiner()
    print(f"All tests passed on {platform.system()}.")
