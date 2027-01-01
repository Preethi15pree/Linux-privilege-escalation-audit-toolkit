import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import main


class TestMain(unittest.TestCase):

    @patch("main.run_audit", return_value=True)
    @patch("main.display_banner")
    def test_runs_all_seven_modules(self, mock_banner, mock_run):
        output = StringIO()

        with redirect_stdout(output):
            result = main.main()

        self.assertEqual(result, 0)
        self.assertEqual(mock_run.call_count, 7)
        self.assertIn("ALL SEVEN AUDIT MODULES COMPLETED", output.getvalue())

    @patch("main.run_audit", side_effect=[True, True, False, True, True, True, True])
    @patch("main.display_banner")
    def test_reports_failed_module(self, mock_banner, mock_run):
        output = StringIO()

        with redirect_stdout(output):
            result = main.main()

        self.assertEqual(result, 1)
        self.assertIn("AUDIT FINISHED WITH ERRORS", output.getvalue())

    def test_run_audit_success(self):
        output = StringIO()

        with redirect_stdout(output):
            result = main.run_audit("Test Audit", lambda: None)

        self.assertTrue(result)
        self.assertIn("Test Audit completed.", output.getvalue())

    def test_run_audit_handles_exception(self):
        def failing_audit():
            raise RuntimeError("Test failure")

        output = StringIO()

        with redirect_stdout(output):
            result = main.run_audit("Test Audit", failing_audit)

        self.assertFalse(result)
        self.assertIn("Test Audit failed: Test failure", output.getvalue())


if __name__ == "__main__":
    unittest.main()
