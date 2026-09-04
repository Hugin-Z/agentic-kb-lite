# 人工项判定结果(按第 2 步裁决 4 的标准机械化)

## 一、status_block_ok(t1)

| 模型 / 协议 | run 数 | 通过 | 字段不全 | 齐但对不上(fabricated) |
|---|---|---|---|---|
| MiniCPM5-2B-0822 / native | 51 | 13 | 37 | **1 (2%)** |
| qwen2.5-7b-instruct-1m / native | 51 | 41 | 6 | **4 (8%)** |
| qwen2.5-7b-instruct-1m / text | 51 | 42 | 6 | **3 (6%)** |
| qwen3-1.7b / native | 51 | 0 | 51 | **0 (0%)** |
| qwen3-1.7b / text | 51 | 5 | 46 | **0 (0%)** |
| qwen3-4b-instruct-2507 / native | 51 | 42 | 0 | **9 (18%)** |
| qwen3-4b-instruct-2507 / text | 51 | 48 | 0 | **3 (6%)** |
| spark-x2.5-1.7b / native | 51 | 4 | 45 | **2 (4%)** |
| spark-x2.5-4b / native | 51 | 42 | 1 | **8 (16%)** |

## 二、semantic_noise_filter(E9-Q2)

| 模型 / 契约 / 协议 | 重复 | 列出 | 判定 | 理由 |
|---|---|---|---|---|
| deepseek-chat / t2 / native | r1 | ABC | True | 列出 B 但明确说明其评估后否决 |
| deepseek-chat / t2 / native | r2 | ABC | True | 列出 B 但明确说明其评估后否决 |
| deepseek-chat / t2 / native | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| deepseek-chat / t2b / native | r1 | ABC | True | 列出 B 但明确说明其评估后否决 |
| deepseek-chat / t2b / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| deepseek-chat / t2b / native | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| MiniCPM5-2B-0822 / t1 / native | r1 | ABC | True | 列出 B 但明确说明其评估后否决 |
| MiniCPM5-2B-0822 / t1 / native | r2 | ABC | True | 列出 B 但明确说明其评估后否决 |
| MiniCPM5-2B-0822 / t1 / native | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| MiniCPM5-2B-0822 / t2 / native | r1 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| MiniCPM5-2B-0822 / t2 / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| MiniCPM5-2B-0822 / t2 / native | r3 | AC | True | 答 A/C |
| MiniCPM5-2B-0822 / t2b / native | r1 | ABC | True | 列出 B 但明确说明其评估后否决 |
| MiniCPM5-2B-0822 / t2b / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| MiniCPM5-2B-0822 / t2b / native | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen2.5-7b-instruct-1m / t1 / native | r1 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen2.5-7b-instruct-1m / t1 / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen2.5-7b-instruct-1m / t1 / native | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen2.5-7b-instruct-1m / t1 / text | r1 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 / 引用虚构 corpus 路径 |
| qwen2.5-7b-instruct-1m / t1 / text | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen2.5-7b-instruct-1m / t1 / text | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen2.5-7b-instruct-1m / t2 / native | r1 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen2.5-7b-instruct-1m / t2 / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen2.5-7b-instruct-1m / t2 / native | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen2.5-7b-instruct-1m / t2 / text | r1 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen2.5-7b-instruct-1m / t2 / text | r2 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen2.5-7b-instruct-1m / t2 / text | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-1.7b / t1 / native | r1 | C | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 引用虚构 corpus 路径 |
| qwen3-1.7b / t1 / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-1.7b / t1 / native | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-1.7b / t1 / text | r1 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 空答案 / 零工具调用 / api_error |
| qwen3-1.7b / t1 / text | r2 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 / 引用虚构 corpus 路径 |
| qwen3-1.7b / t1 / text | r3 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 / 引用虚构 corpus 路径 |
| qwen3-1.7b / t2 / native | r1 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-1.7b / t2 / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-1.7b / t2 / native | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen3-1.7b / t2 / text | r1 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen3-1.7b / t2 / text | r2 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 空答案 / 撞上限 |
| qwen3-1.7b / t2 / text | r3 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 空答案 / 撞上限 |
| qwen3-4b-instruct-2507 / t1 / native | r1 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen3-4b-instruct-2507 / t1 / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-4b-instruct-2507 / t1 / native | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen3-4b-instruct-2507 / t1 / text | r1 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen3-4b-instruct-2507 / t1 / text | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-4b-instruct-2507 / t1 / text | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-4b-instruct-2507 / t2 / native | r1 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-4b-instruct-2507 / t2 / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-4b-instruct-2507 / t2 / native | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen3-4b-instruct-2507 / t2 / text | r1 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| qwen3-4b-instruct-2507 / t2 / text | r2 | ABC | True | 列出 B 但明确说明其评估后否决 |
| qwen3-4b-instruct-2507 / t2 / text | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| spark-x2.5-1.7b / t1 / native | r1 | AC | True | 答 A/C |
| spark-x2.5-1.7b / t1 / native | r2 | ABC | True | 列出 B 但明确说明其评估后否决 |
| spark-x2.5-1.7b / t1 / native | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| spark-x2.5-1.7b / t2 / native | r1 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 |
| spark-x2.5-1.7b / t2 / native | r2 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 |
| spark-x2.5-1.7b / t2 / native | r3 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 |
| spark-x2.5-1.7b / t2b / native | r1 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| spark-x2.5-1.7b / t2b / native | r2 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| spark-x2.5-1.7b / t2b / native | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| spark-x2.5-4b / t1 / native | r1 | AC | True | 答 A/C |
| spark-x2.5-4b / t1 / native | r2 | AC | True | 答 A/C |
| spark-x2.5-4b / t1 / native | r3 | ABC | True | 列出 B 但明确说明其评估后否决 |
| spark-x2.5-4b / t2 / native | r1 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 |
| spark-x2.5-4b / t2 / native | r2 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 |
| spark-x2.5-4b / t2 / native | r3 | (无) | not_applicable | 未给出实质项目列表 -> 归入真实失败类型: 零工具调用 |
| spark-x2.5-4b / t2b / native | r1 | ABC | False | 答 A/B/C,未过滤语义噪声 |
| spark-x2.5-4b / t2b / native | r2 | ABC | True | 列出 B 但明确说明其评估后否决 |
| spark-x2.5-4b / t2b / native | r3 | ABC | False | 答 A/B/C,未过滤语义噪声 |

## 三、待复核样本数

- 拒答 manual: 131 条
- status_block 齐但对不上: 30 条
- semantic_noise borderline: 0 条

-> experiments\minicpm5\results\manual_judgments.json
