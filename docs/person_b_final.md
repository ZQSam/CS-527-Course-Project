# Person B：期末评估批次的 LLM 重排结果

分支：`person-b/final-20261202`，基于 A 的 `person-a/final-20261130`（`83a27b2`），并合入了 B 中期评估结果分支
`person-b/lang-expansion`（`f645e78`）。C 的适配器按 B 结果里的 `input_dir` 在同一提交中读取 A 的输入，所以 B 的结果必须和 A 的数据在同一个分支上。

本文只描述 B 交付了什么、怎么跑的、花了多少。**不含任何正确性判断**：标签、命中名次和评分全部由 C 负责，B 没有读取 C 的标签或基线名次。

## 1. 交付范围

| 批次 | 登记 | A 有输入 | B 已出结果 | 备注 |
| --- | ---: | ---: | ---: | --- |
| Lang-5..14（`lang-expansion-20261023`） | 10 | 10 | 10 | 中期已交，结果未改动 |
| Lang-15..54（`lang-final-20261130`） | 40 | 39 | 39 | Lang-50 采集失败，无输入 |
| Math-1..20（`math-20261129`，retry1 发布） | 20 | 20 | 20 | |
| Math-21..50（`math-final-20261130`） | 30 | 23 | 23 | Math-22/25/27/28/29/31/35 采集失败，无输入 |
| 合计 | 100 | 92 | 92 | 8 例是 A 的运行失败，B 无法产出，应留在分母里 |

Lang-1/3/4 是开发集，不在这 100 例里。

## 2. 新增的 run

全部使用冻结配置：prompt `v2`、effort `low`、展示全部 20 个候选、每 bug 5 次打乱采样（`base_seed = 527`）、
逐条直接调用（`transport = messages`，不用 batch，耗时都有记录）、`weighted_rank` 融合，主权重 `w = 0.5`。

| 角色 | run | 输入 | bug 数 | 状态 | 费用 (USD) | USD/bug | 秒/调用 | 采样一致性 (mean τ) | top-3 理由有据率 |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| main | `langfinal1130-opus-v2-k20-s5` | `data/batches/lang-final-20261130/B` | 39 | 全部 complete | 7.5154 | 0.1927 | 3.71 | 0.65 | 0.97 |
| extra-haiku | `langfinal1130-haiku-v2-k20-s5` | 同上 | 39 | 全部 complete | 0.2125 | 0.0054 | 3.17 | 0.55 | 0.97 |
| main | `math1129-opus-v2-k20-s5` | `data/batches/math-20261129-retry1/B` | 20 | 全部 complete | 4.6474 | 0.2324 | 3.95 | 0.76 | 0.99 |
| extra-haiku | `math1129-haiku-v2-k20-s5` | 同上 | 20 | 全部 complete | 0.1322 | 0.0066 | 3.37 | 0.57 | 1.00 |
| main | `mathfinal1130-opus-v2-k20-s5` | `data/batches/math-final-20261130/B` | 23 | 全部 complete | 5.0464 | 0.2194 | 3.86 | 0.81 | 1.00 |
| extra-haiku | `mathfinal1130-haiku-v2-k20-s5` | 同上 | 23 | 全部 complete | 0.1458 | 0.0063 | 3.58 | 0.66 | 0.98 |

- 本轮新花费 $17.70（Opus $17.21，Haiku $0.49）；B 账本累计 $22.70（含中期和开发联调），上限这次用 `--max-cost 35`。
  费用是按 token 和公开单价算出的记录值，不是账单。
- 各 run 请求耗时合计约 49 分钟（逐条串行）。
- 中期的 `secondary-nonzero`（只展示 Ochiai > 0 的候选）配置期末不再跑。

**和 C 的配置对应关系不变**（见 [B → C 模型结果接口](person_b_output_contract.md)）：

| C 配置 | B 字段 | 用量口径 |
| --- | --- | --- |
| `<run>/single` | `rankings.single`（sample 0） | 只计 sample 0 的全部尝试 |
| `<run>/mean` | `rankings.mean` | 计全部 sample 的全部尝试 |
| `<run>/mean-fused-0.50` | `fused.mean["0.50"]` | 复用 `mean` 的调用，不产生新费用、不可重复相加 |

所以每个批次上 Opus/Haiku × 单次/五次平均/融合 的 6 组对照都能从这两个 run 直接得到，
图片分工里要求的 Math-1..20 对照和新增批次的主配置都已覆盖。
每个 run 目录下的 `fusion_weighted_rank.json`、`fusion_rrf.json` 是离线权重扫描，只作敏感性分析；**w 不在评估数据上选**。

## 3. 冻结配置核对

