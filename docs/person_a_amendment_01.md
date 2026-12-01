# 修订 01：只在插桩运行中失败的测试不进入覆盖率矩阵

适用 cohort：`lang-final-20261130`、`math-final-20261130`。修订记录：
[Lang](../results/lang_final_20261130/amendment-01.json)、[Math](../results/math_final_20261130/amendment-01.json)。
预登记文件本身不改；修订记录里写了它所修订的预登记文件的 SHA-256，以及修订前后的采集代码哈希。

## 为什么要修订

`lang-final-20261130` 第一次采集后，有 11 例覆盖率失败：Lang-42、44～49、51～54。
报错都是 `Instrumented failures differ from Defects4J`。原因如下：

- 触发测试照常失败。另外，`org.apache.commons.lang.EntitiesPerformanceTest` 的 5 个方法也报了 `NullPointerException`：
  `testEscapeArray`、`testLookupArray`、`testLookupHash`、`testLookupTree`、`testUnescapeArray`。
- 这 5 个方法读取的静态字段（`hashEntities`、`treeEntities`、`arrayEntities`）只由同一个类里的 `testBuild*` 方法赋值。
  Defects4J 整类运行时这些方法先跑过，所以能通过；GZoltar 把每个测试方法单独运行，字段还是 null。
- 在 Lang-42～54 每一例中，Defects4J 都已经把这个类的另外 9 个方法当作不稳定测试替换成了空方法，但没有包括这 5 个。
- 同一次运行中，Lang-52 还有一个计时测试 `org.apache.commons.lang.time.StopWatchTest::testStopWatchSimple` 在插桩运行中失败。
- 用原来的采集代码重跑，这 5 个依赖执行顺序的方法一定还会失败，所以这是采集代码检查过严的问题，与 bug 本身无关。

Lang-15～41 和之前的 Lang-5～14 的检出中都没有这个测试类，所以不受影响。

## 规则

如果一个测试只在 GZoltar 插桩运行中失败，而在 Defects4J 整套运行中是通过的，就把它从覆盖率矩阵里去掉。
这里「通过」的依据是：复现阶段已经要求 Defects4J 的失败测试正好等于触发测试，所以触发测试以外的测试在 Defects4J 运行中都通过了。

- 这样的测试仍然写在 `coverage.json` 里：`outcome` 记为 `EXCLUDED`，`instrumented_outcome` 记为 `FAIL`，保留原始覆盖行和堆栈。
  它也会列在 `validation.excluded_instrumentation_only_failures` 里。
- 它不参加 Ochiai/DStar 计算，既不算通过，也不算失败。
- 和 GZoltar 自带 Ochiai 报告的对照仍然把它算作失败，因为 GZoltar 的报告里包含它。
- 下面几种情况仍然直接判这个 bug 失败，不会被这条规则放过：
  - 某个 Defects4J 失败测试在插桩运行中没有失败；
  - 插桩运行不完整；
  - 去掉之后一个失败测试都不剩。

## 没有改的东西

- cohort、bug 清单、各配置文件及其哈希、`preregistration.json`；
- 镜像、Defects4J 版本、测试选择（Defects4J `all_tests`）；
- 重试规则、top_k、公式和聚合方式；
- B 的冻结 rerank 配置。

如果一个 bug 在插桩运行中的失败测试本来就和 Defects4J 一致，修订后的代码写出的 coverage、validation 和排名与之前逐字节相同。
回归核对见 [regression-check.json](../results/lang_final_20261130/amendment-01/regression-check.json)，具体做法是：

- 对 `lang_final_20261130`、`lang_expansion_20261023`、`math_20261129` 下所有已完成的覆盖率结果，
  用修订后的代码从存档的原始文件重新计算，再和存下的文件逐一比较。比较的内容有：
  coverage、validation、源码映射、行级分数、Ochiai/DStar 排名，以及与 GZoltar 报告的对照。
  结果只记录「是否相同」，不输出任何排名或名次。
- 对这 11 个失败的尝试，只用修订后的规则重做覆盖率整理这一步，不计算分数，记录每例排除了哪些测试。

具体条数以该文件的 `summary` 为准。

## 改动的文件

| 文件 | 改动 |
| --- | --- |
| `fl/coverage.py` | `normalize_raw`：多出的插桩失败按上面的规则标为 EXCLUDED，不再直接报错 |
| `fl/sbfl.py` | `score_coverage`：计算时跳过 EXCLUDED；与 GZoltar 报告的对照仍计入 |
| `scripts/build_batch_handoff.py` | 把 `amendment-*.json` 及其证据目录打进 C 数据包，并写进 `release.json` |
| `tests/test_coverage.py`、`tests/test_sbfl.py` | 这条规则的单元测试 |

## 重跑

修订必须先提交，然后才能重跑。每个 bug 仍然最多重跑一次，并且按下面的顺序：

1. 先重跑 11 例的覆盖率：`run_milestone2.py --config configs/batches/lang-final-20261130/coverage.json --bugs 42 44 45 46 47 48 49 51 52 53 54`。
   这一步必须排在第 2 步之前，因为第 2 步会覆盖复现阶段的 `summary.json`，到那时这 11 例就不在里面了。
2. Lang-43、Lang-50 按预登记的重试规则重跑复现，用 `.work/retry/` 下只改 `bug_ids` 的派生配置；复现通过后再跑覆盖率 `--bugs 43 50`。
3. 每例只有这一次重跑。重跑后仍然失败的 bug 记为失败，留在分母里，不替换。

Math-21～50 还没有开始采集，从一开始就使用修订后的代码。

## 报告时要写明

- 每个 bug 被排除了哪些测试（见 `validation.excluded_instrumentation_only_failures`）；
- 这些 bug 的 SBFL 分数不包含被排除的测试；
- 这是在 Lang 采集完成后、看到任何排名之前做出的修订。
