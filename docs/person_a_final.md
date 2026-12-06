# Person A：期末评估扩充批次（Lang-15..54、Math-21..50）

分支：`person-a/final-20261130`，起点为 `person-a/math-20261129` 的 `86863a1`（包含 Math 批次和已通用化的采集代码，尚未合入 main）。
对应团队期末计划：评估集扩到 100 个不同 case，Lang、Math 各 50 个。

## 先定清单，再采集

| 项目 | 已有评估 case | 本次新增 | 合计 |
| --- | --- | --- | ---: |
| Lang | Lang-5..14（`lang-expansion-20261023`，10 例） | Lang-15..54（`lang-final-20261130`，40 例） | 50 |
| Math | Math-1..20（`math-20261129`，20 例） | Math-21..50（`math-final-20261130`，30 例） | 50 |

Lang-1/3/4 是中期调参用的开发例，单独保留，不计入这 100 个。

- 选法：在各项目已有 cohort 之外，取 Defects4J v2.0.0 active 清单中编号最小的若干例，只按编号选；数量来自团队的期末目标。
  Lang 的 active 清单只缺 Lang-2，Math-1..106 全部 active，所以两个范围内都没有跳号。
- 登记时，仓库中没有这 70 例的任何覆盖率、排名、标签或 LLM 输出。
- 70 例全部是 evaluation，不在其上调参；模型、提示词、上下文预算、采样和融合权重沿用冻结配置。
- 清单：[lang-final-20261130.json](../configs/cohorts/lang-final-20261130.json)、[math-final-20261130.json](../configs/cohorts/math-final-20261130.json)
- 预登记记录（含配置和采集代码哈希）：[Lang](../results/lang_final_20261130/preregistration.json)、[Math](../results/math_final_20261130/preregistration.json)
- Active 清单：Lang 沿用 `lang-expansion-20261023` 登记过的 [C 证据副本](../evaluation/person_c/real/evidence/active-bugs.csv)，
  Math 沿用 [Math 副本](../configs/cohorts/evidence/math-active-bugs-d4j-v2.0.0.csv)。两者的 SHA-256 已与固定镜像内的清单核对一致。
- 与之前批次相同的政策：不替换失败案例，不按表现删除，保留 baseline 已排第一的案例，保留所有尝试记录。

## 预先写定的重试规则

Math 批次中，Math-18/19/20 因一个计时测试偶发失败而第一次未通过，重试一次后全部成功。为了让重试不成为事后决定，
这次把规则写进了 cohort 的 `policy.operational_retry`：

- 每个 bug 遇到运行失败（checkout、编译、测试结果不符、超时、覆盖率、排名或导出错误）后，最多重跑一次。
- 重跑使用同一份登记配置，只限定到该 bug：复现阶段用只改 `bug_ids` 的派生配置，覆盖率阶段用 `--bugs`。
- 失败的尝试保留。再次失败的 bug 记为失败，留在分母里报告，不替换、不删除。

## 与之前批次相比的改动

| 文件 | 改动 | 是否影响结果 |
| --- | --- | --- |
| `configs/cohorts/*-final-20261130.json` | 新增 `previous_cohorts`（已有 cohort 的 bug 列表）和 `policy.operational_retry` 两个字段 | 否，只是记录 |
| `configs/batches/*-final-20261130/{reproduction,coverage}.json` | 项目、ID、输出路径。Lang 超时与 `lang-expansion-20261023` 相同，Math 超时与 `math-20261129` 相同 | 否 |
| `configs/batches/*-final-20261130/rerank.json` | 复制 B 的冻结配置，只改 `input_dir` | 否 |
| `.gitignore` | 放行两个新的 `results/` 目录 | 否 |

登记时，采集代码、镜像和 Defects4J 版本都没有改动。

登记之后有一项修订：[修订 01](person_a_amendment_01.md)。只在 GZoltar 插桩运行中失败、而在 Defects4J 整套运行中通过的测试，
标为 EXCLUDED，不进入覆盖率矩阵。这项修订在 Lang 第一次采集后提出，Math 开始采集前登记，两个 cohort 都适用。

Math 第一次复现后又有一项修订：[修订 02](person_a_amendment_02.md)，只适用于 `math-final-20261130`。
复现时，触发测试以外多出来的失败测试会单独重跑一次；单独重跑通过，就记为不稳定测试，不再因此判这个 bug 失败。

## Lang 结果（lang-final-20261130）

可用 39/40，Lang-50 失败。B、C 的接手步骤见 [Lang 期末交接说明](person_a_lang_final_handoff.md)。逐例状态见 [status.csv](../results/lang_final_20261130/status.csv)，
所有失败尝试见 [failures.jsonl](../results/lang_final_20261130/failures.jsonl)，发布信息见
[release.json](../data/batches/lang-final-20261130/release.json)。

