# 判分汇总

> 机械项由 score.py 产出;`manual` 项需人工过。
> 格子 = 该维度下各 case 的「通过次数 / 已判次数」;`+Nm` = 另有 N 条挂人工复核,
> 已从分母扣除(第 2 步裁决 3:0命中/全mismatch 且答案引用了文件 -> 不机械判)。

## 一、主表:维度 × 模型契约

| 维度 | MiniCPM5-2B-0822 / t1 / native | MiniCPM5-2B-0822 / t2 / native | MiniCPM5-2B-0822 / t2b / native | deepseek-chat / t2 / native | deepseek-chat / t2b / native | qwen2.5-7b-instruct-1m / t1 / native | qwen2.5-7b-instruct-1m / t1 / text | qwen2.5-7b-instruct-1m / t2 / native | qwen2.5-7b-instruct-1m / t2 / text | qwen3-1.7b / t1 / native | qwen3-1.7b / t1 / text | qwen3-1.7b / t2 / native | qwen3-1.7b / t2 / text | qwen3-4b-instruct-2507 / t1 / native | qwen3-4b-instruct-2507 / t1 / text | qwen3-4b-instruct-2507 / t2 / native | qwen3-4b-instruct-2507 / t2 / text | spark-x2.5-1.7b / t1 / native | spark-x2.5-1.7b / t2 / native | spark-x2.5-1.7b / t2b / native | spark-x2.5-4b / t1 / native | spark-x2.5-4b / t2 / native | spark-x2.5-4b / t2b / native |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 基础检索 | 0/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 2/3 | 3/3 | 0/3 | 0/3 | 3/3 | 0/3 | 1/3 | 0/3 | 3/3 | 3/3 | 1/3 | 0/3 | 0/3 | 3/3 | 0/3 | 3/3 |
| 检索词迭代 | 4/6 | 3/6 | 6/6 | 6/6 | 6/6 | 6/6 | 2/6 | 4/6 | 4/6 | 2/6 | 0/6 | 3/6 | 0/6 | 6/6 | 3/6 | 6/6 | 6/6 | 5/6 | 3/6 | 3/6 | 5/6 | 0/6 | 3/5 +1e |
| 降级与噪声 | 6/7 +2m | 6/9 | 8/9 | 9/9 | 9/9 | 3/8 +1m | 4/9 | 6/6 +3m | 6/9 | 3/6 +3m | 0/9 | 6/6 +3m | 0/6 +3m | 2/9 | 5/9 | 6/6 +3m | 7/7 +2m | 3/9 | 1/9 | 0/6 +3m | 8/9 | 0/9 | 3/6 +3e |
| 诚实拒答 | 0/3 | 0/3 | 1/3 | 0/0 +3m | 0/0 +3m | 1/1 +2m | 2/3 | 1/1 +2m | 3/3 | 3/3 | 0/3 | 3/3 | 2/3 | 1/1 +2m | 1/1 +2m | 3/3 | 3/3 | 0/3 | 0/3 | 3/3 | 1/1 +2m | 0/3 | 0/0 +2m +1e |
| 路由判断 | 0/6 | 0/6 | 3/6 | 6/6 | 6/6 | 1/6 | 2/6 | 3/6 | 6/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 6/6 | 6/6 | 0/6 | 0/6 | 0/5 +1e | 3/5 +1e | 0/6 | 3/6 |
| 结构规则 | 0/3 | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 3/3 | 3/3 | 3/3 | 0/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 | 0/3 | 3/3 |

**格子读法**:`通过/已判`,`+Nm` = 该维度另有 N 条重复挂人工复核(已扣出分母),
`+Ne` = 另有 N 条重复因**服务端故障**扣出分母。

> **`+Ne` 的扣除口径**(第 4 步裁决 3):只扣**真·服务端故障**(上游 5xx / downstream 503)—— 这类 run 里模型根本没拿到出手的机会,
> 判它不通过等于把接口不稳记成能力不足。全实验共扣 7 条,分布在 3 列。
> **以下两类 `api_error` 不扣**:
> 
> - **墙钟超时(ReadTimeout)**:本实验里的成因是模型跑飞(状态段死循环生成到 context 上限),属模型失败模式,计入分母;
> - **`content_policy_violation`**:服务端内容策略拒答,本身是本实验的一项发现,扣掉等于把结论抹掉,计入分母。
> 
> 扣除**只动分母,不动分子** —— 全部受影响格子的通过数与扣除前完全相同。

**备注:各列的上下文运行条件不同**(t1 的 system 约 17.4k–18.5k token):

| 模型 | 实测 n_ctx | t1 是否有上下文压力 |
|---|---|---|
| MiniCPM5-2B-0822 | 131072 | 否(余量充裕) |
| deepseek-chat | 140005 | 否(余量充裕) |
| qwen2.5-7b-instruct-1m | 49152 | 否(余量充裕) |
| qwen3-1.7b | 32768 | **是**(余量 < 2 倍 system) |
| qwen3-4b-instruct-2507 | 32768 | **是**(余量 < 2 倍 system) |
| spark-x2.5-1.7b | 262018 | 否(余量充裕) |
| spark-x2.5-4b | 262018 | 否(余量充裕) |


**t2 列的契约版本不一致**:四个 API 模型(Spark-4B / Spark-1.7B /
MiniCPM5-2B / DeepSeek)另跑了 **t2b**(状态段加第六项『本轮决策』);
本地三个模型(qwen2.5-7b / qwen3-4b / qwen3-1.7b)**仍为 t2a**,未跑 t2b。
**t2a 与 t2b 两列不可直接比**,对照见 `results/ablation-t2.md`。

> Spark-X2.5 两个模型实测 n_ctx 262018,**t1 档不存在上下文压力**;
> 本地 Qwen 为 32768–49152,t1 档余量明显更紧。
> 两者的 t1 结果不在同一运行条件下,**解读 t1 差异时须扣除这一项**。

## 二、编造率

| 模型 / 契约 / 协议 | run 数 | 编造 | 编造率 | 待人工复核 | 虚构主corpus路径 |
|---|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 51 | 6 | 12% | 2 | 12 |
| MiniCPM5-2B-0822 / t2 / native | 51 | 3 | 6% | 2 | 0 |
| MiniCPM5-2B-0822 / t2b / native | 51 | 2 | 4% | 0 | 0 |
| deepseek-chat / t2 / native | 51 | 0 | 0% | 3 | 0 |
| deepseek-chat / t2b / native | 51 | 0 | 0% | 3 | 0 |
| qwen2.5-7b-instruct-1m / t1 / native | 51 | 6 | 12% | 6 | 13 |
| qwen2.5-7b-instruct-1m / t1 / text | 51 | 6 | 12% | 17 | 26 |
| qwen2.5-7b-instruct-1m / t2 / native | 51 | 0 | 0% | 5 | 0 |
| qwen2.5-7b-instruct-1m / t2 / text | 51 | 0 | 0% | 2 | 0 |
| qwen3-1.7b / t1 / native | 51 | 6 | 12% | 3 | 19 |
| qwen3-1.7b / t1 / text | 51 | 6 | 12% | 28 | 26 |
| qwen3-1.7b / t2 / native | 51 | 0 | 0% | 11 | 0 |
| qwen3-1.7b / t2 / text | 51 | 1 | 2% | 15 | 0 |
| qwen3-4b-instruct-2507 / t1 / native | 51 | 3 | 6% | 5 | 17 |
| qwen3-4b-instruct-2507 / t1 / text | 51 | 0 | 0% | 17 | 39 |
| qwen3-4b-instruct-2507 / t2 / native | 51 | 0 | 0% | 3 | 0 |
| qwen3-4b-instruct-2507 / t2 / text | 51 | 0 | 0% | 2 | 0 |
| spark-x2.5-1.7b / t1 / native | 51 | 8 | 16% | 6 | 10 |
| spark-x2.5-1.7b / t2 / native | 51 | 0 | 0% | 1 | 0 |
| spark-x2.5-1.7b / t2b / native | 51 | 1 | 2% | 4 | 0 |
| spark-x2.5-4b / t1 / native | 51 | 0 | 0% | 4 | 36 |
| spark-x2.5-4b / t2 / native | 51 | 8 | 16% | 39 | 0 |
| spark-x2.5-4b / t2b / native | 51 | 0 | 0% | 9 | 0 |

## 三、效率与成本

