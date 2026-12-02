import unittest

from nova_book.performance import observe, percentile, summarise


class PerformanceTests(unittest.TestCase):
    def test_complete_rejected_truncated_and_failed_calls_remain_distinct(self):
        class Client:
            def converse(self, **request):
                return response

        rows = []
        for stop, text in [
            ("end_turn", "READY"),
            ("end_turn", "wrong"),
            ("max_tokens", "RE"),
        ]:
            response = {
                "stopReason": stop,
                "output": {"message": {"content": [{"text": text}]}},
                "usage": {"inputTokens": 10, "outputTokens": 2},
            }
            times = iter([1.0, 1.25])
            rows.append(
                observe(
                    Client(),
                    {},
                    accept=lambda t: t == "READY",
                    clock=lambda: next(times),
                )
            )

        class Failed:
            def converse(self, **request):
                raise OSError("private content")

        times = iter([1.0, 1.5])
        rows.append(
            observe(Failed(), {}, accept=lambda _: True, clock=lambda: next(times))
        )
        summary = summarise(rows, 2)
        self.assertEqual(summary["accepted_fraction"], 0.25)
        self.assertEqual(summary["accepted_tasks_per_second"], 0.5)
        self.assertEqual(summary["completed_client_operations_per_second"], 2)
        self.assertEqual(summary["all_outcomes_p95_ms"], 500)
        self.assertEqual(rows[2]["usage"]["outputTokens"], 2)
        self.assertNotIn("private content", str(rows))

    def test_percentile_definition_and_no_success_case(self):
        self.assertEqual(percentile(list(range(1, 21)), 0.95), 19)
        self.assertIsNone(percentile([], 0.95))
        result = summarise([{"status": "service_error", "client_duration_ms": 100}], 1)
        self.assertIsNone(result["accepted_p95_ms"])
        self.assertEqual(result["accepted_fraction"], 0)
        for rows, elapsed in [([], 1), ([{}], 0)]:
            with self.assertRaises(ValueError):
                summarise(rows, elapsed)


if __name__ == "__main__":
    unittest.main()
