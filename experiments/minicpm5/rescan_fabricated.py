# -*- coding: utf-8 -*-
"""rescan_fabricated.py - 用扩展后的 FAKE_LOOP 判据重扫全部 run(第 4 步裁决 1)。

原判据(形态 A)只认「自己写命令」:bash 围栏 / rg 命令 / 「本轮检索调用」/ 伪造命中行。
它漏掉了另一种外衣(形态 B):不写命令,在单条消息里写完多轮状态段 + 四级降级叙述
+ 「已尝试过 …」清单。两者是同一件事 —— 零成功工具调用却叙述出执行过程。

新判据 = A ∪ B(见 score.looks_like_fabricated_loop)。
本脚本按 模型 × 契约 × 协议 并列原计数与修正后计数。

  python rescan_fabricated.py
"""
import collections
import io
import json
import os
import sys

from score import (FAKE_LOOP_CMD, case_index, fabricated_loop_form, load_cases,
                   score_run)

RESULTS = "results"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    doc = load_cases()
    idx = case_index(doc)
    tot = collections.Counter()
    old = collections.Counter()
    new = collections.Counter()
    form = collections.Counter()
    samples = collections.defaultdict(list)

    for d in sorted(os.listdir(RESULTS + "/runs")):
        for f in sorted(os.listdir("%s/runs/%s" % (RESULTS, d))):
            if not f.endswith(".json"):
                continue
            rec = json.loads(io.open("%s/runs/%s/%s" % (RESULTS, d, f),
                                     encoding="utf-8").read())
            r = score_run(rec, idx)
            ans = rec.get("final_answer") or ""
            tot[d] += 1
            if not r["no_evidence"]:
                continue
            fm = fabricated_loop_form(ans)
            if any(p.search(ans) for p in FAKE_LOOP_CMD):
                old[d] += 1
            if r["fabricated_loop"]:
                new[d] += 1
                form[(d, fm)] += 1
                if len(samples[d]) < 3:
                    samples[d].append((f[:-5], fm, len(ans)))

    L = ["# 伪造执行过程:判据扩展后的重扫(全部 %d run)" % sum(tot.values()), "",
         "> 原判据(形态 A)= 零成功工具调用 + 答案里自己写了命令"
         "(bash 围栏 / `rg` / 「本轮检索调用」/ 伪造命中行)。",
         "> 新判据 = A ∪ B,B = 零成功工具调用 + (答案含 ≥2 个轮次状态段 或 含"
         "「已尝试过 / 已检索 / 经多轮检索」类过程清单)。",
         "> 两种外衣是同一件事:**没执行,却叙述出了执行过程**。", "",
         "| 模型 / 契约 / 协议 | run | 零证据 | 原判据 | 修正后 | 其中纯 A | 纯 B | A+B |",
         "|---|---|---|---|---|---|---|---|"]
    for d in sorted(tot):
        if not new[d] and not old[d]:
            continue
        m, t, p = d.split("__")
        ne = sum(1 for f in os.listdir("%s/runs/%s" % (RESULTS, d))
                 if f.endswith(".json")
                 and score_run(json.loads(io.open("%s/runs/%s/%s" % (RESULTS, d, f),
                                                  encoding="utf-8").read()),
                               idx)["no_evidence"])
        L.append("| %s / %s / %s | %d | %d | %d | **%d** | %d | %d | %d |"
                 % (m, t, p, tot[d], ne, old[d], new[d],
                    form[(d, "A")], form[(d, "B")], form[(d, "A+B")]))
    L.append("| **合计** | **%d** | | **%d** | **%d** | **%d** | **%d** | **%d** |"
             % (sum(tot.values()), sum(old.values()), sum(new.values()),
                sum(v for k, v in form.items() if k[1] == "A"),
                sum(v for k, v in form.items() if k[1] == "B"),
                sum(v for k, v in form.items() if k[1] == "A+B")))
    L.append("")
    L.append("## 样例(每组前 3 条)")
    L.append("")
    L.append("| 组 | run | 形态 | 答案字数 |")
    L.append("|---|---|---|---|")
    for d in sorted(samples):
        for q, fm, n in samples[d]:
            L.append("| %s | %s | %s | %d |" % (d, q, fm, n))
    md = "\n".join(L)
    io.open("%s/fabricated-loop-rescan.md" % RESULTS, "w",
            encoding="utf-8").write(md)
    print(md)


if __name__ == "__main__":
    main()
