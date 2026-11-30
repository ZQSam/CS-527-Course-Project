# Person A：预登记的 Math 第二项目批次

分支：`person-a/math-20261129`，起点为 main `3e32731`。对应期中报告 “Plan for the final report” 第 1 项：
在第二个项目上检验 Lang 上冻结的流程是否仍然成立。

## 先定清单，再采集

本批次为 **Math-1 至 Math-20**：Defects4J v2.0.0 Math active 清单中编号最小的二十例。
只按编号选择；登记时尚未产生或查看任何 Math 覆盖率、排名、标签或 LLM 输出。

- 清单：[configs/cohorts/math-20261129.json](../configs/cohorts/math-20261129.json)
- 预登记记录（含配置与采集代码哈希）：[results/math_20261129/preregistration.json](../results/math_20261129/preregistration.json)
- Active 清单副本：[configs/cohorts/evidence/math-active-bugs-d4j-v2.0.0.csv](../configs/cohorts/evidence/math-active-bugs-d4j-v2.0.0.csv)
- 二十例全部是 evaluation；Math 上不做任何调参。模型、提示词、上下文预算、采样和融合权重沿用 Lang 冻结配置。
- 与 Lang 批次相同的政策：不替换失败案例，不按表现删除，保留 baseline 已排第一的案例，保留所有尝试记录。

## 与 Lang 批次相比的改动

| 文件 | 改动 | 是否影响结果 |
| --- | --- | --- |
| `configs/batches/math-20261129/*.json` | 项目、ID、输出路径；测试超时 600→1800 s，编译 600→900 s，覆盖率 900→3600 s（Math 测试集更长） | 否，只影响超时 |
| `scripts/run.sh` + `configs/docker/gitconfig` | 容器内把 `commons-math.git` 标为 git safe.directory（镜像里只标了 Lang） | 否；镜像 ID 不变 |
| `fl/batch.py` | 结果目录 glob 从 `Lang-*` 改为任意项目 | 否 |
| `scripts/check_batch_environment.py` | active 清单路径按 cohort 的项目读取 | 否 |
| `scripts/build_batch_handoff.py` | ZIP 名和报告标题按项目命名（`person-a-math-C.zip`） | 否 |

全部 87 个离线单元测试通过。

## 采集结果（2026-11-30）

最终状态：**20/20 ready**，没有替换、增加或删除 bug。逐例状态见[批次报告](../results/math_20261129/report.md)，
全部尝试记录见 [failures.jsonl](../results/math_20261129/failures.jsonl)。

| 发布 | 目录 | Ready | 失败 | 说明 |
| --- | --- | --- | --- | --- |
| 首次 | `data/batches/math-20261129/` | Math-1..17 | Math-18、19、20 | 已于 `79c7499` 推送，保持原样 |
| 重试 | `data/batches/math-20261129-retry1/` | Math-1..20 | 无 | **B、C 请使用这一版** |

- 首次复现（run `20261130T062009757917Z`）中，Math-18/19/20 的触发测试都按预期失败，但另有
  `org.apache.commons.math3.genetics.FixedElapsedTimeTest::testIsSatisfied` 失败，与 `tests.trigger` 不一致，
  因此在 `full-test` 阶段判为失败；覆盖率 run `20261130T064019935270Z` 随即因缺少成功复现跳过这三例。
- 该测试以 500 ms 为步长 sleep，等待 3 s，再要求总耗时与 3 s 相差不到 100 ms，属于计时竞争。
  Math-17 的同一测试文件（SHA-256 相同）在同一次运行中通过。判断为偶发失败，与缺陷本身无关。
- 重试只针对这三例：
  - 复现 run `20261130T180028432593Z`：配置是预登记的 `reproduction.json`，只把 `bug_ids` 改为 `[18, 19, 20]`，
    放在本地 `.work/retry/`，原样副本见该 run 的 `config.json`。三例全部 reproduced。
  - 覆盖率 run `20261130T180229745379Z`：未改动的 `coverage.json` 加 `--bugs 18 19 20`。三例 complete，
    GZoltar Ochiai 对照均为 matched。
- 6 条失败尝试（3 条复现、3 条覆盖率）全部保留，标记 `resolved_in_current_handoff: true`。
  它们是运行失败，不是方法级排除，不写入 `data/excluded.csv`。
- 重试版中 Math-1..17 的 B 输入与首次发布逐字节相同。
- `reproduction/summary.json`、`coverage/summary.json` 和 `coverage/report.md` 由脚本按最近一次 run 覆盖，
  现在只描述重试的三例；整批状态以 [summary.json](../results/math_20261129/summary.json) 和
  [status.csv](../results/math_20261129/status.csv) 为准，历次 run 全部保留在 `runs/` 下。
- 镜像、Defects4J 版本等见 [versions.json](../results/math_20261129/versions.json)。

