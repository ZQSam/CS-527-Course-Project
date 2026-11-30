# Milestone 2: Person A coverage and baseline ranking

Run: `20261130T180229745379Z`

Coverage and SBFL outputs only. Patch labels and Top-k/MRR evaluation belong to Person C.

| Bug | Status | Passing | Failing | Zero-hit completed tests | Parsed methods | GZoltar Ochiai check |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Math-18 | complete | 3454 | 1 | 8 | 5415 | matched |
| Math-19 | complete | 3448 | 1 | 7 | 5409 | matched |
| Math-20 | complete | 3447 | 1 | 8 | 5409 | matched |

## Math-18

- [Execution/provenance record](runs/20261130T180229745379Z/Math-18/result.json)
- [Normalized per-test coverage](../../../data/coverage/math-20261129/20261130T180229745379Z/Math-18/coverage.json)
- [Complete Ochiai ranking](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-18/ochiai.csv)
- [Complete DStar ranking](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-18/dstar.csv)
- [Top candidates with buggy source](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-18/top20.json)
- [Mapping and reference checks](runs/20261130T180229745379Z/Math-18/validation.json)

## Math-19

- [Execution/provenance record](runs/20261130T180229745379Z/Math-19/result.json)
- [Normalized per-test coverage](../../../data/coverage/math-20261129/20261130T180229745379Z/Math-19/coverage.json)
- [Complete Ochiai ranking](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-19/ochiai.csv)
- [Complete DStar ranking](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-19/dstar.csv)
- [Top candidates with buggy source](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-19/top20.json)
- [Mapping and reference checks](runs/20261130T180229745379Z/Math-19/validation.json)

## Math-20

- [Execution/provenance record](runs/20261130T180229745379Z/Math-20/result.json)
- [Normalized per-test coverage](../../../data/coverage/math-20261129/20261130T180229745379Z/Math-20/coverage.json)
- [Complete Ochiai ranking](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-20/ochiai.csv)
- [Complete DStar ranking](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-20/dstar.csv)
- [Top candidates with buggy source](../../../data/sbfl/math-20261129/20261130T180229745379Z/Math-20/top20.json)
- [Mapping and reference checks](runs/20261130T180229745379Z/Math-20/validation.json)

## Interpretation

- The test cohort comes from a validated Defects4J full-suite run. Discovery-only tests are recorded, not added.
- Explicit completion logs account for zero-hit tests omitted by GZoltar's CSV. No missing outcome is assumed to pass.
- Each physical source line uses the OR of its spectrum columns per test. A method receives its maximum line score.
- Concrete production methods/constructors with no recorded hits remain in the full ranking with score zero.
- Equal scores retain rank_min/rank_max and tie_size. method_id only stabilizes their displayed order.
- DStar uses exponent 2. Its infinite scores are the JSON string Infinity, not a nonstandard JSON number.
- Source initializers and implicit/compiler-generated members without a declared method are retained in mapping diagnostics.
- No patch labels, fixed code, or model requests are used. No Top-k accuracy or MRR is claimed.

## Preserved development failures

- [20261130T064019935270Z](runs/20261130T064019935270Z/summary.json): Math-18 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-19 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-20 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first