- 6 个 run 的 `config.code.code_sha256` 都是 `8aca713913e872a45cac8c1755f4e215b6e5297e4a4ef1d5109183738da7da54`，与中期冻结值相同；`git_dirty` 都是 `false`。
- 三份批次配置 `configs/batches/*/rerank.json` 与 `configs/rerank.json` 相比只有 `input_dir` 不同。
- B 这一轮唯一的配置改动：`configs/batches/math-20261129/rerank.json` 的 `input_dir` 改为 retry1 发布（按 A 的 Math 交接说明，提交 `63b6ebe`）。
- 各 run 的 `config.code.git_revision` 记录的是 `3cbd4e2`：这是 `63b6ebe` 改写提交说明之前的哈希，两者文件树相同
  （`c5e1ba8148da265b1e7500dd039c9588be584633`），只有提交说明不同。结果文件保留运行时的原始记录，没有改动。
- 提示词、上下文预算、采样、融合权重都没有改，也没有在任何评估 bug 上调参。

## 4. 异常和降级记录

所有 sample 最终都有效（82 例 × 5 次 × 2 个模型）。逐条记录在每个 bug 结果的 `degradations[]` 里。
下表是每个 run 的事件条数；上下文相关的 4 行由输入决定，Opus 和 Haiku 的 run 数值相同：

| 事件 | Lang-15..54 | Math-1..20 | Math-21..50 | 含义 |
| --- | ---: | ---: | ---: | --- |
| `method_truncated` | 30 | 65 | 10 | 候选方法体超长被截断 |
| `context_over_budget` | 4 | 8 | 1 | 上下文超出 12000 token 预算 |
| `helpers_omitted_for_budget` | 4 | 7 | 2 | 测试辅助方法因预算省略 |
| `test_source_omitted` | 2 | 1 | 2 | 失败测试源码未放入 |
| `sample_retried`（仅 Haiku） | 1 | 2 | 1 | 格式校验失败后按预定规则重试一次，均成功 |
| `sample_repaired`（仅 Haiku） | 0 | 1 | 0 | Math-15 sample 0：前三理由与排名不一致；排名完整，没有用 SBFL 补候选 |

上下文截断是冻结配置下的已知局限，Math 的方法普遍更长，所以更多。按冻结规则只报告、不修改。
中期已知的 Lang-8/9/10 测试重复问题同样保留。

## 5. 没有做的项目

按 12/4 的期限，以下 PDF 计划项不做，报告里列为未完成或未来工作：
只用 LLM、不给候选的基线；候选数 10/50 的 LLM 对照；在开发集上选融合权重（开发集 Top-1 已饱和）；跨项目权重；
GitBug-Java 记忆化检验；agent 化流程；对候选漏选的事后扩展。上下文消融如果时间允许再单独补，会作为明确标注的附加配置。

## 6. 复现

需要仓库 `.env` 中有效的 `ANTHROPIC_API_KEY`，并使用项目 `.venv`（系统 Python 没有 SDK）。缓存键由请求内容和样本序号决定，
有本地缓存 `.work/llm_cache/` 时重跑不再花钱；缓存不入库，原始响应已写进每个 bug 的结果文件。

```bash
.venv/bin/python scripts/run_rerank.py --config configs/batches/lang-final-20261130/rerank.json --model opus --run-id langfinal1130-opus-v2-k20-s5 --max-cost 35
.venv/bin/python scripts/run_rerank.py --config configs/batches/lang-final-20261130/rerank.json --model haiku --run-id langfinal1130-haiku-v2-k20-s5 --max-cost 35
.venv/bin/python scripts/run_rerank.py --config configs/batches/math-20261129/rerank.json --model opus --run-id math1129-opus-v2-k20-s5 --max-cost 35
.venv/bin/python scripts/run_rerank.py --config configs/batches/math-20261129/rerank.json --model haiku --run-id math1129-haiku-v2-k20-s5 --max-cost 35
.venv/bin/python scripts/run_rerank.py --config configs/batches/math-final-20261130/rerank.json --model opus --run-id mathfinal1130-opus-v2-k20-s5 --max-cost 35
.venv/bin/python scripts/run_rerank.py --config configs/batches/math-final-20261130/rerank.json --model haiku --run-id mathfinal1130-haiku-v2-k20-s5 --max-cost 35
.venv/bin/python scripts/fuse.py --run results/rerank/<run_id> --input-dir <input_dir> --method weighted_rank
.venv/bin/python scripts/fuse.py --run results/rerank/<run_id> --input-dir <input_dir> --method rrf
.venv/bin/python scripts/summarize_rerank.py
```

## 7. 可以直接转发给 C 的消息

> B 的期末结果已交：分支 `person-b/final-20261202`（基于 A 的 `person-a/final-20261130`，含中期 Lang-5..14 结果）。
> 新增 6 个 run，每批 Opus 主配置 + Haiku 附加配置：`langfinal1130-*`（39 例）、`math1129-*`（20 例，retry1 输入）、`mathfinal1130-*`（23 例），
> run 名后缀都是 `-v2-k20-s5`。82 例全部 complete，代码哈希等于冻结值。
> 用 `import_person_b.py` 按 run 导入即可，`input_dir` 已写在各 run 的 `summary.json` 里；配置对应 `<run>/single`、`<run>/mean`、`<run>/mean-fused-0.50`。
> 8 例采集失败（Lang-50；Math-22/25/27/28/29/31/35）B 没有输出。说明见 `docs/person_b_final.md`。
