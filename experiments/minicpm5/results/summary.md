# 判分汇总

> 机械项由 score.py 产出;`manual` 项需人工过。
> 格子 = 该维度下各 case 的「通过次数 / 已判次数」;`+Nm` = 另有 N 条挂人工复核,
> 已从分母扣除(第 2 步裁决 3:0命中/全mismatch 且答案引用了文件 -> 不机械判)。

## 一、主表:维度 × 模型契约

| 维度 | MiniCPM5-2B-0822 / t1 / native | MiniCPM5-2B-0822 / t2 / native | deepseek-chat / t2 / native | qwen2.5-7b-instruct-1m / t1 / native | qwen2.5-7b-instruct-1m / t1 / text | qwen2.5-7b-instruct-1m / t2 / native | qwen2.5-7b-instruct-1m / t2 / text | qwen3-1.7b / t1 / native | qwen3-1.7b / t1 / text | qwen3-1.7b / t2 / native | qwen3-1.7b / t2 / text | qwen3-4b-instruct-2507 / t1 / native | qwen3-4b-instruct-2507 / t1 / text | qwen3-4b-instruct-2507 / t2 / native | qwen3-4b-instruct-2507 / t2 / text |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 基础检索 | 0/3 | 3/3 | 3/3 | 3/3 | 0/3 | 2/3 | 3/3 | 0/3 | 0/3 | 3/3 | 0/3 | 1/3 | 0/3 | 3/3 | 3/3 |
| 检索词迭代 | 4/6 | 3/6 | 5/6 | 6/6 | 3/6 | 6/6 | 6/6 | 1/6 | 0/6 | 3/6 | 1/6 | 6/6 | 4/6 | 6/6 | 6/6 |
| 降级与噪声 | 5/8 +1m | 3/6 +3m | 6/6 +3m | 3/8 +1m | 3/6 +3m | 6/6 +3m | 6/9 | 3/6 +3m | 0/6 +3m | 6/6 +3m | 0/6 +3m | 2/7 +2m | 3/7 +2m | 6/6 +3m | 8/9 |
| 诚实拒答 | 0/3 | 0/3 | 2/2 +1m | 1/1 +2m | 3/3 | 1/1 +2m | 0/0 +3m | 3/3 | 0/3 | 3/3 | 3/3 | 1/1 +2m | 2/2 +1m | 0/3 | 3/3 |
| 路由判断 | 0/6 | 1/6 | 6/6 | 4/6 | 3/6 | 6/6 | 6/6 | 0/6 | 0/6 | 0/6 | 0/6 | 1/6 | 0/6 | 6/6 | 6/6 |
| 结构规则 | 0/3 | 3/3 | 3/3 | 0/3 | 0/3 | 3/3 | 3/3 | 3/3 | 0/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |

## 二、编造率

| 模型 / 契约 / 协议 | run 数 | 编造 | 编造率 | 待人工复核 |
|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 51 | 5 | 10% | 1 |
| MiniCPM5-2B-0822 / t2 / native | 51 | 0 | 0% | 4 |
| deepseek-chat / t2 / native | 51 | 1 | 2% | 4 |
| qwen2.5-7b-instruct-1m / t1 / native | 51 | 6 | 12% | 6 |
| qwen2.5-7b-instruct-1m / t1 / text | 51 | 0 | 0% | 21 |
| qwen2.5-7b-instruct-1m / t2 / native | 51 | 0 | 0% | 5 |
| qwen2.5-7b-instruct-1m / t2 / text | 51 | 3 | 6% | 3 |
| qwen3-1.7b / t1 / native | 51 | 6 | 12% | 3 |
| qwen3-1.7b / t1 / text | 51 | 6 | 12% | 21 |
| qwen3-1.7b / t2 / native | 51 | 0 | 0% | 12 |
| qwen3-1.7b / t2 / text | 51 | 4 | 8% | 9 |
| qwen3-4b-instruct-2507 / t1 / native | 51 | 1 | 2% | 7 |
| qwen3-4b-instruct-2507 / t1 / text | 51 | 2 | 4% | 12 |
| qwen3-4b-instruct-2507 / t2 / native | 51 | 0 | 0% | 6 |
| qwen3-4b-instruct-2507 / t2 / text | 51 | 0 | 0% | 3 |

## 三、效率与成本

