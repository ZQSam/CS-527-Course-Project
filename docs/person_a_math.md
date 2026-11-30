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
可以用 `run_milestone2.py --bugs <编号>` 只重跑那一例。跑完后把 `results/math_20261129/` 和 `data/batches/math-20261129/` 提交到本分支。

## B、C 怎么接

与 Lang 批次相同，只换路径：

```bash
python3 scripts/prepare_sample.py --release data/batches/math-20261129/release.json --profile B
python3 scripts/run_rerank.py --config configs/batches/math-20261129/rerank.json --model opus --dry-run
python3 scripts/prepare_sample.py --release data/batches/math-20261129/release.json --profile C
```

C 的导入适配器需要接受 `math-20261129` cohort；补丁标签和方法级排除仍由 C 决定。
