import unittest

from login import validate_login


class LoginValidationTests(unittest.TestCase):
    def test_valid_credentials(self):
        self.assertTrue(validate_login("admin", "admin123"))

    def test_invalid_credentials(self):
        self.assertFalse(validate_login("admin", "wrong-password"))


if __name__ == "__main__":
    unittest.main()
