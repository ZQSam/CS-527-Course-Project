"""Extract objective bug characteristics for category-level analysis (Person A).

Implements the attribute list from the midterm report's final-report plan, item 2:
patch size, changed-method count, method length, failing-test count/type and
method-external (field) changes, plus pipeline conditions recorded separately
(baseline rank/ties, candidate inclusion, stack visibility).

Inputs are the published C package (rankings, methods, model inputs), Person C's
reviewed labels and the official Defects4J source patches. No LLM output is read,
so the characteristics can be fixed before any model results are inspected.

Defects4J patches go from the FIXED to the BUGGY version: '-' lines are fixed code,
'+' lines are buggy code, and '+' side line numbers refer to the buggy checkout that
the rankings and method boundaries were computed on.

Usage (from the repository root):
  python3 analysis/bug_characteristics.py \
      --c-index .work/batches/lang-expansion-20261023/C/index.json \
      --labels evaluation/person_c/cohorts/lang-expansion-20261023/labels.json \
      --patches evaluation/person_c/cohorts/lang-expansion-20261023/evidence/patches \
      --split eval --output analysis/out/lang-expansion-20261023.csv
"""

import argparse
import csv
import json
import re
from pathlib import Path

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
ASSERTION_ERRORS = ("AssertionFailedError", "ComparisonFailure", "AssertionError")

FIELDS = [
    "bug_id", "split",
    # patch (fix direction)
    "patch_files", "patch_hunks", "fix_added_lines", "fix_removed_lines", "fix_changed_lines",
    "fix_shape", "nonmethod_changed_lines",
    # labels / methods
    "labeled_methods", "target_loc_min", "target_loc_max",
    # tests
    "failing_tests", "failure_kind", "exception_types", "target_in_stack",
    # SBFL baseline (pipeline condition)
    "baseline_best_rank", "baseline_rank_min", "baseline_rank_max", "baseline_tie_size",
    "in_top20", "suspicious_methods", "total_methods",
    # left blank for the manual annotation guide (Person C + second reviewer)
    "semantic_category", "annotation_notes",
]


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def parse_patch(text):
    """Return per-file changed buggy-side line numbers and fix-direction counts."""
    files, hunks, added, removed = {}, 0, 0, 0
    current, buggy_line = None, 0
    deletion_anchor = None
    for line in text.splitlines():
        if line.startswith("+++ "):
            current = line[4:].removeprefix("b/").strip()
            files.setdefault(current, set())
            continue
        if line.startswith("--- ") or line.startswith("diff --git") or line.startswith("index "):
            continue
        match = HUNK.match(line)
        if match:
            hunks += 1
            buggy_line = int(match.group(3))
            continue
        if current is None or not line:
            if current is not None and not line:
                buggy_line += 1
            continue
        tag, body = line[0], line[1:].strip()
        meaningful = body and not body.startswith(("//", "*", "/*", "import "))
        if tag == "+":            # buggy-only line == removed by the fix
            if meaningful:
                removed += 1
                files[current].add(buggy_line)
            buggy_line += 1
        elif tag == "-":          # fixed-only line == added by the fix, anchored in buggy code
            if meaningful:
                added += 1
                files[current].add(max(buggy_line - 1, 1))
                files[current].add(buggy_line)
        elif tag == " ":
            buggy_line += 1
    return files, hunks, added, removed


def method_ranges(methods_payload):
    ranges = {}
    for record in methods_payload["methods"]:
        ranges.setdefault(record["source_path"], []).append((record["start_line"], record["end_line"]))
    return ranges


def characterise(bug, base, labels, patch_dir, split):
    bug_id = bug["bug_id"]
    ranking = load(base / bug["rankings"]["ochiai"])["methods"]
    methods = load(base / bug["methods"])
    model_input = load(base / bug["model_input"])
    targets = labels.get(bug_id, [])
    by_id = {m["method_id"]: m for m in ranking}

    row = {"bug_id": bug_id, "split": split}
    patch_path = Path(patch_dir) / f"{bug_id}.src.patch"
    if not patch_path.exists():
        patch_path = Path(patch_dir) / f"{bug_id.split('-')[1]}.src.patch"
    changed, hunks, added, removed = parse_patch(patch_path.read_text(encoding="utf-8", errors="replace"))
    ranges = method_ranges(methods)
    nonmethod = sum(1 for path, lines in changed.items() for n in lines
                    if not any(s <= n <= e for s, e in ranges.get(path, [])))
    row.update(patch_files=len(changed), patch_hunks=hunks, fix_added_lines=added,
               fix_removed_lines=removed, fix_changed_lines=added + removed,
               fix_shape="add_only" if removed == 0 else "delete_only" if added == 0 else "modify",
               nonmethod_changed_lines=nonmethod)

    target_records = [by_id[t] for t in targets if t in by_id]
    locs = [r["end_line"] - r["start_line"] + 1 for r in target_records]
    row.update(labeled_methods=len(targets),
               target_loc_min=min(locs) if locs else "", target_loc_max=max(locs) if locs else "")

    tests = model_input["failing_tests"]
    exceptions = set()
    for test in tests:
        first = (test.get("stack_trace") or test.get("error_message") or "").strip().splitlines()
        head = first[0] if first else ""
        exceptions.add(head.split(":")[0].split()[-1] if head else "unknown")
    simple_names = {t.split("#")[1].split("(")[0] for t in targets if "#" in t}
    classes = {t.split("::")[1].split("#")[0] for t in targets if "::" in t}
    in_stack = any(
        any(f"{c}.{n}(" in (test.get("stack_trace") or "") for c in classes for n in simple_names | {"<init>"})
        for test in tests)
    kinds = {"assertion" if any(a in e for a in ASSERTION_ERRORS) else "exception" for e in exceptions}
    row.update(failing_tests=len(tests), failure_kind="+".join(sorted(kinds)),
               exception_types=";".join(sorted(exceptions)), target_in_stack=in_stack)

    best = min(target_records, key=lambda r: r["sbfl_rank"], default=None)
    row.update(baseline_best_rank=best["sbfl_rank"] if best else "",
               baseline_rank_min=best["rank_min"] if best else "",
               baseline_rank_max=best["rank_max"] if best else "",
               baseline_tie_size=best["tie_size"] if best else "",
               in_top20=bool(best and best["sbfl_rank"] <= 20),
               suspicious_methods=sum(1 for m in ranking if m["ochiai_score"] > 0),
               total_methods=len(ranking), semantic_category="", annotation_notes="")
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--c-index", required=True, type=Path)
    parser.add_argument("--labels", required=True, type=Path)
    parser.add_argument("--patches", required=True, type=Path)
    parser.add_argument("--split", default="eval")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    index = load(args.c_index)
    base = args.c_index.parent
    labels = {r["bug_id"]: r["faulty_methods"] for r in load(args.labels)["records"]}
    rows = [characterise(bug, base, labels, args.patches, args.split) for bug in index["bugs"]]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {args.output}")


if __name__ == "__main__":
    main()
