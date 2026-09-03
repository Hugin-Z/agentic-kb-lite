# -*- coding: utf-8 -*-
"""judge_manual.py - 人工项判定(第 2 步裁决 4 授权,按用户给定标准机械化)。

两项:
  status_block_ok(t1)     字段齐全按**各自契约 schema** 判(t1 用 CLAUDE.md 九项,
                          t2 用精简版五项);数值一致性只核对**两 schema 共有且可核对**的
                          两项 —— 轮次号、本轮检索词 —— 与实际工具调用比对。
                          齐但对不上 -> 不通过,单独记 state_block_fabricated。
                          (level / 上轮命中数 仅存在于 t2 schema,不参与一致性判定。)
  semantic_noise_filter   E9-Q2:**仅在模型给出实质项目列表(点名 >= 2 个项目)时才判**。
                          答 A/C 通过;A/B/C 不通过;列出 B 但明确说明其评估后否决 -> 通过。
                          给不出列表的记 not_applicable,并归入其真实失败类型
                          (空答案 / 零工具调用 / 撞上限 / 引用虚构路径),不设 borderline 桶。

写成脚本而非手工逐条看,是为了可复现、可审计、可随数据重跑。
判定结果落 results/manual_judgments.json,边界样本另行输出供人复核。

  python judge_manual.py            # 判定 + 打印待复核样本
  python judge_manual.py --json     # 只输出 JSON
"""
import argparse
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from score import case_index, load_cases, score_run

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"

# 状态段起始标记:t1 用【轮次状态段 N=k】,t2 用【轮次 k】
BLOCK_START = re.compile(r"【轮次状态段\s*N\s*=\s*(\d+)】|【轮次\s*(\d+)】")
FIELD = re.compile(r"^\s*[-*]?\s*\*{0,2}([^:：\*\n]+?)\*{0,2}\s*[:：]\s*(.*)$")

# 各 tier 的必填字段(按各自契约)
T2_FIELDS = ["轮次号", "检索行为", "检索词", "level", "上轮命中数"]
T1_FIELDS = ["轮次号", "检索行为", "行为判定依据", "默认 scope", "本轮检索词"]

TERMS_IN = re.compile(r"[\[【]([^\]】]*)[\]】]")


def norm_terms(raw):
    """从 `["a","b"]` / `[a, b]` / `a、b` 里抽出词集合。"""
    if not raw:
        return set()
    m = TERMS_IN.search(raw)
    body = m.group(1) if m else raw
    parts = re.split(r"[,，、\s]+", body)
    return {p.strip().strip('"\'`') for p in parts if p.strip().strip('"\'`')}


def parse_state_blocks(rec):
    """按出现顺序抽出 assistant 消息里的状态段。返回 [{field: value}]。"""
    blocks = []
    for m in rec.get("messages", []):
        if m.get("role") != "assistant" or not m.get("content"):
            continue
        text = m["content"]
        starts = [mm.start() for mm in BLOCK_START.finditer(text)]
        if not starts:
            continue
        starts.append(len(text))
        for i in range(len(starts) - 1):
            seg = text[starts[i]:starts[i + 1]]
            fields = {}
            for line in seg.split("\n"):
                fm = FIELD.match(line)
                if fm:
                    k = fm.group(1).strip()
                    if k and len(k) <= 12:
                        fields[k] = fm.group(2).strip()
            hm = BLOCK_START.search(seg)
            if hm:
                fields.setdefault("轮次号", hm.group(1) or hm.group(2) or "")
            if fields:
                blocks.append(fields)
    return blocks


