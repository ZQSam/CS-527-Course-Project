# Person B：期末评估批次的 LLM 重排结果

分支：`person-b/final-20261202`，基于 A 的 `person-a/final-20261130`（`83a27b2`），并合入了 B 中期评估结果分支
`person-b/lang-expansion`（`f645e78`）。C 的适配器按 B 结果里的 `input_dir` 在同一提交中读取 A 的输入，所以 B 的结果必须和 A 的数据在同一个分支上。

本文只描述 B 交付了什么、怎么跑的、花了多少，以及不依赖标签的过程数据。**不含任何正确性判断**：标签、命中名次和评分全部由 C 负责；
B 没有读取 C 的逐例标签或基线名次，所有配置在看到新批次之前就已冻结。

## 1. 交付范围

| 批次 | 登记 | A 有输入 | B 已出结果 | 备注 |
| --- | ---: | ---: | ---: | --- |
| Lang-5..14（`lang-expansion-20261023`） | 10 | 10 | 10 | 中期已交，结果未改动 |
| Lang-15..54（`lang-final-20261130`） | 40 | 39 | 39 | Lang-50 采集失败，无输入 |
| Math-1..20（`math-20261129`，retry1 发布） | 20 | 20 | 20 | |
| Math-21..50（`math-final-20261130`） | 30 | 23 | 23 | Math-22/25/27/28/29/31/35 采集失败，无输入 |
| 合计 | 100 | 92 | 92 | 8 例是 A 的运行失败，B 无法产出，应留在分母里 |

Lang-1/3/4 是开发集，不在这 100 例里。

| 交付物 | 位置 |
| --- | --- |
| 逐例结果（排名、融合、成本、原始响应） | `results/rerank/<run_id>/<bug_id>.json`，每个 run 另有 `summary.json`、`calls.jsonl` |
| 离线融合权重扫描（只作敏感性分析） | `results/rerank/<run_id>/fusion_weighted_rank.json`、`fusion_rrf.json` |
| run 索引 | `results/rerank/README.md`、`results/rerank/index.json` |
| 逐例流水线条件表（第 5 节） | `results/rerank/pipeline_conditions.csv`，由 `scripts/export_pipeline_conditions.py` 生成 |

## 2. 新增的 run

全部使用冻结配置：prompt `v2`、effort `low`、展示全部 20 个候选、每 bug 5 次打乱采样（`base_seed = 527`）、
逐条直接调用（`transport = messages`，不用 batch，耗时都有记录）、`weighted_rank` 融合，主权重 `w = 0.5`。

| 角色 | run | 输入 | bug 数 | 费用 (USD) | USD/bug | 秒/调用 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| main | `langfinal1130-opus-v2-k20-s5` | `data/batches/lang-final-20261130/B` | 39 | 7.5154 | 0.1927 | 3.71 |
| extra-haiku | `langfinal1130-haiku-v2-k20-s5` | 同上 | 39 | 0.2125 | 0.0054 | 3.17 |
| main | `math1129-opus-v2-k20-s5` | `data/batches/math-20261129-retry1/B` | 20 | 4.6474 | 0.2324 | 3.95 |
| extra-haiku | `math1129-haiku-v2-k20-s5` | 同上 | 20 | 0.1322 | 0.0066 | 3.37 |
| main | `mathfinal1130-opus-v2-k20-s5` | `data/batches/math-final-20261130/B` | 23 | 5.0464 | 0.2194 | 3.86 |
| extra-haiku | `mathfinal1130-haiku-v2-k20-s5` | 同上 | 23 | 0.1458 | 0.0063 | 3.58 |

中期的 `secondary-nonzero`（只展示 Ochiai > 0 的候选）配置期末不再跑。

**和 C 的配置对应关系不变**（见 [B → C 模型结果接口](person_b_output_contract.md)）：

| C 配置 | B 字段 | 用量口径 |
| --- | --- | --- |
| `<run>/single` | `rankings.single`（sample 0） | 只计 sample 0 的全部尝试 |
| `<run>/mean` | `rankings.mean` | 计全部 sample 的全部尝试 |
| `<run>/mean-fused-0.50` | `fused.mean["0.50"]` | 复用 `mean` 的调用，不产生新费用、不可重复相加 |

所以每个批次上 Opus/Haiku × 单次/五次平均/融合 的 6 组对照都能从这两个 run 直接得到，
图片分工里要求的 Math-1..20 对照和新增批次的主配置都已覆盖。离线权重扫描只作敏感性分析，**w 不在评估数据上选**。