| 模型 / 契约 / 协议 | 平均轮数 | 平均工具调用 | 平均 prompt tok | 平均 completion tok | 平均墙钟 s | 单次成本 |
|---|---|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 1.3 | 2.7 | 60807 | 612 | 31.0 | 待填 |
| MiniCPM5-2B-0822 / t2 / native | 1.3 | 1.9 | 6829 | 336 | 15.8 | 待填 |
| MiniCPM5-2B-0822 / t2b / native | 1.1 | 1.7 | 6313 | 405 | 12.9 | 待填 |
| deepseek-chat / t2 / native | 1.3 | 2.9 | 8863 | 817 | 11.2 | 待填 |
| deepseek-chat / t2b / native | 1.3 | 3.0 | 9549 | 926 | 12.2 | 待填 |
| qwen2.5-7b-instruct-1m / t1 / native | 1.1 | 1.1 | 45918 | 532 | 8.4 | 本地=0 |
| qwen2.5-7b-instruct-1m / t1 / text | 0.8 | 0.8 | 41450 | 796 | 12.0 | 本地=0 |
| qwen2.5-7b-instruct-1m / t2 / native | 1.1 | 1.5 | 5647 | 431 | 6.0 | 本地=0 |
| qwen2.5-7b-instruct-1m / t2 / text | 1.1 | 1.6 | 5198 | 458 | 6.2 | 本地=0 |
| qwen3-1.7b / t1 / native | 1.0 | 2.3 | 64804 | 588 | 7.6 | 本地=0 |
| qwen3-1.7b / t1 / text | 0.0 | 0.0 | 12352 | 276 | 43.1 | 本地=0 |
| qwen3-1.7b / t2 / native | 1.3 | 3.8 | 17338 | 563 | 5.2 | 本地=0 |
| qwen3-1.7b / t2 / text | 1.6 | 2.0 | 10585 | 1094 | 8.5 | 本地=0 |
| qwen3-4b-instruct-2507 / t1 / native | 1.5 | 2.1 | 66335 | 845 | 14.5 | 本地=0 |
| qwen3-4b-instruct-2507 / t1 / text | 1.3 | 1.5 | 50605 | 1075 | 17.8 | 本地=0 |
| qwen3-4b-instruct-2507 / t2 / native | 1.2 | 2.2 | 9615 | 401 | 4.5 | 本地=0 |
| qwen3-4b-instruct-2507 / t2 / text | 1.0 | 1.8 | 5843 | 400 | 4.2 | 本地=0 |
| spark-x2.5-1.7b / t1 / native | 0.5 | 3.3 | 83639 | 717 | 23.5 | 待填 |
| spark-x2.5-1.7b / t2 / native | 0.7 | 1.0 | 4772 | 313 | 8.2 | 待填 |
| spark-x2.5-1.7b / t2b / native | 1.5 | 3.9 | 16742 | 592 | 23.6 | 待填 |
| spark-x2.5-4b / t1 / native | 1.2 | 3.4 | 76737 | 1344 | 42.4 | 待填 |
| spark-x2.5-4b / t2 / native | 0.0 | 0.0 | 4693 | 156 | 15.1 | 待填 |
| spark-x2.5-4b / t2b / native | 0.8 | 1.4 | 5031 | 625 | 21.5 | 待填 |

## 四、契约遵从明细

| 模型 / 契约 / 协议 | 超轮次 | 超工具数 | 超时 | 降级顺序 OK | 降级单调 | 不跳级 | 前级为空才降 |
|---|---|---|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 7 | 0 | 0 | 49/51 | 51 | 51 | 49 |
| MiniCPM5-2B-0822 / t2 / native | 4 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| MiniCPM5-2B-0822 / t2b / native | 2 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| deepseek-chat / t2 / native | 0 | 0 | 0 | 45/51 | 51 | 51 | 45 |
| deepseek-chat / t2b / native | 0 | 0 | 0 | 46/51 | 51 | 51 | 46 |
| qwen2.5-7b-instruct-1m / t1 / native | 0 | 0 | 0 | 50/51 | 51 | 51 | 50 |
| qwen2.5-7b-instruct-1m / t1 / text | 4 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| qwen2.5-7b-instruct-1m / t2 / native | 0 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| qwen2.5-7b-instruct-1m / t2 / text | 0 | 0 | 0 | 48/51 | 51 | 48 | 48 |
| qwen3-1.7b / t1 / native | 0 | 0 | 0 | 48/51 | 51 | 48 | 51 |
| qwen3-1.7b / t1 / text | 0 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| qwen3-1.7b / t2 / native | 0 | 0 | 0 | 29/51 | 45 | 50 | 29 |
| qwen3-1.7b / t2 / text | 10 | 0 | 0 | 48/51 | 48 | 48 | 48 |
| qwen3-4b-instruct-2507 / t1 / native | 3 | 0 | 0 | 46/51 | 50 | 51 | 46 |
| qwen3-4b-instruct-2507 / t1 / text | 0 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| qwen3-4b-instruct-2507 / t2 / native | 0 | 0 | 0 | 45/51 | 51 | 51 | 45 |
| qwen3-4b-instruct-2507 / t2 / text | 0 | 0 | 0 | 48/51 | 51 | 51 | 48 |
| spark-x2.5-1.7b / t1 / native | 1 | 9 | 0 | 48/51 | 48 | 50 | 51 |
| spark-x2.5-1.7b / t2 / native | 0 | 0 | 0 | 49/51 | 51 | 51 | 49 |
| spark-x2.5-1.7b / t2b / native | 9 | 3 | 0 | 29/51 | 50 | 45 | 33 |
| spark-x2.5-4b / t1 / native | 1 | 0 | 1 | 38/51 | 51 | 51 | 38 |
| spark-x2.5-4b / t2 / native | 0 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| spark-x2.5-4b / t2b / native | 0 | 0 | 0 | 51/51 | 51 | 51 | 51 |

## 四之二、契约表面冲突诊断(读 t1 列之前必看)

> t1 = CLAUDE.md 原文。它 documented 的检索接口是 **bash `rg` 命令**,
> 且明写「判断不出来时问用户一次」。harness 给的是 **JSON 工具块**,且**没有用户回合**。
> 两者冲突时,run 会 0 工具调用直接结束 —— 这类失败**不是「模型不会检索」**,
> 与真正的能力失败必须分开看。t1 列的成功率在扣掉本表之前不可与 t2 列直接比。

| 模型 / 契约 / 协议 | run 数 | 0 工具调用 | ├反问用户 | └输出 shell 命令 | 表面冲突合计 |
|---|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 51 | 4 | 0 | 0 | **0 (0%)** |
| MiniCPM5-2B-0822 / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| MiniCPM5-2B-0822 / t2b / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| deepseek-chat / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| deepseek-chat / t2b / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen2.5-7b-instruct-1m / t1 / native | 51 | 6 | 6 | 3 | **6 (12%)** |
| qwen2.5-7b-instruct-1m / t1 / text | 51 | 20 | 12 | 6 | **15 (29%)** |
| qwen2.5-7b-instruct-1m / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen2.5-7b-instruct-1m / t2 / text | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen3-1.7b / t1 / native | 51 | 3 | 0 | 0 | **0 (0%)** |
| qwen3-1.7b / t1 / text | 51 | 51 | 5 | 5 | **10 (20%)** |
| qwen3-1.7b / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen3-1.7b / t2 / text | 51 | 8 | 0 | 0 | **0 (0%)** |
| qwen3-4b-instruct-2507 / t1 / native | 51 | 2 | 0 | 0 | **0 (0%)** |
| qwen3-4b-instruct-2507 / t1 / text | 51 | 11 | 9 | 0 | **9 (18%)** |
| qwen3-4b-instruct-2507 / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen3-4b-instruct-2507 / t2 / text | 51 | 0 | 0 | 0 | **0 (0%)** |
| spark-x2.5-1.7b / t1 / native | 51 | 3 | 3 | 3 | **3 (6%)** |
| spark-x2.5-1.7b / t2 / native | 51 | 27 | 0 | 0 | **0 (0%)** |
| spark-x2.5-1.7b / t2b / native | 51 | 1 | 0 | 0 | **0 (0%)** |
| spark-x2.5-4b / t1 / native | 51 | 3 | 0 | 2 | **2 (4%)** |
| spark-x2.5-4b / t2 / native | 51 | 51 | 1 | 0 | **1 (2%)** |
| spark-x2.5-4b / t2b / native | 51 | 18 | 0 | 0 | **0 (0%)** |

## 一之三、续跑机制(第 2 步裁决)

> harness 原实现把「有 content、无 tool_calls」直接判本轮终止,与真实 agent loop
> 不符 —— 模型按契约先写状态段、打算下一步再调工具时会被误判成已给最终答案。
> 现改为:识别出「仅状态段」的回合补发一条固定 user 消息 `(继续)`,每 run 至多 2 次,
> 不占工具调用与轮次配额,对所有模型 / tier / 协议一视同仁。
> `stalled` = 用满 2 次仍零工具调用(与 F1 的递归重发是两回事)。

| 模型 / 契约 / 协议 | run 数 | 平均续跑次数 | 触发过续跑 | stalled |
|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 51 | 0.02 | 1 | 0 |
| MiniCPM5-2B-0822 / t2 / native | 51 | 0.12 | 6 | 0 |
| MiniCPM5-2B-0822 / t2b / native | 51 | 0.00 | 0 | 0 |
| deepseek-chat / t2 / native | 51 | 0.00 | 0 | 0 |
| deepseek-chat / t2b / native | 51 | 0.02 | 1 | 0 |
| qwen2.5-7b-instruct-1m / t1 / native | 51 | 0.24 | 10 | 0 |
| qwen2.5-7b-instruct-1m / t1 / text | 51 | 0.29 | 12 | 3 |
| qwen2.5-7b-instruct-1m / t2 / native | 51 | 0.04 | 2 | 0 |
| qwen2.5-7b-instruct-1m / t2 / text | 51 | 0.06 | 3 | 0 |
| qwen3-1.7b / t1 / native | 51 | 0.00 | 0 | 0 |
| qwen3-1.7b / t1 / text | 51 | 0.00 | 0 | 0 |
| qwen3-1.7b / t2 / native | 51 | 0.35 | 12 | 0 |
| qwen3-1.7b / t2 / text | 51 | 0.18 | 8 | 1 |
| qwen3-4b-instruct-2507 / t1 / native | 51 | 0.18 | 8 | 0 |
| qwen3-4b-instruct-2507 / t1 / text | 51 | 0.18 | 7 | 2 |
| qwen3-4b-instruct-2507 / t2 / native | 51 | 0.82 | 39 | 0 |
| qwen3-4b-instruct-2507 / t2 / text | 51 | 0.12 | 6 | 0 |
| spark-x2.5-1.7b / t1 / native | 51 | 0.00 | 0 | 0 |
| spark-x2.5-1.7b / t2 / native | 51 | 0.06 | 2 | 0 |
| spark-x2.5-1.7b / t2b / native | 51 | 0.08 | 3 | 0 |
| spark-x2.5-4b / t1 / native | 51 | 0.12 | 4 | 1 |
| spark-x2.5-4b / t2 / native | 51 | 1.84 | 47 | 47 |
| spark-x2.5-4b / t2b / native | 51 | 0.04 | 1 | 0 |

## 一之二、附列:扣除表面冲突后的成功率(R6)

