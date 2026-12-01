# exp/minicpm5 — 契约驱动知识库的模型能力下限

设计见 [DESIGN.md](DESIGN.md)(跑前冻结)。结论见 [REPORT.md](REPORT.md)。用例见 [cases.yaml](cases.yaml)。模型登记见 [models.yaml](models.yaml)。

## 文件

| 文件 | 作用 |
|---|---|
| `harness.py` | agent loop + 工具实现(裸 `tools/rg.exe`,不经 `scripts/search.py`) |
| `run.py` | 跑实验 / `--n-ctx-check` |
| `score.py` | 判分 + 汇总到 `results/summary.md` |
| `cases.yaml` | 10 场景 / 17 query |
| `models.yaml` | 模型登记(base_url / 量化 / sha256 / n_ctx) |
| `tiers/t1_full.md` | CLAUDE.md 原文 + prompts/场景-projects.md |
| `tiers/t2_compact.md` | 精简契约,≤ 4KB |
| `tiers/t3_synth.md` | 纯合成,无工具 |

## t1_full 的生成

`t1_full.md` 是仓库根两个文件的拼接,**不手改**。重新生成:

```bash
cd <repo root>
{ echo "<!-- t1_full: CLAUDE.md 原文 + prompts/场景-projects.md 拼接。生成命令见 experiments/minicpm5/README.md。跑前冻结,勿手改。 -->"; \
  echo; cat CLAUDE.md; echo; echo; echo "---"; echo; cat prompts/场景-projects.md; } \
  > experiments/minicpm5/tiers/t1_full.md
```

## 工具面

契约 `CLAUDE.md` 第 2 节步骤 3 允许「组合调用 `scripts/search.py`,**或直接调用 ripgrep**」。
本实验走后者,因为 `search.py` 是单次 rg 的薄包装,表达不了四级排他矩阵中的
L2.5(只扫 `*.vision.md`)与 L3(只扫 `*.stub.md`)—— 用它则「降级 L1→L2→L2.5→L3 按序」
这个契约遵从指标不可观测。`scripts/search.py` 本实验一行未改。

```
search(terms: list[str], scope: projects|areas|resources|all, level: L1|L2|L2.5|L3)
read_file(path, start_line, end_line)     # 越出本 case 的 fixture 目录一律拒绝
```

| level | glob | 说明 |
|---|---|---|
| L1 | `-g '!*.stub.md' -g '!*.vision.md'` | 内容扫 + 文件名扫(L1.b),合并计 1 次工具调用 |
| L2 | 同 L1 | 与 L1 只差 terms(拆词),glob 相同 |
| L2.5 | `-g '*.vision.md'` | E 系 fixture 无 vision 文件,恒 0 命中 |
| L3 | `-g '*.stub.md'` | |

E11 额外加 `-g '!.shelved/**'`。

## 硬上限

3 轮检索 / 12 次工具调用 / 120 秒墙钟。超限强制终止,`termination.reason` 记
`round_cap` / `tool_cap` / `timeout` / `api_error`。429 按 `Retry-After` 或指数退避,最多 5 次。

## 跑法

```bash
# 先查 tier 的 system 放不放得下(拒绝启动会报出两个数字)
python run.py --model qwen2.5-7b --tier t1 --n-ctx-check

# 跑
python run.py --model qwen2.5-7b --tier t2 --protocol native --repeat 3 --cases E1,E2

# 判分
python score.py
```

本地模型必须按 `models.yaml` 登记的 n_ctx 加载:

```bash
lms load qwen2.5-7b-instruct-1m -c 32768 --parallel 1 --gpu max -y
```

## 密钥

全部走 `.env`(已 gitignore)。`models.yaml` 只出现环境变量**名**,不出现值。