## 3. 成本和耗时

按项目汇总全部 92 例（Lang 含中期的 Lang-5..14）：

| 项目 | 模型 | bug 数 | 费用 (USD) | USD/bug | 秒/调用 |
| --- | --- | ---: | ---: | ---: | ---: |
| Lang | Opus（main） | 49 | 9.6411 | 0.1968 | 3.89 |
| Lang | Haiku（extra） | 49 | 0.2740 | 0.0056 | 3.22 |
| Math | Opus（main） | 43 | 9.6938 | 0.2254 | 3.90 |
| Math | Haiku（extra） | 43 | 0.2781 | 0.0065 | 3.49 |

- 期末这一轮新花费 $17.70（Opus $17.21，Haiku $0.49）；B 账本累计 $22.70（含中期和开发联调），上限这次用 `--max-cost 35`。
  费用是按 token 和公开单价算出的记录值，不是账单。期末 6 个 run 的请求耗时合计约 49 分钟（逐条串行）。
- **Haiku 每个 bug 便宜约 35 倍，但每次调用并不快多少**（约 3.2–3.5 秒，Opus 约 3.9 秒）。在这条流水线里延迟主要来自输入长度（每次约 8–9 千 token），而不是模型大小。
- Math 每例比 Lang 贵约 15%，因为 Math 的提示词更长（估算 token 中位数 9448 对 8208）。
- 单次 LLM 的费用约是表中五次平均的 1/5；融合不产生新调用。

## 4. 冻结配置核对和异常记录

**冻结配置**
- 6 个新 run 的 `config.code.code_sha256` 都是 `8aca713913e872a45cac8c1755f4e215b6e5297e4a4ef1d5109183738da7da54`，与中期冻结值相同；`git_dirty` 都是 `false`。
- 三份批次配置 `configs/batches/*/rerank.json` 与 `configs/rerank.json` 相比只有 `input_dir` 不同。
- B 这一轮唯一的配置改动：`configs/batches/math-20261129/rerank.json` 的 `input_dir` 改为 retry1 发布（按 A 的 Math 交接说明，提交 `63b6ebe`）。
- 各 run 的 `config.code.git_revision` 记录的是 `3cbd4e2`：这是 `63b6ebe` 改写提交说明之前的哈希，两者文件树相同
  （`c5e1ba8148da265b1e7500dd039c9588be584633`），只有提交说明不同。结果文件保留运行时的原始记录，没有改动。
- 提示词、上下文预算、采样、融合权重都没有改，也没有在任何评估 bug 上调参。
- `scripts/export_pipeline_conditions.py` 是本轮新增的只读导出脚本，不在 `code_sha256` 覆盖的文件范围内，也不参与生成排名。

**样本状态**

按 B 的口径，所有排名都完整：82 例 × 5 次 × 2 个模型，没有失败的 sample，也没有用 SBFL 补候选。
按 C 的严格口径（[PERSON_B.md](../evaluation/person_c/PERSON_B.md)：`repaired` 记为解析错误，`mean` 要求全部 sample 正常），
有 1 个 sample 是 `repaired`，即 `math1129-haiku` 的 Math-15（sample 0，前三条理由与排名的前三位不一致，`filled_from_sbfl` 为 0）。
它的单次、五次平均和融合会被计为解析错误。这只影响 Haiku 附加配置，Opus 主配置不受影响。这是预先定好的规则，B 不为此重跑或替换。

**降级记录**

逐条记录在每个 bug 结果的 `degradations[]` 里。下表是每个新 run 的事件条数；上下文相关的 4 行由输入决定，Opus 和 Haiku 的 run 数值相同：

| 事件 | Lang-15..54 | Math-1..20 | Math-21..50 | 含义 |
| --- | ---: | ---: | ---: | --- |
| `method_truncated` | 30 | 65 | 10 | 候选方法体超长被截断（每个被截断的候选一条） |
| `context_over_budget` | 4 | 8 | 1 | 上下文超出 12000 token 预算 |
| `helpers_omitted_for_budget` | 4 | 7 | 2 | 测试辅助方法因预算省略 |
| `test_source_omitted` | 2 | 1 | 2 | 有失败测试的源码未放入 |
| `sample_retried`（仅 Haiku） | 1 | 2 | 1 | 格式校验失败后按预定规则重试一次，均成功 |
| `sample_repaired`（仅 Haiku） | 0 | 1 | 0 | 即上面的 Math-15 |

## 5. 逐例流水线条件表