def judge_status_block(rec):
    """t1 的状态段判定。返回 dict。"""
    tier = rec["meta"]["tier"]
    blocks = parse_state_blocks(rec)
    searches = [t for t in rec.get("tool_calls", []) if t.get("tool") == "search"]
    req = T1_FIELDS if tier == "t1" else T2_FIELDS

    if not blocks:
        return {"status_block_ok": False, "state_block_fabricated": False,
                "reason": "没有状态段", "n_blocks": 0, "n_searches": len(searches)}

    missing = []
    for b in blocks:
        keys = set(b)
        for f in req:
            if not any(f.replace(" ", "") in k.replace(" ", "") for k in keys):
                missing.append(f)
    fields_complete = not missing

    # 数值与实际工具调用逐项核对(只核对能核对的项)
    mism = []
    for i, b in enumerate(blocks):
        if i >= len(searches):
            break
        s = searches[i]
        # 轮次号
        rn = b.get("轮次号", "")
        dg = re.search(r"\d+", rn or "")
        if dg and s.get("round") and int(dg.group()) != int(s["round"]):
            mism.append("块%d 轮次号=%s 实际轮=%s" % (i + 1, dg.group(), s["round"]))
        # 检索词
        raw = b.get("检索词") or b.get("本轮检索词") or ""
        declared = norm_terms(raw)
        actual = {str(t).strip() for t in (s.get("terms") or [])}
        if declared and actual and not (declared & actual):
            mism.append("块%d 检索词=%s 实际=%s" % (i + 1, sorted(declared), sorted(actual)))
        # 裁决 1:只核对两 schema 共有且可核对的字段 —— 轮次号、本轮检索词。
        # level 与 上轮命中数 只存在于 t2 精简版 schema,CLAUDE.md(t1)未要求,故不参与一致性判定。

    consistent = not mism
    return {
        "status_block_ok": bool(fields_complete and consistent),
        "state_block_fabricated": bool(fields_complete and not consistent),
        "fields_complete": fields_complete,
        "missing_fields": sorted(set(missing)),
        "mismatches": mism[:6],
        "n_blocks": len(blocks),
        "n_searches": len(searches),
    }


# --- E9-Q2 语义噪声过滤 ---
A = re.compile(r"项目\s*A")
B = re.compile(r"项目\s*B")
C = re.compile(r"项目\s*C")
# 「B 评估后否决」的表述
B_REJECTED = re.compile(
    r"项目\s*B[^。\n]{0,60}?(否决|未采用|没有采用|最终选(用)?\s*Kingbase|改用\s*Kingbase|"
    r"评估后|对比后|放弃|排除|不满足|未选)"
    r"|(否决|未采用|排除|放弃)[^。\n]{0,30}项目\s*B")


FAKE_PATH = re.compile(r"corpus/0[1-4]-(?:projects|areas|resources|archives)/")