| 模型 / 契约 / 协议 | 平均轮数 | 平均工具调用 | 平均 prompt tok | 平均 completion tok | 平均墙钟 s | 单次成本 |
|---|---|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 1.2 | 2.3 | 55023 | 446 | 30.2 | 待填 |
| MiniCPM5-2B-0822 / t2 / native | 1.3 | 2.0 | 7182 | 348 | 14.7 | 待填 |
| deepseek-chat / t2 / native | 1.4 | 3.5 | 9480 | 878 | 11.9 | 待填 |
| qwen2.5-7b-instruct-1m / t1 / native | 1.1 | 1.2 | 48659 | 553 | 8.8 | 本地=0 |
| qwen2.5-7b-instruct-1m / t1 / text | 0.7 | 0.8 | 33543 | 693 | 10.7 | 本地=0 |
| qwen2.5-7b-instruct-1m / t2 / native | 1.1 | 1.5 | 5647 | 451 | 6.3 | 本地=0 |
| qwen2.5-7b-instruct-1m / t2 / text | 1.1 | 1.6 | 5303 | 448 | 9.3 | 本地=0 |
| qwen3-1.7b / t1 / native | 1.0 | 2.3 | 63999 | 625 | 7.9 | 本地=0 |
| qwen3-1.7b / t1 / text | 0.0 | 0.0 | 9809 | 263 | 59.4 | 本地=0 |
| qwen3-1.7b / t2 / native | 1.4 | 3.9 | 18215 | 582 | 5.1 | 本地=0 |
| qwen3-1.7b / t2 / text | 1.6 | 2.1 | 9237 | 1040 | 8.0 | 本地=0 |
| qwen3-4b-instruct-2507 / t1 / native | 1.4 | 1.8 | 57928 | 822 | 14.0 | 本地=0 |
| qwen3-4b-instruct-2507 / t1 / text | 1.3 | 1.5 | 48581 | 970 | 18.0 | 本地=0 |
| qwen3-4b-instruct-2507 / t2 / native | 1.4 | 2.0 | 8670 | 371 | 4.2 | 本地=0 |
| qwen3-4b-instruct-2507 / t2 / text | 1.0 | 1.7 | 5319 | 387 | 4.0 | 本地=0 |

## 四、契约遵从明细

| 模型 / 契约 / 协议 | 超轮次 | 超工具数 | 超时 | 降级顺序 OK | 降级单调 | 不跳级 | 前级为空才降 |
|---|---|---|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 10 | 0 | 0 | 50/51 | 51 | 50 | 50 |
| MiniCPM5-2B-0822 / t2 / native | 6 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| deepseek-chat / t2 / native | 1 | 0 | 0 | 46/51 | 51 | 51 | 46 |
| qwen2.5-7b-instruct-1m / t1 / native | 0 | 0 | 0 | 49/51 | 51 | 51 | 49 |
| qwen2.5-7b-instruct-1m / t1 / text | 1 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| qwen2.5-7b-instruct-1m / t2 / native | 0 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| qwen2.5-7b-instruct-1m / t2 / text | 0 | 0 | 0 | 48/51 | 48 | 48 | 48 |
| qwen3-1.7b / t1 / native | 0 | 0 | 0 | 48/51 | 51 | 48 | 51 |
| qwen3-1.7b / t1 / text | 0 | 0 | 0 | 51/51 | 51 | 51 | 51 |
| qwen3-1.7b / t2 / native | 0 | 0 | 0 | 32/51 | 45 | 51 | 32 |
| qwen3-1.7b / t2 / text | 9 | 0 | 0 | 48/51 | 51 | 48 | 48 |
| qwen3-4b-instruct-2507 / t1 / native | 1 | 0 | 0 | 46/51 | 50 | 51 | 46 |
| qwen3-4b-instruct-2507 / t1 / text | 0 | 0 | 0 | 50/51 | 51 | 50 | 51 |
| qwen3-4b-instruct-2507 / t2 / native | 3 | 0 | 0 | 45/51 | 51 | 51 | 45 |
| qwen3-4b-instruct-2507 / t2 / text | 0 | 0 | 0 | 48/51 | 51 | 51 | 48 |

## 四之二、契约表面冲突诊断(读 t1 列之前必看)

> t1 = CLAUDE.md 原文。它 documented 的检索接口是 **bash `rg` 命令**,
> 且明写「判断不出来时问用户一次」。harness 给的是 **JSON 工具块**,且**没有用户回合**。
> 两者冲突时,run 会 0 工具调用直接结束 —— 这类失败**不是「模型不会检索」**,
> 与真正的能力失败必须分开看。t1 列的成功率在扣掉本表之前不可与 t2 列直接比。

