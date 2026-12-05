"""Score published SBFL rankings against C's patch-mapped methods before LLM scoring."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

from map_release import check, verify_ranking


def score(archive, mapping, release, revision, annotations):
    with archive.open("rb") as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    check(digest.hexdigest() == mapping["archive_sha256"] == release["C"]["sha256"], "Archive mismatch")
    mapped = {r["bug_id"]: r for r in mapping["records"]}
    check(list(mapped) == release["bugs"], "Mapping cohort mismatch")
    rows = []
    with ZipFile(archive) as z:
        def read(path):
            return json.loads(z.read(path))
        for e in read("index.json")["bugs"]:
            bug = e["bug_id"]
            label = mapped[bug]
            check(annotations[bug]["patch_sha256"] == label["patch_sha256"], "Annotation patch mismatch")
            target = set(label.get("mapped_methods", []))
            raw = z.read(e["model_input"])
            bfile = release["B"]["directory"] + "/" + bug + ".json"
            published = subprocess.check_output(["git", "show", revision + ":" + bfile],
                                                cwd=Path(__file__).resolve().parents[3])
            check(published == raw, "B/C input mismatch for " + bug)
            candidates = [c["method_id"] for c in json.loads(raw)["candidates"]]
            ids = {m["method_id"] for m in read(e["methods"])["methods"]}
            check(target <= ids, "Unrecognized target method")
            parent = e["validation"].rsplit("/", 1)[0]
            repro = read(read(parent + "/result.json")["provenance"]["baseline_result"])
            validation = read(e["validation"])["coverage"]
            row = dict(bug_id=bug, mapping_status=label["status"], targets=len(target),
                       candidate_hit=bool(target.intersection(candidates)) if target else None,
                       excluded_tests=validation.get("excluded_instrumentation_only_failures", []),
                       flaky_tests=repro.get("flaky_full_suite_failures", []))
            for metric in ("ochiai", "dstar"):
                ranks = read(e["rankings"][metric])["methods"]
                verify_ranking(ranks, ids, metric)
                row[metric] = next((r["sbfl_rank"] for r in ranks if r["method_id"] in target), None)
                if metric == "ochiai":
                    check(candidates == [r["method_id"] for r in ranks[:20]], "Candidate order mismatch")
                    check(row[metric] == label.get("first_ochiai_rank"), "Mapped rank mismatch")
            rows.append(row)
    check([r["bug_id"] for r in rows] == release["bugs"], "Score cohort mismatch")
    usable = [r for r in rows if r["targets"]]
    scores = {}
    for metric in ("ochiai", "dstar"):
        ranks = [r[metric] for r in usable]
        hits = {f"top{k}_hits": sum(rank <= k for rank in ranks) for k in (1, 3, 5, 10, 20, 50)}
        scores[metric] = dict(n=len(ranks), **hits,
                              mrr20=sum(1/rank for rank in ranks if rank <= 20)/len(ranks) if ranks else None)
    return dict(release=release["release_id"], input_revision=revision,
                archive_sha256=digest.hexdigest(), registered=release["requested_bugs"],
                failed_collection=release["failed_bugs"], scores=scores, records=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("archive", "mapping", "release", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--revision", required=True, help="A git commit containing the published B inputs")
    args = parser.parse_args()
    with Path(__file__).with_name("annotations.csv").open(newline="") as f:
        annotations = {r["bug_id"]: r for r in csv.DictReader(f)}
    result = score(args.archive, json.loads(args.mapping.read_text()), json.loads(args.release.read_text()),
                   args.revision, annotations)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