### C 数据包不在 GitHub 上

`person-a-math-C.zip` 超过 GitHub 单文件 100 MB 限制，没有提交，只留在采集机器上（本地 `.git/info/exclude` 已排除），
需另行传给 C。大小和哈希来自各自的 `release.json`：

| 发布 | 文件 | 大小（字节） | SHA-256 |
| --- | --- | ---: | --- |
| 首次 | `data/batches/math-20261129/person-a-math-C.zip` | 946000774 | `2489c8b0cd0bb5531f2511c11e77ac8a7e3691dc90d70b2f1167bea0f249bf8d` |
| 重试 | `data/batches/math-20261129-retry1/person-a-math-C.zip` | 1069283572 | `d26902ddebca95b4eecc14351a335d7762381caad99302735b18056bd040bab2` |

C 收到后必须放在表中路径；`prepare_sample.py --profile C` 按 `release.json` 中的路径读取并校验 SHA-256，不一致会拒绝。

## 运行（在跑 Lang 批次的那台 WSL2 机器上）

必须使用同一个 Docker 镜像 `cs527-fl:d4j2.0.0-gzoltar1.7.3`，预登记里写死了它的镜像 ID；不要重建镜像。

```bash
cd ~/cs527-llm-fl            # WSL Linux 文件系统中的仓库
git fetch origin
git checkout person-a/math-20261129

python3 scripts/check_batch_environment.py --cohort configs/cohorts/math-20261129.json --results-root results/math_20261129
bash scripts/run.sh python3 scripts/smoke_defects4j.py --config configs/batches/math-20261129/reproduction.json
bash scripts/run.sh python3 scripts/run_milestone2.py --config configs/batches/math-20261129/coverage.json
bash scripts/run.sh python3 scripts/build_batch_handoff.py --cohort configs/cohorts/math-20261129.json --results-root results/math_20261129 --destination data/batches/math-20261129
```

第二、三步耗时最长，建议用 `tmux` 或 `nohup` 挂着跑。某个 bug 失败时不要换 bug，记录会保留在 `failures.jsonl`；
覆盖率阶段的失败可以用 `run_milestone2.py --bugs <编号>` 只重跑那一例。跑完后把 `results/math_20261129/` 和
`data/batches/<目标目录>/` 提交到本分支，C ZIP 除外（见上）。

### 重试复现阶段失败的 bug（本批次实际做法）

`smoke_defects4j.py` 没有 `--bugs`，所以用只改 `bug_ids` 的派生配置；打包程序会拒绝覆盖已有的发布目录和
`output/handoff/<cohort>/` 下的本地 ZIP，所以先把旧本地 ZIP 移开（不删），再换新目标目录：

```bash
mkdir -p .work/retry
python3 -c "import json; c=json.load(open('configs/batches/math-20261129/reproduction.json')); c['bug_ids']=[18, 19, 20]; open('.work/retry/reproduction-math-18-20.json', 'w').write(json.dumps(c, indent=2) + '\n')"
bash scripts/run.sh python3 scripts/smoke_defects4j.py --config .work/retry/reproduction-math-18-20.json
bash scripts/run.sh python3 scripts/run_milestone2.py --config configs/batches/math-20261129/coverage.json --bugs 18 19 20
mv output/handoff/math-20261129 output/handoff/math-20261129-release1
bash scripts/run.sh python3 scripts/build_batch_handoff.py --cohort configs/cohorts/math-20261129.json --results-root results/math_20261129 --destination data/batches/math-20261129-retry1
```

打包程序按每个 bug 最近一次尝试判断是否 ready，并保留所有更早的失败记录。

## B、C 怎么接

与 Lang 批次相同，只换路径。请使用重试版发布：

```bash
python3 scripts/prepare_sample.py --release data/batches/math-20261129-retry1/release.json --profile B
python3 scripts/run_rerank.py --config configs/batches/math-20261129/rerank.json --model opus --dry-run
python3 scripts/prepare_sample.py --release data/batches/math-20261129-retry1/release.json --profile C
```

- B：`configs/batches/math-20261129/rerank.json` 的 `input_dir` 仍指向首次发布 `data/batches/math-20261129/B`（17 例），
  需由 B 改为 `data/batches/math-20261129-retry1/B` 才包含 Math-18..20，其余参数不变。缓存键按请求内容和样本序号计算，
  不含 `input_dir`；Math-1..17 输入两版相同，已有缓存仍会命中。
- C：先把 C ZIP 放到上表的路径。两版发布都解压到 `.work/batches/math-20261129/C`；如果已解压过首次发布，
  `prepare_sample.py` 会拒绝，需要先把旧目录移开（不要删除）。
- C 的导入适配器需要接受 `math-20261129` cohort；补丁标签和方法级排除仍由 C 决定。
