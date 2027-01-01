import unittest
from unittest.mock import patch

from modules.system_info import collect_system_info


class TestSystemInfo(unittest.TestCase):

    def test_system_information_fields(self):
        info = collect_system_info()

        expected_fields = [
            "Username",
            "User ID",
            "Primary Group",
            "Operating System",
            "Distribution",
            "Kernel Version",
            "Architecture"
        ]

        for field in expected_fields:
            self.assertIn(field, info)
            self.assertIsNotNone(info[field])
            self.assertNotEqual(str(info[field]).strip(), "")

    def test_user_information_is_consistent(self):
        info = collect_system_info()

        self.assertIsInstance(info["Username"], str)
        self.assertIsInstance(info["User ID"], int)
        self.assertIsInstance(info["Primary Group"], str)

    @patch("modules.system_info.platform.release", return_value="test-kernel")
    def test_kernel_version_is_collected(self, mock_release):
        info = collect_system_info()

        self.assertEqual(info["Kernel Version"], "test-kernel")
        mock_release.assert_called_once()


if __name__ == "__main__":
    unittest.main()
