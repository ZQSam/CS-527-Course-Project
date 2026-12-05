"""Reconcile the pinned B outputs with the frozen C categories and method targets."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from import_person_b import GitSource, adapt_run, request_cost_summary
from evaluate import score_record, require
sys.path.insert(0, str(HERE.parents[2]))
from rerank.validate import validate_response

REV = "178a02dd9fbdf062fd3a65f2be08e48477f9aaac"
A_REV = "83a27b29fe0462d1ba0bd58e634458258b8202af"
MID = HERE.parent / "cohorts/lang-expansion-20261023"
RUNS = [
    ("langexp1023", "lang-expansion-20261023", "midterm", "Lang"),
    ("langfinal1130", "lang-final-20261130", "final-expansion", "Lang"),
    ("math1129", "math-20261129-retry1", "math-first20", "Math"),
    ("mathfinal1130", "math-final-20261130", "final-expansion", "Math"),
]
VARIANTS = ("single", "mean", "mean-fused-0.50")


def read_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def ranks(rank):
    return [int(bool(rank) and rank <= k) for k in (1, 3, 5)] + [1 / rank if rank and rank <= 20 else 0]


def main():
    out = HERE / "model_results"
    source = GitSource(HERE.parents[2], REV)
    ledger = read_csv(HERE / "case_status.csv")
    manifest = json.loads((MID / "manifest.json").read_text())
    targets = {r["bug_id"]: set(r["faulty_methods"]) for r in json.loads((MID / "labels.json").read_text())["records"]}
    for file in ("lang_final_mapping.json", "math_retry1_mapping.json", "math_final_mapping.json"):
        for r in json.loads((HERE / file).read_text())["records"]:
            targets[r["bug_id"]] = set(r["mapped_methods"])
    cases = {r["bug_id"]: r for r in ledger if r["collection"] == "ready"}
    require(len(cases) == 92 and set(cases) == set(targets), "C cohort mismatch")
    conditions = list(csv.DictReader(source.read("results/rerank/pipeline_conditions.csv").decode().splitlines()))
    cond = {(r["run_id"], r["bug_id"]): r for r in conditions}
    require(len(cond) == len(conditions) == 184, "Condition keys")
    records, costs, audit, attempts, condition_keys = [], [], [], [], set()
    for prefix, batch, cohort, project in RUNS:
        ids = [b for b, r in cases.items() if b.startswith(project + "-") and r["cohort"] == cohort]
        inputs = f"data/batches/{batch}/B"
        require(not source.git("diff", "--name-only", A_REV, REV, "--", inputs), "B inputs differ from A")
        for model in ("opus", "haiku"):
            run = f"{prefix}-{model}-v2-k20-s5"
            summary = json.loads(source.read(f"results/rerank/{run}/summary.json"))
            require(summary["input_dir"] == inputs and {r["bug_id"] for r in summary["bugs"]} == set(ids), "Wrong run cohort")
            docs, inspection, calls = adapt_run(source, run, {**manifest, "bugs": [{"bug_id": b} for b in ids]})
            attempts += calls
            for item in inspection["bugs"]:
                require(item["shown"] == 20 and item["dropped"] == 0 and item["samples_planned"] == 5, "Candidate/sample scope changed")
            total = request_cost_summary(calls)
            require(abs(sum(float(cond[run,b]["cost_usd"]) for b in ids)-summary["totals"]["cost_usd"]) < .000001, "Cost reconciliation")
            audit.append(dict(run=run, inputs=len(ids), **total, sample_states=dict(sum(
                (Counter(b["sample_status_counts"]) for b in inspection["bugs"]), Counter()))))
            logs = [json.loads(line) for line in source.read(f"results/rerank/{run}/calls.jsonl").splitlines()]
            logged = {a["cache_key"]: a for a in logs}
            require(len(logged) == len(logs) == len(calls), "Incomplete call log")
            for doc in docs:
                variant = doc["configuration"]["variant"]
                if variant not in VARIANTS:
                    continue
                cfg = doc["configuration"]["b_config"]
                require(cfg["model_key"] == model and cfg["code"]["code_sha256"] == "8aca713913e872a45cac8c1755f4e215b6e5297e4a4ef1d5109183738da7da54" and
                        cfg["prompt_version"] == "v2" and cfg["sampling"]["base_seed"] == 527 and cfg["fusion"]["primary_weight"] == .5, "Configuration drift")
                require({r["bug_id"] for r in doc["records"]} == set(ids), "Missing predictions")
                for r in doc["records"]:
                    bug = r["bug_id"]
                    c = cond[run, bug]
                    condition_keys.add((run,bug))
                    if variant == "mean":
                        raw = json.loads(source.read(f"results/rerank/{run}/{bug}.json"))
                        for sample in raw["samples"]:
                            labels = sample["labels"]
                            require(list(labels.values()) == sample["display_order"] and set(labels.values()) == set(r["candidate_method_ids"]), "Display mapping")
                            for attempt in sample["attempts"]:
                                log = logged[attempt["cache_key"]]
                                require(log["bug_id"] == bug and log["sample_index"] == sample["sample_index"] and
                                        all(log[k] == val for k,val in attempt.items() if k != "raw_response"), "Call log mismatch")
                                parsed = validate_response(attempt["raw_response"], list(labels))
                                require(parsed["status"] == attempt["status"], "Raw response status mismatch")
                            # In these eight runs every retry ended in a valid last response.
                            require(not parsed["missing"] and parsed["status"] == sample["status"] and
                                    [labels[k] for k in parsed["ranking"]] == sample["ranking"], "Raw response order mismatch")
                        sample_costs = [round(sum(a["cost_usd"] for a in s["attempts"]), 6) for s in raw["samples"]]
                        require(round(sum(sample_costs), 6) == float(c["cost_usd"]), "Per-bug cost mismatch")
                    costs.append(dict(bug=bug, project=project, cohort=batch, model=model, variant=variant, usd=r["usage"]["cost_usd"]))
                    if not targets[bug]:
                        continue
                    score = score_record(bug, targets[bug], r, "candidates", 20)
                    case = cases[bug]
                    require(score["candidate_hit"] == (case["ochiai_top20_contains_target"] == "True"), "Candidate target mismatch")
                    records.append(dict(bug_id=bug, project=project, batch=batch, tags=case["tags"], model=model,
                        variant=variant, status=score["status"], ochiai_rank=int(case["ochiai_rank"]),
                        model_rank=score["first_hit_rank"], candidate_hit=score["candidate_hit"],
                        stack_visible=int(c["stack_marked_candidates"])>0, truncated=int(c["truncated_candidates"])>0))
    require(condition_keys == set(cond) and len(records)==89*6 and len(costs)==92*6,"Incomplete reconciliation")
    bad = [(r["bug_id"], r["model"], r["variant"], r["status"]) for r in records if r["status"]!="ok"]
    require(set(bad)=={("Math-15","haiku",v,"parse_error") for v in VARIANTS},"Unexpected failure status")
    groups = defaultdict(list)
    for r in records:
        tags = r["tags"].split("+")
        keys = ["all", r["project"], r["batch"], *["tag/"+t for t in tags],
                *[r["project"]+"/tag/"+t for t in tags],
                "stack/"+str(r["stack_visible"]), "truncated/"+str(r["truncated"])]
        for group in keys:
            groups[group,r["model"],r["variant"]].append(r)
    metrics = []
    for (g,m,v), rr in groups.items():
        base = [ranks(x["ochiai_rank"]) for x in rr]
        res = [ranks(x["model_rank"]) for x in rr]
        shifts = [y[-1]-x[-1] for x,y in zip(base,res)]
        row = dict(group=g,model=m,variant=v,n=len(rr),candidate_hits=sum(x["candidate_hit"] for x in rr))
        for i,k in enumerate(("top1","top3","top5","mrr20")):
            x,y = [sum(z[i] for z in values) for values in (base,res)]
            if i<3:
                row.update({f"baseline_{k}_hits":x,f"model_{k}_hits":y,f"delta_{k}_pp":round(100*(y-x)/len(rr),4)})
            else:
                row.update(baseline_mrr20=round(x/len(rr),6),model_mrr20=round(y/len(rr),6),delta_mrr20=round((y-x)/len(rr),6))
        row.update(improved=sum(d>0 for d in shifts),tied=shifts.count(0),regressed=sum(d<0 for d in shifts))
        metrics.append(row)
    costrows=[]
    for g in ["all","Lang","Math"]+[item[1] for item in RUNS]:
        for m in ("opus","haiku"):
            for v in VARIANTS[:2]:
                values=[r["usd"] for r in costs if g in ("all",r["project"],r["cohort"]) and r["model"]==m and r["variant"]==v]
                costrows.append(dict(group=g, model=m, variant=v, n=len(values), recorded_usd=round(sum(values),6),usd_per_bug=round(mean(values),6)))
    out.mkdir(exist_ok=True)
    write_csv(out/"per_bug.csv", records)
    write_csv(out/"paired_scores.csv", metrics)
    write_csv(out/"costs.csv", costrows)
    (out/"audit.json").write_text(json.dumps(dict(b_revision=REV,inputs=92,eligible=89,runs=audit,
        evaluation_requests=request_cost_summary(attempts),strict_failures=bad),indent=2)+"\n")
    for r in ledger:
        if r["bug_id"] in cases:
            r["llm_evaluation"]="scored" if targets[r["bug_id"]] else "output_verified_outside_method_scope"
    write_csv(HERE/"case_status.csv",ledger)


if __name__ == "__main__":
    main()
