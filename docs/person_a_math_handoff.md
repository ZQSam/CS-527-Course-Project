# Math-1..20 交接说明（B、C 共用）

Person A 已完成预登记 Math 批次的采集：**20/20 ready**，没有替换、增加或删除 bug。
B 和 C 接手需要的信息都在本文里；采集过程和重试原因见 [Math 批次记录](person_a_math.md)。有问题找 Sam。

## 1. 先拿到代码和数据（B、C 都要做）

数据和配套代码在分支 `person-a/math-20261129` 上，**还没有合入 main**：

```bash
cd ~/cs527-llm-fl
git fetch origin
git checkout person-a/math-20261129
```

这个分支还改了几处采集和打包代码（见 [Math 批次记录](person_a_math.md) 的改动表），下面的命令都请在这个分支上运行。

**只用重试版发布 `data/batches/math-20261129-retry1/`。** 旁边的 `data/batches/math-20261129/` 是首次发布，
缺 Math-18..20，只作为历史记录保留，不要用。

## 2. 交接内容在哪里

| 内容 | 位置 | 在 GitHub 上 | 谁用 |
| --- | --- | --- | --- |
| 发布清单：bug 列表、B 目录、C 数据包哈希 | [`data/batches/math-20261129-retry1/release.json`](../data/batches/math-20261129-retry1/release.json) | 是 | B、C |
| B 的模型输入：每个 bug 一份 JSON，以及 `index.json`、`status.json`、`failures.jsonl` | [`data/batches/math-20261129-retry1/B/`](../data/batches/math-20261129-retry1/B/) | 是 | B |
| C 数据包 `person-a-math-C.zip` | `data/batches/math-20261129-retry1/person-a-math-C.zip` | **否**：1069283572 字节，超过 GitHub 单文件限制，由 Sam 另行发送 | C |
| 批次报告、逐例状态、全部失败尝试、版本 | [report.md](../results/math_20261129/report.md)、[status.csv](../results/math_20261129/status.csv)、[failures.jsonl](../results/math_20261129/failures.jsonl)、[versions.json](../results/math_20261129/versions.json) | 是 | B、C |
| 预登记记录和清单 | [preregistration.json](../results/math_20261129/preregistration.json)、[math-20261129.json](../configs/cohorts/math-20261129.json) | 是 | C |
| Math active 清单副本 | [`configs/cohorts/evidence/math-active-bugs-d4j-v2.0.0.csv`](../configs/cohorts/evidence/math-active-bugs-d4j-v2.0.0.csv) | 是 | C |
| B 的批次配置 | [`configs/batches/math-20261129/rerank.json`](../configs/batches/math-20261129/rerank.json) | 是 | B |

C 数据包的 SHA-256 是 `d26902ddebca95b4eecc14351a335d7762381caad99302735b18056bd040bab2`，与 `release.json` 中的值一致。

## 3. B 要做的事

1. 检查输入。这一步不需要 Docker、Java 或网络：

   ```bash
   python3 scripts/prepare_sample.py --release data/batches/math-20261129-retry1/release.json --profile B
   ```

2. 改配置。`configs/batches/math-20261129/rerank.json` 的 `input_dir` 现在还指向首次发布（只有 17 例），只改这一行：

   ```json
   "input_dir": "data/batches/math-20261129-retry1/B",
   ```

   模型、提示词版本、上下文预算、采样和融合权重沿用 Lang 冻结配置，不要改；Math 上不调参。
   预登记记录里没有 `rerank.json`，改这一行不会让 A 的校验失败。

3. 先估算费用，再按自己的预算正式运行：

   ```bash
   python3 scripts/run_rerank.py --config configs/batches/math-20261129/rerank.json --model opus --dry-run
   ```

   缓存键由请求内容和样本序号决定，不含 `input_dir`。Math-1..17 的输入在两版发布中逐字节相同，
   所以如果已经用首次发布跑过，这 17 例的缓存仍会命中。

