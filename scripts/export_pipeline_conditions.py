#!/usr/bin/env python3
"""Export per-bug pipeline conditions of the evaluation rerank runs as one CSV.

Label-free by construction: it reads only B result files and A model inputs, never labels, patches or
baseline hit ranks. C joins the rows with its labels for the bug-characteristic analysis.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]

# Evaluation runs with the frozen configuration (all 20 candidates shown, prompt v2, 5 samples).
RUNS = (
    ("langexp1023-opus-v2-k20-s5", "lang-expansion-20261023", "main"),
    ("langexp1023-haiku-v2-k20-s5", "lang-expansion-20261023", "extra-haiku"),
    ("langfinal1130-opus-v2-k20-s5", "lang-final-20261130", "main"),
    ("langfinal1130-haiku-v2-k20-s5", "lang-final-20261130", "extra-haiku"),
    ("math1129-opus-v2-k20-s5", "math-20261129", "main"),
    ("math1129-haiku-v2-k20-s5", "math-20261129", "extra-haiku"),
    ("mathfinal1130-opus-v2-k20-s5", "math-final-20261130", "main"),
    ("mathfinal1130-haiku-v2-k20-s5", "math-final-20261130", "extra-haiku"),
)

COLUMNS = (
    "bug_id", "project", "cohort", "run_id", "role", "model",
    "samples_planned", "samples_not_ok", "samples_repaired", "samples_retried",
    "candidates_shown", "zero_score_candidates", "sbfl_top1_tie_size",
    "failing_tests", "failing_test_classes", "test_sources_omitted", "helpers_included", "helpers_omitted_for_budget",
    "stack_marked_candidates", "truncated_candidates", "estimated_prompt_tokens", "context_over_budget",
    "sample_kendall_tau_mean", "sample_top1_agreement",
    "single_top1_differs_from_sbfl", "mean_top1_differs_from_sbfl", "fused050_top1_differs_from_sbfl",
    "grounded_rate", "calls", "input_tokens", "output_tokens", "cost_usd", "latency_s",
)


def rows_for_run(run_id: str, cohort: str, role: str):
    run_dir = REPOSITORY / "results/rerank" / run_id
    summary = json.loads((run_dir / "summary.json").read_text())
    input_dir = REPOSITORY / summary["input_dir"]
    index = json.loads((input_dir / "index.json").read_text())
    for entry in sorted(index["bugs"], key=lambda item: (item["bug_id"].split("-")[0], int(item["bug_id"].split("-")[1]))):
        bug_id = entry["bug_id"]
        result = json.loads((run_dir / f"{bug_id}.json").read_text())
        model_input = json.loads((input_dir / f"{bug_id}.json").read_text())
        kinds = Counter(event["kind"] for event in result["degradations"])
        tests_omitted = sum(event.get("count", 1) for event in result["degradations"]
                            if event["kind"] == "test_source_omitted")
        candidates = model_input["candidates"]
        sbfl_top1 = result["rankings"]["sbfl"][0]
        stability = result["mean_rank_stats"].get("stability") or {}
        context, cost = result["context"], result["cost"]
        yield {
            "bug_id": bug_id, "project": model_input["project"], "cohort": cohort, "run_id": run_id, "role": role,
            "model": result["config"]["model"],
            "samples_planned": len(result["samples"]),
            "samples_not_ok": sum(sample["status"] != "ok" for sample in result["samples"]),
            "samples_repaired": kinds.get("sample_repaired", 0),
            "samples_retried": kinds.get("sample_retried", 0),
            "candidates_shown": len(context["shown"]),
            "zero_score_candidates": sum(candidate["ochiai_score"] == 0 for candidate in candidates),
            "sbfl_top1_tie_size": candidates[0]["tie_size"],
            "failing_tests": len(model_input["failing_tests"]),
            "failing_test_classes": len({test["executed_class"] for test in model_input["failing_tests"]}),
            "test_sources_omitted": tests_omitted,
            "helpers_included": context["helpers_included"],
            "helpers_omitted_for_budget": context["helpers_omitted_for_budget"],
            "stack_marked_candidates": len(context["stack_marked_candidates"]),
            "truncated_candidates": kinds.get("method_truncated", 0),
            "estimated_prompt_tokens": context["estimated_tokens"],
            "context_over_budget": kinds.get("context_over_budget", 0) > 0,
            "sample_kendall_tau_mean": stability.get("pairwise_kendall_tau_mean"),
            "sample_top1_agreement": stability.get("top1_agreement"),
            "single_top1_differs_from_sbfl": result["rankings"]["single"][0] != sbfl_top1,
            "mean_top1_differs_from_sbfl": result["rankings"]["mean"][0] != sbfl_top1,
            "fused050_top1_differs_from_sbfl": result["fused"]["mean"]["0.50"][0] != sbfl_top1,
            "grounded_rate": result["evidence_summary"].get("grounded_rate"),
            "calls": cost["calls"], "input_tokens": cost["input_tokens"], "output_tokens": cost["output_tokens"],
            "cost_usd": cost["cost_usd"], "latency_s": cost["latency_s"],
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(REPOSITORY / "results/rerank/pipeline_conditions.csv"))
    args = parser.parse_args()
    rows = [row for run_id, cohort, role in RUNS for row in rows_for_run(run_id, cohort, role)]
    with open(args.output, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows ({len({row['bug_id'] for row in rows})} bugs) to {args.output}")


if __name__ == "__main__":
    main()
