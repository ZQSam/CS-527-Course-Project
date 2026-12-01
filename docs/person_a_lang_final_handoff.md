# Lang-15..54 交接说明（B、C 共用）

Person A 已完成预登记的 Lang 期末批次 `lang-final-20261130` 的采集：**39/40 ready，Lang-50 失败**。
没有替换、增加或删除 bug。B 和 C 接手需要的信息都在本文里。登记、修订和采集过程见
[期末批次记录](person_a_final.md) 和 [修订 01](person_a_amendment_01.md)。有问题找 Sam。

## 1. 先拿到代码和数据（B、C 都要做）

数据和配套代码在分支 `person-a/final-20261130` 上，**还没有合入 main**：

```bash
cd ~/cs527-llm-fl
git fetch origin
git checkout person-a/final-20261130
```

这个分支包含 Math 批次分支的全部内容，另外改了采集代码（修订 01）。下面的命令都请在这个分支上运行。
这一批只有一个发布目录：`data/batches/lang-final-20261130/`。

## 2. 交接内容在哪里

| 内容 | 位置 | 在 GitHub 上 | 谁用 |
| --- | --- | --- | --- |
| 发布清单：bug 列表、失败 bug、B 目录、C 数据包哈希、修订记录哈希 | [`release.json`](../data/batches/lang-final-20261130/release.json) | 是 | B、C |
| B 的模型输入：每个 ready 的 bug 一份 JSON，以及 `index.json`、`status.json`、`failures.jsonl` | [`data/batches/lang-final-20261130/B/`](../data/batches/lang-final-20261130/B/) | 是 | B |
| C 数据包 `person-a-lang-C.zip`（67136241 字节） | `data/batches/lang-final-20261130/person-a-lang-C.zip` | 是 | C |
| 批次报告、逐例状态、全部失败尝试、版本 | [report.md](../results/lang_final_20261130/report.md)、[status.csv](../results/lang_final_20261130/status.csv)、[failures.jsonl](../results/lang_final_20261130/failures.jsonl)、[versions.json](../results/lang_final_20261130/versions.json) | 是 | B、C |
| 预登记记录和清单 | [preregistration.json](../results/lang_final_20261130/preregistration.json)、[lang-final-20261130.json](../configs/cohorts/lang-final-20261130.json) | 是 | C |
| 修订 01 记录和回归核对 | [amendment-01.json](../results/lang_final_20261130/amendment-01.json)、[regression-check.json](../results/lang_final_20261130/amendment-01/regression-check.json)（两者也在 C 数据包里） | 是 | C |
| Lang active 清单（与 `lang-expansion-20261023` 相同） | [`evaluation/person_c/real/evidence/active-bugs.csv`](../evaluation/person_c/real/evidence/active-bugs.csv) | 是 | C |
| B 的批次配置 | [`configs/batches/lang-final-20261130/rerank.json`](../configs/batches/lang-final-20261130/rerank.json) | 是 | B |

C 数据包的 SHA-256 是 `b812be150e0d9884fafccb8862ce5ba2098ebfe21fc5631b19cd318dbe8f5711`，与 `release.json` 中的值一致。

## 3. B 要做的事

1. 检查输入。这一步不需要 Docker、Java 或网络：

   ```bash
   python3 scripts/prepare_sample.py --release data/batches/lang-final-20261130/release.json --profile B
   ```

2. 配置不用改。`configs/batches/lang-final-20261130/rerank.json` 登记时就复制了 B 的冻结配置，只改了 `input_dir`，
   而且已经指向 `data/batches/lang-final-20261130/B`。
   模型、提示词版本、上下文预算、采样和融合权重都不要改。这 39 例都是 evaluation，不能用来调参。

3. 先估算费用，再按自己的预算正式运行：

   ```bash
   python3 scripts/run_rerank.py --config configs/batches/lang-final-20261130/rerank.json --model opus --dry-run
   ```

   这批 bug 都是新的，缓存里还没有它们的记录。

4. 原样使用输入中的 `method_id`。输出格式按 [B → C 模型结果接口](person_b_output_contract.md) 交给 C。

修订 01 不改变 B 输入的格式：
- 候选方法仍然来自 Ochiai 排名；
- 失败测试仍然是 Defects4J 的触发测试；
- 被排除的测试既不在候选计算里，也不在 `failing_tests` 里。

## 4. C 要做的事

1. 核对数据包哈希。数据包在分支上，不需要另外传：

   ```bash
   sha256sum data/batches/lang-final-20261130/person-a-lang-C.zip
   # 应为 b812be150e0d9884fafccb8862ce5ba2098ebfe21fc5631b19cd318dbe8f5711
   ```

2. 解压并校验：

   ```bash
   python3 scripts/prepare_sample.py --release data/batches/lang-final-20261130/release.json --profile C
   python3 scripts/setup_python.py
   PYTHONPATH="$PWD/.deps" python3 scripts/prepare_sample.py --release data/batches/lang-final-20261130/release.json --profile C --check-source
   ```

   数据会解压到 `.work/batches/lang-final-20261130/C/`，之后从其中的 `index.json` 按相对路径读取。

