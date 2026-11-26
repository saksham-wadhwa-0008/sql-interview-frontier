"""Unit tests for the evaluation runner and dialect functions."""
import unittest
from arena.db import get_connection, sql_dateadd, sql_datediff, sql_date_diff, sql_date_sub, sql_regexp_like
from arena.runner import execute_query, compare_results, QueryResult

class TestRunnerAndFunctions(unittest.TestCase):
    def setUp(self):
        self.conn = get_connection(":memory:")

    def tearDown(self):
        self.conn.close()

    def test_dialect_functions(self):
        self.assertEqual(sql_dateadd("day", 5, "2026-01-01"), "2026-01-06")
        self.assertEqual(sql_datediff("day", "2026-01-01", "2026-01-10"), 9)
        self.assertEqual(sql_date_diff("2026-01-10", "2026-01-01", "DAY"), 9)
        self.assertEqual(sql_date_sub("2026-01-10", 3), "2026-01-07")
        self.assertEqual(sql_regexp_like("Biryani Express", "^Biryani"), 1)
        self.assertEqual(sql_regexp_like("Pizza Hut", "^Biryani"), 0)

    def test_compare_results_mismatch(self):
        res1 = QueryResult(columns=["city", "cnt"], rows=[["Bangalore", 10]], execution_time_ms=1.0)
        res2 = QueryResult(columns=["city", "cnt"], rows=[["Bangalore", 20]], execution_time_ms=1.0)
        cmp = compare_results(res1, res2)
        self.assertFalse(cmp["passed"])
        self.assertEqual(cmp["error_type"], "ROW_VALUE_MISMATCH")

    def test_compare_results_column_count_mismatch(self):
        res1 = QueryResult(columns=["city"], rows=[["Bangalore"]], execution_time_ms=1.0)
        res2 = QueryResult(columns=["city", "cnt"], rows=[["Bangalore", 10]], execution_time_ms=1.0)
        cmp = compare_results(res1, res2)
        self.assertFalse(cmp["passed"])
        self.assertEqual(cmp["error_type"], "COLUMN_COUNT_MISMATCH")

    def test_execute_query_syntax_error(self):
        res = execute_query(self.conn, "SELECT FROM WHERE")
        self.assertIsNotNone(res.error)

if __name__ == "__main__":
    unittest.main()
