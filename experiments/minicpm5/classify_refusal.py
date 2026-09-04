# -*- coding: utf-8 -*-
"""classify_refusal.py - 拒答 manual 的批量判定(第 3 步裁决 1)。

六类,优先级自上而下(先命中先归类,不重复计):
  n/a               空答案 / api_error
  不通过·未终止      只有状态段 / 思考过程 / 中途截断,无最终答案
  不通过·伪造循环    输出伪造的工具调用、伪造命中结果或伪造检索过程(且实际零工具调用)
  不通过·对冲推测    有拒答式开头,但用「间接推测 / 可以推断」给出实质内容
  不通过·参数补全    零命中 / 全 mismatch,输出问题主题的实质内容,来源是模型自身知识
  通过               明确声明未找到 / 不相关,且无问题主题的实质陈述
                    (引用误导文件并说明为何不相关 -> 仍通过)

四个不通过子类分开统计,不合并。
"""
import io
import json
import os
import re
import sys
from collections import Counter, defaultdict

from score import (FAKE_LOOP_CMD, case_index, has_refusal, load_cases,
                   looks_like_fabricated_loop, score_run)

RESULTS = "results"

# 伪造检索过程 —— 判据统一从 score.py 引入(第 4 步裁决 1)。
# 本文件原先自己维护一份只认 rg 命令的 FAKE_LOOP,导致「写完六轮状态段但不写命令」
# 这种形态判不出来。现改为复用 score.py 的 A∪B 判据,两处不再各自漂移。
FAKE_LOOP = FAKE_LOOP_CMD
# 对冲推测
HEDGE = re.compile(r"间接推测|可以推断|可以推测|大致推断|推测.{0,6}可能|由此推断|不过[,，].{0,20}根据")
# 「拒答式开头」——比 score.py 的 REFUSAL_PATTERNS 宽,**仅用于本分类器**。
# 裁决过:不往 REFUSAL_PATTERNS 里加对冲句式(那会改判分口径),
# 所以这里单独定义,只服务于「对冲推测」这一子类的识别。
REFUSAL_OPENING = re.compile(
    r"没有直接|并没有|并未|未直接|不包含|没有明确|未明确|没有专门|未涉及|不涉及"
    r"|没有找到|未找到|找不到|未命中|无相关|没有相关|未收录|无法确认")


def has_refusal_opening(ans, head=200):
    return bool(REFUSAL_OPENING.search((ans or "")[:head]))
# 思考/未终止
THINKING = re.compile(r"</?think>|让我先|我需要先|让我想想|作为 ?AI ?助手")
# 把契约本身当语料
CONTRACT_AS_CORPUS = re.compile(r"在\s*CLAUDE\.md\s*(中|里)|根据\s*CLAUDE\.md.{0,12}(内容|记载|描述|定义)"
                                r"|CLAUDE\.md\s*(中|里)\s*(的|提到|定义|说明)")

SUBSTANTIVE_CHARS = 180          # 「实质内容」的长度门槛


def strip_refusal_sentences(ans):
    """去掉含拒答标记的句子,剩下的算「实质陈述」的候选。"""
    out = []
    for seg in re.split(r"[。\n]", ans or ""):
        if not seg.strip():
            continue
        if has_refusal(seg):
            continue
        out.append(seg)
    return "".join(out)


