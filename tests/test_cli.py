"""Tests for taptype CLI entry points."""

from __future__ import annotations

import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from taptype import __version__
from taptype.app import main

REPO_ROOT = Path(__file__).resolve().parent.parent


class CliTests(unittest.TestCase):
    def test_help_and_version_flags(self) -> None:
        for flag in ("--help", "-h", "help"):
            buf = io.StringIO()
            with redirect_stdout(buf), self.assertRaises(SystemExit) as ctx:
                main([flag])
            self.assertEqual(ctx.exception.code, 0)
            self.assertIn("taptype", buf.getvalue())

        for flag in ("--version", "-v", "version"):
            buf = io.StringIO()
            with redirect_stdout(buf), self.assertRaises(SystemExit) as ctx:
                main([flag])
            self.assertEqual(ctx.exception.code, 0)
            self.assertIn(__version__, buf.getvalue())

    def test_module_cli_smoke(self) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(REPO_ROOT)
        res = subprocess.run(
            [sys.executable, "-m", "taptype", "--version"],
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn(__version__, res.stdout)

    def test_main_script_smoke(self) -> None:
        res = subprocess.run(
            [sys.executable, str(REPO_ROOT / "main.py"), "--version"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn(__version__, res.stdout)
