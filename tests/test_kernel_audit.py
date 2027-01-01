import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from modules import kernel_audit


class TestKernelAudit(unittest.TestCase):

    @patch("modules.kernel_audit.subprocess.run")
    def test_get_package_info(self, mock_run):
        mock_run.return_value.stdout = (
            "linux-image-amd64:\n"
            "  Installed: 7.1.5-1kali1\n"
            "  Candidate: 7.3.7-1kali4\n"
        )

        installed, candidate = kernel_audit.get_package_info()

        self.assertEqual(installed, "7.1.5-1kali1")
        self.assertEqual(candidate, "7.3.7-1kali4")

    @patch("modules.kernel_audit.platform.release", return_value="7.1.5-kali")
    @patch("modules.kernel_audit.get_package_info", return_value=("7.1.5-1", "7.3.7-1"))
    @patch("modules.kernel_audit.subprocess.run")
    def test_detects_newer_kernel_candidate(self, mock_run, mock_info, mock_release):
        mock_run.return_value.returncode = 0

        output = StringIO()
        with redirect_stdout(output):
            kernel_audit.main()

        self.assertIn("Kernel package update available", output.getvalue())

    @patch("modules.kernel_audit.get_package_info", return_value=("Unknown", "Unknown"))
    def test_handles_unknown_versions(self, mock_info):
        output = StringIO()
        with redirect_stdout(output):
            kernel_audit.main()

        self.assertIn("Could not determine package versions", output.getvalue())

    @patch("modules.kernel_audit.get_package_info", return_value=("7.1.5-1", "(none)"))
    def test_handles_no_candidate_package(self, mock_info):
        output = StringIO()
        with redirect_stdout(output):
            kernel_audit.main()

        self.assertIn("No candidate package available", output.getvalue())


if __name__ == "__main__":
    unittest.main()
