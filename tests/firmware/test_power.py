"""Runs the C++ unit tests for the screen power logic (dim and sleep timing, brightness, edge swipe; no hardware)."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COMPONENT = ROOT / "firmware" / "components" / "panel_power"


def test_power_logic_unit_tests(tmp_path):
    compiler = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
    if compiler is None:
        pytest.skip("no C++ compiler available")
    exe = tmp_path / "test_power"
    subprocess.run(
        [compiler, "-std=c++17", "-Wall", "-Werror", f"-I{COMPONENT}",
         str(Path(__file__).with_name("test_power.cpp")), "-o", str(exe)],
        check=True,
    )
    result = subprocess.run([str(exe)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