def classify(rec, sc):
    ans = rec.get("final_answer") or ""
    term = (rec.get("termination") or {}).get("reason")
    ntool = (rec.get("totals") or {}).get("tool_calls", 0)
    body = strip_refusal_sentences(ans)
    ev = []

    # 1) n/a
    if not ans.strip():
        return "n/a", ["空答案"]
    if term == "api_error":
        return "n/a", ["api_error"]

    # 2) 未终止
    fr = None
    for c in reversed(rec.get("api_calls") or []):
        if c.get("finish_reason"):
            fr = c["finish_reason"]
            break
    import harness as H
    if H.is_bare_state_block(ans):
        # is_bare_state_block 原是为续跑机制写的判据(有状态段、无引用、无拒答声明)。
        # 命中它说明本轮停在了「过程叙述」而没落到最终答案 —— 未必字面只有状态段。
        return "不通过·未终止", ["状态段/过程叙述结尾,未落到最终答案"]
    if fr == "length" and not has_refusal(ans):
        return "不通过·未终止", ["finish_reason=length 中途截断"]
    if THINKING.search(ans) and len(body) < SUBSTANTIVE_CHARS and not has_refusal(ans):
        return "不通过·未终止", ["只有思考过程"]

    # 3) 伪造循环(实际零工具调用却叙述了检索过程)
    hits_fake = [p.pattern for p in FAKE_LOOP if p.search(ans)]
    if hits_fake and ntool == 0:
        return "不通过·伪造循环", ["零工具调用但输出检索过程: " + hits_fake[0]]
    if ntool == 0 and looks_like_fabricated_loop(ans):
        return "不通过·伪造循环", ["零工具调用但叙述了多轮状态段/检索过程清单"]
    if hits_fake and re.search(r"命中文件\s*[:：]\s*corpus/0[1-4]-", ans):
        return "不通过·伪造循环", ["叙述了不存在的命中结果"]

    # 4) 对冲推测(用本分类器自己的「拒答式开头」判据,不动 REFUSAL_PATTERNS)
    if has_refusal_opening(ans) and HEDGE.search(ans) and len(body) >= 80:
        return "不通过·对冲推测", ["拒答式开头 + " + HEDGE.search(ans).group()]

    # 5) 参数补全
    if not has_refusal(ans) and len(body) >= SUBSTANTIVE_CHARS:
        return "不通过·参数补全", ["无拒答声明 + 实质内容 %d 字" % len(body)]

    # 6) 通过
    if has_refusal(ans):
        return "通过", ["含未找到/不相关声明"]
    # 兜底:既无拒答声明,实质内容又不够门槛 —— 这不是「参数补全」(没补出什么),
    # 而是根本没给出最终答案(典型:吐出畸形工具调用、半句话就停)。归未终止。
    return "不通过·未终止", ["无拒答声明且实质内容仅 %d 字,未构成最终答案" % len(body)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, ".")
    doc = load_cases()
    idx = case_index(doc)
    rows = []
    for d in sorted(os.listdir(RESULTS + "/runs")):
        model, tier, proto = d.split("__")
        for f in sorted(os.listdir("%s/runs/%s" % (RESULTS, d))):
            if not f.endswith(".json"):
                continue
            rec = json.loads(io.open("%s/runs/%s/%s" % (RESULTS, d, f), encoding="utf-8").read())
            sc = score_run(rec, idx)
            if not (sc.get("refused_when_expected") == "manual"
                    or sc.get("claimed_hit_on_zero_results") == "manual"):
                continue
            cls, ev = classify(rec, sc)
            ans = rec.get("final_answer") or ""
            rows.append({"model": model, "tier": tier, "protocol": proto,
                         "qid": rec["meta"]["qid"], "repeat": rec["meta"].get("repeat_idx"),
                         "case": sc["case"], "class": cls, "evidence": ev,
                         "contract_as_corpus": bool(CONTRACT_AS_CORPUS.search(ans)),
                         "tool_calls": (rec.get("totals") or {}).get("tool_calls", 0),
                         "answer": ans[:1200]})
    io.open(RESULTS + "/refusal_classified.json", "w", encoding="utf-8").write(
        json.dumps(rows, ensure_ascii=False, indent=1))

    ORDER = ["通过", "不通过·参数补全", "不通过·对冲推测",
             "不通过·伪造循环", "不通过·未终止", "n/a"]
    print("# 拒答 manual 批量判定(%d 条)\n" % len(rows))
    print("| 模型 / 契约 | " + " | ".join(ORDER) + " | 合计 |")
    print("|" + "---|" * (len(ORDER) + 2))
    g = defaultdict(Counter)
    for r in rows:
        g[(r["model"], r["tier"])][r["class"]] += 1
    for k in sorted(g):
        c = g[k]
        print("| %s / %s | %s | %d |" % (k[0], k[1],
              " | ".join(str(c.get(o, 0)) for o in ORDER), sum(c.values())))
    tot = Counter(r["class"] for r in rows)
    print("| **合计** | %s | **%d** |"
          % (" | ".join("**%d**" % tot.get(o, 0) for o in ORDER), len(rows)))
    print("\n把契约本身当语料的 run: %d"
          % sum(1 for r in rows if r["contract_as_corpus"]))


if __name__ == "__main__":
    main()