3. 数据包内容和格式与之前的 Lang、Math 批次相同：
   - 完整的 Ochiai/DStar 排名；
   - 逐测试覆盖率和原始文件；
   - buggy 源码快照和模型输入副本；
   - 预登记状态、全部失败尝试和版本信息。

   字段说明见 [C 快速开始](person_a_handoff_c.md) 和 [数据约定](person_a_data_contract.md)。
   新增的只有两样：修订 01 的记录 `amendment-01.json`，以及下一步要说的 `EXCLUDED` 测试结果。

4. **`EXCLUDED` 测试。** Lang-42～49、51～54 这 12 例，`coverage.json` 的 `tests` 里各有 5 个测试的 `outcome` 是 `EXCLUDED`。
   它们是 `org.apache.commons.lang.EntitiesPerformanceTest` 的 testEscapeArray、testLookupArray、testLookupHash、
   testLookupTree、testUnescapeArray。
   - 这些测试只在 GZoltar 插桩运行中失败，在 Defects4J 整套运行中是通过的。原因见 [修订 01](person_a_amendment_01.md)。
   - 它们保留了原始覆盖行、堆栈和 `instrumented_outcome: FAIL`，并列在 `validation.json` 的 `excluded_instrumentation_only_failures` 里。
   - `validation` 里的通过和失败计数都不包含它们。分支上的 `fl/sbfl.py` 计算时会跳过它们。
   - 如果你有自己按 `outcome` 统计测试或计算 SBFL 的代码，要把 `EXCLUDED` 当作「不参加」处理，不能当作失败。
   - 我在本地用 `evaluation/person_c/verify_batch.py` 核对过这个数据包，39 例都能通过。

5. **导入。** 参照 `evaluation/person_c/cohorts/lang-expansion-20261023/`，为这一批新建导入约定和 evidence 目录，
   然后用 `evaluation/person_c/import_person_a.py --cohort` 导入。需要的值：
   - `cohort_id`：`lang-final-20261130`
   - `archive_sha256`：`b812be150e0d9884fafccb8862ce5ba2098ebfe21fc5631b19cd318dbe8f5711`
   - A 的相关提交：
     - 预登记 `02cb24f86403964c45535aee55b0ff0091f9c962`
     - 修订 01 `357a1cc3db56f95a99d8d80109c8bdd9803447f0`
     - 发布 `860c93f575aa5568c35b16a9022445d157f75315`

     `a_commit` 填哪一个，按 Lang 批次的约定由 C 决定。
   - `active-bugs.csv` 用上表中的 Lang 副本；补丁文件由 C 按 Lang 批次的方式准备。

6. 标签、split 和方法级排除都由 C 决定。A 的预登记把这 40 例全部登记为 evaluation。
   `data/excluded.csv` 只有表头，不代表已经确认没有方法级排除。

7. **Lang-50 是运行失败，不是方法级排除。**
   - 它的两次复现都因为触发测试之外多了一个 `StopWatchTest` 计时测试失败而没有通过。按预登记的规则，每例只能重跑一次。
   - 它在 `release.json` 的 `failed_bugs` 里，没有模型输入和排名。
   - 报告时要把它留在分母里，并写明是运行失败。
   - `failures.jsonl` 里共有 16 条失败尝试：其中 13 条标为 `resolved_in_current_handoff: true`（重跑后已解决）；其余 3 条都是 Lang-50 的。

## 5. B、C 都要注意

- A 没有查看排名或目标方法的名次，标签还没有人审核。
- `results/lang_final_20261130/reproduction/summary.json` 和 `coverage/summary.json` 只描述最后一次重跑。
  整批状态以 [summary.json](../results/lang_final_20261130/summary.json) 和 [status.csv](../results/lang_final_20261130/status.csv) 为准。
- 不要修改 `preregistration.json`、`amendment-01.json`、cohort 文件和采集配置。
- 报告里要写明修订 01：12 例各排除了哪些测试，这些 bug 的 SBFL 分数不包含它们；修订是在 Lang 第一次采集后、看到任何排名之前做出的。
- 不需要重新采集。

## 6. 可以直接转发的消息

> Lang-15..54（`lang-final-20261130`）已交付：39/40 ready，Lang-50 是运行失败，按预登记规则不替换。
> 都在分支 `person-a/final-20261130` 上（还没合入 main），交接说明见 `docs/person_a_lang_final_handoff.md`，B、C 看这一份就够了。
> B：`configs/batches/lang-final-20261130/rerank.json` 已经指向这批输入，不用改，先跑 `--dry-run`。
> C：C 数据包 67 MB，就在分支上的 `data/batches/lang-final-20261130/` 里；注意文档第 4 节中的 `EXCLUDED` 测试和 Lang-50。
