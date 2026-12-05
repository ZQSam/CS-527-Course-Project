"""Map developer patch edits to A's existing buggy methods using the pinned C release."""
import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from import_person_a import D4J_COMMIT, blob, check, map_changes, sha, verify_ranking


def map_file(section, raw, methods):
    old, new = re.search(rb"(?m)^index ([0-9a-f]+)\.\.([0-9a-f]+)", section).groups()
    check(blob(raw).startswith(new.decode()), "Buggy source blob mismatch")
    lines = raw.splitlines(keepends=True)
    rebuilt, consumed, changes = [], 0, []
    hunks = re.split(rb"(?m)^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n", section)
    check(len(hunks) > 1, "Missing hunks")
    for i in range(1, len(hunks), 5):
        a, n, b, m, body = hunks[i:i + 5]
        start = int(b) - 1
        check(start >= consumed, "Overlapping hunks")
        rebuilt.extend(lines[consumed:start])
        check(len(rebuilt) == int(a) - 1, "Fixed hunk offset mismatch")
        fixed_side, buggy_side, changed = [], [], []
        def flush():
            if changed:
                positions = [pos for sign, pos in changed if sign == b"+"]
                changes.append(dict(buggy_lines=positions, insertion_gap=None if positions else changed[0][1] - 1))
                changed.clear()
        for row in body.splitlines(keepends=True):
            sign, data = row[:1], row[1:]
            check(sign in (b" ", b"-", b"+"), "Unexpected diff line")
            if sign == b" ":
                flush()
            else:
                changed.append((sign, start + len(buggy_side) + 1))
            if sign != b"+":
                fixed_side.append(data)
            if sign != b"-":
                buggy_side.append(data)
        flush()
        check(len(fixed_side) == int(n or 1) and len(buggy_side) == int(m or 1), "Hunk size mismatch")
        consumed = start + len(buggy_side)
        check(lines[start:consumed] == buggy_side, "Buggy-side context mismatch")
        rebuilt.extend(fixed_side)
    fixed_blob = blob(b"".join(rebuilt + lines[consumed:]))
    check(fixed_blob.startswith(old.decode()), "Fixed source blob mismatch")
    return map_changes(dict(changes=changes, buggy_blob=blob(raw), fixed_blob=fixed_blob), methods)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("archive", "release", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--defects4j", required=True, type=Path, help="Defects4J v2.0.0 checkout")
    args = parser.parse_args()
    release = json.loads(args.release.read_text())
    with args.archive.open("rb") as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    check(digest.hexdigest() == release["C"]["sha256"], "Archive hash differs from release")
    benchmark = args.defects4j / "framework/projects"
    rows = []
    with ZipFile(args.archive) as z:
        def read(name):
            return json.loads(z.read(name))
        entries = read("index.json")["bugs"]
        check([e["bug_id"] for e in entries] == release["bugs"], "Release cohort mismatch")
        for entry in entries:
            bug = entry["bug_id"]
            project, number = bug.split("-")
            row = dict(bug_id=bug)
            rows.append(row)
            model = read(entry["model_input"])
            meta = next(r for r in csv.DictReader((benchmark/project/"active-bugs.csv").open()) if r["bug.id"]==number)
            check(model["provenance"]["defects4j_commit"] == D4J_COMMIT and model["provenance"]["original_buggy_revision"] == meta["revision.id.buggy"], "Revision mismatch")
            record = read(entry["methods"])
            check(record["provenance"]["checkout_head"] == entry["checkout_head"] == model["provenance"]["checkout_head"], "Checkout mismatch")
            methods = record["methods"]
            ids = {m["method_id"] for m in methods}
            ranks = read(entry["rankings"]["ochiai"])["methods"]
            verify_ranking(ranks, ids, "ochiai")
            check([m["method_id"] for m in model["candidates"]] == [m["method_id"] for m in ranks[:20]], "Candidate mismatch")
            patch = (benchmark/project/"patches"/f"{number}.src.patch").read_bytes()
            row.update(patch_sha256=sha(patch), checkout=entry["checkout_head"])
            found, outside, evidence = set(), 0, []
            try:
                for section in re.split(rb"(?m)(?=^diff --git )", patch)[1:]:
                    path = re.search(rb"(?m)^\+\+\+ b/([^\n]+)", section).group(1).decode()
                    raw = z.read(entry["source_checkout"] + "/" + path)
                    file_methods = [m for m in methods if m["source_path"] == path]
                    file_hash = sha(raw)
                    check(all(m["source_sha256"] == file_hash for m in file_methods), "Method index source hash mismatch")
                    mapping = map_file(section, raw, file_methods)
                    found.update(mapping["mapped_method_ids"])
                    outside += len(mapping["outside_method_changes"])
                    evidence.append(dict(path=path, **mapping))
            except (ValueError, KeyError, AttributeError) as exc:
                row.update(status="mapping_review", issue=str(exc))
                continue
            row.update(status="mixed_scope" if found and outside else "mapped" if found else "outside_only",
                       mapped_methods=sorted(found), outside_locations=outside, files=evidence,
                       first_ochiai_rank=next((r["sbfl_rank"] for r in ranks if r["method_id"] in found),None))
    args.output.write_text(json.dumps(dict(release=release["release_id"], archive_sha256=digest.hexdigest(),
        failed_collection=release["failed_bugs"], records=rows),indent=2)+"\n")


if __name__ == "__main__":
    main()
