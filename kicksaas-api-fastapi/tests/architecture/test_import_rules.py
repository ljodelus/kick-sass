# SPDX-License-Identifier: Apache-2.0
"""Runs the import rules of .importlinter as a test, so that a broken layer fails the suite."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]


def test_respects_the_import_rules() -> None:
    linter = Path(sys.executable).with_name(
        "lint-imports.exe" if sys.platform == "win32" else "lint-imports"
    )

    result = subprocess.run(  # noqa: S603
        [str(linter), "--config", str(ROOT / ".importlinter")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