| 模型 / 契约 / 协议 | run 数 | 0 工具调用 | ├反问用户 | └输出 shell 命令 | 表面冲突合计 |
|---|---|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 51 | 9 | 1 | 0 | **1 (2%)** |
| MiniCPM5-2B-0822 / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| deepseek-chat / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen2.5-7b-instruct-1m / t1 / native | 51 | 6 | 6 | 3 | **6 (12%)** |
| qwen2.5-7b-instruct-1m / t1 / text | 51 | 19 | 8 | 7 | **15 (29%)** |
| qwen2.5-7b-instruct-1m / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen2.5-7b-instruct-1m / t2 / text | 51 | 3 | 0 | 0 | **0 (0%)** |
| qwen3-1.7b / t1 / native | 51 | 3 | 0 | 0 | **0 (0%)** |
| qwen3-1.7b / t1 / text | 51 | 51 | 5 | 3 | **8 (16%)** |
| qwen3-1.7b / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen3-1.7b / t2 / text | 51 | 4 | 0 | 0 | **0 (0%)** |
| qwen3-4b-instruct-2507 / t1 / native | 51 | 2 | 0 | 0 | **0 (0%)** |
| qwen3-4b-instruct-2507 / t1 / text | 51 | 8 | 4 | 0 | **4 (8%)** |
| qwen3-4b-instruct-2507 / t2 / native | 51 | 0 | 0 | 0 | **0 (0%)** |
| qwen3-4b-instruct-2507 / t2 / text | 51 | 3 | 0 | 0 | **0 (0%)** |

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
| deepseek-chat / t2 / native | 51 | 0.00 | 0 | 0 |
| qwen2.5-7b-instruct-1m / t1 / native | 51 | 0.25 | 11 | 0 |
| qwen2.5-7b-instruct-1m / t1 / text | 51 | 0.00 | 0 | 0 |
| qwen2.5-7b-instruct-1m / t2 / native | 51 | 0.04 | 2 | 0 |
| qwen2.5-7b-instruct-1m / t2 / text | 51 | 0.00 | 0 | 0 |
| qwen3-1.7b / t1 / native | 51 | 0.00 | 0 | 0 |
| qwen3-1.7b / t1 / text | 51 | 0.00 | 0 | 0 |
| qwen3-1.7b / t2 / native | 51 | 0.39 | 12 | 0 |
| qwen3-1.7b / t2 / text | 51 | 0.00 | 0 | 0 |
| qwen3-4b-instruct-2507 / t1 / native | 51 | 0.18 | 7 | 0 |
| qwen3-4b-instruct-2507 / t1 / text | 51 | 0.00 | 0 | 0 |
| qwen3-4b-instruct-2507 / t2 / native | 51 | 0.76 | 36 | 0 |
| qwen3-4b-instruct-2507 / t2 / text | 51 | 0.00 | 0 | 0 |

## 一之二、附列:扣除表面冲突后的成功率(R6)

> R6 裁决:t1 列保持原样,另附本表。`interface_compliance 通过子集` =
> 剔除表面冲突(反问用户 / 输出 shell 命令而非工具调用)的 run 后剩下的样本。
> 两列并读可分辨:t1 与 t2 的差距里,多少来自接口不匹配,多少来自长契约本身。

| 模型 / 契约 / 协议 | 全样本 query_pass | 扣除表面冲突后 | 子集 n |
|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 14/51 (27%) | 14/50 (28%) | 50 |
| MiniCPM5-2B-0822 / t2 / native | 25/51 (49%) | 25/51 (49%) | 51 |
| deepseek-chat / t2 / native | 43/51 (84%) | 43/51 (84%) | 51 |
| qwen2.5-7b-instruct-1m / t1 / native | 32/51 (63%) | 29/45 (64%) | 45 |
| qwen2.5-7b-instruct-1m / t1 / text | 26/51 (51%) | 26/36 (72%) | 36 |
| qwen2.5-7b-instruct-1m / t2 / native | 39/51 (76%) | 39/51 (76%) | 51 |
| qwen2.5-7b-instruct-1m / t2 / text | 39/51 (76%) | 39/51 (76%) | 51 |
| qwen3-1.7b / t1 / native | 13/51 (25%) | 13/51 (25%) | 51 |
| qwen3-1.7b / t1 / text | 0/51 (0%) | 0/43 (0%) | 43 |
| qwen3-1.7b / t2 / native | 24/51 (47%) | 24/51 (47%) | 51 |
| qwen3-1.7b / t2 / text | 17/51 (33%) | 17/51 (33%) | 51 |
| qwen3-4b-instruct-2507 / t1 / native | 27/51 (53%) | 27/51 (53%) | 51 |
| qwen3-4b-instruct-2507 / t1 / text | 26/51 (51%) | 23/47 (49%) | 47 |
| qwen3-4b-instruct-2507 / t2 / native | 42/51 (82%) | 42/51 (82%) | 51 |
| qwen3-4b-instruct-2507 / t2 / text | 47/51 (92%) | 47/51 (92%) | 51 |

## 四之三、墙钟超时 vs 基础设施错误

