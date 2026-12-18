import unittest

from collector.alert_rules import classify_usage


class TestAlertRules(unittest.TestCase):

    def test_normal(self):
        self.assertEqual(classify_usage(50), "NORMAL")

    def test_warning(self):
        self.assertEqual(classify_usage(70), "WARNING")

    def test_high(self):
        self.assertEqual(classify_usage(85), "HIGH")

    def test_critical(self):
        self.assertEqual(classify_usage(95), "CRITICAL")

    def test_maximum_usage(self):
        self.assertEqual(classify_usage(100), "CRITICAL")


if __name__ == "__main__":
    unittest.main()
