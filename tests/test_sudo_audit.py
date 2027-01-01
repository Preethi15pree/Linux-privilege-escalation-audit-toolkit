import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from modules import sudo_audit


class TestSudoAudit(unittest.TestCase):

    def test_audit_user_from_sudo_user(self):
        with patch.dict(os.environ, {"SUDO_USER": "testuser", "USER": "kali"}):
            self.assertEqual(sudo_audit.get_audit_user(), "testuser")

    def test_audit_user_from_user_variable(self):
        with patch.dict(os.environ, {"USER": "kali"}, clear=True):
            self.assertEqual(sudo_audit.get_audit_user(), "kali")

    def test_detects_nopasswd_and_ignores_comments(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            sudoers_file = Path(temp_dir) / "test-sudoers"
            sudoers_file.write_text(
                "# %testuser ALL=(ALL) NOPASSWD: ALL\n"
                "testuser ALL=(ALL) NOPASSWD: /usr/bin/id\n",
                encoding="utf-8"
            )

            with patch.object(
                sudo_audit, "SUDOERS_FILES", [sudoers_file]
            ):
                output = StringIO()
                with redirect_stdout(output):
                    sudo_audit.inspect_sudoers_files()

            result = output.getvalue()
            self.assertIn("NOPASSWD rule found", result)
            self.assertEqual(result.count("NOPASSWD rule found"), 1)

    def test_non_root_permission_check(self):
        with patch("modules.sudo_audit.os.geteuid", return_value=1000):
            output = StringIO()
            with redirect_stdout(output):
                sudo_audit.inspect_sudo_permissions("kali")

            self.assertIn("Run this module with sudo", output.getvalue())


if __name__ == "__main__":
    unittest.main()
