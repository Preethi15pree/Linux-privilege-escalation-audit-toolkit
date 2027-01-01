import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from modules import service_audit


class TestServiceAudit(unittest.TestCase):

    def test_detects_world_writable_service_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            service_file = Path(temp_dir) / "test.service"
            service_file.write_text("[Service]\nExecStart=/bin/true\n")
            service_file.chmod(0o666)

            output = StringIO()
            with patch.object(service_audit, "SERVICE_DIRS", [temp_dir]):
                with redirect_stdout(output):
                    service_audit.main()

            self.assertIn("Writable service file", output.getvalue())
            self.assertIn("Files requiring review: 1", output.getvalue())

    def test_secure_service_file_is_not_flagged(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            service_file = Path(temp_dir) / "secure.service"
            service_file.write_text("[Service]\nExecStart=/bin/true\n")
            service_file.chmod(0o644)

            output = StringIO()
            with patch.object(service_audit, "SERVICE_DIRS", [temp_dir]):
                with redirect_stdout(output):
                    service_audit.main()

            self.assertNotIn("Writable service file", output.getvalue())
            self.assertIn("Files requiring review: 0", output.getvalue())

    def test_ignores_non_service_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            other_file = Path(temp_dir) / "notes.txt"
            other_file.write_text("Test file")

            output = StringIO()
            with patch.object(service_audit, "SERVICE_DIRS", [temp_dir]):
                with redirect_stdout(output):
                    service_audit.main()

            self.assertIn("Service files checked: 0", output.getvalue())


if __name__ == "__main__":
    unittest.main()