`results/rerank/pipeline_conditions.csv`：8 个评估 run（中期 Lang-5..14 的 Opus/Haiku，加上期末 6 个 run），每个 bug 每个模型一行，共 184 行、92 个 bug。
它回应中期报告 §2 的要求：把基线、候选、栈可见性和截断等**流水线条件**和语义分类分开记录。
表中只有 B 结果和 A 模型输入里的信息，**不含标签、补丁或命中名次**；C 用 `bug_id` 和自己的标签合并后，再做按 bug 特征的分析。

| 列 | 含义 |
| --- | --- |
| `bug_id`、`project`、`cohort`、`run_id`、`role`、`model` | 标识；`role` 为 `main`（Opus）或 `extra-haiku` |
| `samples_planned`、`samples_not_ok`、`samples_repaired`、`samples_retried` | 采样状态；`samples_not_ok > 0` 的行在 C 的严格口径下 single/mean 可能记为解析错误 |
| `candidates_shown`、`zero_score_candidates` | 展示给模型的候选数（全部为 20），其中 Ochiai 为 0 的个数 |
| `sbfl_top1_tie_size` | SBFL 第 1 名所在的同分组大小（> 1 表示首位并列） |
| `failing_tests`、`failing_test_classes` | 失败测试数、执行的测试类数 |
| `test_sources_omitted`、`helpers_included`、`helpers_omitted_for_budget` | 测试源码和辅助方法是否放入提示词 |
| `stack_marked_candidates` | 方法体内有行号出现在失败栈项目帧中、在提示词里用 `>>` 标出的候选数（栈可见性） |
| `truncated_candidates`、`estimated_prompt_tokens`、`context_over_budget` | 截断的候选数、估算提示词 token、是否超出预算 |
| `sample_kendall_tau_mean`、`sample_top1_agreement` | 5 次采样之间排名的平均 Kendall τ、首位一致率 |
| `single_top1_differs_from_sbfl`、`mean_top1_differs_from_sbfl`、`fused050_top1_differs_from_sbfl` | 该配置的首位是否和 SBFL 首位不同（只说明改没改，不说明对不对） |
| `grounded_rate` | 前三条理由中能在展示代码里找到所引行号的比例 |
| `calls`、`input_tokens`、`output_tokens`、`cost_usd`、`latency_s` | 该 bug 在该 run 的用量（5 次采样合计） |

不依赖标签的分布（Opus 主配置，每项目一行）：

| 项目 | bug 数 | 有截断的 bug | 被截断的候选 | 超预算 | 没有候选在栈中 | SBFL 首位并列 | 多于 1 个失败测试 | 估算 token 中位数 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lang | 49 | 4 | 30 | 4 | 31 | 13 | 14 | 8208 |
| Math | 43 | 12 | 75 | 9 | 28 | 25 | 11 | 9448 |

一半以上的 bug 没有任何候选的代码行出现在失败栈的项目帧中，这时提示词里没有 `>>` 标记，模型只能依靠代码、测试和错误信息判断。
Math 的首位并列和截断都明显多于 Lang，C 做跨项目比较时应和语义分类一起看。

## 6. 采样稳定性

| 项目 | 模型 | 5 次采样的平均 Kendall τ | 平均首位一致率 | 5 次首位全相同的 bug | 五次平均首位 ≠ SBFL 首位 | 融合 w=0.5 首位 ≠ SBFL 首位 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lang | Opus | 0.658 | 0.988 | 47/49 | 18/49 | 12/49 |
| Lang | Haiku | 0.564 | 0.959 | 42/49 | 20/49 | 14/49 |
| Math | Opus | 0.788 | 0.967 | 38/43 | 28/43 | 25/43 |
| Math | Haiku | 0.618 | 0.879 | 30/43 | 29/43 | 24/43 |

- 两个模型的首位都很稳定，整体排名的稳定性一般（τ 约 0.56–0.79）。分歧主要在中后段，所以五次平均主要改变后面的顺序，很少改变首位。
- Haiku 的稳定性在两个项目上都低于 Opus，在 Math 上差得更多。
- 「首位 ≠ SBFL」只说明 LLM 改动了多少首位，好坏要看 C 的评分；融合会把一部分改动拉回 SBFL 的首位。

## 7. 零成本复现核对

用同样的命令把 8 个评估 run 全部重跑一遍，输出写到仓库外的临时目录，花费上限设为当时账本的累计金额（$22.700305）。
这样只要有一个请求没命中本地缓存，脚本就会因超出预算直接停止，不会产生新花费。