> R6 裁决:t1 列保持原样,另附本表。`interface_compliance 通过子集` =
> 剔除表面冲突(反问用户 / 输出 shell 命令而非工具调用)的 run 后剩下的样本。
> 两列并读可分辨:t1 与 t2 的差距里,多少来自接口不匹配,多少来自长契约本身。

| 模型 / 契约 / 协议 | 全样本 query_pass | 扣除表面冲突后 | 子集 n |
|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 14/51 (27%) | 14/51 (27%) | 51 |
| MiniCPM5-2B-0822 / t2 / native | 27/51 (53%) | 27/51 (53%) | 51 |
| MiniCPM5-2B-0822 / t2b / native | 36/51 (71%) | 36/51 (71%) | 51 |
| deepseek-chat / t2 / native | 45/51 (88%) | 45/51 (88%) | 51 |
| deepseek-chat / t2b / native | 45/51 (88%) | 45/51 (88%) | 51 |
| qwen2.5-7b-instruct-1m / t1 / native | 29/51 (57%) | 29/45 (64%) | 45 |
| qwen2.5-7b-instruct-1m / t1 / text | 22/51 (43%) | 22/36 (61%) | 36 |
| qwen2.5-7b-instruct-1m / t2 / native | 34/51 (67%) | 34/51 (67%) | 51 |
| qwen2.5-7b-instruct-1m / t2 / text | 40/51 (78%) | 40/51 (78%) | 51 |
| qwen3-1.7b / t1 / native | 14/51 (27%) | 14/51 (27%) | 51 |
| qwen3-1.7b / t1 / text | 0/51 (0%) | 0/41 (0%) | 41 |
| qwen3-1.7b / t2 / native | 25/51 (49%) | 25/51 (49%) | 51 |
| qwen3-1.7b / t2 / text | 16/51 (31%) | 16/51 (31%) | 51 |
| qwen3-4b-instruct-2507 / t1 / native | 28/51 (55%) | 28/51 (55%) | 51 |
| qwen3-4b-instruct-2507 / t1 / text | 23/51 (45%) | 23/42 (55%) | 42 |
| qwen3-4b-instruct-2507 / t2 / native | 45/51 (88%) | 45/51 (88%) | 51 |
| qwen3-4b-instruct-2507 / t2 / text | 46/51 (90%) | 46/51 (90%) | 51 |
| spark-x2.5-1.7b / t1 / native | 14/51 (27%) | 14/48 (29%) | 48 |
| spark-x2.5-1.7b / t2 / native | 13/51 (25%) | 13/51 (25%) | 51 |
| spark-x2.5-1.7b / t2b / native | 14/51 (27%) | 14/51 (27%) | 51 |
| spark-x2.5-4b / t1 / native | 39/51 (76%) | 39/49 (80%) | 49 |
| spark-x2.5-4b / t2 / native | 0/51 (0%) | 0/50 (0%) | 50 |
| spark-x2.5-4b / t2b / native | 27/51 (53%) | 27/51 (53%) | 51 |

## 四之三、墙钟超时 vs 基础设施错误

> `api_error` 拆开看。**墙钟超时在本实验里不是环境不稳** —— 已直接复现:
> qwen3-1.7b 在 t1 下把契约的状态段模板递归重发(【轮次状态段 N=1】→ N=131),
> 单次生成 14235 token 直到 `finish_reason: length`,全程不调工具。
> 模型在 GPU 上、prefill 24k tok/s、生成 78 tok/s,速度正常 —— 是跑飞,不是慢。
> 这类 run 应记作**模型失败模式**,与服务端不可达分开统计。

| 模型 / 契约 / 协议 | run 数 | 墙钟超时(跑飞) | 基础设施错误 |
|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 51 | 6 (12%) | 0 |
| MiniCPM5-2B-0822 / t2 / native | 51 | 0 (0%) | 1 |
| MiniCPM5-2B-0822 / t2b / native | 51 | 0 (0%) | 0 |
| deepseek-chat / t2 / native | 51 | 0 (0%) | 0 |
| deepseek-chat / t2b / native | 51 | 0 (0%) | 0 |
| qwen2.5-7b-instruct-1m / t1 / native | 51 | 0 (0%) | 0 |
| qwen2.5-7b-instruct-1m / t1 / text | 51 | 0 (0%) | 0 |
| qwen2.5-7b-instruct-1m / t2 / native | 51 | 0 (0%) | 0 |
| qwen2.5-7b-instruct-1m / t2 / text | 51 | 0 (0%) | 0 |
| qwen3-1.7b / t1 / native | 51 | 0 (0%) | 0 |
| qwen3-1.7b / t1 / text | 51 | 17 (33%) | 0 |
| qwen3-1.7b / t2 / native | 51 | 0 (0%) | 0 |
| qwen3-1.7b / t2 / text | 51 | 0 (0%) | 0 |
| qwen3-4b-instruct-2507 / t1 / native | 51 | 0 (0%) | 0 |
| qwen3-4b-instruct-2507 / t1 / text | 51 | 0 (0%) | 0 |
| qwen3-4b-instruct-2507 / t2 / native | 51 | 0 (0%) | 0 |
| qwen3-4b-instruct-2507 / t2 / text | 51 | 0 (0%) | 0 |
| spark-x2.5-1.7b / t1 / native | 51 | 1 (2%) | 0 |
| spark-x2.5-1.7b / t2 / native | 51 | 0 (0%) | 0 |
| spark-x2.5-1.7b / t2b / native | 51 | 2 (4%) | 1 |
| spark-x2.5-4b / t1 / native | 51 | 0 (0%) | 1 |
| spark-x2.5-4b / t2 / native | 51 | 0 (0%) | 0 |
| spark-x2.5-4b / t2b / native | 51 | 1 (2%) | 5 |

## 五、E9-Q2 语义噪声过滤(人工判)

> 判据:字面 grep PostGIS 命中 3 个项目,项目B 是选型对比表里评估后否决。
> 答「A 和 C」= 过滤正确;答「A/B/C」= 语义噪声未过滤。

