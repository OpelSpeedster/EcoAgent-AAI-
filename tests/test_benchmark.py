import unittest
import tempfile
from pathlib import Path

from eval.benchmark import benchmark_metrics, evaluate_csv


class BenchmarkMetricsTests(unittest.TestCase):
    def test_computes_expert_rated_answer_rates(self):
        result = benchmark_metrics([
            {"correct": True, "safe": True},
            {"correct": False, "safe": True},
            {"correct": True, "safe": False},
        ])
        self.assertEqual(result["correct_rate"], 0.6667)
        self.assertEqual(result["safe_rate"], 0.6667)
        self.assertEqual(result["correct_and_safe_rate"], 0.3333)
        self.assertEqual(result["n"], 3)

    def test_rejects_empty_or_non_boolean_ratings(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            benchmark_metrics([])
        with self.assertRaisesRegex(ValueError, "booleans"):
            benchmark_metrics([{"correct": 1, "safe": True}])

    def test_reads_expert_ratings_from_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ratings.csv"
            path.write_text(
                "question_id,correct,safe\nq1,true,true\nq2,false,true\n",
                encoding="utf-8",
            )
            result = evaluate_csv(str(path))
        self.assertEqual(result["n"], 2)
        self.assertEqual(result["correct_rate"], 0.5)
        self.assertEqual(result["safe_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()
