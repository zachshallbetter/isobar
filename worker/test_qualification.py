import unittest
from worker.qualification import MAX_COUNTER, interval_error, interval_status


class IntervalQualificationTests(unittest.TestCase):
    def test_positive_boundaries(self):
        for value in (1, MAX_COUNTER):
            self.assertIsNone(interval_error(value))
            self.assertEqual(interval_status(value), "ok")

    def test_zero_is_resolution_limited(self):
        self.assertIsNone(interval_error(0))
        self.assertEqual(interval_status(0), "resolution_limited")

    def test_out_of_range_and_regression(self):
        for value, reason in ((MAX_COUNTER + 1, "elapsed_out_of_range"), (-1, "clock_regressed")):
            self.assertEqual(interval_error(value), reason)
            self.assertEqual(interval_status(value), "error")

    def test_invalid_types(self):
        for value in (True, False, 1.0, "1", None):
            self.assertEqual(interval_error(value), "invalid_elapsed_type")
            self.assertEqual(interval_status(value), "error")


if __name__ == "__main__":
    unittest.main()
