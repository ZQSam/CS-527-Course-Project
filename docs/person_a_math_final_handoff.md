# Math-21..50 交接说明（B、C 共用）

Person A 已完成预登记的 Math 期末批次 `math-final-20261130` 的采集：**23/30 ready，7 例失败**（Math-22、25、27、28、29、31、35）。
没有替换、增加或删除 bug。B 和 C 接手需要的信息都在本文里。登记、修订和采集过程见
[期末批次记录](person_a_final.md)、[修订 01](person_a_amendment_01.md) 和 [修订 02](person_a_amendment_02.md)。有问题找 Sam。

## 1. 先拿到代码和数据（B、C 都要做）

数据和配套代码在分支 `person-a/final-20261130` 上，**还没有合入 main**：

```bash
cd ~/cs527-llm-fl
git fetch origin
git checkout person-a/final-20261130
git pull --ff-only origin person-a/final-20261130
```

如果之前为 Lang 期末批次已经切到这个分支，最后一行会把 Math 的内容拉下来。
这个分支包含 Lang 期末批次的全部内容，另外又改了复现和打包代码（修订 02）。下面的命令都请在这个分支上运行。
这一批只有一个发布目录：`data/batches/math-final-20261130/`。

Math-1..20 是另一个批次（`data/batches/math-20261129-retry1/`，见 [Math-1..20 交接说明](person_a_math_handoff.md)），
和本批分开导入。

## 2. 交接内容在哪里

| 内容 | 位置 | 在 GitHub 上 | 谁用 |
| --- | --- | --- | --- |
| 发布清单：bug 列表、失败 bug、B 目录、C 数据包哈希、修订记录哈希 | [`release.json`](../data/batches/math-final-20261130/release.json) | 是 | B、C |
| B 的模型输入：每个 ready 的 bug 一份 JSON，以及 `index.json`、`status.json`、`failures.jsonl` | [`data/batches/math-final-20261130/B/`](../data/batches/math-final-20261130/B/) | 是 | B |
| C 数据包 `person-a-math-C.zip`（751031916 字节） | `data/batches/math-final-20261130/person-a-math-C.zip` | **否**：超过 GitHub 单文件 100 MB 的上限，由 Sam 另行发送 | C |
| 批次报告、逐例状态、全部失败尝试、版本 | [report.md](../results/math_final_20261130/report.md)、[status.csv](../results/math_final_20261130/status.csv)、[failures.jsonl](../results/math_final_20261130/failures.jsonl)、[versions.json](../results/math_final_20261130/versions.json) | 是 | B、C |
| 预登记记录和清单 | [preregistration.json](../results/math_final_20261130/preregistration.json)、[math-final-20261130.json](../configs/cohorts/math-final-20261130.json) | 是 | C |
| 修订 01 记录 | [amendment-01.json](../results/math_final_20261130/amendment-01.json)（也在 C 数据包里） | 是 | C |
| 修订 02 记录和回归核对 | [amendment-02.json](../results/math_final_20261130/amendment-02.json)、[regression-check.json](../results/math_final_20261130/amendment-02/regression-check.json)（两者也在 C 数据包里） | 是 | C |
| Math active 清单副本（与 `math-20261129` 相同） | [`configs/cohorts/evidence/math-active-bugs-d4j-v2.0.0.csv`](../configs/cohorts/evidence/math-active-bugs-d4j-v2.0.0.csv) | 是 | C |
| B 的批次配置 | [`configs/batches/math-final-20261130/rerank.json`](../configs/batches/math-final-20261130/rerank.json) | 是 | B |

C 数据包的 SHA-256 是 `befd58ae58441443b2a7b9ef80b73d3cdb9ce5bae566240744402aeaa042d0c4`，与 `release.json` 中的值一致。

## 3. B 要做的事

1. 检查输入。这一步不需要 Docker、Java 或网络，也不需要 C 数据包：

   ```bash
   python3 scripts/prepare_sample.py --release data/batches/math-final-20261130/release.json --profile B
   ```

