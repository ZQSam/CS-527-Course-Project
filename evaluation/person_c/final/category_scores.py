"""Aggregate one existing Person C evaluation summary at a time."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

TAGS = set("text boundary guard numeric state type uncertain".split())


def indexed(rows):
    result = {}
    for row in rows:
        key = row["bug_id"]
        if key in result:
            raise ValueError(f"Duplicate bug: {key}")
        result[key] = row
    return result


def aggregate(summary, annotations, model, baseline, first_pass):
    configs = {item["configuration_id"]: item for item in summary["scores"]}
    baseline_rows = indexed(configs[baseline]["per_bug"])
    model_rows = indexed(configs[model]["per_bug"])
    if not baseline_rows or baseline_rows.keys() != model_rows.keys():
        raise ValueError("Comparison requires the same nonempty cohort for both systems")
    if summary["rank_cutoff"] != 20:
        raise ValueError("Expected MRR@20")
    groups = defaultdict(list)
    for bug, before in baseline_rows.items():
        after = model_rows[bug]
        a = annotations[bug]
        if not first_pass and (a["category_review"] != "reviewed" or not a["reviewer"].strip() or not a["reviewed_tags"]):
            raise ValueError(f"{bug}: reviewed tags and reviewer required")
        tags = (a["reviewed_tags"] or a["category_tags"]).split("+")
        if not set(tags) <= TAGS or len(tags) != len(set(tags)):
            raise ValueError(f"Invalid tags: {bug}")
        if before["candidate_hit"] is None or before["candidate_hit"] != after["candidate_hit"]:
            raise ValueError(f"Incompatible candidate sets: {bug}")
        for group in ["all", "project/" + a["project"], *["category/" + tag for tag in tags]]:
            groups[group].append((before, after))
    for name, pairs in sorted(groups.items()):
        n = len(pairs)
        row = {"group": name, "n": n, "candidate_hits": sum(b["candidate_hit"] for b, _ in pairs)}
        for metric in ["top1", "top3", "top5", "reciprocal_rank"]:
            old = sum(b[metric] for b, _ in pairs) / n
            new = sum(a[metric] for _, a in pairs) / n
            key = "mrr20" if metric == "reciprocal_rank" else metric
            row.update({baseline_key: round(val, 6) for baseline_key, val in
                        [(f"baseline_{key}", old), (f"model_{key}", new)]})
            diff = new - old
            if key == "mrr20":
                row["delta_mrr20"] = round(diff, 6)
            else:
                row[f"delta_{key}_pp"] = round(100 * diff, 4)
        changes = [a["reciprocal_rank"] - b["reciprocal_rank"] for b, a in pairs]
        row.update(improved=sum(v > 0 for v in changes), tied=changes.count(0), regressed=sum(v < 0 for v in changes))
        yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--model", required=True)
    parser.add_argument("--baseline", default="ochiai")
    parser.add_argument("--annotations", type=Path, default=Path(__file__).with_name("annotations.csv"))
    parser.add_argument("--first-pass", action="store_true", help="Allow provisional tags in exploratory tables")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    with args.annotations.open(newline="") as f:
        annotations = indexed(csv.DictReader(f))
    rows = list(aggregate(json.loads(args.summary.read_text()), annotations, args.model, args.baseline, args.first_pass))
    with args.output.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