- 结果：8 个 run 全部成功，4 个批次 184 个结果文件全部来自缓存，账本金额不变（新花费 $0）。
- 逐文件比较，和已提交结果不同的只有这些字段：`cache_hit`/`cache_hits`、本次实付金额 `paid_usd`/`paid_usd_this_run`（重放为 0）、
  生成时间 `created_at`、记录的 `git_revision`。排名、五次平均、所有融合权重、成本、token、原始响应和证据标注全部一致。
- 唯一例外是诊断字段 `mean_rank_stats.stability.top1_mode`（`math1129-haiku` 的 Math-13 不同）。
  原因是 5 次采样的首位出现 2:2 并列时，代码用 `max(set(...))` 选众数，结果取决于 Python 每次运行的字符串哈希随机化。
  全部结果里只有 2 处这样的并列（另一处是 `mathfinal1130-haiku` 的 Math-32，这次碰巧一致）。
  这个字段不参与排名、融合和 C 的评分，导出表也不用它；代码已冻结，不改，在此说明。

## 8. 局限

- **上下文截断。** 冻结的 12000 token 预算下，Math 有 12 个 bug、75 个候选方法体被截断，9 个 bug 超出预算；Lang 为 4 个 bug、30 个候选。
  截断的部分如果正好包含缺陷，模型就看不到。这是冻结配置下的已知局限，按规则只报告、不修改。
- **配置冻结的代价。** 提示词和预算是在 Lang 开发集上定的，没有为 Math 调整。这保证了评估的独立性，但 Math 上的结果可能低估了调整后能达到的水平。
- **候选召回上限。** 模型只能重排 SBFL 前 20 个候选；目标不在前 20 的 bug，任何重排都无法命中（由 C 统计）。
- **模型可能见过这些 bug。** Defects4J 的补丁是公开的，模型可能在训练中见过；原计划的 GitBug-Java 检验没有做，这仍是未排除的威胁。
- **理由不代表因果。** `grounded_rate` 只检查所引行号是否在展示的代码里，不说明解释正确。
- 中期已知的 Lang-8/9/10 测试重复问题同样保留。

## 9. 没有做的项目

按 12/4 的期限，以下 PDF 计划项不做，报告里列为未完成或未来工作：
只用 LLM、不给候选的基线；候选数 10/50 的 LLM 对照；在开发集上选融合权重（开发集 Top-1 已饱和）；跨项目权重；
GitBug-Java 记忆化检验；agent 化流程；对候选漏选的事后扩展。

**上下文消融（去掉栈或测试源码再跑）也决定不做。** 它不需要改代码，用 Haiku 在 Math-1..20 上跑也只要约 $0.3，
但每多一个配置，C 在 12/4 晚上就要多评一组分，而结论只覆盖 20 例、一个模型，说服力有限。
第 5 节的表已经记录了每例的栈可见性、测试源码和截断情况，C 可以用它们做描述性的对照，作为部分替代。

## 10. 复现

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
python3 scripts/export_pipeline_conditions.py
```

零成本复现：把批次配置复制一份、只把 `output_root` 改到仓库外的目录，再用上面的命令加 `--max-cost <当前账本累计金额>` 运行。

## 11. 可以直接转发给 C 的消息

> B 的期末结果已交：分支 `person-b/final-20261202`（基于 A 的 `person-a/final-20261130`，含中期 Lang-5..14 结果）。
> 新增 6 个 run，每批 Opus 主配置 + Haiku 附加配置：`langfinal1130-*`（39 例）、`math1129-*`（20 例，retry1 输入）、`mathfinal1130-*`（23 例），
> run 名后缀都是 `-v2-k20-s5`。82 例全部完成，代码哈希等于冻结值，从缓存零成本重放结果一致。
> 用 `import_person_b.py` 按 run 导入即可，`input_dir` 已写在各 run 的 `summary.json` 里；配置对应 `<run>/single`、`<run>/mean`、`<run>/mean-fused-0.50`。
> 注意：按你的严格口径，`math1129-haiku` 的 Math-15 有 1 个 `repaired` sample，它的 single/mean/融合会记为解析错误；Opus 不受影响。
> 另外交了不含标签的逐例流水线条件表 `results/rerank/pipeline_conditions.csv`（栈可见性、截断、采样稳定性、成本等），可以按 `bug_id` 和你的标签合并做特征分析。
> 8 例采集失败（Lang-50；Math-22/25/27/28/29/31/35）B 没有输出。说明见 `docs/person_b_final.md`。