2. 配置不用改。`configs/batches/math-final-20261130/rerank.json` 登记时就复制了 B 的冻结配置，只改了 `input_dir`，
   而且已经指向 `data/batches/math-final-20261130/B`。
   模型、提示词版本、上下文预算、采样和融合权重都不要改。这 23 例都是 evaluation，不能用来调参。

3. 先估算费用，再按自己的预算正式运行：

   ```bash
   python3 scripts/run_rerank.py --config configs/batches/math-final-20261130/rerank.json --model opus --dry-run
   ```

   这批 bug 都是新的，缓存里还没有它们的记录。

4. 原样使用输入中的 `method_id`。输出格式按 [B → C 模型结果接口](person_b_output_contract.md) 交给 C。

两项修订都不改变 B 输入的格式：
- 候选方法仍然来自 Ochiai 排名。修订 01 排除的测试不参加计算。
- `failing_tests` 只列 Defects4J 的触发测试。Math-30、33 在整套运行中多出的
  `FixedElapsedTimeTest::testIsSatisfied` 失败被记为不稳定测试，不在 `failing_tests` 里（修订 02）。

## 4. C 要做的事

1. 从 Sam 那里拿到 C 数据包，放到固定路径，并核对哈希：

   ```bash
   sha256sum data/batches/math-final-20261130/person-a-math-C.zip
   # 应为 befd58ae58441443b2a7b9ef80b73d3cdb9ce5bae566240744402aeaa042d0c4
   ```

2. 解压并校验：

   ```bash
   python3 scripts/prepare_sample.py --release data/batches/math-final-20261130/release.json --profile C
   python3 scripts/setup_python.py
   PYTHONPATH="$PWD/.deps" python3 scripts/prepare_sample.py --release data/batches/math-final-20261130/release.json --profile C --check-source
   ```

   数据会解压到 `.work/batches/math-final-20261130/C/`，之后从其中的 `index.json` 按相对路径读取。

3. 数据包内容和格式与之前的 Lang、Math 批次相同：
   - 完整的 Ochiai/DStar 排名；
   - 逐测试覆盖率和原始文件；
   - buggy 源码快照和模型输入副本；
   - 预登记状态、全部失败尝试和版本信息。

   字段说明见 [C 快速开始](person_a_handoff_c.md) 和 [数据约定](person_a_data_contract.md)。
   新增的内容有三样：
   - 两份修订记录 `amendment-01.json`、`amendment-02.json`；
   - 下面第 4 步说的 `EXCLUDED` 测试结果；
   - 第 5 步说的不稳定测试记录。

4. **`EXCLUDED` 测试（修订 01）。** Math-21、23、33、34 这 4 例，`coverage.json` 的 `tests` 里各有 1 个测试的 `outcome` 是 `EXCLUDED`，
   都是 `org.apache.commons.math3.genetics.FixedElapsedTimeTest::testIsSatisfied`。
   - 这个测试在 GZoltar 插桩运行中失败，在 Defects4J 整套运行中是通过的（Math-33 的整套运行见下一步）。原因见 [修订 01](person_a_amendment_01.md)。
   - 它保留了原始覆盖行、堆栈和 `instrumented_outcome: FAIL`，并列在 `validation.json` 中 `coverage.excluded_instrumentation_only_failures` 里。
   - `validation` 里的通过和失败计数都不包含它。分支上的 `fl/sbfl.py` 计算时会跳过它。
   - 如果你有自己按 `outcome` 统计测试或计算 SBFL 的代码，要把 `EXCLUDED` 当作「不参加」处理，不能当作失败。
   - 我在本地用 `evaluation/person_c/verify_batch.py` 核对过这个数据包，23 例都能通过。

5. **不稳定测试（修订 02）。** Math-30、33 重跑复现的 `result.json`（run `20261201T073103178510Z`）里有两个新字段：
   - `flaky_full_suite_failures`：`FixedElapsedTimeTest::testIsSatisfied`。它在 Defects4J 整套运行中失败，单独重跑时通过。
   - `extra_failure_reruns`：单独重跑的记录，对应的命令输出是同目录下的 `test-extra-001.*` 文件。

   之后在 GZoltar 下：Math-30 这个测试通过，按普通的通过测试计入；Math-33 这个测试失败，由修订 01 标为 `EXCLUDED`。
   Math-23、32、34 重跑复现时，这个测试在整套运行中直接通过，所以没有这两个字段。