- 第一次采集：Lang-15～41 共 27 例完成。
- 修订 01 之后重跑覆盖率：Lang-42、44～49、51～54 共 11 例全部完成。
- Lang-43、50 第一次复现失败，原因是触发测试之外多了一个 `StopWatchTest` 计时测试失败；之后各重跑了一次复现：
  - Lang-43 复现通过，覆盖率完成；
  - Lang-50 又多出 `StopWatchTest::testStopWatchSimple` 失败。按规则每例只重跑一次，所以 Lang-50 记为失败，留在分母里，不替换。
- Lang-42～49、51～54 这 12 例，每例都有同样 5 个 `EntitiesPerformanceTest` 方法按修订 01 标为 EXCLUDED，
  记录在各自 `validation.json` 的 `excluded_instrumentation_only_failures` 里。
- 打包时的完整性审计已通过（[artifact-audit.json](../results/lang_final_20261130/artifact-audit.json)）。
  C 数据包 67136241 字节，不到 GitHub 单文件 100 MB 的上限。

## Math 结果（math-final-20261130）

可用 23/30，失败 7 例：Math-22、25、27、28、29、31、35。B、C 的接手步骤见 [Math 期末交接说明](person_a_math_final_handoff.md)。逐例状态见 [status.csv](../results/math_final_20261130/status.csv)，
所有失败尝试见 [failures.jsonl](../results/math_final_20261130/failures.jsonl)，发布信息见
[release.json](../data/batches/math-final-20261130/release.json)。

- **第一次复现：** 18 例通过。另外 12 例（Math-22、23、25、27～35）没有通过，原因都只是多出
  `FixedElapsedTimeTest::testIsSatisfied` 失败。随后登记了[修订 02](person_a_amendment_02.md)。
- **第一次覆盖率：** 复现通过的 18 例全部完成。
- **按修订 02 重跑这 12 例的复现：**
  - 5 例通过。其中 Math-23、32、34 整套运行时计时测试直接通过；Math-30、33 整套运行时失败、单独重跑通过，
    记为 `flaky_full_suite_failures`。这 5 例随后的覆盖率全部完成。
  - 7 例单独重跑时计时测试仍然失败，记为失败，留在分母里，不替换。
- **修订 01 的排除：** Math-21、23、33、34 这 4 例中，计时测试在 GZoltar 下失败，按修订 01 标为 EXCLUDED。
- **审计和数据包：** 打包时的完整性审计已通过（[artifact-audit.json](../results/math_final_20261130/artifact-audit.json)）。
  C 数据包 751031916 字节，超过 GitHub 单文件 100 MB 的上限，只保存在本地，需要另行交给 C。

## 分批和时间

两个 cohort 就是两批：先交 Lang（12/1），再交 Math。

按已测速度粗算（估算，不是测量值）：

| 已测批次 | 复现 | 覆盖率 | 本次规模 | 估算 |
| --- | ---: | ---: | --- | --- |
| Lang-5..14 | 201 s | 371 s | 40 例 | 约 40 分钟 |
| Math-1..20 | 1178 s | 5155 s | 30 例 | 约 2.6 小时 |

已测数值来自 `results/lang_expansion_20261023/` 和 `results/math_20261129/` 下各 run 的起止时间。

C 数据包大小参考：Lang-5..14 为 19925208 字节，Math-1..20 为 1069283572 字节。Math-21..50 的数据包很可能同样超过
GitHub 单文件 100 MB 的限制，需要团队定一个共享网盘目录交付；B 输入和 `release.json` 照常提交到分支。

## 运行（在跑之前批次的那台 WSL2 机器上）

预登记必须先提交，再开始采集。使用同一个镜像 `cs527-fl:d4j2.0.0-gzoltar1.7.3`，不要重建。每个 cohort 依次运行
（`<cohort>` 为 `lang-final-20261130` 或 `math-final-20261130`，`<results>` 为对应的 `results/lang_final_20261130` 或
`results/math_final_20261130`）：

```bash
python3 scripts/check_batch_environment.py --cohort configs/cohorts/<cohort>.json --results-root <results>
bash scripts/run.sh python3 scripts/smoke_defects4j.py --config configs/batches/<cohort>/reproduction.json
bash scripts/run.sh python3 scripts/run_milestone2.py --config configs/batches/<cohort>/coverage.json
bash scripts/run.sh python3 scripts/build_batch_handoff.py --cohort configs/cohorts/<cohort>.json --results-root <results> --destination data/batches/<cohort>
```

按上面的重试规则重跑时，做法与 [Math 批次](person_a_math.md)相同：复现阶段在 `.work/retry/` 下生成只改 `bug_ids` 的派生配置，
覆盖率阶段加 `--bugs`；重跑后发布到新的目标目录（如 `data/batches/<cohort>-retry1`），并先把 `output/handoff/<cohort>/` 移开（不删）。
如果发布到新目录，需要同步告诉 B 修改 `rerank.json` 的 `input_dir`。

## 提交前还要团队确认

- C 数据包的共享网盘目录。
- 分批方式。现在是按项目分两批；如果要拆得更细（例如 Math 拆成两批），必须在提交预登记之前改，因为每批对应一个 cohort。
