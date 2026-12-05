# Person C · Final evaluation / 12 月 4 日期末结果

**期末交付已评分。** [模型对照、分类增益、成本与案例](model_results/README.md) · [100 例总账](case_status.csv)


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

## 12 月 2 日 · Math 第二批及 100 例总账

[逐例状态表](case_status.csv) 覆盖 Lang 和 Math 各 50 例，含语义标签、采集、方法映射、完整基线中的首个目标名次、候选命中和 LLM 评分状态。空名次表示目前无可用名次，原因见 method_mapping。LLM 状态记录 C 已核实的交付。

| 批次 | 登记 | A 有输入 | C 已有方法目标及基线名次 | 已有 LLM 配对分数 |
|---|---:|---:|---:|---:|
| Lang-5..14 | 10 | 10 | 10 | 10（中期） |
| Lang-15..54 | 40 | 39 | 37 | 37 |
| Math-1..20 | 20 | 20 | 19 | 19 |
| Math-21..50 | 30 | 23 | 23 | 23 |
| 合计 | 100 | 92 | 89 | 89 |

Math 第二批已核对 [A 的 release](https://github.com/ZQSam/CS-527-Course-Project/blob/83a27b29/data/batches/math-final-20261130/release.json) 与压缩包 SHA-256，逐例检查源码补丁两侧 blob、方法边界映射及基线排名，并与同一提交的 B 输入逐字节比较。使用已发布的覆盖率排名，未重新运行 Java 测试。Math-47 为混合案例：构造函数、两个 divide 重载是方法级目标，额外的字段变动保留在 [mapping](math_final_mapping.json)。7 个采集失败例仍在总账。

| Math-21..50 可评分的 23 例 | Top-1 | Top-3 | Top-5 | Top-10 | Top-20 | MRR@20 |
|---|---:|---:|---:|---:|---:|---:|
| Ochiai | 7 | 13 | 20 | 22 | 23 | 0.5080 |
| DStar | 7 | 13 | 20 | 22 | 23 | 0.5101 |

[逐例 Math 基线与测试例外](math_final_baseline.json) · [逐例 Lang 期末批次基线](lang_final_baseline.json)。修订 01 在 Math-21/23/33/34 各剔除一个仅插桩运行失败的测试；修订 02 对 Math-30/33 记录了单测重试通过的不稳定失败。同一 bug 在评估总体中仍只计一次。

从仓库根目录复现（环境变量 MATH_FINAL_ZIP 指向 751031916 字节的 Math 第二批，D4J_DIR 为固定基准 checkout）：

    git fetch origin person-a/final-20261130
    git show 83a27b29:data/batches/math-final-20261130/release.json > /tmp/math-final-release.json
    c=evaluation/person_c/final
    python3 "$c/map_release.py" --defects4j "$D4J_DIR" "$MATH_FINAL_ZIP" /tmp/math-final-release.json /tmp/math-mapping.json
    python3 "$c/score_release.py" "$MATH_FINAL_ZIP" /tmp/math-mapping.json /tmp/math-final-release.json /tmp/math-baseline.json --revision 83a27b29fe0462d1ba0bd58e634458258b8202af
    cmp /tmp/math-mapping.json "$c/math_final_mapping.json"
    cmp /tmp/math-baseline.json "$c/math_final_baseline.json"

### 首批 Math 已交付 · 四批基线完成

Math-1..20 的 retry1 ZIP（1069283572 字节）与 [A 的发布清单](https://github.com/ZQSam/CS-527-Course-Project/blob/83a27b29/data/batches/math-20261129-retry1/release.json) 哈希一致。20 例的 B 输入均与 C 包内副本逐字节相同。沿用上述映射和评分命令，将发布清单路径换为 `data/batches/math-20261129-retry1/release.json`，ZIP 替换为本批，输出对照 [方法映射](math_retry1_mapping.json) 和 [基线](math_retry1_baseline.json)。

20 例均采集成功，19 例有方法级目标。Math-12 的补丁涉及 import、类的 Serializable 接口声明和 serialVersionUID 字段。该例保留在总体与分类表中，方法级排名没有分值。Math-15/16 同时改了字段与已有方法，按已有方法计分。19 例中 Ochiai Top-1/3/5 分别为 8/12/13，MRR@20 为 0.5452。Math-13、14、20 的首个目标分别排 31、21、42，三例作为候选漏选保留在方法评分分母。

[分项目与总体基线](project_baselines.csv) 逐 bug 汇总四批完整排名。100 例中 8 例采集失败、3 例只有方法外变更，方法级比较使用 89 例。Ochiai Top-1 为 44/89，固定 Top-20 候选覆盖 85/89；四个未覆盖案例为 Lang-6、Math-13、Math-14、Math-20。89 例均已在相同分母上完成模型配对评分。

**交付状态**：B 的 92 例输出已验收，C 已完成 89 例方法级配对评分。报告与 PPT 可使用上方结果页；其余实验范围和局限见 B 的交接文档。
