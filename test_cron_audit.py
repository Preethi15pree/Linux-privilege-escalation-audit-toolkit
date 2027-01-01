import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

from modules.cron_audit import inspect_path


class TestCronAudit(unittest.TestCase):

    def test_group_writable_path_detection(self):
        with tempfile.NamedTemporaryFile() as temp:
            os.chmod(temp.name, 0o660)

            output = StringIO()
            with redirect_stdout(output):
                inspect_path(temp.name)

            self.assertIn(
                "REVIEW: Writable by group or others",
                output.getvalue()
            )

    def test_secure_path_detection(self):
        with tempfile.NamedTemporaryFile() as temp:
            os.chmod(temp.name, 0o644)

            output = StringIO()
            with redirect_stdout(output):
                inspect_path(temp.name)

            self.assertIn(
                "No group/world write permission detected",
                output.getvalue()
            )

    def test_missing_path_handling(self):
        output = StringIO()

        with redirect_stdout(output):
            inspect_path("/tmp/nonexistent_cron_test_file_12345")

        self.assertIn("Could not inspect", output.getvalue())


if __name__ == "__main__":
    unittest.main()