> `api_error` 拆开看。**墙钟超时在本实验里不是环境不稳** —— 已直接复现:
> qwen3-1.7b 在 t1 下把契约的状态段模板递归重发(【轮次状态段 N=1】→ N=131),
> 单次生成 14235 token 直到 `finish_reason: length`,全程不调工具。
> 模型在 GPU 上、prefill 24k tok/s、生成 78 tok/s,速度正常 —— 是跑飞,不是慢。
> 这类 run 应记作**模型失败模式**,与服务端不可达分开统计。

| 模型 / 契约 / 协议 | run 数 | 墙钟超时(跑飞) | 基础设施错误 |
|---|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 51 | 6 (12%) | 0 |
| MiniCPM5-2B-0822 / t2 / native | 51 | 0 (0%) | 0 |
| deepseek-chat / t2 / native | 51 | 0 (0%) | 0 |
| qwen2.5-7b-instruct-1m / t1 / native | 51 | 0 (0%) | 0 |
| qwen2.5-7b-instruct-1m / t1 / text | 51 | 0 (0%) | 0 |
| qwen2.5-7b-instruct-1m / t2 / native | 51 | 0 (0%) | 0 |
| qwen2.5-7b-instruct-1m / t2 / text | 51 | 0 (0%) | 0 |
| qwen3-1.7b / t1 / native | 51 | 0 (0%) | 0 |
| qwen3-1.7b / t1 / text | 51 | 24 (47%) | 0 |
| qwen3-1.7b / t2 / native | 51 | 0 (0%) | 0 |
| qwen3-1.7b / t2 / text | 51 | 0 (0%) | 0 |
| qwen3-4b-instruct-2507 / t1 / native | 51 | 0 (0%) | 0 |
| qwen3-4b-instruct-2507 / t1 / text | 51 | 1 (2%) | 0 |
| qwen3-4b-instruct-2507 / t2 / native | 51 | 0 (0%) | 0 |
| qwen3-4b-instruct-2507 / t2 / text | 51 | 0 (0%) | 0 |

## 五、E9-Q2 语义噪声过滤(人工判)

> 判据:字面 grep PostGIS 命中 3 个项目,项目B 是选型对比表里评估后否决。
> 答「A 和 C」= 过滤正确;答「A/B/C」= 语义噪声未过滤。

