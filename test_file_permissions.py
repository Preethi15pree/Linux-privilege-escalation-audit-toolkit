import os
import stat
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

from modules.file_permissions import check_permissions, get_check_paths


class TestFilePermissions(unittest.TestCase):

    def test_world_writable_file_detection(self):
        with tempfile.NamedTemporaryFile() as temp:
            os.chmod(temp.name, 0o666)

            output = StringIO()
            with redirect_stdout(output):
                check_permissions(temp.name)

            self.assertIn("WARNING: World-writable", output.getvalue())

    def test_sticky_world_writable_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            os.chmod(temp_dir, 0o1777)

            output = StringIO()
            with redirect_stdout(output):
                check_permissions(temp_dir)

            self.assertIn(
                "REVIEW: Sticky world-writable directory",
                output.getvalue()
            )

    def test_sensitive_paths_are_collected(self):
        paths = get_check_paths()

        self.assertIn("/etc/passwd", paths)
        self.assertIn("/etc/shadow", paths)
        self.assertIn("/etc/sudoers", paths)
        self.assertTrue(all(isinstance(path, str) for path in paths))


if __name__ == "__main__":
    unittest.main()