4. 原样使用输入中的 `method_id`，输出格式按 [B → C 模型结果接口](person_b_output_contract.md) 交给 C。

## 4. C 要做的事

1. 从 Sam 那里拿到 C 数据包，放到固定路径，并核对哈希：

   ```bash
   sha256sum data/batches/math-20261129-retry1/person-a-math-C.zip
   # 应为 d26902ddebca95b4eecc14351a335d7762381caad99302735b18056bd040bab2
   ```

2. 解压并校验：

   ```bash
   python3 scripts/prepare_sample.py --release data/batches/math-20261129-retry1/release.json --profile C
   python3 scripts/setup_python.py
   PYTHONPATH="$PWD/.deps" python3 scripts/prepare_sample.py --release data/batches/math-20261129-retry1/release.json --profile C --check-source
   ```

   数据解压到 `.work/batches/math-20261129/C/`，从其中的 `index.json` 按相对路径读取。
   如果以前解压过首次发布，脚本会拒绝覆盖；先把旧的 `.work/batches/math-20261129/C` 移到别处，不要删除。

3. 数据包内容和格式与 Lang 批次相同：完整 Ochiai/DStar 排名、逐测试覆盖率和原始文件、buggy 源码快照、
   模型输入副本、预登记状态、全部失败尝试和版本信息。字段说明见 [C 快速开始](person_a_handoff_c.md)
   和 [数据约定](person_a_data_contract.md)。

4. 导入。`evaluation/person_c/import_person_a.py` 已支持 `--cohort`，可以参照
   `evaluation/person_c/cohorts/lang-expansion-20261023/` 新建 `math-20261129` 的导入约定和 evidence 目录。
   需要的值：
   - `cohort_id`：`math-20261129`
   - `archive_sha256`：`d26902ddebca95b4eecc14351a335d7762381caad99302735b18056bd040bab2`
   - A 的相关提交：预登记 `4766085`，重试版发布 `75b22d57048cf3317dbf189dd19199d84e8ad2e5`；`a_commit` 按 Lang 批次的约定由 C 决定
   - Math 的 `active-bugs.csv` 可用上表中的副本（列与 Lang 的相同），补丁文件由 C 按 Lang 批次的方式准备

5. 标签、split 和方法级排除都由 C 决定。A 的预登记把 20 例全部登记为 evaluation。
   `data/excluded.csv` 只有表头，不代表已经确认没有排除。

6. `failures.jsonl` 里有 6 条失败尝试：Math-18/19/20 首次的复现和覆盖率各一条。它们都在重试中解决了，
   标记为 `resolved_in_current_handoff: true`。这些是运行失败，不是方法级排除。

## 5. B、C 都要注意

- A 没有查看排名和目标方法所在的位置，标签还没有人审核。
- `results/math_20261129/reproduction/summary.json` 和 `coverage/summary.json` 只描述最后一次重试的三例；
  整批状态以 [summary.json](../results/math_20261129/summary.json) 和 [status.csv](../results/math_20261129/status.csv) 为准。
- 不要修改 `preregistration.json`、cohort 文件和采集配置；B 只改 `rerank.json` 的 `input_dir`。
- 不需要重新采集。如果确实要重跑，步骤见 [Math 批次记录](person_a_math.md)。

## 6. 可以直接转发的消息

> Math-1..20 已全部 ready（20/20），在分支 `person-a/math-20261129`（还没合入 main）。
> 交接说明统一在 `docs/person_a_math_handoff.md`，B、C 看这一份就够了。
> B：把 `configs/batches/math-20261129/rerank.json` 的 `input_dir` 改为 `data/batches/math-20261129-retry1/B`，先 `--dry-run`。
> C：C 数据包 1.07 GB 不在 GitHub 上，我单独发你，放到 `data/batches/math-20261129-retry1/person-a-math-C.zip` 后按文档第 4 节操作。
