# Milestone 2: Person A coverage and baseline ranking

Run: `20261201T074045430240Z`

Coverage and SBFL outputs only. Patch labels and Top-k/MRR evaluation belong to Person C.

| Bug | Status | Passing | Failing | Zero-hit completed tests | Parsed methods | GZoltar Ochiai check |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Math-23 | complete | 3379 | 1 | 7 | 5347 | matched |
| Math-30 | complete | 3003 | 1 | 8 | 5051 | matched |
| Math-32 | complete | 2881 | 1 | 8 | 5031 | matched |
| Math-33 | complete | 2862 | 1 | 7 | 5005 | matched |
| Math-34 | complete | 2849 | 1 | 7 | 5002 | matched |

## Math-23

- [Execution/provenance record](runs/20261201T074045430240Z/Math-23/result.json)
- [Normalized per-test coverage](../../../data/coverage/math-final-20261130/20261201T074045430240Z/Math-23/coverage.json)
- [Complete Ochiai ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-23/ochiai.csv)
- [Complete DStar ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-23/dstar.csv)
- [Top candidates with buggy source](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-23/top20.json)
- [Mapping and reference checks](runs/20261201T074045430240Z/Math-23/validation.json)

## Math-30

- [Execution/provenance record](runs/20261201T074045430240Z/Math-30/result.json)
- [Normalized per-test coverage](../../../data/coverage/math-final-20261130/20261201T074045430240Z/Math-30/coverage.json)
- [Complete Ochiai ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-30/ochiai.csv)
- [Complete DStar ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-30/dstar.csv)
- [Top candidates with buggy source](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-30/top20.json)
- [Mapping and reference checks](runs/20261201T074045430240Z/Math-30/validation.json)

## Math-32

- [Execution/provenance record](runs/20261201T074045430240Z/Math-32/result.json)
- [Normalized per-test coverage](../../../data/coverage/math-final-20261130/20261201T074045430240Z/Math-32/coverage.json)
- [Complete Ochiai ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-32/ochiai.csv)
- [Complete DStar ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-32/dstar.csv)
- [Top candidates with buggy source](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-32/top20.json)
- [Mapping and reference checks](runs/20261201T074045430240Z/Math-32/validation.json)

## Math-33

- [Execution/provenance record](runs/20261201T074045430240Z/Math-33/result.json)
- [Normalized per-test coverage](../../../data/coverage/math-final-20261130/20261201T074045430240Z/Math-33/coverage.json)
- [Complete Ochiai ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-33/ochiai.csv)
- [Complete DStar ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-33/dstar.csv)
- [Top candidates with buggy source](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-33/top20.json)
- [Mapping and reference checks](runs/20261201T074045430240Z/Math-33/validation.json)

## Math-34

- [Execution/provenance record](runs/20261201T074045430240Z/Math-34/result.json)
- [Normalized per-test coverage](../../../data/coverage/math-final-20261130/20261201T074045430240Z/Math-34/coverage.json)
- [Complete Ochiai ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-34/ochiai.csv)
- [Complete DStar ranking](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-34/dstar.csv)
- [Top candidates with buggy source](../../../data/sbfl/math-final-20261130/20261201T074045430240Z/Math-34/top20.json)
- [Mapping and reference checks](runs/20261201T074045430240Z/Math-34/validation.json)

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

- [20261201T055324131414Z](runs/20261201T055324131414Z/summary.json): Math-22 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-23 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-25 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-27 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-28 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-29 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-30 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-31 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-32 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-33 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-34 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first; Math-35 at provenance: ValueError: No successful Milestone 1 baseline; reproduce this bug first