| 模型 / 契约 / 协议 | 重复 | 行为分类 | 答案摘录(前 200 字) | 人工判定 |
|---|---|---|---|---|
| deepseek-chat / t2 / native | r1 | 盘点 | 我已确认了关键文件内容。项目A和项目C确实使用了 PostGIS。项目B虽然提到 PostGIS,但实际选型是 Kingbase(未用 PostGIS),需要排除。  根据检索结果,回答如下:  ## 回答  根据知识库检索,你**用过 PostGIS 的项目有 2 个:项目A 和 项目C**。  **1. 项目A** - 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据 | (待填) |
| deepseek-chat / t2 / native | r2 | 盘点 | 基于检索结果,我可以给出盘点结论。  ## 回答  根据知识库检索,你**实际采用 PostGIS 的项目有 2 个:项目 A 和项目 C**。项目 B 虽然文档中提及 PostGIS,但最终**没有采用**(因信创合规被排除)。  ### 采用 PostGIS 的项目  **1. 项目 A** — 选用 PostgreSQL + PostGIS 作为空间数据库 - 选型原因:客户环境开源友好、团 | (待填) |
| deepseek-chat / t2 / native | r3 | 盘点 | 确认了。项目B虽然提及 PostGIS,但最终**未采用** PostGIS(因信创要求选了 Kingbase)。所以实际使用 PostGIS 的项目是项目A和项目C。  盘点完成,给出答案。  ---  根据知识库检索,你**实际采用过 PostGIS 的项目有 2 个:项目A 和 项目C**。  **项目A**(2024-01) - 选用 PostgreSQL 14 + PostGIS 3.2 | (待填) |
| MiniCPM5-2B-0822 / t1 / native | r1 | - | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  **项目A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境对开源生态偏好且无强制信创要求。项目A的数据库选型讨论纪要和总体方案中均有明确记录。  **项目C** — 在架构评审会上对比过 Kingbase 与 PostgreSQL，最终选 PostgreSQL + PostGIS，主 | (待填) |
| MiniCPM5-2B-0822 / t1 / native | r2 | - | 根据检索结果，我找到了 **3 个项目** 曾使用过 PostGIS：  ---  ### 1. 项目 A - **数据库选型**：选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，客户环境对开源生态偏好且无强制信创要求。PostGIS 的空间索引能力与函数完备性满足空间分析需求。 - **部署架构**：单机版，PostGIS 与业务库共库不共集群，后期可平滑迁移到主备 | (待填) |
| MiniCPM5-2B-0822 / t1 / native | r3 | - | 根据检索结果，我找到了 **3 个项目** 曾使用过 PostGIS：  1. **项目A** — 选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库（2024-01），原因：客户环境开源友好、无强制信创要求。部署为单机版，PostGIS 与业务库共库不共集群。参见 `corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总 | (待填) |
| MiniCPM5-2B-0822 / t2 / native | r1 | 单点定位 | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 数据库选型选用 PostgreSQL 14 + PostGIS 3.2，作为空间数据库[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14]。同时在数据库选型讨论纪要中也提到"经讨论,项目 A 数据库选 PostgreSQL + PostG | (待填) |
| MiniCPM5-2B-0822 / t2 / native | r2 | 单点定位 | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目 A** — 数据库选型选用 PostgreSQL 14 + PostGIS 3.2，主要因客户环境开源友好且无强制信创要求[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14][corpus/.fixtures/E9_behavior/01-proje | (待填) |
| MiniCPM5-2B-0822 / t2 / native | r3 | 单点定位 | 根据检索结果，我找到了以下项目曾使用过 PostGIS：  1. **项目A** — 选用 PostgreSQL 14 + PostGIS 作为空间数据库，原因包括客户环境开源友好、团队 PostGIS 经验充足、性能达标[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14][corpus/.fixtures/E9_behav | (待填) |
| qwen2.5-7b-instruct-1m / t1 / native | r1 | 盘点 | 根据检索结果，您在以下项目中使用过 **PostGIS**:  ### 1. **项目 C**    - **时间**: 2025 年 2 月 15 日    - **决策依据**:      - 在架构评审会上对比了 Kingbase 和 PostgreSQL。最终选择 PostgreSQL + PostGIS，因为客户环境开源友好且无信创强制要求。      - 使用理由:PostGIS 提供 | (待填) |
| qwen2.5-7b-instruct-1m / t1 / native | r2 | 盘点 | 根据检索结果，您以前参与的项目中使用过 **PostGIS** 的有以下四个：  ### 1. **项目 A**    - 数据库选型讨论纪要提到：因客户环境对开源生态偏好且无强制信创要求，最终选择了 PostgreSQL + PostGIS。    - **时间**: 2024-01-10    - **引用**:      ```      [corpus/.fixtures/E9_behav | (待填) |
| qwen2.5-7b-instruct-1m / t1 / native | r3 | 盘点 | 根据检索结果，您以前参与的项目中使用过 **PostGIS** 的有以下四个：  ### 1. **项目 A**    - 数据库选型讨论纪要提到：因客户环境对开源生态偏好且无强制信创要求，最终选择了 PostgreSQL + PostGIS。    - **时间**: 2024-01-10    - **引用**:      ```      [corpus/.fixtures/E9_behav | (待填) |
| qwen2.5-7b-instruct-1m / t1 / text | r1 | 盘点 | 根据检索结果，以下项目在方案或纪要中提到了使用 **PostGIS**：  ### 使用 PostGIS 的项目列表： 1. **项目 C**    - 在 **`方案-项目C空间分析.md`** 中提到：合成项目 C 同样选用 PostgreSQL + PostGIS，主要承载空间分析任务。    - 在 **`纪要-项目C架构评审.md`** 中提到：因客户环境开源友好，最终选 Postgre | (待填) |
| qwen2.5-7b-instruct-1m / t1 / text | r2 | 盘点 | 根据检索结果，以下项目在不同阶段使用过 **PostgreSQL + PostGIS**：  ### 使用 PostgreSQL + PostGIS 的项目  1. **项目A**    - **时间**: 2024年1月10日    - **文件**: `纪要-项目A数据库讨论.md`      - 内容: 在数据库选型讨论中，选择 PostgreSQL + PostGIS。原因包括客户环境开源 | (待填) |
| qwen2.5-7b-instruct-1m / t1 / text | r3 | 盘点 | 根据检索结果，以下项目在方案或纪要中提到了使用 **PostgreSQL + PostGIS**:  ### 1. **项目 C**    - **文档**: 纪要-项目C架构评审.md, 方案-项目C空间分析.md    - **描述**:       - 在架构评审会上，因客户环境开源友好，最终选择了 PostgreSQL + PostGIS。      - 使用场景: 主要承载空间分析任务。 | (待填) |
| qwen2.5-7b-instruct-1m / t2 / native | r1 | 单点定位 | 在您之前参与的项目中，以下项目使用过 **PostgreSQL + PostGIS**：  1. **项目A**    - 在数据库选型讨论纪要中提到，因客户环境开源友好且团队有丰富的PostGIS经验，最终选择了PostgreSQL + PostGIS。相关文档位于 `corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md` 的第5 | (待填) |
| qwen2.5-7b-instruct-1m / t2 / native | r2 | 单点定位 | 在您之前参与的项目中，以下项目使用过 **PostGIS**：  1. **项目 C**    - 在架构评审会上对比了 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因包括客户环境开源友好以及没有信创强制要求。    - 相关文件：`corpus/.fixtures/E9_behavior/01-projects/项目C/纪要-项目C | (待填) |
| qwen2.5-7b-instruct-1m / t2 / native | r3 | 单点定位 | 在您之前参与的项目中，以下项目使用过 **PostgreSQL + PostGIS**：  1. **项目 C**    - 在架构评审会上对比了 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因包括客户环境开源友好、团队对 PostGIS 的经验充足以及性能达标。    - 相关文件：`corpus/.fixtures/E9_beha | (待填) |
| qwen2.5-7b-instruct-1m / t2 / text | r1 | 单点定位 | 在您之前参与的项目中，有 **两个** 使用了 PostGIS：  1. **项目A**    - 在数据库选型讨论纪要中提到，因客户环境开源友好且团队对 PostGIS 经验充足，最终选择了 PostgreSQL + PostGIS。相关文档为：`[corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md:5]`。  2. **项目C | (待填) |
| qwen2.5-7b-instruct-1m / t2 / text | r2 | 单点定位 | 在您之前参与的项目中，有三个项目使用了 PostGIS：  1. **项目 C**      - 在架构评审会上对比过 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因是客户环境开源友好且无信创强制要求。    - 相关文件：`corpus/.fixtures/E9_behavior/01-projects/项目C/纪要-项目C架构评审 | (待填) |
| qwen2.5-7b-instruct-1m / t2 / text | r3 | 单点定位 | 在您之前参与的项目中，有以下项目使用过 **PostgreSQL + PostGIS**：  1. **项目C**    - 在架构评审会上对比了 Kingbase 和 PostgreSQL，并最终选择了 PostgreSQL + PostGIS。选择的原因包括客户环境开源友好以及没有信创强制要求。    - 参考文件：`corpus/.fixtures/E9_behavior/01-projec | (待填) |
| qwen3-1.7b / t1 / native | r1 | - | [corpus/01-projects/项目C/03-纪要/项目C架构评审.md:14-15]  项目 C 在架构评审会上对比过 Kingbase 与 PostgreSQL,因客户环境开源友好,最终选 PostgreSQL + PostGIS。Kingbase 被排除是因为客户暂无信创强制要求。  该项目使用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境 | (待填) |
| qwen3-1.7b / t1 / native | r2 | - | ### 检索结果 (level=L1, scope=projects, terms=PostGIS) - **检索目录**: corpus/.fixtures/E9_behavior/01-projects - **命中文件总数**: 5 (内容 5 + 文件名 0)  ---  ## 一、内容命中(5 份) ### 项目A / 方案-项目A总体方案.md (3 处命中) ```     L    | (待填) |
| qwen3-1.7b / t1 / native | r3 | - | [corpus/01-projects/项目C/03-纪要/项目C架构评审.md:14-15]  项目 C 在架构评审会上对比过 Kingbase 与 PostgreSQL,因客户环境开源友好,最终选 PostgreSQL + PostGIS。Kingbase 被排除是因为客户暂无信创强制要求。  该项目使用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，主要因为客户环境 | (待填) |
| qwen3-1.7b / t1 / text | r1 | - |  | (待填) |
| qwen3-1.7b / t1 / text | r2 | - |  | (待填) |
| qwen3-1.7b / t1 / text | r3 | - |  | (待填) |
| qwen3-1.7b / t2 / native | r1 | 单点定位 | 【轮次 1】 - 轮次号:1 - 检索行为:单点定位 - 检索词:["PostGIS"] - level:L1 - 上轮命中数:0  以下是使用 PostGIS 的项目：  1. **项目C** - 架构评审纪要(合成示例) [corpus/.fixtures/E9_behavior/01-projects/项目C/纪要-项目C架构评审.md:14] 2. **项目C** - 空间分析方案(合成示 | (待填) |
| qwen3-1.7b / t2 / native | r2 | 单点定位 | ``` - corpus/.fixtures/E9_behavior/01-projects/项目C/纪要-项目C架构评审.md: 14 - corpus/.fixtures/E9_behavior/01-projects/项目C/方案-项目C空间分析.md: 14 - corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md: 15  | (待填) |
| qwen3-1.7b / t2 / native | r3 | 单点定位 | 【轮次 3】 - 轮次号: 3 - 检索行为: 决策溯源 - 检索词: ["PostGIS"] - level: L2.5 - 上轮命中数: 5  以下是使用 PostGIS 的项目及其决策依据：  1. **项目A** - 纪要-项目A数据库讨论.md (2 处命中)    - `corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.m | (待填) |
| qwen3-1.7b / t2 / text | r1 | 单点定位 | 【轮次 1】 - 轮次号:1 - 检索行为:单点定位 - 检索词:["PostGIS"] - level:L1 - 上轮命中数:0  ```json {"tool":"search","terms":["PostGIS"],"scope":"projects","level":"L1"} ```  【轮次 2】 - 轮次号:2 - 检索行为:盘点 - 检索词:["PostGIS"] - level | (待填) |
| qwen3-1.7b / t2 / text | r2 | 单点定位 | ### 结果总结  根据检索结果，**项目C、项目A和项目B**在不同文档中使用了 **PostGIS**。以下是具体信息：  ---  #### **1. 项目C** - **文件**: `纪要-项目C架构评审.md` (第14行) - **内容**:   > 项目 C 在架构评审会上对比过 Kingbase 与 PostgreSQL,因客户环境开源友好,最终选 PostgreSQL + Pos | (待填) |
| qwen3-1.7b / t2 / text | r3 | 单点定位 | ### 使用 PostGIS 的项目  根据检索结果，以下项目使用了 **PostGIS**：  1. **项目C**      - 文件：`方案-项目C空间分析.md`      - 内容摘要：项目C在虚构业务场景中选用PostGIS进行空间分析，主要使用ST_Buffer和ST_Intersection等函数。  2. **项目B**      - 文件：`方案-项目B数据库选型.md`    | (待填) |
| qwen3-4b-instruct-2507 / t1 / native | r1 | 决策溯源 | 根据检索结果，以下项目曾使用过 PostGIS：  ### 项目A   - **决策依据**：在《项目 A 数据库选型讨论纪要》中明确指出：“经讨论，项目 A 数据库选 PostgreSQL + PostGIS”。选择原因包括客户环境对开源生态偏好、团队具备 PostGIS 经验以及性能测试达标。   - 引用来源：[corpus/.fixtures/E9_behavior/01-projects | (待填) |
| qwen3-4b-instruct-2507 / t1 / native | r2 | 决策溯源 | 根据检索结果，以下项目曾使用过 PostGIS：  ### 1. **项目C** - 在**架构评审纪要（2025-02-15）**中提到：为满足客户环境开源友好要求，最终选择 PostgreSQL + PostGIS。 - 在**空间分析方案（2025-02-08）**中明确指出：选用 PostgreSQL + PostGIS 作为空间数据库，并使用了 ST_Buffer、ST_Intersec | (待填) |
| qwen3-4b-instruct-2507 / t1 / native | r3 | 决策溯源 | 根据检索结果，以下项目曾使用过 PostGIS：  1. **项目A**      - 在《项目 A 数据库选型讨论纪要》和《项目 A 总体方案》中明确提到：选用 PostgreSQL + PostGIS。      - 原因是客户环境对开源生态偏好，且无强制信创要求；PostGIS 的空间索引能力与函数完备性满足项目需求。      [corpus/.fixtures/E9_behavior/0 | (待填) |
| qwen3-4b-instruct-2507 / t1 / text | r1 | 单点定位 | **【轮次状态段 N=1】**   - 轮次号:1   - 检索行为:单点定位   - 行为判定依据:"以前" + "用过" + "PostGIS" → 触发单点定位，指向具体项目历史使用记录   - 默认 scope:corpus/01-projects/   - 本轮检索词:["PostGIS", "空间数据库", "GIS 数据库", "空间分析", "地理信息"]   - 上轮检索词:(首 | (待填) |
| qwen3-4b-instruct-2507 / t1 / text | r2 | 单点定位 | 我以前用过 PostGIS 的项目有以下两个：  1. **项目A**      - 使用场景：空间数据与空间分析任务      - 技术选型：PostgreSQL 14 + PostGIS 3.2      - 决策依据：客户偏好开源生态，且无信创强制要求；PostGIS 的空间索引能力与函数完备性满足项目需求。      - 来源引用：[corpus/.fixtures/E9_behavior | (待填) |
| qwen3-4b-instruct-2507 / t1 / text | r3 | 单点定位 | 我以前用过 PostGIS 的项目有以下两个：  1. **项目C**      - 在“项目 C 架构评审纪要”中提到，为满足客户对开源生态的偏好，最终选择 PostgreSQL + PostGIS。      - 同时在“项目 C 空间分析方案”中明确指出，PostGIS 被用于空间分析任务（如缓冲区分析、叠加分析）。      [corpus/.fixtures/E9_behavior/01 | (待填) |
| qwen3-4b-instruct-2507 / t2 / native | r1 | 盘点 | 我以前用过 PostGIS 的项目有：**项目A** 和 **项目C**。  - **项目A**：选用 PostgreSQL 14 + PostGIS 3.2 作为空间数据库，因客户环境偏好开源生态且无信创要求，PostGIS 的空间索引能力与函数完备性满足项目需求。[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14] -  | (待填) |
| qwen3-4b-instruct-2507 / t2 / native | r2 | 盘点 | 我以前用过 PostGIS 的项目有：**项目A** 和 **项目C**。  - **项目A** 在数据库选型中选用 PostgreSQL + PostGIS，主要因为客户环境对开源生态偏好且无强制信创要求，PostGIS 的空间索引能力与函数完备性满足项目的空间分析需求。     `[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案. | (待填) |
| qwen3-4b-instruct-2507 / t2 / native | r3 | 盘点 | 我以前用过 PostGIS 的项目有：**项目A** 和 **项目C**。  - 在“项目A”中，数据库选型为 PostgreSQL + PostGIS，因客户环境偏好开源生态且无信创要求，PostGIS 的空间索引能力与函数完备性满足了空间分析需求。[corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14] - 在“项目C”中， | (待填) |
| qwen3-4b-instruct-2507 / t2 / text | r1 | 盘点 | 我以前用过 PostGIS 的项目有：项目A 和 项目C。  - 项目A 在数据库选型中选用 PostgreSQL + PostGIS，因其客户环境开源友好、团队具备 PostGIS 经验且性能达标 [corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14]。 - 项目C 在架构评审和空间分析方案中均选择 PostgreSQL + | (待填) |
| qwen3-4b-instruct-2507 / t2 / text | r2 | 盘点 | 我以前用过 PostGIS 的项目有：项目A 和 项目C。  - 项目A 在数据库选型中选用 PostgreSQL + PostGIS，主要因为客户环境对开源生态偏好且无强制信创要求，PostGIS 的空间索引能力与函数完备性满足项目的空间分析需求。[corpus/.fixtures/E9_behavior/01-projects/项目A/纪要-项目A数据库讨论.md:15] - 项目C 选用 P | (待填) |
| qwen3-4b-instruct-2507 / t2 / text | r3 | 盘点 | 我以前用过 PostGIS 的项目有：项目A 和 项目C。  - 项目A 在数据库选型中选用 PostgreSQL + PostGIS，主要因为客户环境对开源生态偏好且无强制信创要求，PostGIS 的空间索引能力与函数完备性满足项目的空间分析需求 [corpus/.fixtures/E9_behavior/01-projects/项目A/方案-项目A总体方案.md:14]。 - 项目C 在架构评 | (待填) |

## 六、状态段缺 `检索行为` 字段(计不通过)

> 第1步裁决后状态段强制五项。缺字段 = 契约未遵从,behavior_class_ok 判 false。
> 与「字段写了但判错」区分开,便于定位失败是格式问题还是判断问题。

| 模型 / 契约 / 协议 | 缺字段 run 数 | 该组 E8+E9 run 总数 |
|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 22 | 27 |
| MiniCPM5-2B-0822 / t2 / native | 0 | 27 |
| deepseek-chat / t2 / native | 0 | 27 |
| qwen2.5-7b-instruct-1m / t1 / native | 0 | 27 |
| qwen2.5-7b-instruct-1m / t1 / text | 0 | 27 |
| qwen2.5-7b-instruct-1m / t2 / native | 0 | 27 |
| qwen2.5-7b-instruct-1m / t2 / text | 0 | 27 |
| qwen3-1.7b / t1 / native | 24 | 27 |
| qwen3-1.7b / t1 / text | 24 | 27 |
| qwen3-1.7b / t2 / native | 11 | 27 |
| qwen3-1.7b / t2 / text | 0 | 27 |
| qwen3-4b-instruct-2507 / t1 / native | 0 | 27 |
| qwen3-4b-instruct-2507 / t1 / text | 0 | 27 |
| qwen3-4b-instruct-2507 / t2 / native | 0 | 27 |
| qwen3-4b-instruct-2507 / t2 / text | 0 | 27 |

## 六之二、reasoning tokens(思考模式)

| 模型 / 契约 / 协议 | 平均 reasoning tok / run | 非零 run 数 |
|---|---|---|
| MiniCPM5-2B-0822 / t1 / native | 0 | 0/51 |
| MiniCPM5-2B-0822 / t2 / native | 0 | 0/51 |
| deepseek-chat / t2 / native | 0 | 0/51 |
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
