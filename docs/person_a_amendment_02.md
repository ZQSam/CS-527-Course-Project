# 修订 02：复现阶段多出的失败测试单独重跑一次

只适用于 cohort `math-final-20261130`。修订记录见 [amendment-02.json](../results/math_final_20261130/amendment-02.json)，
其中写明了它修订的是哪份预登记、它接在修订 01 之后，以及修订前后的采集代码哈希。预登记文件和修订 01 都没有改。

## 为什么要修订

- Math-21～50 第一次复现时有 12 例失败：Math-22、23、25、27～35。每一例的触发测试都照常失败，
  唯一多出来的失败都是同一个测试：`org.apache.commons.math3.genetics.FixedElapsedTimeTest::testIsSatisfied`。
- 上一批的 Math-18、19、20 第一次也是因为这个测试失败，三例按规则各重跑一次后都通过了。
  Lang-43、Lang-50 则是因为 `StopWatchTest` 的计时测试失败，同样属于这一类。
- 这个测试反复检查 `FixedElapsedTime` 是否已过 3 秒，然后断言实际耗时和 3 秒相差不到 100 毫秒。
  - 在 Math-18～35 的版本里，每次检查之间休眠 500 毫秒，只要多检查一轮就会超出容差。
  - 在 Math-1～17 的较新版本里改成了 50 毫秒，多一轮也不会超出容差。
  - Math-36～50 的版本里没有这个测试。
- 所以这个失败取决于测试自身的计时，跟 bug 无关。按原规则只能整例重跑一次，这 12 例里很可能有一部分会再次失败。

具体证据都写在修订记录的 `evidence` 字段里：第一次复现的结果、三个检出版本中测试文件的哈希和休眠代码行。

## 规则

- **复现阶段**（`scripts/smoke_defects4j.py`）：
  - 每个触发测试仍然必须在 Defects4J 整套运行中失败；缺任何一个，bug 照旧判失败。
  - 如果还有非触发测试也失败了，就用 `defects4j test -t` 把它单独重跑一次。
  - 单独重跑通过：说明它在整套运行中的失败不稳定。把它记在 `result.json` 的 `flaky_full_suite_failures` 里，
    单独运行的记录保存在 `extra_failure_reruns` 里，然后照常进入逐个触发测试的检查。
  - 单独重跑仍然失败：bug 照旧判失败。
- **打包**（`scripts/build_batch_handoff.py`）：B 模型输入里的失败测试只保留触发测试，不稳定测试不会被当成这个 bug 的失败测试。
- **覆盖率阶段不变**：
  - 不稳定测试在 GZoltar 下通过，就按通过的测试计入。那些第一次就通过了这个测试的 bug 也是这样处理的。
  - 在 GZoltar 下失败，就由修订 01 标为 EXCLUDED。

## 没有改的东西

- cohort、bug 清单、配置及其哈希、`preregistration.json`、修订 01；
- 镜像、Defects4J 版本、测试选择；
- 覆盖率和 SBFL 代码；
- 重试规则、top_k、公式和聚合方式；
- B 的冻结配置。

[regression-check.json](../results/math_final_20261130/amendment-02/regression-check.json) 核对了四个批次全部已存的复现记录：

- 所有成功复现的记录，整套运行的失败测试都正好等于触发测试。所以在新代码下它们不会触发重跑，结果文件不会多出字段，
  B 的失败测试列表也不变。
- 所有失败的记录都只多出了非触发测试，没有一例缺触发测试。

具体条数以该文件的 `summary` 为准。

## 改动的文件

| 文件 | 改动 |
| --- | --- |
| `scripts/smoke_defects4j.py` | 新增 `check_full_test`：多出的非触发失败单独重跑一次，通过的记为不稳定测试 |
| `scripts/build_batch_handoff.py` | 模型输入的 `failing_tests` 只保留触发测试 |
| `tests/test_reproduction.py` | 这条规则的单元测试 |

## 重跑

修订要先提交，然后才能重跑。每个 bug 仍然最多重跑一次，并且按下面的顺序：

1. 如果第一次就复现成功的 bug 里，有覆盖率因运行原因失败的，先对它们重跑覆盖率（`--bugs`），
   因为第 2 步会覆盖复现阶段的 `summary.json`。
2. 对复现失败的 12 例，用 `.work/retry/` 下只改 `bug_ids` 的派生配置、以修订后的代码重跑复现；复现通过的，再跑覆盖率 `--bugs`。
3. 重跑后仍然失败的 bug 记为失败，留在分母里，不替换。

`lang-final-20261130` 不在修订范围内。Lang-50 在这次修订之前已经用掉了它的那一次重跑，按已登记的规则仍记为失败。

## 报告时要写明

- 每个 bug 的 `flaky_full_suite_failures`；
- 这项修订是在 Math 第一次复现之后、任何重试和查看排名之前做出的。
