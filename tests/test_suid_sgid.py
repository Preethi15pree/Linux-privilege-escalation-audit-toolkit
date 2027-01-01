import subprocess
import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

from modules import suid_sgid


class TestSuidSgid(unittest.TestCase):

    @patch("modules.suid_sgid.subprocess.run")
    def test_detects_suid_and_sgid_findings(self, mock_run):
        mock_run.side_effect = [
            SimpleNamespace(stdout="/usr/bin/passwd\n", returncode=0),
            SimpleNamespace(stdout="/usr/bin/ssh-keysign\n", returncode=0)
        ]

        findings = suid_sgid.scan_suid_sgid()

        self.assertEqual(len(findings), 2)
        self.assertEqual(findings[0]["type"], "SUID")
        self.assertEqual(findings[1]["type"], "SGID")

    @patch("modules.suid_sgid.subprocess.run")
    def test_flags_risky_binary(self, mock_run):
        mock_run.side_effect = [
            SimpleNamespace(stdout="/usr/bin/find\n", returncode=0),
            SimpleNamespace(stdout="", returncode=0)
        ]

        findings = suid_sgid.scan_suid_sgid()

        self.assertEqual(findings[0]["status"], "REVIEW REQUIRED")

    @patch("modules.suid_sgid.subprocess.run")
    def test_classifies_standard_binary(self, mock_run):
        mock_run.side_effect = [
            SimpleNamespace(stdout="/usr/bin/passwd\n", returncode=0),
            SimpleNamespace(stdout="", returncode=0)
        ]

        findings = suid_sgid.scan_suid_sgid()

        self.assertEqual(findings[0]["status"], "Standard review")

    @patch("modules.suid_sgid.subprocess.run")
    def test_handles_scan_timeout(self, mock_run):
        mock_run.side_effect = [
            subprocess.TimeoutExpired(cmd="find", timeout=120),
            SimpleNamespace(stdout="/usr/bin/ssh-keysign\n", returncode=0)
        ]

        output = StringIO()
        with redirect_stdout(output):
            findings = suid_sgid.scan_suid_sgid()

        self.assertIn("SUID scan timed out", output.getvalue())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["type"], "SGID")

    @patch("modules.suid_sgid.subprocess.run")
    def test_handles_operating_system_error(self, mock_run):
        mock_run.side_effect = [
            OSError("Test error"),
            SimpleNamespace(stdout="", returncode=0)
        ]

        output = StringIO()
        with redirect_stdout(output):
            findings = suid_sgid.scan_suid_sgid()

        self.assertIn("SUID scan error", output.getvalue())
        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
