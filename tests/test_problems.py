"""Test suite verifying all problems, schemas, and reference solutions."""
import unittest
from arena.seed.generator import initialize_database
from arena.problems.registry import get_all_problems
from arena.runner import grade_problem, execute_query
from arena.db import get_connection

class TestProblemIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = initialize_database()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_all_problems_reference_solutions(self):
        problems = get_all_problems()
        self.assertGreaterEqual(len(problems), 18, "Should have at least 18 curated problems")
        
        for problem in problems:
            with self.subTest(problem_id=problem.id):
                result = grade_problem(problem, problem.reference_sql)
                self.assertTrue(
                    result["passed"],
                    f"Problem {problem.id} failed its own reference evaluation! Message: {result.get('message')}"
                )

if __name__ == "__main__":
    unittest.main()
