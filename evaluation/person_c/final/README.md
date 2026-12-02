# Person C · Final evaluation / 12 月 1 日工作稿

100 例均有复核标签。96 例为助手证据复核，另 4 例由 Person C 明确确认，见[裁定记录](category_decisions.md)。annotations.csv 保留原始初标、最终标签、证据和复核人。100 行是登记总体。没有模型输入、预测分数或修复版代码需要发给 B。分类用于分析。

## 证据与范围

- Lang-5..54 与 Math-1..50，各 50 个不同的评估 bug；Lang-1/3/4 另属开发集。
- 官方 Defects4J v2.0.0 commit 01f13c69425fb8a0db290d12b1d48da1641bf6a9。源码补丁方向是 fixed → buggy；读修复时要反向看。patch_sha256 是原始字节的 SHA-256。changed_files 统计生产补丁的文件段；patch_churn 是 hunk 中增加和删除的文本行总数，包括注释、空行。二者都不等于改变的方法数。
- A 的状态取自 [期末交接快照](https://github.com/ZQSam/CS-527-Course-Project/blob/897459d1/docs/person_a_final.md) 及其已有批次。100 个登记，92 个有采集输入。Lang-50 和 Math-22/25/27/28/29/31/35 采集失败，保留行。ready 描述的是 A 的采集状态；B 输出、方法映射和本次语义标签复核各自独立。
- Lang-5..14 是看过成绩的回顾性分析。其余 90 例本轮仅用固定补丁初标，未读取其模型输出。各例语义复核来源见 reviewer 列，方法级标签另行记录。

## 语义分类 v1

依据开发者补丁中发生变化的行为，选一个或多个标签，用 + 分隔；每个标签都应能用一句可核对的证据解释。只因补丁出现 if/throw 或位于 Math 项目不足以判类。

| 标签 | 何时使用 |
|---|---|
| text | 文本、Unicode、词法、格式串的解析或生成规则改变。 |
| boundary | 缺陷涉及索引、区间、端点、长度、终止或分支适用条件。 |
| guard | 输入、空值、异常类型或失败处理本身属于行为变化。 |
| numeric | 数值公式、整数溢出、精度、舍入、特殊数值或数值算法改变。 |
| state | 取错数据来源、状态更新顺序、缓存、迭代器或跨调用状态改变。 |
| type | 对象类型、类型转换、继承、接口、序列化或相等性契约改变。 |
| uncertain | 现有证据不足以判断，保留疑问并补看触发测试与代码。 |

**怎样复核。** 先按 patch_url 回看补丁，必要时核对触发测试与 buggy 源码。把确认后的标签写入 reviewed_tags；填 reviewer，category_review 改为 reviewed。改判用 review_note 留下证据或分歧。优先一起核对 uncertain、多标签及跨类型边界的案例，第二人未读不能写成已复核。新批次在看分数前保存一份带版本的表。旧十例单独声明为回顾性。涉及方法数、方法外字段、方法长度时等 A 的精确方法边界；失败测试数和候选信息另取 A 的记录。

## 如何评分

保留已有 Person C 评分器的结果定义：多目标 bug 使用首个匹配方法；固定 top-20 内未命中时 reciprocal rank = 0。对同一批 bug 比较 baseline 与 LLM 的 Top-1/3/5、MRR@20，Top-k 差值用百分点。按 reciprocal rank 的变化统计提升/持平/退步，每个标签都报 n；多标签组有重叠。另看各项目的构成，例如数值类可能主要来自 Math，小组结果只作描述。

在本目录运行，即可复现采用定稿分类的 lang_midterm_reviewed.csv。原 lang_midterm_pilot.csv 是初标时保存的快照。脚本从既有评估 summary 逐例计算分组结果；输入应是采用相同候选列表、相同 cutoff 的两套配置。每次处理一个已有 summary。

    python3 category_scores.py ../cohorts/lang-expansion-20261023/results/person_b/summary.json --model langexp1023-opus-v2-k20-s5/single --output lang_midterm_reviewed.csv

默认要求显式复核。--first-pass 用于初标试算。示例复算 Ochiai Top-1 5/10、Opus single 9/10、差 +40 个百分点；MRR@20 0.597687 → 0.900000；4 例提升、6 例持平。仅为 Lang 中期回放。

期末表分开报：①全部登记的 100 例及采集失败原因；②有成对结果的样本数和性能；③对全部登记案例单列端到端成功数/100。采集失败不能混称模型排错，候选未命中要保留在可评估分母。B 还没交的预测先记 pending。跨批次的汇总必须按 bug 合并后重新算，不能简单平均各批次百分比。

## 12 月 1 日 · 分类定稿与 Lang 进度

分类表 SHA-256 为 `dc9bd22e6f50171e3dde12fb4e07edfbb5ad4871ce08d24eec6a672f2691f054`。这次用户确认限于四个语义标签。按项目与类别的样本数和采集状态见 [category_coverage.csv](category_coverage.csv)。26 个 text 全部来自 Lang；33 个 numeric 中 29 个来自 Math。跨项目比较要同时列分项目结果。

[新增 Lang 映射](lang_final_mapping.json) 钉住 A 的 [83a27b29 发布](https://github.com/ZQSam/CS-527-Course-Project/blob/83a27b29/data/batches/lang-final-20261130/release.json)。核对整包 SHA-256、发布清单、buggy revision、方法索引与候选排序，并以逐文件补丁重建 fixed blob 对照 blob ID。使用 A 在包内发布的 buggy 方法边界。每个 bug 的源码位置、插入间隙、映射方法、方法外位置与 Ochiai 首个目标名次均已保存。这是程序映射，没有给方法级标签补记人工签字。

| 新 Lang 批次 | 数量 | 如何计入 |
|---|---:|---|
| 已登记 | 40 | Lang-15..54 全部保留 |
| 采集失败 | 1 | Lang-50 无 C 数据 |
| 仅方法外修改 | 2 | Lang-23 修复新增 equals/hashCode 等成员；Lang-25 修改实体映射表。按现有方法定义无法计算目标名次 |
| 有已有方法目标 | 37 | 36 例仅命中方法，Lang-32 同时涉及字段初始化及已有方法，保留混合范围说明 |

在这 37 个可映射 bug 中，Ochiai 首位命中 24 个，Top-10/20/50 分别命中 35/37/37 个。仅为新 Lang 批次的基线；最终需与同一分母的模型结果配对，并同时披露 40 个登记案例的流转。

在仓库根目录运行以下命令。D4J_DIR 指向上述固定版本的 Defects4J checkout。

    git fetch origin person-a/final-20261130
    release_dir=data/batches/lang-final-20261130
    git show "83a27b29:${release_dir}/release.json" > /tmp/lang-final-release.json
    git show "83a27b29:${release_dir}/person-a-lang-C.zip" > /tmp/lang-final-C.zip
    python3 evaluation/person_c/final/map_release.py --defects4j "$D4J_DIR" /tmp/lang-final-C.zip /tmp/lang-final-release.json /tmp/lang_final_mapping.json
    cmp /tmp/lang_final_mapping.json evaluation/person_c/final/lang_final_mapping.json

Math 两批的 C 包需另行交付并按对应 release.json 校验；随后进行同类映射与方法外案例核查。B 的逐例排名到齐后，再计算各类别实际增益。覆盖表中的 ready 描述采集成功，不能当成方法可评分或 LLM 已完成。