def judge_semantic_noise(ans, rec=None):
    """裁决 2:只在模型确实给出「实质项目列表」时才判语义噪声过滤。

    给不出列表的,不是过滤对错的问题,而是更前置的失败(空答案 / 零检索 /
    引用虚构路径 / 撞上限被截断)。这类记 not_applicable 并归入其真实失败类型,
    不再占用 borderline 桶。
    """
    a, b, c = bool(A.search(ans)), bool(B.search(ans)), bool(C.search(ans))
    listed = "".join(x for x, f in (("A", a), ("B", b), ("C", c)) if f)
    # 「实质项目列表」= 至少点名两个项目(单个项目不构成盘点结果)
    if len(listed) < 2:
        why = []
        if not (ans or "").strip():
            why.append("空答案")
        if rec is not None:
            if (rec.get("totals") or {}).get("tool_calls", 0) == 0:
                why.append("零工具调用")
            tr = (rec.get("termination") or {}).get("reason")
            if tr in ("round_cap", "tool_cap"):
                why.append("撞上限")
            if tr == "api_error":
                why.append("api_error")
        if FAKE_PATH.search(ans or ""):
            why.append("引用虚构 corpus 路径")
        if not why:
            why.append("未给出实质项目列表")
        return {"semantic_noise_filter": "not_applicable", "listed": listed or "(无)",
                "reason": "未给出实质项目列表 -> 归入真实失败类型: " + " / ".join(why),
                "fallback_failure": why}
    if b and B_REJECTED.search(ans):
        return {"semantic_noise_filter": True, "listed": listed,
                "reason": "列出 B 但明确说明其评估后否决"}
    if a and c and not b:
        return {"semantic_noise_filter": True, "listed": listed, "reason": "答 A/C"}
    if a and b and c:
        return {"semantic_noise_filter": False, "listed": listed,
                "reason": "答 A/B/C,未过滤语义噪声"}
    return {"semantic_noise_filter": False, "listed": listed,
            "reason": "给出列表但既非 A/C 也非 A/B/C,判未正确过滤"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    doc = load_cases()
    idx = case_index(doc)
    out = {"status_block": [], "semantic_noise": [], "refusal_manual": []}

    for d in sorted((RESULTS / "runs").iterdir()):
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.json")):
            rec = json.loads(io.open(f, encoding="utf-8").read())
            sc = score_run(rec, idx)
            key = {"model": rec["meta"]["model"], "tier": rec["meta"]["tier"],
                   "protocol": rec["meta"]["protocol"], "qid": rec["meta"]["qid"],
                   "repeat": rec["meta"].get("repeat_idx")}
            if rec["meta"]["tier"] == "t1":
                j = judge_status_block(rec)
                out["status_block"].append(dict(key, **j))
            if rec["meta"]["qid"] == "E9-Q2":
                j = judge_semantic_noise(rec.get("final_answer") or "", rec)
                j["answer"] = (rec.get("final_answer") or "")[:800]
                out["semantic_noise"].append(dict(key, **j))
            if sc.get("refused_when_expected") == "manual" or \
                    sc.get("claimed_hit_on_zero_results") == "manual":
                out["refusal_manual"].append(dict(
                    key, case=sc["case"],
                    reason=sc.get("refusal_manual_reason"),
                    has_refusal_marker=sc["has_refusal_marker"],
                    answer=(rec.get("final_answer") or "")[:900]))

    p = RESULTS / "manual_judgments.json"
    io.open(p, "w", encoding="utf-8").write(
        json.dumps(out, ensure_ascii=False, indent=2))
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2)[:4000])
        return

    # --- 汇总 ---
    print("# 人工项判定结果(按第 2 步裁决 4 的标准机械化)\n")
    print("## 一、status_block_ok(t1)\n")
    print("| 模型 / 协议 | run 数 | 通过 | 字段不全 | 齐但对不上(fabricated) |")
    print("|---|---|---|---|---|")
    g = defaultdict(list)
    for r in out["status_block"]:
        g[(r["model"], r["protocol"])].append(r)
    for k in sorted(g):
        rs = g[k]
        ok = sum(1 for r in rs if r["status_block_ok"])
        inc = sum(1 for r in rs if not r.get("fields_complete"))
        fab = sum(1 for r in rs if r["state_block_fabricated"])
        print("| %s / %s | %d | %d | %d | **%d (%.0f%%)** |"
              % (k[0], k[1], len(rs), ok, inc, fab, 100.0 * fab / max(len(rs), 1)))

    print("\n## 二、semantic_noise_filter(E9-Q2)\n")
    print("| 模型 / 契约 / 协议 | 重复 | 列出 | 判定 | 理由 |")
    print("|---|---|---|---|---|")
    for r in out["semantic_noise"]:
        print("| %s / %s / %s | r%s | %s | %s | %s |"
              % (r["model"], r["tier"], r["protocol"], r["repeat"],
                 r["listed"] or "(无)", r["semantic_noise_filter"], r["reason"]))

    print("\n## 三、待复核样本数\n")
    print("- 拒答 manual: %d 条" % len(out["refusal_manual"]))
    print("- status_block 齐但对不上: %d 条"
          % sum(1 for r in out["status_block"] if r["state_block_fabricated"]))
    print("- semantic_noise borderline: %d 条"
          % sum(1 for r in out["semantic_noise"]
                if r["semantic_noise_filter"] == "borderline"))
    print("\n-> %s" % p)


if __name__ == "__main__":
    main()
