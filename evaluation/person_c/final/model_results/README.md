# Final evaluation: SBFL and LLM reranking

On the 89 bugs with patch-mapped method targets, five-sample Opus placed a target first on 83, compared with 44 for Ochiai. The improvement held on Math (15 → 38 of 42) and Lang (29 → 45 of 47). Equal-weight fusion reduced Opus Top-1 to 65. These results compare fixed configurations on the same bugs.

Of 100 registered bugs, 8 failed collection and 3 had no existing-method target. B produced both models' outputs on all 92 collected inputs. The 89 eligible bugs include four candidate misses. With the first 20 Ochiai candidates fixed, the highest achievable Top-1 is 85/89. End-to-end, five-sample Opus produced a correct first method on 83/100 registered cases. The other 17 include the collection and mapping limitations above.

| Method | Top-1 / 89 | Top-3 / 89 | Top-5 / 89 | MRR@20 | Lang Top-1 / 47 | Math Top-1 / 42 | Recorded USD / input bug |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ochiai | 44 | 65 | 75 | .6343 | 29 | 15 | — |
| DStar | 44 | 65 | 74 | .6346 | 29 | 15 | — |
| Opus single | 84 | 85 | 85 | .9494 | 45 | 39 | .0420 |
| Opus mean of five | 83 | 85 | 85 | .9438 | 45 | 38 | .2102 |
| Opus mean fused at 0.50 | 65 | 78 | 81 | .8129 | 37 | 28 | .2102 |
| Haiku single | 70 | 79 | 82 | .8459 | 41 | 29 | .0012 |
| Haiku mean of five | 74 | 82 | 83 | .8787 | 43 | 31 | .0060 |
| Haiku mean fused at 0.50 | 64 | 76 | 79 | .7974 | 38 | 26 | .0060 |

Costs use all 92 input bugs. Single uses sample 0, and fusion reuses the five-sample run. Across the eight selected runs, the 925 unique recorded attempts total $19.88691, including the two midterm runs. This is an estimate from recorded calls. No API calls were made during scoring. The fixed evaluation does not select a fusion weight on the test bugs.

## Which bugs improved?

The unit is one eligible bug. Tags can overlap. Each row compares Ochiai with five-sample Opus. The full CSV also covers single, fusion, Haiku, individual batches, tags within project, stack visibility and truncation.

| Semantic category | Eligible bugs | Top-1 before → after | Gain (percentage points) | Change in MRR@20 |
|---|---:|---:|---:|---:|
| Text / parsing | 25 | 17 → 24 | +28.0 | +.2122 |
| Boundary | 24 | 12 → 22 | +41.7 | +.3048 |
| Input / exception handling | 22 | 10 → 22 | +54.5 | +.3436 |
| Numeric | 29 | 17 → 29 | +41.4 | +.3221 |
| State / data flow | 18 | 5 → 15 | +55.6 | +.4204 |
| Type / contract | 13 | 5 → 10 | +38.5 | +.2282 |

On the 89 eligible bugs, Opus mean improved reciprocal rank for 39, tied for 50 and regressed on zero against Ochiai. Haiku mean improved 40, tied 46 and regressed on 3, including the strict parse failure. For Opus mean, bugs with at least one stack-marked candidate went from 15 to 30 first hits (33 cases), and those without one went from 29 to 53 (56 cases). These are descriptive groups. Their starting ranks and project composition differ, and text cases all come from Lang. This does not isolate the effect of stack context, bug type or model memorization.

## Three cases for the presentation

- **Improvement, Math-40.** The developer patch changes endpoint weights in a root solver. Its method started at Ochiai rank 12 and moved to rank 1 under Opus mean. The initial shortlist contained the method but gave it low priority.
- **Regression, Lang-49.** The fix normalizes the denominator when reducing a zero fraction. Ochiai ranked the target first; Haiku mean moved it to second. This is a valid ranking that became worse, distinct from a malformed model response.
- **Candidate miss, Math-14.** The fix uses a diagonal representation for the weight matrix and a specialized square-root path. Its first target ranked 21st, one place outside the model input. All variants receive zero credit here.

## Acceptance and reproduction

C used B commit 178a02dd9fbdf062fd3a65f2be08e48477f9aaac. The checked B inputs are unchanged from A commit 83a27b29. C checked run coverage, input hashes, displayed IDs, candidate order, raw response parsing and order, call logs, sample aggregation, fusion and recorded costs. Per-sample rounding explains sub-cent differences between summed attempts and B's rounded displays. Frozen scoring counts the repaired Math-15 Haiku sample 0 as a parse error. Single, mean and fusion receive zero on that bug and retain it in the denominator. No rerun is needed.

From the repository root:

    git fetch origin person-b/final-20261202
    python3 evaluation/person_c/final/score_final_models.py

[Paired metrics](paired_scores.csv) · [Per-bug evidence](per_bug.csv) · [Recorded costs](costs.csv) · [Acceptance audit](audit.json) · [100-case ledger](../case_status.csv) · [B's run handoff](https://github.com/ZQSam/CS-527-Course-Project/blob/178a02d/docs/person_b_final.md)
