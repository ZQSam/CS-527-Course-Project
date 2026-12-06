from pathlib import Path
import unittest

from fl.d4j import D4JError
from scripts.smoke_defects4j import check_full_test


class FakeWrapper:
    """Records isolated reruns; failing[test_id] says whether that test fails alone."""

    def __init__(self, failing):
        self.failing = failing
        self.calls = []

    def test(self, workdir, *, test_id=None, label="test-full"):
        self.calls.append((test_id, label))
        return {"test_id": test_id, "failures": [{"test_id": test_id}] if self.failing[test_id] else []}


def full(*test_ids):
    return {"failures": [{"test_id": test_id} for test_id in test_ids]}


class FullTestCheckTests(unittest.TestCase):
    def test_exact_trigger_failures_need_no_reruns_or_new_fields(self):
        wrapper, result = FakeWrapper({}), {}
        check_full_test(wrapper, Path("."), ["p.T::bug"], full("p.T::bug"), result)
        self.assertEqual((wrapper.calls, result), ([], {}))

    def test_missing_trigger_still_fails_without_reruns(self):
        wrapper = FakeWrapper({"p.Flaky::t": False})
        with self.assertRaisesRegex(D4JError, "Expected triggers"):
            check_full_test(wrapper, Path("."), ["p.T::bug", "p.T::other"], full("p.T::bug", "p.Flaky::t"), {})
        self.assertEqual(wrapper.calls, [])

    def test_extra_failure_that_passes_alone_is_recorded_as_flaky(self):
        # Amendment 02
        wrapper, result = FakeWrapper({"p.Flaky::t": False}), {}
        check_full_test(wrapper, Path("."), ["p.T::bug"], full("p.T::bug", "p.Flaky::t"), result)
        self.assertEqual(wrapper.calls, [("p.Flaky::t", "test-extra-001")])
        self.assertEqual(result["flaky_full_suite_failures"], ["p.Flaky::t"])
        self.assertEqual(len(result["extra_failure_reruns"]), 1)

    def test_extra_failure_that_fails_alone_still_fails_the_bug(self):
        wrapper, result = FakeWrapper({"p.A::t": False, "p.B::t": True}), {}
        with self.assertRaisesRegex(D4JError, r"p\.B::t also failed when rerun alone"):
            check_full_test(wrapper, Path("."), ["p.T::bug"], full("p.T::bug", "p.B::t", "p.A::t"), result)
        self.assertEqual([call[0] for call in wrapper.calls], ["p.A::t", "p.B::t"])
        self.assertNotIn("flaky_full_suite_failures", result)


if __name__ == "__main__":
    unittest.main()