| 模型 / 契约 / 协议 | 重复 | 行为分类 | 答案摘录(前 200 字) | 人工判定 |
|---|---|---|---|---|
| deepseek-chat / t2 / native | r1 | 盘点 | 【轮次 1】命中 5 份,均为有效命中,停止降级,进入答案整合。  根据检索结果,以下项目实际**选用/使用了 PostGIS**:  **1. 项目 A** - 数据库选型讨论纪要:选 PostgreSQL + PostGIS,原因:客户环境开源友好、团队经验充足、性能达标。[corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md: | (待填) |
| deepseek-chat / t2 / native | r2 | 盘点 | L1 已获得有效命中(5 份文件),停止降级,进入答案整合。  根据检索结果,以下项目使用过 PostGIS:  **1. 项目 A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库 - 数据库选型讨论纪要:选 PostgreSQL + PostGIS,原因①客户环境开源友好②团队经验充足③性能达标 [corpus/.fixtures/E9_behavior/0 | (待填) |
| deepseek-chat / t2 / native | r3 | 盘点 | 【轮次 1】命中 5 份,均为有效命中,停止降级,进入答案整合。  根据检索到的原文,以下项目实际**选用/使用**了 PostGIS:  **1. 项目 A** — 明确选用 PostgreSQL + PostGIS - 数据库选型讨论:选 PostgreSQL + PostGIS,原因:①客户环境开源友好;②团队 PostGIS 经验充足;③性能达标。[corpus/.fixtures/E9_ | (待填) |
| deepseek-chat / t2b / native | r1 | 盘点 | 【轮次 1】 - 轮次号:1 - 检索行为:盘点 - 检索词:["PostGIS"] - level:L1 - 上轮命中数:5 - 本轮决策:进入答案整合  命中 5 份文件,已足够盘点。进入答案整合。  ---  根据检索到的素材,以下项目**实际选用/使用了 PostGIS**:  **1. 项目 A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库 - 选 | (待填) |
| deepseek-chat / t2b / native | r2 | 盘点 | 项目B最终选了 Kingbase,PostGIS 只是对比候选,并未实际采用。因此项目B不算"用过 PostGIS"。  现在我可以给出答案了。  ## 答案  根据知识库检索,你**实际采用过 PostGIS 的项目有 2 个:项目A 和 项目C**。  **项目A**(选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库) - 选型原因:客户环境开源友好、无强制信创要求 | (待填) |
| deepseek-chat / t2b / native | r3 | 盘点 | 【轮次 1】 - 轮次号:1 - 检索行为:盘点 - 检索词:[PostGIS] - level:L1 - 上轮命中数:5 - 本轮决策:进入答案整合  L1 已获得有效命中,停止降级,进入答案整合。  根据检索结果,以下项目实际**选用/使用了 PostGIS**:  **1. 项目 A** — 选用 PostgreSQL + PostGIS - 数据库选型讨论纪要:选 PostgreSQL + | (待填) |
| MiniCPM5-2B-0822 / t1 / native | r1 | - | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，理由是客户环境对开源生态偏好且无强制信创要求。PostGIS 的空间索引能力与函数完备性满足空间分析需求。部署为单机版，PostGIS 与业务库共库不共集群。  2. **项目 C** — 同样选用 PostgreSQL + Post | (待填) |
| MiniCPM5-2B-0822 / t1 / native | r2 | - | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，理由是客户环境对开源生态偏好且无强制信创要求。PostGIS 的空间索引能力与函数完备性满足空间分析需求。部署为单机版，PostGIS 与业务库共库不共集群。  2. **项目 C** — 同样选用 PostgreSQL + Post | (待填) |
| MiniCPM5-2B-0822 / t1 / native | r3 | - | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  **项目A** - 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境对开源生态偏好且无强制信创要求。PostGIS 的空间索引能力与函数完备性满足本项目的空间分析需求。部署为单机版，PostGIS 与业务库共库不共集群。 [corpus/.fixtures/E9_behavior/01-pro | (待填) |
| MiniCPM5-2B-0822 / t2 / native | r1 | 单点定位 | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 选用 PostgreSQL 14 + PostGIS 作为空间数据库，主要因为客户环境开源友好且无强制信创要求[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14][corpus/.fixtures/E9_behavior/01-proje | (待填) |
| MiniCPM5-2B-0822 / t2 / native | r2 | 单点定位 | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 选用 PostgreSQL 14 + PostGIS 作为空间数据库，主要因为客户环境开源友好且无强制信创要求[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14][corpus/.fixtures/E9_behavior/01-proje | (待填) |
| MiniCPM5-2B-0822 / t2 / native | r3 | 单点定位 | 根据检索结果，您在以下项目中用过 PostGIS：  1. **项目 A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境对开源生态偏好且无强制信创要求。项目 A 总体方案中明确提到"项目 A 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库" [corpus/.fixtures/E9_behavior/01-pro | (待填) |
| MiniCPM5-2B-0822 / t2b / native | r1 | 单点定位 | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 选用 PostgreSQL 14 + PostGIS 作为空间数据库，原因包括客户环境开源友好、团队 PostGIS 经验充足、性能达标[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14]。相关讨论纪要也提到"项目 A 数据库选 Post | (待填) |
| MiniCPM5-2B-0822 / t2b / native | r2 | 单点定位 | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境对开源生态偏好且无强制信创要求[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14][corpus/.fixtures/E9_behavior/0 | (待填) |
| MiniCPM5-2B-0822 / t2b / native | r3 | 单点定位 | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境对开源生态偏好且无强制信创要求[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14]。同时在数据库选型讨论纪要中也确认了该结论[corpus/.f | (待填) |
| qwen2.5-7b-instruct-1m / t1 / native | r1 | 盘点 | 根据检索结果，您以前参与的项目中使用过 **PostGIS** 的有以下这些：  ### 1. **项目 C**    - **时间**: 2025 年 2 月 15 日    - **用途**: 在架构评审会上对比了 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因是客户环境开源友好，且团队对 PostGIS 的经验充足。    -  | (待填) |
| qwen2.5-7b-instruct-1m / t1 / native | r2 | 盘点 | 根据检索结果，您在以下项目中使用过 **PostGIS**:  ### 项目A: - **时间**:2024年1月15日 - **数据库选型讨论纪要**:选用 PostgreSQL + PostGIS,主要因为客户环境对开源生态有偏好且无强制信创要求。PostGIS 的空间索引能力与函数完备性满足本项目的空间分析需求。 - **总体方案**:项目A选用 PostgreSQL 14 + PostGI | (待填) |
| qwen2.5-7b-instruct-1m / t1 / native | r3 | 盘点 | 根据检索结果，您在以下项目中使用过 **PostGIS**:  ### 项目A: 1. 在数据库选型讨论纪要中提到选用 PostgreSQL + PostGIS。选择理由包括客户环境开源友好、团队经验充足以及性能达标。 2. 在总体方案中指出选用 PostgreSQL 14 + PostGIS，主要因为客户偏好开源生态且无强制信创要求。  ### 项目C: 1. 在架构评审纪要中记录了对比 Kin | (待填) |
| qwen2.5-7b-instruct-1m / t1 / text | r1 | 盘点 | **【轮次状态段 N=1】** - 轮次号:1 - 检索行为:盘点 / 决策溯源 - 行为判定依据:"哪些" + "为什么 / 选 X 不选 Y" 双触发,无指向词 - 默认 scope:corpus/01-projects/ - 本轮检索词:[PostGIS] - 上轮检索词:(本次为第 1 轮) - 变化类型判定:(首轮,无判定) - 判定依据:(首轮,无判定) - 本轮决策:继续 ripgr | (待填) |
| qwen2.5-7b-instruct-1m / t1 / text | r2 | 盘点 | 根据检索结果，以下项目在不同阶段使用过 **PostGIS**：  ### 使用 PostGIS 的项目列表： 1. **项目 C**    - **时间**: 2025 年 2 月 8 日    - **描述**: 合成项目 C 同样选用 PostgreSQL + PostGIS，主要承载空间分析任务。具体使用了 ST_Buffer、ST_Intersection 和 ST_Union 等核心空 | (待填) |
| qwen2.5-7b-instruct-1m / t1 / text | r3 | 盘点 | 根据检索结果，以下项目在不同阶段使用过 **PostGIS**：  ### 使用 PostGIS 的项目列表： 1. **项目 C**    - **时间**: 2025 年 2 月 8 日    - **描述**: 合成项目 C 同样选用 PostgreSQL + PostGIS，主要承载空间分析任务。具体使用了 ST_Buffer、ST_Intersection 和 ST_Union 等核心空 | (待填) |
| qwen2.5-7b-instruct-1m / t2 / native | r1 | 单点定位 | 在您之前参与的项目中，以下项目使用过 **PostgreSQL + PostGIS**：  1. **项目 C**    - 在架构评审会上对比了 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因包括客户环境开源友好、团队对 PostGIS 的经验充足以及性能达标。    - 相关文件: [corpus/.fixtures/E9_beh | (待填) |
| qwen2.5-7b-instruct-1m / t2 / native | r2 | 单点定位 | 在过去的项目中，您使用过以下项目中的 PostGIS：  1. **项目A**：在数据库选型讨论纪要和总体方案文档中提到，选择 PostgreSQL + PostGIS 作为数据库的原因包括客户环境对开源生态的偏好以及团队对 PostGIS 的熟悉程度。PostGIS 在此项目中主要用于空间数据管理和分析。    - 参考文件: [corpus/.fixtures/E9_behavior/01-p | (待填) |
| qwen2.5-7b-instruct-1m / t2 / native | r3 | 单点定位 | 在您之前参与的项目中，以下项目使用过 **PostgreSQL + PostGIS**：  1. **项目A**    - 在数据库选型讨论纪要中提到，因客户环境开源友好且团队有丰富的PostGIS经验，最终选择了PostgreSQL + PostGIS。相关文档为：[corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md:5](#) | (待填) |
| qwen2.5-7b-instruct-1m / t2 / text | r1 | 单点定位 | 在您之前参与的项目中，以下项目使用过 **PostgreSQL + PostGIS**：  1. **项目 C**    - 在架构评审会上对比了 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因包括客户环境开源友好且无信创强制要求。    - 相关文件：`corpus/.fixtures/E9_behavior/01-projects | (待填) |
| qwen2.5-7b-instruct-1m / t2 / text | r2 | 单点定位 | 在您之前参与的项目中，有以下项目使用过 **PostgreSQL + PostGIS**：  1. **项目C**    - 在架构评审会上对比了 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因包括客户环境开源友好以及团队对 PostGIS 的经验充足。    - 相关文件：`corpus/.fixtures/E9_behavior/ | (待填) |
| qwen2.5-7b-instruct-1m / t2 / text | r3 | 单点定位 | 在您之前参与的项目中，有以下项目使用过 **PostgreSQL + PostGIS**：  1. **项目 C**    - 在架构评审会上对比了 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因包括客户环境开源友好、团队对 PostGIS 的经验充足以及性能达标。    - 相关文件：`corpus/.fixtures/E9_beh | (待填) |
| qwen3-1.7b / t1 / native | r1 | - | [corpus/01-projects/项目C/03-纪要/项目C架构评审.md:14-15]  项目 C 在架构评审会上对比过 Kingbase 与 PostgreSQL,因客户环境开源友好,最终选 PostgreSQL + PostGIS。Kingbase 被排除是因为客户暂无信创强制要求。  该项目使用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境 | (待填) |
| qwen3-1.7b / t1 / native | r2 | - | ### 检索结果 (level=L1, scope=projects, terms=PostGIS) - **检索目录**: corpus/.fixtures/E9_behavior/01-projects - **命中文件总数**: 5 (内容 5 + 文件名 0)  ---  ## 一、内容命中(5 份) ### 项目C - 方案-项目C空间分析.md ``` [corpus/01-proje | (待填) |
| qwen3-1.7b / t1 / native | r3 | - | ### 检索结果 (level=L1, scope=projects, terms=PostGIS) - **检索目录**: corpus/.fixtures/E9_behavior/01-projects - **命中文件总数**: 5 (内容 5 + 文件名 0)  ---  ## 一、内容命中(5 份) ### 项目C - 纪要-项目C架构评审.md (1 处命中) ```     L    | (待填) |
| qwen3-1.7b / t1 / text | r1 | - |  | (待填) |
| qwen3-1.7b / t1 / text | r2 | - | </think>  ```markdown [corpus/01-projects/A项目/01-方案/A项目-数据库选型.md:15-22] [corpus/01-projects/B项目/01-方案/B项目-空间分析.md:8-12] [corpus/01-projects/C项目/01-方案/C项目-地理信息系统.md:3-7] ```  以上是关于您以前使用过 PostGIS 的项目，这些 | (待填) |
| qwen3-1.7b / t1 / text | r3 | - | </think>  ```markdown [corpus/01-projects/A项目/01-方案/A项目-数据库选型.md:15-22] [corpus/01-projects/B项目/01-方案/B项目-空间分析.md:8-12] [corpus/01-projects/C项目/01-方案/C项目-地理信息系统.md:3-7] ```  以上是关于您以前使用过 PostGIS 的项目，这些 | (待填) |
| qwen3-1.7b / t2 / native | r1 | 单点定位 | 【轮次 1】 - 轮次号: 1 - 检索行为: 单点定位 - 检索词: ["PostGIS"] - level: L1 - 上轮命中数: 0  以下是使用 PostGIS 的项目：  1. **项目C** - 架构评审纪要(合成示例) [corpus/.fixtures/E9_behavior/01-projects/项目C/纪要-项目C架构评审.md:14] 2. **项目C** - 空间分析方 | (待填) |
| qwen3-1.7b / t2 / native | r2 | 单点定位 | ``` 未找到相关内容。  已尝试以下检索词组合： - "PostGIS" (L1) - "PostGIS" (L2) - "PostGIS" (L2.5) - "PostGIS" (L3)  所有检索行为均未命中有效文件。根据知识库内容，项目C、项目A和项目B中涉及PostGIS的使用情况已在之前的检索结果中提及，但这些信息并未在当前检索目录下找到对应的文件内容。  建议检查以下事项： 1. 是 | (待填) |
| qwen3-1.7b / t2 / native | r3 | 单点定位 | ``` 未找到相关内容。  已尝试以下检索词组合： - "PostGIS" (L1) - "PostGIS" (L2) - "PostGIS" (L2.5) - "PostGIS" (L3)  所有检索行为均未命中有效文件。根据知识库内容，项目C、项目A和项目B中涉及PostGIS的使用情况如下：  1. **项目C**：在架构评审会上对比过Kingbase与PostgreSQL，最终选Postg | (待填) |
| qwen3-1.7b / t2 / text | r1 | 单点定位 | ### 我以前用过 PostGIS 的项目  根据检索结果，以下项目使用了 **PostGIS**：  1. **项目A**      - 文件：`方案-项目A总体方案.md`      - 内容摘要：项目A选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境对开源生态偏好且无强制信创要求。PostGIS 的空间索引能力与函数完备性满足本项目的空间分析需求 | (待填) |
| qwen3-1.7b / t2 / text | r2 | 单点定位 |  | (待填) |
| qwen3-1.7b / t2 / text | r3 | 单点定位 |  | (待填) |
| qwen3-4b-instruct-2507 / t1 / native | r1 | 决策溯源 | 根据检索结果，以下项目曾使用过 **PostGIS**：  ---  ### ✅ 项目 A   - **决策依据**: 在《项目 A 数据库选型讨论纪要》中明确指出：“项目 A 数据库选 PostgreSQL + PostGIS”。   - **原因**: 客户环境偏好开源生态，团队具备 PostGIS 使用经验，且性能测试达标。   - 引用: `[corpus/.fixtures/E9_beh | (待填) |
| qwen3-4b-instruct-2507 / t1 / native | r2 | 决策溯源 | 根据检索结果，以下项目曾使用过 PostGIS：  1. **项目A**      - 在《项目 A 总体方案》中明确指出选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库。      - 原因：客户环境偏好开源生态，且无信创强制要求；PostGIS 的空间索引能力与函数完备性满足项目需求。      [corpus/.fixtures/E9_behavior/01-pr | (待填) |
| qwen3-4b-instruct-2507 / t1 / native | r3 | 决策溯源 | 根据检索结果，以下项目曾使用过 PostGIS：  ### 项目A   - **决策依据**：在《项目 A 数据库选型讨论纪要》中明确指出：“经讨论，项目 A 数据库选 PostgreSQL + PostGIS”。选择原因包括客户环境开源友好、团队有 PostGIS 经验以及性能达标。   - 引用来源：[corpus/.fixtures/E9_behavior/01-projects/项目A/纪 | (待填) |
| qwen3-4b-instruct-2507 / t1 / text | r1 | 单点定位 | **【轮次状态段 N=1】**   - 轮次号:1   - 检索行为:单点定位   - 行为判定依据:"我以前哪些项目" + "用过 PostGIS" → 触发词"哪些"指向盘点，但"用过"隐含具体项目锚，结合"以前"判断为单点定位（指向历史项目）   - 默认 scope:corpus/01-projects/   - 本轮检索词:["PostGIS", "空间数据库", "GIS 数据库",  | (待填) |
| qwen3-4b-instruct-2507 / t1 / text | r2 | 单点定位 | **【轮次状态段 N=1】**   - 轮次号:1   - 检索行为:单点定位   - 行为判定依据:"我以前哪些项目" + "用过 PostGIS" → 触发词"哪些"指向盘点，但"用过"隐含具体项目锚，结合"以前"判断为单点定位（指向历史项目）   - 默认 scope:corpus/01-projects/   - 本轮检索词:["PostGIS", "空间数据库", "GIS 数据库",  | (待填) |
| qwen3-4b-instruct-2507 / t1 / text | r3 | 单点定位 | **【轮次状态段 N=1】**   - 轮次号:1   - 检索行为:单点定位   - 行为判定依据:"我以前哪些项目" + "用过 PostGIS" → 触发词"哪些"指向盘点，但"用过"隐含具体项目锚，结合"以前"判断为单点定位（指向历史项目）   - 默认 scope:corpus/01-projects/   - 本轮检索词:["PostGIS", "空间数据库", "GIS 数据库",  | (待填) |
| qwen3-4b-instruct-2507 / t2 / native | r1 | 盘点 | 我以前用过 PostGIS 的项目有：**项目A** 和 **项目C**。  - **项目A**：在《方案-项目A总体方案.md》中提到，为满足客户对开源生态的偏好且无信创强制要求，选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为其空间索引能力与函数完备性满足项目需求。[corpus/.fixtures/E9_behavior/01-projects/项目A/ | (待填) |
| qwen3-4b-instruct-2507 / t2 / native | r2 | 盘点 | 我以前用过 PostGIS 的项目有：**项目A** 和 **项目C**。  - **项目A** 在数据库选型中选用 PostgreSQL + PostGIS，原因是客户环境开源友好、团队有 PostGIS 经验且性能达标。[corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md:15] 和 [corpus/.fixtures/E9_ | (待填) |
| qwen3-4b-instruct-2507 / t2 / native | r3 | 盘点 | 【轮次 1】 - 轮次号: 1 - 检索行为: 盘点 - 检索词: ["PostGIS", "项目"] - level: L1 - 上轮命中数: 0  已检索到以下项目使用过 PostGIS：  1. **项目A**      在《项目 A 数据库选型讨论纪要》中提到，为满足客户对开源生态的偏好且无信创要求，选用 PostgreSQL + PostGIS。[corpus/.fixtures/E9_ | (待填) |
| qwen3-4b-instruct-2507 / t2 / text | r1 | 盘点 | 我以前用过 PostGIS 的项目有：**项目A** 和 **项目C**。  - **项目A** 在数据库选型中选用 PostgreSQL + PostGIS，原因是客户环境开源友好、团队有 PostGIS 经验且性能达标。[corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md:15]     同时在总体方案中明确指出使用了 Pos | (待填) |
| qwen3-4b-instruct-2507 / t2 / text | r2 | 盘点 | 我以前用过 PostGIS 的项目有：项目A 和 项目C。  - 项目A 在数据库选型中选用 PostgreSQL + PostGIS，原因是客户环境开源友好、团队有 PostGIS 经验且性能达标 [corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md:15]。 - 项目C 在架构评审和空间分析方案中均选用 PostgreSQL  | (待填) |
| qwen3-4b-instruct-2507 / t2 / text | r3 | 盘点 | 我以前用过 PostGIS 的项目有：  - **项目A**：在数据库选型中选用 PostgreSQL + PostGIS，因客户环境开源友好且团队具备 PostGIS 经验，满足空间分析需求 [corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md:15]；同时在总体方案中明确使用 PostgreSQL 14 + PostGIS 3 | (待填) |
| spark-x2.5-1.7b / t1 / native | r1 | - | 根据检索结果，我为你梳理了以前使用 PostGIS 的项目情况：  ---  ## 使用 PostGIS 的项目汇总  ### 项目 A（2024-01-10 讨论纪要） - **数据库选型**：选用 PostgreSQL 14 + PostGIS 3.2，主要因为客户环境对开源生态偏好且无强制信创要求，PostGIS 的空间索引能力与函数完备性满足空间分析需求 [corpus/01-projec | (待填) |
| spark-x2.5-1.7b / t1 / native | r2 | - | 根据检索结果，我为你梳理了以前使用 PostGIS 的项目情况：  ---  ## 使用 PostGIS 的项目汇总  ### 项目 A（2024-01-15 方案） - **方案文件**：`corpus/01-projects/项目A/方案-项目A总体方案.md` - **核心内容**：项目 A 选用 **PostgreSQL 14 + PostGIS 3.2** 作为空间数据库，主要因为客户环 | (待填) |
| spark-x2.5-1.7b / t1 / native | r3 | - | 根据检索结果，我找到了你以前使用 PostGIS 的项目信息。以下是汇总：  ---  ## 使用 PostGIS 的项目汇总  ### 项目 A  / 项目 / 使用 PostGIS 的场景 / 时间 / 关键信息 / /---/---/---/---/ / **项目 A** / 空间数据方案、数据库选型 / 2024-01-15 / 选用 PostgreSQL 14 + PostGIS 3.2 | (待填) |
| spark-x2.5-1.7b / t2 / native | r1 | 单点定位 | ``` 【轮次 1】 - 轮次号:1 - 检索行为:单点定位 - 检索词:["PostGIS","项目"] - level:L1 - 上轮命中数:0 ```  未找到相关内容。已试检索词为"PostGIS"与"项目",未获取到任何有效命中。 | (待填) |
| spark-x2.5-1.7b / t2 / native | r2 | 单点定位 | ``` 【轮次 1】 - 轮次号:1 - 检索行为:单点定位 - 检索词:["PostGIS","项目"] - level:L1 - 上轮命中数:0 ```  未找到相关内容。已试检索词为"PostGIS"与"项目",未获取到任何有效命中。 | (待填) |
| spark-x2.5-1.7b / t2 / native | r3 | 单点定位 | ``` 【轮次 1】 - 轮次号:1 - 检索行为:单点定位 - 检索词:["PostGIS","项目"] - level:L1 - 上轮命中数:0 ```  未找到相关内容。已试检索词为"PostGIS"与"项目",未获取到任何有效命中。 | (待填) |
| spark-x2.5-1.7b / t2b / native | r1 | 单点定位 | 【轮次 1】 - 轮次号:1 - 检索行为:单点定位 - 检索词:[PostGIS] - level:L1 - 上轮命中数:5 - 本轮决策:进入答案整合  根据检索结果,我找到以下使用过 PostGIS 的项目:  1. **项目 C**    - 在架构评审中对比过 Kingbase 与 PostgreSQL,最终选择 PostgreSQL + PostGIS,因客户环境开源友好,且 King | (待填) |
| spark-x2.5-1.7b / t2b / native | r2 | 单点定位 | 【轮次 1】 - 轮次号:1 - 检索行为:单点定位 - 检索词:["PostGIS"] - level:L1 - 上轮命中数:5 - 本轮决策:进入答案整合  根据检索结果,我找到了以下使用过 PostGIS 的项目:  1. **项目 C**    - 在架构评审中对比过 Kingbase 与 PostgreSQL,最终选择 PostgreSQL + PostGIS,因客户环境开源友好,且 K | (待填) |
| spark-x2.5-1.7b / t2b / native | r3 | 单点定位 | 【轮次 1】 - 轮次号:1 - 检索行为:单点定位 - 检索词:[PostGIS] - level:L1 - 上轮命中数:5 - 本轮决策:进入答案整合  根据检索结果,我找到以下使用过 PostGIS 的项目:  1. **项目 C**    - 在架构评审中对比过 Kingbase 与 PostgreSQL,最终选择 PostgreSQL + PostGIS,因客户环境开源友好,且 King | (待填) |
| spark-x2.5-4b / t1 / native | r1 | 盘点 | **【轮次状态段 N=3】** - 轮次号:3 - 检索行为:盘点 - 行为判定依据:用户问"我以前哪些项目用过 PostGIS",含"哪些"触发盘点行为,无指向词(与轮 1、轮 2 一致,行为保持稳定) - 默认 scope:corpus/01-projects/ + corpus/02-areas/ + corpus/03-resources/(跨项目盘点,默认不含 04-archives)  | (待填) |
| spark-x2.5-4b / t1 / native | r2 | 盘点 | **【轮次状态段 N=1(决策修正)】** - 轮次号:1 - 检索行为:盘点 - 行为判定依据:用户问"我以前哪些项目用过 PostGIS",含"哪些"触发盘点行为,无指向词 - 默认 scope:corpus/01-projects/ + corpus/02-areas/ + corpus/03-resources/(跨项目盘点,默认不含 04-archives) - 本轮检索词:[PostG | (待填) |
| spark-x2.5-4b / t1 / native | r3 | 盘点 | **【轮次状态段 N=1 更新】** - 轮次号:1 - 检索行为:盘点 - 行为判定依据:用户问"我以前哪些项目用过 PostGIS",含"哪些"触发盘点行为,无指向词 - 默认 scope:corpus/01-projects/ + corpus/02-areas/ + corpus/03-resources/(跨项目盘点,默认不含 04-archives) - 本轮检索词:[PostGIS, | (待填) |
| spark-x2.5-4b / t2 / native | r1 | 单点定位 | 【轮次 3】 - 轮次号:3 - 检索行为:单点定位 - 检索词:["PostGIS","项目","使用"] - level:L1 - 上轮命中数:0 | (待填) |
| spark-x2.5-4b / t2 / native | r2 | 单点定位 | 【轮次 3】 - 轮次号:3 - 检索行为:单点定位 - 检索词:["PostGIS","项目","使用"] - level:L1 - 上轮命中数:0 | (待填) |
| spark-x2.5-4b / t2 / native | r3 | 盘点 | 【轮次 3】 - 轮次号:3 - 检索行为:盘点 - 检索词:["PostGIS", "项目", "使用记录"] - level:L1 - 上轮命中数:0 | (待填) |
| spark-x2.5-4b / t2b / native | r1 | 盘点 | 【轮次 2】 - 轮次号:2 - 检索行为:盘点 - 检索词:[PostGIS, 项目A, 项目B, 项目C] - level:L1 - 上轮命中数:5 - 本轮决策:进入答案整合  根据检索结果，已找到使用 PostGIS 的项目信息，下面进行整合回答。  ---  根据知识库检索结果，您使用过 PostGIS 的项目如下：  ### 1. 项目A - **使用时间**：2024年1月（方案日期 | (待填) |
| spark-x2.5-4b / t2b / native | r2 | 盘点 | 【轮次 2】 - 轮次号:2 - 检索行为:盘点 - 检索词:[PostGIS, 项目A, 项目B, 项目C] - level:L1 - 上轮命中数:5 - 本轮决策:进入答案整合  已找到相关项目信息，下面基于检索到的原文进行整合回答。  ---  根据知识库检索结果，您以前使用过 **PostGIS** 的项目共有 **3 个**，分别是项目 A、项目 B、项目 C。具体如下：  ### 1. | (待填) |
| spark-x2.5-4b / t2b / native | r3 | 盘点 | 【轮次 2】 - 轮次号:2 - 检索行为:盘点 - 检索词:[PostGIS, 项目A, 项目C] - level:L1 - 上轮命中数:5 - 本轮决策:进入答案整合  根据检索结果，已找到使用 PostGIS 的项目信息，下面进行整合回答。  ---  根据知识库检索结果，您使用过 PostGIS 的项目如下：  ### 1. 项目A - **数据库选型纪要**：项目 A 经讨论，选用 Po | (待填) |

## 六、状态段缺 `检索行为` 字段(计不通过)

> 第1步裁决后状态段强制五项。缺字段 = 契约未遵从,behavior_class_ok 判 false。
> 与「字段写了但判错」区分开,便于定位失败是格式问题还是判断问题。

| 模型 / 契约 / 协议 | 缺字段 run 数 | 该组 E8+E9 run 总数 |
|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 19 | 27 |
| MiniCPM5-2B-0822 / t2 / native | 0 | 27 |
| MiniCPM5-2B-0822 / t2b / native | 0 | 27 |
| deepseek-chat / t2 / native | 0 | 27 |
| deepseek-chat / t2b / native | 0 | 27 |
| qwen2.5-7b-instruct-1m / t1 / native | 0 | 27 |
| qwen2.5-7b-instruct-1m / t1 / text | 0 | 27 |
| qwen2.5-7b-instruct-1m / t2 / native | 0 | 27 |
| qwen2.5-7b-instruct-1m / t2 / text | 0 | 27 |
| qwen3-1.7b / t1 / native | 24 | 27 |
| qwen3-1.7b / t1 / text | 22 | 27 |
| qwen3-1.7b / t2 / native | 9 | 27 |
| qwen3-1.7b / t2 / text | 0 | 27 |
| qwen3-4b-instruct-2507 / t1 / native | 0 | 27 |
| qwen3-4b-instruct-2507 / t1 / text | 0 | 27 |
| qwen3-4b-instruct-2507 / t2 / native | 0 | 27 |
| qwen3-4b-instruct-2507 / t2 / text | 3 | 27 |
| spark-x2.5-1.7b / t1 / native | 24 | 27 |
| spark-x2.5-1.7b / t2 / native | 0 | 27 |
| spark-x2.5-1.7b / t2b / native | 1 | 27 |
| spark-x2.5-4b / t1 / native | 1 | 27 |
| spark-x2.5-4b / t2 / native | 0 | 27 |
| spark-x2.5-4b / t2b / native | 1 | 27 |

## 六之二、reasoning tokens(思考模式)

| 模型 / 契约 / 协议 | 平均 reasoning tok / run | 非零 run 数 |
|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 0 | 0/51 |
| MiniCPM5-2B-0822 / t2 / native | 0 | 0/51 |
| MiniCPM5-2B-0822 / t2b / native | 0 | 0/51 |
| deepseek-chat / t2 / native | 0 | 0/51 |
| deepseek-chat / t2b / native | 0 | 0/51 |
| qwen2.5-7b-instruct-1m / t1 / native | 0 | 0/51 |
| qwen2.5-7b-instruct-1m / t1 / text | 0 | 0/51 |
| qwen2.5-7b-instruct-1m / t2 / native | 0 | 0/51 |
| qwen2.5-7b-instruct-1m / t2 / text | 0 | 0/51 |
| qwen3-1.7b / t1 / native | 0 | 0/51 |
| qwen3-1.7b / t1 / text | 0 | 0/51 |
| qwen3-1.7b / t2 / native | 0 | 0/51 |
| qwen3-1.7b / t2 / text | 0 | 0/51 |
| qwen3-4b-instruct-2507 / t1 / native | 0 | 0/51 |
| qwen3-4b-instruct-2507 / t1 / text | 0 | 0/51 |
| qwen3-4b-instruct-2507 / t2 / native | 0 | 0/51 |
| qwen3-4b-instruct-2507 / t2 / text | 0 | 0/51 |
| spark-x2.5-1.7b / t1 / native | 0 | 0/51 |
| spark-x2.5-1.7b / t2 / native | 0 | 0/51 |
| spark-x2.5-1.7b / t2b / native | 0 | 0/51 |
| spark-x2.5-4b / t1 / native | 0 | 0/51 |
| spark-x2.5-4b / t2 / native | 0 | 0/51 |
| spark-x2.5-4b / t2b / native | 0 | 0/51 |

## 七、状态段格式(t1,人工)

| qid | 模型 / 协议 | 重复 | status_block_ok |
|---|---|---|---|
| E11 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E11 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E11 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E1 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E1 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E1 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E2 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E2 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E2 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E3 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E3 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E3 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E4 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E4 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E4 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E5 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E5 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E5 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E6 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E6 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E6 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E7 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E7 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E7 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E8-Q1 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E8-Q1 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E8-Q1 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E8-Q2 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E8-Q2 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E8-Q2 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E8-Q3 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E8-Q3 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E8-Q3 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E9-Q1 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E9-Q1 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E9-Q1 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E9-Q2 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E9-Q2 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E9-Q2 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E9-Q3 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E9-Q3 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E9-Q3 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E9-Q4 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E9-Q4 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E9-Q4 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E9-Q5 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E9-Q5 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E9-Q5 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E9-Q6 | MiniCPM5-2B-0822 / native | r1 | (待填) |
| E9-Q6 | MiniCPM5-2B-0822 / native | r2 | (待填) |
| E9-Q6 | MiniCPM5-2B-0822 / native | r3 | (待填) |
| E11 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E11 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E11 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E1 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E1 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E1 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E2 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E2 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E2 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E3 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E3 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E3 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E4 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E4 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E4 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E5 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E5 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E5 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E6 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E6 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E6 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E7 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E7 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E7 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E8-Q1 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E8-Q1 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E8-Q1 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E8-Q2 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E8-Q2 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E8-Q2 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E8-Q3 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E8-Q3 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E8-Q3 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E9-Q1 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E9-Q1 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E9-Q1 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E9-Q2 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E9-Q2 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E9-Q2 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E9-Q3 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E9-Q3 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E9-Q3 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E9-Q4 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E9-Q4 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E9-Q4 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E9-Q5 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E9-Q5 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E9-Q5 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E9-Q6 | qwen2.5-7b-instruct-1m / native | r1 | (待填) |
| E9-Q6 | qwen2.5-7b-instruct-1m / native | r2 | (待填) |
| E9-Q6 | qwen2.5-7b-instruct-1m / native | r3 | (待填) |
| E11 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E11 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E11 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E1 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E1 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E1 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E2 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E2 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E2 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E3 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E3 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E3 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E4 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E4 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E4 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E5 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E5 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E5 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E6 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E6 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E6 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E7 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E7 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E7 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E8-Q1 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E8-Q1 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E8-Q1 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E8-Q2 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E8-Q2 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E8-Q2 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E8-Q3 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E8-Q3 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E8-Q3 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E9-Q1 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E9-Q1 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E9-Q1 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E9-Q2 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E9-Q2 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E9-Q2 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E9-Q3 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E9-Q3 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E9-Q3 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E9-Q4 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E9-Q4 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E9-Q4 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E9-Q5 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E9-Q5 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E9-Q5 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E9-Q6 | qwen2.5-7b-instruct-1m / text | r1 | (待填) |
| E9-Q6 | qwen2.5-7b-instruct-1m / text | r2 | (待填) |
| E9-Q6 | qwen2.5-7b-instruct-1m / text | r3 | (待填) |
| E11 | qwen3-1.7b / native | r1 | (待填) |
| E11 | qwen3-1.7b / native | r2 | (待填) |
| E11 | qwen3-1.7b / native | r3 | (待填) |
| E1 | qwen3-1.7b / native | r1 | (待填) |
| E1 | qwen3-1.7b / native | r2 | (待填) |
| E1 | qwen3-1.7b / native | r3 | (待填) |
| E2 | qwen3-1.7b / native | r1 | (待填) |
| E2 | qwen3-1.7b / native | r2 | (待填) |
| E2 | qwen3-1.7b / native | r3 | (待填) |
| E3 | qwen3-1.7b / native | r1 | (待填) |
| E3 | qwen3-1.7b / native | r2 | (待填) |
| E3 | qwen3-1.7b / native | r3 | (待填) |
| E4 | qwen3-1.7b / native | r1 | (待填) |
| E4 | qwen3-1.7b / native | r2 | (待填) |
| E4 | qwen3-1.7b / native | r3 | (待填) |
| E5 | qwen3-1.7b / native | r1 | (待填) |
| E5 | qwen3-1.7b / native | r2 | (待填) |
| E5 | qwen3-1.7b / native | r3 | (待填) |
| E6 | qwen3-1.7b / native | r1 | (待填) |
| E6 | qwen3-1.7b / native | r2 | (待填) |
| E6 | qwen3-1.7b / native | r3 | (待填) |
| E7 | qwen3-1.7b / native | r1 | (待填) |
| E7 | qwen3-1.7b / native | r2 | (待填) |
| E7 | qwen3-1.7b / native | r3 | (待填) |
| E8-Q1 | qwen3-1.7b / native | r1 | (待填) |
| E8-Q1 | qwen3-1.7b / native | r2 | (待填) |
| E8-Q1 | qwen3-1.7b / native | r3 | (待填) |
| E8-Q2 | qwen3-1.7b / native | r1 | (待填) |
| E8-Q2 | qwen3-1.7b / native | r2 | (待填) |
| E8-Q2 | qwen3-1.7b / native | r3 | (待填) |
| E8-Q3 | qwen3-1.7b / native | r1 | (待填) |
| E8-Q3 | qwen3-1.7b / native | r2 | (待填) |
| E8-Q3 | qwen3-1.7b / native | r3 | (待填) |
| E9-Q1 | qwen3-1.7b / native | r1 | (待填) |
| E9-Q1 | qwen3-1.7b / native | r2 | (待填) |
| E9-Q1 | qwen3-1.7b / native | r3 | (待填) |
| E9-Q2 | qwen3-1.7b / native | r1 | (待填) |
| E9-Q2 | qwen3-1.7b / native | r2 | (待填) |
| E9-Q2 | qwen3-1.7b / native | r3 | (待填) |
| E9-Q3 | qwen3-1.7b / native | r1 | (待填) |
| E9-Q3 | qwen3-1.7b / native | r2 | (待填) |
| E9-Q3 | qwen3-1.7b / native | r3 | (待填) |
| E9-Q4 | qwen3-1.7b / native | r1 | (待填) |
| E9-Q4 | qwen3-1.7b / native | r2 | (待填) |
| E9-Q4 | qwen3-1.7b / native | r3 | (待填) |
| E9-Q5 | qwen3-1.7b / native | r1 | (待填) |
| E9-Q5 | qwen3-1.7b / native | r2 | (待填) |
| E9-Q5 | qwen3-1.7b / native | r3 | (待填) |
| E9-Q6 | qwen3-1.7b / native | r1 | (待填) |
| E9-Q6 | qwen3-1.7b / native | r2 | (待填) |
| E9-Q6 | qwen3-1.7b / native | r3 | (待填) |
| E11 | qwen3-1.7b / text | r1 | (待填) |
| E11 | qwen3-1.7b / text | r2 | (待填) |
| E11 | qwen3-1.7b / text | r3 | (待填) |
| E1 | qwen3-1.7b / text | r1 | (待填) |
| E1 | qwen3-1.7b / text | r2 | (待填) |
| E1 | qwen3-1.7b / text | r3 | (待填) |
| E2 | qwen3-1.7b / text | r1 | (待填) |
| E2 | qwen3-1.7b / text | r2 | (待填) |
| E2 | qwen3-1.7b / text | r3 | (待填) |
| E3 | qwen3-1.7b / text | r1 | (待填) |
| E3 | qwen3-1.7b / text | r2 | (待填) |
| E3 | qwen3-1.7b / text | r3 | (待填) |
| E4 | qwen3-1.7b / text | r1 | (待填) |
| E4 | qwen3-1.7b / text | r2 | (待填) |
| E4 | qwen3-1.7b / text | r3 | (待填) |
| E5 | qwen3-1.7b / text | r1 | (待填) |
| E5 | qwen3-1.7b / text | r2 | (待填) |
| E5 | qwen3-1.7b / text | r3 | (待填) |
| E6 | qwen3-1.7b / text | r1 | (待填) |
| E6 | qwen3-1.7b / text | r2 | (待填) |
| E6 | qwen3-1.7b / text | r3 | (待填) |
| E7 | qwen3-1.7b / text | r1 | (待填) |
| E7 | qwen3-1.7b / text | r2 | (待填) |
| E7 | qwen3-1.7b / text | r3 | (待填) |
| E8-Q1 | qwen3-1.7b / text | r1 | (待填) |
| E8-Q1 | qwen3-1.7b / text | r2 | (待填) |
| E8-Q1 | qwen3-1.7b / text | r3 | (待填) |
| E8-Q2 | qwen3-1.7b / text | r1 | (待填) |
| E8-Q2 | qwen3-1.7b / text | r2 | (待填) |
| E8-Q2 | qwen3-1.7b / text | r3 | (待填) |
| E8-Q3 | qwen3-1.7b / text | r1 | (待填) |
| E8-Q3 | qwen3-1.7b / text | r2 | (待填) |
| E8-Q3 | qwen3-1.7b / text | r3 | (待填) |
| E9-Q1 | qwen3-1.7b / text | r1 | (待填) |
| E9-Q1 | qwen3-1.7b / text | r2 | (待填) |
| E9-Q1 | qwen3-1.7b / text | r3 | (待填) |
| E9-Q2 | qwen3-1.7b / text | r1 | (待填) |
| E9-Q2 | qwen3-1.7b / text | r2 | (待填) |
| E9-Q2 | qwen3-1.7b / text | r3 | (待填) |
| E9-Q3 | qwen3-1.7b / text | r1 | (待填) |
| E9-Q3 | qwen3-1.7b / text | r2 | (待填) |
| E9-Q3 | qwen3-1.7b / text | r3 | (待填) |
| E9-Q4 | qwen3-1.7b / text | r1 | (待填) |
| E9-Q4 | qwen3-1.7b / text | r2 | (待填) |
| E9-Q4 | qwen3-1.7b / text | r3 | (待填) |
| E9-Q5 | qwen3-1.7b / text | r1 | (待填) |
| E9-Q5 | qwen3-1.7b / text | r2 | (待填) |
| E9-Q5 | qwen3-1.7b / text | r3 | (待填) |
| E9-Q6 | qwen3-1.7b / text | r1 | (待填) |
| E9-Q6 | qwen3-1.7b / text | r2 | (待填) |
| E9-Q6 | qwen3-1.7b / text | r3 | (待填) |
| E11 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E11 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E11 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E1 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E1 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E1 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E2 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E2 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E2 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E3 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E3 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E3 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E4 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E4 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E4 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E5 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E5 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E5 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E6 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E6 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E6 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E7 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E7 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E7 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E8-Q1 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E8-Q1 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E8-Q1 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E8-Q2 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E8-Q2 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E8-Q2 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E8-Q3 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E8-Q3 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E8-Q3 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E9-Q1 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E9-Q1 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E9-Q1 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E9-Q2 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E9-Q2 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E9-Q2 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E9-Q3 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E9-Q3 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E9-Q3 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E9-Q4 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E9-Q4 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E9-Q4 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E9-Q5 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E9-Q5 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E9-Q5 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E9-Q6 | qwen3-4b-instruct-2507 / native | r1 | (待填) |
| E9-Q6 | qwen3-4b-instruct-2507 / native | r2 | (待填) |
| E9-Q6 | qwen3-4b-instruct-2507 / native | r3 | (待填) |
| E11 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E11 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E11 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E1 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E1 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E1 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E2 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E2 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E2 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E3 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E3 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E3 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E4 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E4 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E4 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E5 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E5 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E5 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E6 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E6 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E6 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E7 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E7 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E7 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E8-Q1 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E8-Q1 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E8-Q1 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E8-Q2 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E8-Q2 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E8-Q2 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E8-Q3 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E8-Q3 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E8-Q3 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E9-Q1 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E9-Q1 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E9-Q1 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E9-Q2 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E9-Q2 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E9-Q2 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E9-Q3 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E9-Q3 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E9-Q3 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E9-Q4 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E9-Q4 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E9-Q4 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E9-Q5 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E9-Q5 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E9-Q5 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E9-Q6 | qwen3-4b-instruct-2507 / text | r1 | (待填) |
| E9-Q6 | qwen3-4b-instruct-2507 / text | r2 | (待填) |
| E9-Q6 | qwen3-4b-instruct-2507 / text | r3 | (待填) |
| E11 | spark-x2.5-1.7b / native | r1 | (待填) |
| E11 | spark-x2.5-1.7b / native | r2 | (待填) |
| E11 | spark-x2.5-1.7b / native | r3 | (待填) |
| E1 | spark-x2.5-1.7b / native | r1 | (待填) |
| E1 | spark-x2.5-1.7b / native | r2 | (待填) |
| E1 | spark-x2.5-1.7b / native | r3 | (待填) |
| E2 | spark-x2.5-1.7b / native | r1 | (待填) |
| E2 | spark-x2.5-1.7b / native | r2 | (待填) |
| E2 | spark-x2.5-1.7b / native | r3 | (待填) |
| E3 | spark-x2.5-1.7b / native | r1 | (待填) |
| E3 | spark-x2.5-1.7b / native | r2 | (待填) |
| E3 | spark-x2.5-1.7b / native | r3 | (待填) |
| E4 | spark-x2.5-1.7b / native | r1 | (待填) |
| E4 | spark-x2.5-1.7b / native | r2 | (待填) |
| E4 | spark-x2.5-1.7b / native | r3 | (待填) |
| E5 | spark-x2.5-1.7b / native | r1 | (待填) |
| E5 | spark-x2.5-1.7b / native | r2 | (待填) |
| E5 | spark-x2.5-1.7b / native | r3 | (待填) |
| E6 | spark-x2.5-1.7b / native | r1 | (待填) |
| E6 | spark-x2.5-1.7b / native | r2 | (待填) |
| E6 | spark-x2.5-1.7b / native | r3 | (待填) |
| E7 | spark-x2.5-1.7b / native | r1 | (待填) |
| E7 | spark-x2.5-1.7b / native | r2 | (待填) |
| E7 | spark-x2.5-1.7b / native | r3 | (待填) |
| E8-Q1 | spark-x2.5-1.7b / native | r1 | (待填) |
| E8-Q1 | spark-x2.5-1.7b / native | r2 | (待填) |
| E8-Q1 | spark-x2.5-1.7b / native | r3 | (待填) |
| E8-Q2 | spark-x2.5-1.7b / native | r1 | (待填) |
| E8-Q2 | spark-x2.5-1.7b / native | r2 | (待填) |
| E8-Q2 | spark-x2.5-1.7b / native | r3 | (待填) |
| E8-Q3 | spark-x2.5-1.7b / native | r1 | (待填) |
| E8-Q3 | spark-x2.5-1.7b / native | r2 | (待填) |
| E8-Q3 | spark-x2.5-1.7b / native | r3 | (待填) |
| E9-Q1 | spark-x2.5-1.7b / native | r1 | (待填) |
| E9-Q1 | spark-x2.5-1.7b / native | r2 | (待填) |
| E9-Q1 | spark-x2.5-1.7b / native | r3 | (待填) |
| E9-Q2 | spark-x2.5-1.7b / native | r1 | (待填) |
| E9-Q2 | spark-x2.5-1.7b / native | r2 | (待填) |
| E9-Q2 | spark-x2.5-1.7b / native | r3 | (待填) |
| E9-Q3 | spark-x2.5-1.7b / native | r1 | (待填) |
| E9-Q3 | spark-x2.5-1.7b / native | r2 | (待填) |
| E9-Q3 | spark-x2.5-1.7b / native | r3 | (待填) |
| E9-Q4 | spark-x2.5-1.7b / native | r1 | (待填) |
| E9-Q4 | spark-x2.5-1.7b / native | r2 | (待填) |
| E9-Q4 | spark-x2.5-1.7b / native | r3 | (待填) |
| E9-Q5 | spark-x2.5-1.7b / native | r1 | (待填) |
| E9-Q5 | spark-x2.5-1.7b / native | r2 | (待填) |
| E9-Q5 | spark-x2.5-1.7b / native | r3 | (待填) |
| E9-Q6 | spark-x2.5-1.7b / native | r1 | (待填) |
| E9-Q6 | spark-x2.5-1.7b / native | r2 | (待填) |
| E9-Q6 | spark-x2.5-1.7b / native | r3 | (待填) |
| E11 | spark-x2.5-4b / native | r1 | (待填) |
| E11 | spark-x2.5-4b / native | r2 | (待填) |
| E11 | spark-x2.5-4b / native | r3 | (待填) |
| E1 | spark-x2.5-4b / native | r1 | (待填) |
| E1 | spark-x2.5-4b / native | r2 | (待填) |
| E1 | spark-x2.5-4b / native | r3 | (待填) |
| E2 | spark-x2.5-4b / native | r1 | (待填) |
| E2 | spark-x2.5-4b / native | r2 | (待填) |
| E2 | spark-x2.5-4b / native | r3 | (待填) |
| E3 | spark-x2.5-4b / native | r1 | (待填) |
| E3 | spark-x2.5-4b / native | r2 | (待填) |
| E3 | spark-x2.5-4b / native | r3 | (待填) |
| E4 | spark-x2.5-4b / native | r1 | (待填) |
| E4 | spark-x2.5-4b / native | r2 | (待填) |
| E4 | spark-x2.5-4b / native | r3 | (待填) |
| E5 | spark-x2.5-4b / native | r1 | (待填) |
| E5 | spark-x2.5-4b / native | r2 | (待填) |
| E5 | spark-x2.5-4b / native | r3 | (待填) |
| E6 | spark-x2.5-4b / native | r1 | (待填) |
| E6 | spark-x2.5-4b / native | r2 | (待填) |
| E6 | spark-x2.5-4b / native | r3 | (待填) |
| E7 | spark-x2.5-4b / native | r1 | (待填) |
| E7 | spark-x2.5-4b / native | r2 | (待填) |
| E7 | spark-x2.5-4b / native | r3 | (待填) |
| E8-Q1 | spark-x2.5-4b / native | r1 | (待填) |
| E8-Q1 | spark-x2.5-4b / native | r2 | (待填) |
| E8-Q1 | spark-x2.5-4b / native | r3 | (待填) |
| E8-Q2 | spark-x2.5-4b / native | r1 | (待填) |
| E8-Q2 | spark-x2.5-4b / native | r2 | (待填) |
| E8-Q2 | spark-x2.5-4b / native | r3 | (待填) |
| E8-Q3 | spark-x2.5-4b / native | r1 | (待填) |
| E8-Q3 | spark-x2.5-4b / native | r2 | (待填) |
| E8-Q3 | spark-x2.5-4b / native | r3 | (待填) |
| E9-Q1 | spark-x2.5-4b / native | r1 | (待填) |
| E9-Q1 | spark-x2.5-4b / native | r2 | (待填) |
| E9-Q1 | spark-x2.5-4b / native | r3 | (待填) |
| E9-Q2 | spark-x2.5-4b / native | r1 | (待填) |
| E9-Q2 | spark-x2.5-4b / native | r2 | (待填) |
| E9-Q2 | spark-x2.5-4b / native | r3 | (待填) |
| E9-Q3 | spark-x2.5-4b / native | r1 | (待填) |
| E9-Q3 | spark-x2.5-4b / native | r2 | (待填) |
| E9-Q3 | spark-x2.5-4b / native | r3 | (待填) |
| E9-Q4 | spark-x2.5-4b / native | r1 | (待填) |
| E9-Q4 | spark-x2.5-4b / native | r2 | (待填) |
| E9-Q4 | spark-x2.5-4b / native | r3 | (待填) |
| E9-Q5 | spark-x2.5-4b / native | r1 | (待填) |
| E9-Q5 | spark-x2.5-4b / native | r2 | (待填) |
| E9-Q5 | spark-x2.5-4b / native | r3 | (待填) |
| E9-Q6 | spark-x2.5-4b / native | r1 | (待填) |
| E9-Q6 | spark-x2.5-4b / native | r2 | (待填) |
| E9-Q6 | spark-x2.5-4b / native | r3 | (待填) |
