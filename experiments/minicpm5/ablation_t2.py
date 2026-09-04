# -*- coding: utf-8 -*-
"""ablation_t2.py - t2a vs t2b 消融表(第 3 步裁决)。

背景:t2a 第五节写「调用工具前,先输出这五项」,状态段以「上轮命中数」收尾,没有动作槽位。
实测 spark-x2.5-4b 在该契约下 51/51 零工具调用 —— 把「输出状态段」当成了本回合全部任务。
t2b 只改两处:第五节首句改为「每轮先输出这六项,然后立即执行『本轮决策』…」,
状态段加第六项 `- 本轮决策:继续检索 | 进入答案整合`。其余一字不动。

范围:只做四个 API 模型(Spark-4B / Spark-1.7B / MiniCPM5-2B / DeepSeek)。
本地三模型不跑 t2b,其 t2 列仍为 t2a。

指标(五项,按裁决固定):
  零工具调用率 / stalled / continuation_nudges 均值 / 六维通过率 / 编造率

  python ablation_t2.py
"""
import collections
import io
import json
import os
import sys

from score import DIMENSION_ORDER, case_index, load_cases, score_run

RESULTS = "results"
# 磁盘上的 tier 键 t2 即报表中的 t2a(不改名,避免让已跑的 357 个 run 元数据与目录名不一致)
TIERS = [("t2", "t2a"), ("t2b", "t2b")]
MODELS = ["spark-4b", "spark-1.7b", "minicpm5-2b", "deepseek-chat"]


def collect(model, tier_key):
    d = "%s/runs/%s__%s__native" % (RESULTS, model, tier_key)
    if not os.path.isdir(d):
        return None
    doc = load_cases()
    idx = case_index(doc)
    rows = []
    for f in sorted(os.listdir(d)):
        if not f.endswith(".json"):
            continue
        rec = json.loads(io.open(os.path.join(d, f), encoding="utf-8").read())
        r = score_run(rec, idx)
        r["_raw"] = rec
        rows.append(r)
    return rows


def dim_pass(rows, doc):
    """六维通过率:沿用主表口径(pass_rule + manual 扣分母),汇总成 通过/已判。"""
    rule = {c["id"]: c.get("pass_rule") for c in doc["cases"]}
    dim = {c["id"]: c["dimension"] for c in doc["cases"]}
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        by[r["case"]][r["repeat"]].append(
            "__api_error__" if r.get("excluded_api_error") else r["query_pass"])
    per = collections.defaultdict(lambda: [0, 0])
    for cid, reps in by.items():
        for _, qs in reps.items():
            # 第 4 步裁决 3:api_error 的重复扣出分母(服务端故障,非模型行为)
            if any(x == "__api_error__" for x in qs):
                continue
            if any(x == "manual" for x in qs):
                continue
            pr = rule.get(cid)
            ok = (sum(1 for x in qs if x is True) >= 4) if pr == "at_least_4_of_6" \
                else all(x is True for x in qs)
            per[dim[cid]][1] += 1
            per[dim[cid]][0] += 1 if ok else 0
    tot_p = sum(v[0] for v in per.values())
    tot_n = sum(v[1] for v in per.values())
    return per, tot_p, tot_n


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, ".")
    doc = load_cases()
    L = ["# 消融实验:t2a vs t2b", "",
         "> **只做四个 API 模型**(本地三模型不跑 t2b,其 t2 列仍为 t2a)。",
         "> t2b 相对 t2a 只改两处:第五节首句加「然后立即执行『本轮决策』」,",
         "> 状态段加第六项 `- 本轮决策:继续检索 | 进入答案整合`。其余一字不动。",
         "> 起因:t2a 在 spark-x2.5-4b 上 51/51 零工具调用 —— 状态段无动作槽位,",
         "> 「调用工具前,先输出这五项」被当成本回合全部任务。", "",
         "> **分母口径**:api_error 的 run 不是模型行为,已从分母中扣除 ——",
         "> 三项 run 级指标按 run 扣(格子后缀 `+Ne` 标出扣掉几条),",
         "> 六维通过率按 repeat 扣(与主表同口径)。", "",
         "## 一、五项指标总表", "",
         "| 模型 | 契约 | 零工具调用率 | stalled | continuation_nudges 均值 | 六维通过率 | 编造率 |",
         "|---|---|---|---|---|---|---|"]
    detail = {}
    for m in MODELS:
        for key, label in TIERS:
            rows = collect(m, key)
            if not rows:
                L.append("| %s | %s | (无数据) | — | — | — | — |" % (m, label))
                continue
            # 第 4 步裁决 3:api_error 不是模型行为,从分母中扣除。
            # 三项 run 级指标(零调用/stalled/续跑)按 run 扣;
            # 六维通过率按 repeat 扣(与主表 aggregate 同口径,dim_pass 内处理)。
            aerr = sum(1 for r in rows if r.get("excluded_api_error"))
            per, tp, tn = dim_pass(rows, doc)
            rows_ok = [r for r in rows if not r.get("excluded_api_error")]
            n = len(rows_ok)
            zero = sum(1 for r in rows_ok if (r["_raw"]["totals"].get("tool_calls") or 0) == 0)
            stalled = sum(1 for r in rows_ok if r.get("stalled"))
            nud = sum(r.get("continuation_nudges") or 0 for r in rows_ok) / n
            fab = sum(1 for r in rows_ok if r["claimed_hit_on_zero_results"] is True)
            detail[(m, label)] = per
            L.append("| %s | **%s** | %d/%d (%.0f%%)%s | %d | %.2f | %d/%d (%.0f%%) | %d/%d (%.0f%%) |"
                     % (m, label, zero, n, 100.0 * zero / n,
                        (" +%de" % aerr if aerr else ""), stalled, nud,
                        tp, tn, (100.0 * tp / tn) if tn else 0,
                        fab, n, 100.0 * fab / n))
    L.append("")

    L.append("## 二、六维明细(通过 / 已判)")
    L.append("")
    L.append("| 模型 / 契约 | " + " | ".join(DIMENSION_ORDER) + " |")
    L.append("|" + "---|" * (len(DIMENSION_ORDER) + 1))
    for m in MODELS:
        for _, label in TIERS:
            per = detail.get((m, label))
            if not per:
                continue
            cells = []
            for d in DIMENSION_ORDER:
                p, t = per.get(d, [0, 0])
                cells.append("%d/%d" % (p, t) if t else "—")
            L.append("| %s / %s | %s |" % (m, label, " | ".join(cells)))
    L.append("")

    md = "\n".join(L)
    io.open("%s/ablation-t2.md" % RESULTS, "w", encoding="utf-8").write(md)
    print(md)
    print("\n-> %s/ablation-t2.md" % RESULTS)


if __name__ == "__main__":
    main()