6. **导入。** 参照分支上的 `evaluation/person_c/cohorts/lang-expansion-20261023/`，为这一批新建导入约定和 evidence 目录，
   然后用 `evaluation/person_c/import_person_a.py --cohort` 导入。需要的值：
   - `cohort_id`：`math-final-20261130`
   - `archive_sha256`：`befd58ae58441443b2a7b9ef80b73d3cdb9ce5bae566240744402aeaa042d0c4`
   - A 的相关提交：
     - 预登记 `02cb24f86403964c45535aee55b0ff0091f9c962`
     - 修订 01 `357a1cc3db56f95a99d8d80109c8bdd9803447f0`
     - 修订 02 `27403ba78f32b52864e8ca72ce3f8ad8b15ff5c0`
     - 发布 `897459d1ab526717d8a0c3b0a4ff5ddd38ac0946`

     `a_commit` 填哪一个，按之前批次的约定由 C 决定。
   - `active-bugs.csv` 用上表中的 Math 副本；补丁文件由 C 按之前批次的方式准备。

7. 标签、split 和方法级排除都由 C 决定。A 的预登记把这 30 例全部登记为 evaluation。
   `data/excluded.csv` 只有表头，不代表已经确认没有方法级排除。

8. **7 例失败都是运行失败，不是方法级排除。**
   - 这 7 例第一次复现时，触发测试之外多了 `FixedElapsedTimeTest::testIsSatisfied` 失败。
   - 按修订 02 重跑复现时，这个测试单独重跑也失败了。按预登记的规则每例只能重跑一次，所以记为失败。
   - 它们在 `release.json` 的 `failed_bugs` 里，没有模型输入和排名。
   - 报告时要把它们留在分母里，并写明是运行失败。
   - `failures.jsonl` 里共有 31 条失败尝试：
     - 10 条标为 `resolved_in_current_handoff: true`。它们属于 Math-23、30、32、33、34，每例 2 条：第一次复现和第一次覆盖率（复现没通过，所以没跑成）。
     - 其余 21 条属于这 7 例，每例 3 条：第一次复现、第一次覆盖率和重跑复现。

## 5. B、C 都要注意

- A 没有查看排名或目标方法的名次，标签还没有人审核。
- `results/math_final_20261130/reproduction/summary.json` 和 `coverage/summary.json` 只描述最后一次重跑。
  整批状态以 [summary.json](../results/math_final_20261130/summary.json) 和 [status.csv](../results/math_final_20261130/status.csv) 为准。
- 不要修改 `preregistration.json`、`amendment-01.json`、`amendment-02.json`、cohort 文件和采集配置。
- 报告里要写明两项修订：
  - 修订 01：Math-21、23、33、34 各排除了 `FixedElapsedTimeTest::testIsSatisfied`，这些 bug 的 SBFL 分数不包含它。
    这项修订在 Lang 第一次采集后、Math 开始采集前登记。
  - 修订 02：只适用于本批，Math-30、33 记了不稳定测试。这项修订在 Math 第一次复现之后、任何重跑和查看排名之前做出。
- 不需要重新采集。

## 6. 可以直接转发的消息

> Math-21..50（`math-final-20261130`）已交付：23/30 ready，Math-22、25、27、28、29、31、35 这 7 例是运行失败，按预登记规则不替换。
> 都在分支 `person-a/final-20261130` 上（还没合入 main），交接说明见 `docs/person_a_math_final_handoff.md`，B、C 看这一份就够了。
> B：`configs/batches/math-final-20261130/rerank.json` 已经指向这批输入，不用改，先跑 `--dry-run`。
> C：C 数据包 751 MB 不在 GitHub 上，我单独发你，放到 `data/batches/math-final-20261130/person-a-math-C.zip` 后按文档第 4 节操作；
> 注意第 4 节中的 `EXCLUDED` 测试、不稳定测试记录和 7 例失败。
