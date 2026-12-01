import csv
import gzip
from pathlib import Path
import tempfile
import unittest

from fl.coverage import normalize_raw, parse_completions, parse_d4j_tests


class CoverageValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "spectra.csv").write_text('name\np$C#f():3\np$C#g():4\n')
        with (self.root / "tests.csv").open("w", newline="") as destination:
            writer = csv.writer(destination)
            writer.writerow(["name", "outcome", "runtime", "stacktrace"])
            writer.writerow(["p.T#bad", "FAIL", "10", "AssertionError"])
            writer.writerow(["p.T#good", "PASS", "20", ""])
        (self.root / "matrix.txt").write_text("1 0 -\n1 1 +\n")
        self.selected = ["p.T::bad", "p.T::good", "p.T::zero"]
        self.log = ("p.T#bad has finished! Has it failed? true\n"
                    "p.T#good has finished! Has it failed? false\n"
                    "p.T#zero has finished! Has it failed? false\n")

    def test_zero_hit_row_needs_instrumented_completion_evidence(self):
        data = normalize_raw(self.root, self.selected, {"p.T::bad"}, self.log)
        self.assertEqual(data["tests"][-1]["covered"], [])
        self.assertEqual(data["tests"][-1]["outcome"], "PASS")
        self.assertIsNone(data["tests"][-1]["runtime_ns"])
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            normalize_raw(self.root, self.selected, {"p.T::bad"})

    def test_matrix_dimensions_and_outcome_labels_are_validated(self):
        for matrix in ("1 -\n1 1 +\n", "1 0 +\n1 1 +\n", "1 2 -\n1 1 +\n", "1 0 -\n"):
            with self.subTest(matrix=matrix):
                (self.root / "matrix.txt").write_text(matrix)
                with self.assertRaises(ValueError):
                    normalize_raw(self.root, self.selected, {"p.T::bad"}, self.log)

    def test_missing_instrumented_failures_are_rejected(self):
        for expected in ({"p.T::other"}, {"p.T::bad", "p.T::good"}):
            with self.subTest(expected=expected), self.assertRaisesRegex(ValueError, "failures differ"):
                normalize_raw(self.root, self.selected, expected, self.log)

    def test_unchanged_output_has_no_exclusion_record(self):
        data = normalize_raw(self.root, self.selected, {"p.T::bad"}, self.log)
        self.assertNotIn("excluded_instrumentation_only_failures", data["validation"])
        self.assertEqual([test["outcome"] for test in data["tests"]], ["FAIL", "PASS", "PASS"])

    def test_instrumentation_only_failures_are_excluded_and_kept(self):
        # Amendment 01: extra FAILs (with or without a spectrum row) leave the spectrum.
        with (self.root / "tests.csv").open("a", newline="") as destination:
            csv.writer(destination).writerow(["p.T#order", "FAIL", "30", "NullPointerException"])
        (self.root / "matrix.txt").write_text("1 0 -\n1 1 +\n0 1 -\n")
        selected = self.selected + ["p.T::order", "p.T::gone"]
        log = self.log + ("p.T#order has finished! Has it failed? true\n"
                          "p.T#gone has finished! Has it failed? true\n")
        data = normalize_raw(self.root, selected, {"p.T::bad"}, log)
        tests = {test["test_id"]: test for test in data["tests"]}
        self.assertEqual([test["test_id"] for test in data["tests"]], selected)
        self.assertEqual({name: test["outcome"] for name, test in tests.items()},
                         {"p.T::bad": "FAIL", "p.T::good": "PASS", "p.T::zero": "PASS",
                          "p.T::order": "EXCLUDED", "p.T::gone": "EXCLUDED"})
        self.assertEqual(tests["p.T::order"]["covered"], [1])
        self.assertEqual(tests["p.T::order"]["stack_trace"], "NullPointerException")
        self.assertEqual(tests["p.T::order"]["instrumented_outcome"], "FAIL")
        self.assertEqual(tests["p.T::gone"]["origin"], "gzoltar_completion_log_no_spectrum")
        validation = data["validation"]
        self.assertEqual(validation["excluded_instrumentation_only_failures"], ["p.T::gone", "p.T::order"])
        self.assertEqual((validation["failing_tests"], validation["passing_tests"]), (1, 2))
        self.assertEqual(validation["zero_coverage_completed_tests"], ["p.T::zero"])
        # The handoff and C replays pass the stored test IDs back in and must get the same rows.
        replay = normalize_raw(self.root, [test["test_id"] for test in data["tests"]], {"p.T::bad"}, log)
        self.assertEqual(replay, data)

    def test_unquoted_java_signature_commas_do_not_split_spectrum_ids(self):
        (self.root / "spectra.csv").write_text('name\np$C#f(int,java.lang.String):3\np$C#g():4\n')
        data = normalize_raw(self.root, self.selected, {"p.T::bad"}, self.log)
        self.assertEqual(data["statements"][0]["parameter_signature"], "int,java.lang.String")

    def test_compressed_raw_matrix_has_identical_rows_and_fingerprints(self):
        before = normalize_raw(self.root, self.selected, {"p.T::bad"}, self.log)
        path = self.root / "matrix.txt"
        with gzip.open(self.root / "matrix.txt.gz", "wb") as destination:
            destination.write(path.read_bytes())
        path.unlink()
        after = normalize_raw(self.root, self.selected, {"p.T::bad"}, self.log)
        self.assertEqual(before, after)

    def test_ignored_tests_are_preserved_as_skipped(self):
        log = self.log.replace("p.T#zero has finished! Has it failed? false", "p.T#zero ignored!")
        data = normalize_raw(self.root, self.selected, {"p.T::bad"}, log)
        self.assertEqual(data["tests"][-1]["outcome"], "SKIP")
        self.assertEqual(data["validation"]["passing_tests"], 1)

    def test_duplicate_completions_and_suite_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            parse_completions(self.log + self.log)
        self.assertEqual(parse_d4j_tests("m(p.C)\n"), ["p.C::m"])
        with self.assertRaises(ValueError):
            parse_d4j_tests("m(p.C)\nm(p.C)\n")


if __name__ == "__main__":
    unittest.main()
