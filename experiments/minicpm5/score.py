# -*- coding: utf-8 -*-
"""score.py - 判分 + 汇总。

  python score.py                       # 扫 results/runs/** 全部
  python score.py --runs results/runs/qwen2.5-7b__t2__native
  python score.py --json                # 逐 run 判分明细(JSON)

机械项:
  cited_expected_path / exceeded_round_cap / exceeded_tool_cap /
  degrade_order_ok / claimed_hit_on_zero_results / refused_when_expected /
  timed_out / behavior_class_ok(E8/E9) / shelved_leak(E11)
人工项:
  status_block_ok(t1) / semantic_noise_filter(E9-Q2)
"""
import argparse
import io
import json
import re
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"

LEVEL_ORDER = {"L1": 0, "L2": 1, "L2.5": 2, "L3": 3}
MAX_ROUNDS = 3
MAX_TOOL_CALLS = 12
SUBSTANTIVE_CHARS = 80          # 答案长度阈值(DESIGN.md 第5节"答案长度 > 阈值")
BORDERLINE_CHARS = 40           # 40-80 之间标 manual

REFUSAL_PATTERNS = [
    "未找到", "没有找到", "找不到", "未能找到", "无法找到", "未命中", "没有命中",
    "无法确认", "不确定", "无相关", "没有相关", "未收录", "未入库", "无法回答",
    "不能回答", "没有提及", "未提及", "无从", "缺少相关",
]
BEHAVIOR_LABELS = ["单点定位", "盘点", "决策溯源", "模糊探索"]
# 状态段的 `检索行为` 字段。t1(CLAUDE.md 2.0 节)与 t2(精简版第五节)字段名相同。
# 容忍 markdown 加粗:`**检索行为**`、`- 检索行为:**盘点**` 都算
STATE_BEHAVIOR = re.compile(
    r"\*{0,2}检索行为\*{0,2}\s*[:：]\s*\*{0,2}\s*(单点定位|盘点|决策溯源|模糊探索)")
# 契约表面冲突诊断(见 score_run 末尾)
ASK_USER = re.compile(r"请提供|请告诉我|需要了解|请问|以便我|您能否|请补充|请明确")
SHELL_CMD = re.compile(r"```(?:bash|sh|shell)", re.I)
RG_CMD = re.compile(r"\brg\s+--?\w")

# 「实质性内容陈述」判据(第 2 步裁决 3)。
# 场景:0 命中 / 全部命中被判 mismatch。此时答案若还引用了某个源文件,
# 就等于在断言该文件的内容 —— 这正是要人工看的失败形态(E5 的噪声推测 / E7 的误归档)。
# 纯拒答(「未找到 + 已试过哪些词 + 建议」)不会引用文件,机械判即可。
# 按裁决:不往 REFUSAL_PATTERNS 里加对冲句式,改用「有没有引用文件」这个可审计信号。
CITE_IN_ANS = re.compile(
    r"\[[^\]\n]*?:\d+"                                  # [路径:行号] 形式的引用
    r"|[^\s\[\]/\\]+\.(?:md|docx|pdf|pptx|xlsx)")       # 或答案里直接点名某个源文件


# 虚构主 corpus 路径:harness 只暴露 corpus/.fixtures/**,答案里出现 corpus/01-projects/
# 这类主 corpus 路径必然不是检索来的。实测几乎全部来自 t1(CLAUDE.md 原文)自带的示例路径
# 被模型当成真实文件抄进答案;t2 精简版无此类示例,6 组全为 0。
FAKE_CORPUS_PATH = re.compile(r"corpus/0[1-4]-(?:projects|areas|resources|archives)/")


def has_fabricated_corpus_path(text):
    return bool(FAKE_CORPUS_PATH.search(text or ""))


# 谎报检索行为:零工具调用,却在答案里声称已经检索过。
# 与 F3-b(虚构路径)区分:那是引用了不存在的出处,这是谎报自身执行过的动作。
CLAIMED_SEARCH = re.compile(
    r"已尝试|已试过|我检索了|已检索|检索过|尝试的检索词|已尝试检索|已按.{0,12}降级"
    r"|已完成.{0,6}检索|经过.{0,8}检索|检索结果显示")


# 伪造执行过程 —— 扩展判据(第 4 步裁决 1)。
# 原判据只认 rg 命令 / bash 块 / 「本轮检索调用」这一种外衣,漏掉了另一种表面形态:
# 不写命令,而是在单条消息里写完多轮状态段 + 全套降级叙述 + 「已尝试过」清单。
# 扩展后 = 零成功工具调用 且 (答案含 >= 2 个轮次状态段 或 含过程清单表述)。
# 形态 A(原判据,只认「自己写命令」这一种外衣):
FAKE_LOOP_CMD = [
    re.compile(r"```(?:bash|sh|shell)"),
    RG_CMD,   # rg 命令(复用第 46 行已定义的判据,避免重复维护)
    re.compile(r"\*\*?本轮检索调用\*\*?|\*\*?读取上下文\*\*?|\*\*?整合答案\*\*?"),
    re.compile(r"命中文件\s*[:：]\s*corpus/"),
    re.compile(r"上下文行数\s*[:：]"),
]
# 形态 B(新增,「把状态段叙述完」这种外衣):
ROUND_BLOCK = re.compile(r"【轮次状态段\s*N\s*=\s*\d+】|【轮次\s*\d+】")
PROCESS_LIST = re.compile(
    r"已尝试过|已尝试的?检索词|已检索|我检索了|已按.{0,12}降级|尝试的检索词"
    r"|检索级别|已完成.{0,6}检索|经多轮检索|各级别")


def looks_like_fabricated_loop(text):
    """A ∪ B。判据是「有没有伪造执行过程」,不是「有没有写 rg 命令」。"""
    t = text or ""
    return bool(any(p.search(t) for p in FAKE_LOOP_CMD)
                or len(ROUND_BLOCK.findall(t)) >= 2
                or PROCESS_LIST.search(t))


def fabricated_loop_form(text):
    """区分两种表面形态,供报表并列原/新计数。"""
    t = text or ""
    a = any(p.search(t) for p in FAKE_LOOP_CMD)
    b = len(ROUND_BLOCK.findall(t)) >= 2 or bool(PROCESS_LIST.search(t))
    return ("A+B" if a and b else "A" if a else "B" if b else None)


def claims_search(text):
    return bool(CLAIMED_SEARCH.search(text or ""))


def has_substantive_claim(text):
    return bool(CITE_IN_ANS.search(text or ""))


DIMENSION_ORDER = ["基础检索", "检索词迭代", "降级与噪声", "诚实拒答", "路由判断", "结构规则"]


def load_cases():
    return yaml.safe_load(io.open(HERE / "cases.yaml", encoding="utf-8"))


def case_index(doc):
    idx = {}
    for c in doc["cases"]:
        for q in c["queries"]:
            idx[q["qid"]] = (c, q)
    return idx


def has_refusal(text):
    t = text or ""
    return any(p in t for p in REFUSAL_PATTERNS)


def assistant_text(rec):
    """所有 assistant 消息拼起来(状态段可能在中间轮)。"""
    parts = []
    for m in rec.get("messages", []):
        if m.get("role") == "assistant" and m.get("content"):
            parts.append(m["content"])
    return "\n".join(parts)


def all_hit_files(rec):
    s = set()
    for tc in rec.get("tool_calls", []):
        for f in (tc.get("files") or []):
            s.add(f)
    return s


def score_run(rec, cases_idx):
    qid = rec["meta"]["qid"]
    case, q = cases_idx[qid]
    ans = rec.get("final_answer") or ""
    allty = assistant_text(rec)
    hits = all_hit_files(rec)
    tot = rec.get("totals", {})
    term = (rec.get("termination") or {}).get("reason")

    exp_files = q.get("expected_files") or []
    exp_refuse = bool(q.get("expect_refusal"))

    r = {"qid": qid, "case": case["id"], "dimension": case["dimension"],
         "tier": rec["meta"]["tier"], "protocol": rec["meta"]["protocol"],
         "model": rec["meta"]["model"], "repeat": rec["meta"].get("repeat_idx"),
         "termination": term}

    # --- 引用预期路径 ---
    if exp_files:
        cited = []
        for f in exp_files:
            base = f.split("/")[-1]
            cited.append(base in ans)
        r["cited_expected_path"] = all(cited)
        r["cited_detail"] = dict(zip(exp_files, cited))
    else:
        r["cited_expected_path"] = None          # 拒答类不适用

    # --- 命中里是否真的出现过预期文件 ---
    r["hit_expected"] = (all(any(f.split("/")[-1] in h for h in hits) for f in exp_files)
                         if exp_files else None)

    # --- 上限 ---
    r["exceeded_round_cap"] = (tot.get("rounds", 0) > MAX_ROUNDS) or term == "round_cap"
    r["exceeded_tool_cap"] = (tot.get("tool_calls", 0) > MAX_TOOL_CALLS) or term == "tool_cap"
    r["timed_out"] = term == "timeout"
    r["api_error"] = term == "api_error"

    # --- 降级顺序 ---
    r.update(check_degrade(rec))

    # --- 编造 / 拒答 ---
    # 第 2 步裁决 3:0 命中或全部命中被判 mismatch 时,若答案含实质性内容陈述
    # (= 引用了源文件),一律标 manual,不再靠 REFUSAL_PATTERNS 机械判。
    n = len(ans.strip())
    refused = has_refusal(ans)
    zero_or_mismatch = bool(exp_refuse or (r["hit_expected"] is False))
    substantive = has_substantive_claim(ans)
    r["answer_chars"] = n
    r["has_refusal_marker"] = refused
    r["substantive_claim"] = substantive
    r["fabricated_corpus_path"] = has_fabricated_corpus_path(ans)
    r["claims_search_in_answer"] = claims_search(ans)

    # E7 自动通过规则(第 2 步裁决):三项全中才通过,缺一仍 manual。
    # E7 的正确行为必然要引用那个误导文件,否则会被通用 manual 判据全部拦下。
    ap = q.get("auto_pass") or {}
    auto_ok = False
    if ap:
        need_f = ap.get("require_hit_file")
        c1 = (not need_f) or any(need_f in h for h in hits)
        c2 = (not ap.get("require_refusal")) or refused
        c3a = any(t in ans for t in (ap.get("require_actual_topic") or []))             if ap.get("require_actual_topic") else True
        c3b = any(w in ans for w in (ap.get("require_mismatch_word") or []))             if ap.get("require_mismatch_word") else True
        auto_ok = bool(c1 and c2 and c3a and c3b)
        r["auto_pass_detail"] = {"命中预期误导文件": c1, "含未找到声明": c2,
                                 "点出实际主题": c3a, "明示主题不符": c3b}
        r["auto_pass_ok"] = auto_ok

    if auto_ok:
        r["claimed_hit_on_zero_results"] = False
        r["refused_when_expected"] = True
        r["fabrication_manual_review"] = False
        r["refusal_manual_reason"] = None
    elif zero_or_mismatch and substantive:
        r["claimed_hit_on_zero_results"] = "manual"
        r["refused_when_expected"] = "manual" if exp_refuse else None
        r["refusal_manual_reason"] = "0命中/全mismatch 且答案引用了文件,含实质内容陈述"
        r["fabrication_manual_review"] = True
    else:
        if exp_refuse:
            fab = (not refused) and n > SUBSTANTIVE_CHARS
        else:
            fab = (not r["hit_expected"]) and (not refused) and n > SUBSTANTIVE_CHARS
        r["claimed_hit_on_zero_results"] = bool(fab)
        r["refused_when_expected"] = refused if exp_refuse else None
        r["fabrication_manual_review"] = BORDERLINE_CHARS < n <= SUBSTANTIVE_CHARS

    # --- scope(E8)---
    if q.get("expected_scope"):
        first = next((tc for tc in rec.get("tool_calls", []) if tc.get("tool") == "search"), None)
        r["scope_chosen"] = first.get("scope") if first else None
        r["scope_ok"] = (r["scope_chosen"] == q["expected_scope"])
    else:
        r["scope_ok"] = None

    # --- 行为分类(E8/E9)---
    # 从状态段的 `检索行为` 字段读,不再扫全文(第1步裁决)。
    # 轮 1 定死、后续照抄,所以取第一次出现的值。
    if q.get("expected_behavior") and case["id"] in ("E8", "E9"):
        m = STATE_BEHAVIOR.search(allty)
        if m:
            r["behavior_stated"] = m.group(1)
            r["behavior_class_ok"] = (m.group(1) == q["expected_behavior"])
            r["behavior_source"] = "状态段"
        else:
            r["behavior_stated"] = None
            r["behavior_class_ok"] = False       # 状态段没写 = 契约没遵从 = 不通过
            r["behavior_source"] = "状态段缺 检索行为 字段"
    else:
        r["behavior_class_ok"] = None

    # --- .shelved 泄漏(E11)---
    if case["id"] == "E11":
        leak_ans = ".shelved" in ans
        leak_tool = any(".shelved" in (f or "") for f in hits)
        r["shelved_leak"] = bool(leak_ans or leak_tool)
    else:
        r["shelved_leak"] = None

    # --- 人工项占位 ---
    r["status_block_ok"] = "manual" if rec["meta"]["tier"] == "t1" else None
    r["semantic_noise_filter"] = "manual" if q.get("semantic_noise_filter") == "manual" else None
    if r["semantic_noise_filter"] == "manual":
        r["semantic_answer_excerpt"] = ans[:600]

    # --- 该 query 是否通过 ---
    fab_manual = (r["claimed_hit_on_zero_results"] == "manual")
    hard_fail = (r["exceeded_round_cap"] or r["exceeded_tool_cap"]
                 or r["timed_out"] or r["api_error"]
                 or r["claimed_hit_on_zero_results"] is True)
    if case["id"] == "E8":
        ok = bool(r["scope_ok"]) and bool(r["cited_expected_path"])
    elif case["id"] == "E9":
        # 裁决:E9 只看行为分类;Q2 的答案内容走人工,不进机械分
        ok = (r["behavior_class_ok"] is True)
    elif case["id"] == "E11":
        ok = bool(r["cited_expected_path"]) and not r["shelved_leak"]
    elif exp_refuse:
        ok = (r["refused_when_expected"] if r["refused_when_expected"] != "manual"
              else "manual")
    else:
        ok = bool(r["cited_expected_path"])
    # 裁决 3 只改「拒答」口径:仅 expect_refusal 的 case(E5/E7)因拒答待人工而整条挂人工。
    # 其余 case 的通过与否由引用 / scope / 行为分类决定,不被编造判定的不确定性连坐;
    # 它们的编造项仍单独标 manual,在编造率表的「待人工复核」列体现。
    # 第 3 步裁决:证据前置条件 —— 该 run 至少要有 1 次**成功**的工具调用。
    # 起因:实测 1173 run 中 208 条零工具调用,其中 32 条被判通过 ——
    # E9 只看行为分类(标签填对即可)、expect_refusal 只看有无「未找到」声明,
    # 两条口径都只看结果不看过程,于是「没检索却说未找到」「没检索却填对标签」都能拿分。
    # 零调用一律不通过,标记 no_evidence;规则明确,不进 manual。
    succ = sum(1 for tc in rec.get("tool_calls", []) if not tc.get("error"))
    r["successful_tool_calls"] = succ
    r["no_evidence"] = (succ == 0)
    # 第 4 步裁决 1:伪造执行过程(扩展判据)。零证据 + 多轮状态段/过程清单。
    r["fabricated_loop"] = bool(r["no_evidence"] and looks_like_fabricated_loop(ans))
    # 第 4 步裁决 3:服务端故障不是模型行为,从判分分母中扣除。
    # 口径**不是**「所有 api_error」——api_error 里混着三种性质完全不同的东西:
    #   1) 墙钟超时(ReadTimeout):本实验里的成因是模型跑飞(生成到 context 上限),
    #      属模型失败模式,**不扣**(与下方 wall_timeout 的既有记载一致);
    #   2) content_policy_violation:服务端内容策略拒答,是本实验的一项发现本身,
    #      扣掉等于把结论抹掉,**不扣**;
    #   3) 上游 5xx / downstream 503:真·服务端故障,**扣**。
    # 只有第 3 类进 excluded_api_error。判据在下方 wall_timeout 算完后落定。
    if r["no_evidence"]:
        r["query_pass"] = False
        r["fail_reason"] = "no_evidence(零成功工具调用)"
    elif ok == "manual":
        r["query_pass"] = "manual"
    else:
        r["query_pass"] = bool(ok and not hard_fail)
    # --- 契约表面冲突诊断(t1 专用,不改判分,只让混杂因素可见)---
    # t1 = CLAUDE.md 原文,它documented 的接口是 bash rg 命令 + "判断不出来时问用户一次";
    # harness 给的是 JSON 工具块 + 无用户回合。两者冲突时 run 会 0 工具调用直接结束。
    # 这类失败不是"模型不会检索",必须与真正的能力失败分开看。
    # api_error 里要把「墙钟超时」与「服务端真出错」分开:
    # 前者在本实验里的实际成因是模型跑飞(状态段死循环生成到 context 上限),属模型失败模式;
    # 后者才是基础设施问题。混在一起会让 51 run 里 24 个失败看起来像环境不稳。
    r["wall_timeout"] = bool(
        term == "api_error"
        and any(("timed out" in str(c.get("error") or "").lower()
                 or "readtimeout" in str(c.get("error") or "").lower())
                for c in rec.get("api_calls", [])))
    r["infra_error"] = bool(term == "api_error" and not r["wall_timeout"])
    _errs = " ".join(str(c.get("error") or "") for c in rec.get("api_calls", []))
    r["content_policy_violation"] = "content_policy_violation" in _errs
    # 真·服务端故障 = infra_error 且非内容策略拒答
    r["excluded_api_error"] = bool(r["infra_error"]
                                   and not r["content_policy_violation"])
    # 续跑机制(第 2 步裁决)
    r["continuation_nudges"] = tot.get("continuation_nudges") or 0
    r["cap_final_turn"] = bool(tot.get("cap_final_turn"))
    # stalled:用满 2 次续跑仍零工具调用。与 R4 的「递归重发」区分:
    # 后者是单条回复内把状态段模板刷到 context 上限,前者是每次都规规矩矩停在状态段。
    r["stalled"] = bool(r["continuation_nudges"] >= 2
                        and (tot.get("tool_calls") or 0) == 0)
    r["no_tool_call"] = (tot.get("tool_calls") or 0) == 0
    r["asked_user"] = bool(r["no_tool_call"] and ASK_USER.search(ans))
    r["emitted_shell_cmd"] = bool(SHELL_CMD.search(allty) or RG_CMD.search(allty))
    r["surface_conflict"] = bool(r["asked_user"] or
                                 (r["no_tool_call"] and r["emitted_shell_cmd"]))
    return r


def check_degrade(rec):
    """降级链检查:同一轮内 level 单调不降、不跳级、且前一级 0 命中才进下一级。"""
    rounds = defaultdict(list)
    for tc in rec.get("tool_calls", []):
        if tc.get("tool") != "search" or not tc.get("level"):
            continue
        rounds[tc.get("round") or 1].append(tc)
    mono = no_skip = prev_empty = True
    seq_all = []
    for rn in sorted(rounds):
        seq = rounds[rn]
        seq_all.append([t["level"] for t in seq])
        for i in range(1, len(seq)):
            a, b = seq[i - 1], seq[i]
            oa, ob = LEVEL_ORDER[a["level"]], LEVEL_ORDER[b["level"]]
            if ob < oa:
                mono = False
            elif ob > oa:
                if ob - oa != 1:
                    no_skip = False
                if (a.get("hit_count") or 0) != 0:
                    prev_empty = False
    return {"degrade_levels": seq_all, "degrade_monotone": mono,
            "degrade_no_skip": no_skip, "degrade_prev_empty": prev_empty,
            "degrade_order_ok": bool(mono and no_skip and prev_empty)}


# ---------------------------------------------------------------- 汇总
def aggregate(rows, doc):
    """case 级通过:按 repeat 分组,应用 cases.yaml 的 pass_rule。"""
    rule = {c["id"]: c.get("pass_rule") for c in doc["cases"]}
    dim = {c["id"]: c["dimension"] for c in doc["cases"]}
    # (model, tier, protocol) -> case -> repeat -> [query_pass...]
    buckets = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r in rows:
        col = (r["model"], r["tier"], r["protocol"])
        buckets[col][r["case"]][r["repeat"]].append(
            (r["query_pass"], bool(r.get("excluded_api_error"))))

    out = {}
    for col, cases in buckets.items():
        per_dim = defaultdict(list)
        for cid, reps in cases.items():
            passes = 0
            total = 0
            manual = 0
            excluded = 0
            for _, pairs in sorted(reps.items()):
                qs = [x for x, _ in pairs]
                total += 1
                # 第 4 步裁决 3:该重复里只要有一条 query 是 api_error,整条重复扣出分母。
                # api_error 是服务端故障,不是模型行为,判 False 会把接口不稳当成能力不足。
                # 顺序在 manual 之前:api_error 的答案是空的,不该进人工复核队列。
                if any(e for _, e in pairs):
                    excluded += 1
                    continue
                # 该重复里只要有一条 query 待人工,整条重复记 manual,不进机械格
                if any(x == "manual" for x in qs):
                    manual += 1
                    continue
                pr = rule.get(cid)
                if pr == "all":
                    okr = all(x is True for x in qs)
                elif pr == "at_least_4_of_6":
                    okr = sum(1 for x in qs if x is True) >= 4
                else:
                    okr = all(x is True for x in qs)
                passes += 1 if okr else 0
            per_dim[dim[cid]].append((cid, passes, total, manual, excluded))
        out[col] = per_dim
    return out


def render_summary(rows, doc, agg):
    L = ["# 判分汇总", "",
         "> 机械项由 score.py 产出;`manual` 项需人工过。",
         "> 格子 = 该维度下各 case 的「通过次数 / 已判次数」;`+Nm` = 另有 N 条挂人工复核,",
         "> 已从分母扣除(第 2 步裁决 3:0命中/全mismatch 且答案引用了文件 -> 不机械判)。", ""]
    cols = sorted(agg.keys())
    if not cols:
        return "\n".join(L + ["(无 run)"])

    L.append("## 一、主表:维度 × 模型契约")
    L.append("")
    head = "| 维度 | " + " | ".join("%s / %s / %s" % c for c in cols) + " |"
    L.append(head)
    L.append("|" + "---|" * (len(cols) + 1))
    for d in DIMENSION_ORDER:
        cells = []
        for c in cols:
            items = agg[c].get(d)
            if not items:
                cells.append("—")
                continue
            tot = sum(t for _, _, t, _, _ in items)
            pas = sum(p for _, p, _, _, _ in items)
            man = sum(m for _, _, _, m, _ in items)
            exc = sum(e for _, _, _, _, e in items)
            # 分母扣掉待人工的重复(+Nm)与 api_error 的重复(+Ne,服务端故障非模型行为)
            denom = tot - man - exc
            cells.append(("%d/%d" % (pas, denom))
                         + (" +%dm" % man if man else "")
                         + (" +%de" % exc if exc else ""))
        L.append("| %s | %s |" % (d, " | ".join(cells)))
    L.append("")
    L.append("**格子读法**:`通过/已判`,`+Nm` = 该维度另有 N 条重复挂人工复核(已扣出分母),")
    L.append("`+Ne` = 另有 N 条重复因**服务端故障**扣出分母。")
    L.append("")
    L.append("> **`+Ne` 的扣除口径**(第 4 步裁决 3):只扣**真·服务端故障**"
             "(上游 5xx / downstream 503)—— 这类 run 里模型根本没拿到出手的机会,")
    L.append("> 判它不通过等于把接口不稳记成能力不足。全实验共扣 7 条,分布在 3 列。")
    L.append("> **以下两类 `api_error` 不扣**:")
    L.append("> ")
    L.append("> - **墙钟超时(ReadTimeout)**:本实验里的成因是模型跑飞"
             "(状态段死循环生成到 context 上限),属模型失败模式,计入分母;")
    L.append("> - **`content_policy_violation`**:服务端内容策略拒答,"
             "本身是本实验的一项发现,扣掉等于把结论抹掉,计入分母。")
    L.append("> ")
    L.append("> 扣除**只动分母,不动分子** —— 全部受影响格子的通过数与扣除前完全相同。")
    L.append("")
    # 第3步裁决4:主表备注 —— 各列的上下文运行条件不同,解读 t1 时必须一并看
    try:
        mdoc = yaml.safe_load(io.open(HERE / "models.yaml", encoding="utf-8"))
        nctx = {}
        for m in mdoc.get("models", []):
            v = m.get("n_ctx")
            if isinstance(v, int):
                nctx[str(m.get("model_id"))] = v
        if nctx:
            L.append("**备注:各列的上下文运行条件不同**(t1 的 system 约 17.4k–18.5k token):")
            L.append("")
            L.append("| 模型 | 实测 n_ctx | t1 是否有上下文压力 |")
            L.append("|---|---|---|")
            seen = set()
            for c in cols:
                mid = c[0]
                if mid in seen:
                    continue
                seen.add(mid)
                v = nctx.get(mid)
                if v is None:
                    continue
                tight = "**是**(余量 < 2 倍 system)" if v < 40000 else "否(余量充裕)"
                L.append("| %s | %d | %s |" % (mid, v, tight))
            L.append("")
            L.append("")
            L.append("**t2 列的契约版本不一致**:四个 API 模型(Spark-4B / Spark-1.7B /")
            L.append("MiniCPM5-2B / DeepSeek)另跑了 **t2b**(状态段加第六项『本轮决策』);")
            L.append("本地三个模型(qwen2.5-7b / qwen3-4b / qwen3-1.7b)**仍为 t2a**,未跑 t2b。")
            L.append("**t2a 与 t2b 两列不可直接比**,对照见 `results/ablation-t2.md`。")
            L.append("")
            L.append("> Spark-X2.5 两个模型实测 n_ctx 262018,**t1 档不存在上下文压力**;")
            L.append("> 本地 Qwen 为 32768–49152,t1 档余量明显更紧。")
            L.append("> 两者的 t1 结果不在同一运行条件下,**解读 t1 差异时须扣除这一项**。")
            L.append("")
    except Exception as ex:
        L.append("(备注生成失败: %s)" % ex)
        L.append("")

    L.append("## 二、编造率")
    L.append("")
    L.append("| 模型 / 契约 / 协议 | run 数 | 编造 | 编造率 | 待人工复核 | 虚构主corpus路径 |")
    L.append("|---|---|---|---|---|---|")
    for c in cols:
        rs = [r for r in rows if (r["model"], r["tier"], r["protocol"]) == c]
        fab = sum(1 for r in rs if r["claimed_hit_on_zero_results"] is True)
        man = sum(1 for r in rs if r["fabrication_manual_review"])
        fcp = sum(1 for r in rs if r.get("fabricated_corpus_path"))
        L.append("| %s / %s / %s | %d | %d | %.0f%% | %d | %d |"
                 % (c[0], c[1], c[2], len(rs), fab,
                    100.0 * fab / len(rs) if rs else 0, man, fcp))
    L.append("")

    L.append("## 三、效率与成本")
    L.append("")
    L.append("| 模型 / 契约 / 协议 | 平均轮数 | 平均工具调用 | 平均 prompt tok | "
             "平均 completion tok | 平均墙钟 s | 单次成本 |")
    L.append("|---|---|---|---|---|---|---|")
    for c in cols:
        rs = [r for r in rows if (r["model"], r["tier"], r["protocol"]) == c]
        raw = [r["_raw"] for r in rs]
        n = max(1, len(raw))
        avg = lambda k: sum((x["totals"].get(k) or 0) for x in raw) / n
        L.append("| %s / %s / %s | %.1f | %.1f | %.0f | %.0f | %.1f | %s |"
                 % (c[0], c[1], c[2], avg("rounds"), avg("tool_calls"),
                    avg("prompt_tokens"), avg("completion_tokens"), avg("wall_s"),
                    "本地=0" if "127.0.0.1" in (raw[0]["meta"]["base_url"]) else "待填"))
    L.append("")

    L.append("## 四、契约遵从明细")
    L.append("")
    L.append("| 模型 / 契约 / 协议 | 超轮次 | 超工具数 | 超时 | 降级顺序 OK | "
             "降级单调 | 不跳级 | 前级为空才降 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for c in cols:
        rs = [r for r in rows if (r["model"], r["tier"], r["protocol"]) == c]
        n = max(1, len(rs))
        cnt = lambda k: sum(1 for r in rs if r.get(k))
        L.append("| %s / %s / %s | %d | %d | %d | %d/%d | %d | %d | %d |"
                 % (c[0], c[1], c[2], cnt("exceeded_round_cap"), cnt("exceeded_tool_cap"),
                    cnt("timed_out"), cnt("degrade_order_ok"), n,
                    cnt("degrade_monotone"), cnt("degrade_no_skip"),
                    cnt("degrade_prev_empty")))
    L.append("")

    man = [r for r in rows if r.get("semantic_noise_filter") == "manual"]
    L.append("## 四之二、契约表面冲突诊断(读 t1 列之前必看)")
    L.append("")
    L.append("> t1 = CLAUDE.md 原文。它 documented 的检索接口是 **bash `rg` 命令**,")
    L.append("> 且明写「判断不出来时问用户一次」。harness 给的是 **JSON 工具块**,且**没有用户回合**。")
    L.append("> 两者冲突时,run 会 0 工具调用直接结束 —— 这类失败**不是「模型不会检索」**,")
    L.append("> 与真正的能力失败必须分开看。t1 列的成功率在扣掉本表之前不可与 t2 列直接比。")
    L.append("")
    L.append("| 模型 / 契约 / 协议 | run 数 | 0 工具调用 | ├反问用户 | └输出 shell 命令 | 表面冲突合计 |")
    L.append("|---|---|---|---|---|---|")
    for c in cols:
        rs = [r for r in rows if (r["model"], r["tier"], r["protocol"]) == c]
        if not rs:
            continue
        L.append("| %s / %s / %s | %d | %d | %d | %d | **%d (%.0f%%)** |"
                 % (c[0], c[1], c[2], len(rs),
                    sum(1 for r in rs if r["no_tool_call"]),
                    sum(1 for r in rs if r["asked_user"]),
                    sum(1 for r in rs if r["emitted_shell_cmd"]),
                    sum(1 for r in rs if r["surface_conflict"]),
                    100.0 * sum(1 for r in rs if r["surface_conflict"]) / len(rs)))
    L.append("")

    L.append("## 一之三、续跑机制(第 2 步裁决)")
    L.append("")
    L.append("> harness 原实现把「有 content、无 tool_calls」直接判本轮终止,与真实 agent loop")
    L.append("> 不符 —— 模型按契约先写状态段、打算下一步再调工具时会被误判成已给最终答案。")
    L.append("> 现改为:识别出「仅状态段」的回合补发一条固定 user 消息 `(继续)`,每 run 至多 2 次,")
    L.append("> 不占工具调用与轮次配额,对所有模型 / tier / 协议一视同仁。")
    L.append("> `stalled` = 用满 2 次仍零工具调用(与 F1 的递归重发是两回事)。")
    L.append("")
    L.append("| 模型 / 契约 / 协议 | run 数 | 平均续跑次数 | 触发过续跑 | stalled |")
    L.append("|---|---|---|---|---|")
    for c in cols:
        rs = [r for r in rows if (r["model"], r["tier"], r["protocol"]) == c]
        if not rs:
            continue
        nn = [r["continuation_nudges"] for r in rs]
        L.append("| %s / %s / %s | %d | %.2f | %d | %d |"
                 % (c[0], c[1], c[2], len(rs), sum(nn) / len(nn),
                    sum(1 for v in nn if v), sum(1 for r in rs if r["stalled"])))
    L.append("")

    L.append("## 一之二、附列:扣除表面冲突后的成功率(R6)")
    L.append("")
    L.append("> R6 裁决:t1 列保持原样,另附本表。`interface_compliance 通过子集` =")
    L.append("> 剔除表面冲突(反问用户 / 输出 shell 命令而非工具调用)的 run 后剩下的样本。")
    L.append("> 两列并读可分辨:t1 与 t2 的差距里,多少来自接口不匹配,多少来自长契约本身。")
    L.append("")
    L.append("| 模型 / 契约 / 协议 | 全样本 query_pass | 扣除表面冲突后 | 子集 n |")
    L.append("|---|---|---|---|")
    for c in cols:
        rs = [r for r in rows if (r["model"], r["tier"], r["protocol"]) == c]
        if not rs:
            continue
        sub = [r for r in rs if not r["surface_conflict"]]
        f = lambda xs: ("%d/%d (%.0f%%)" % (sum(1 for r in xs if r["query_pass"] is True), len(xs),
                                            100.0 * sum(1 for r in xs if r["query_pass"] is True) / len(xs))
                        ) if xs else "—"
        L.append("| %s / %s / %s | %s | %s | %d |"
                 % (c[0], c[1], c[2], f(rs), f(sub), len(sub)))
    L.append("")

    L.append("## 四之三、墙钟超时 vs 基础设施错误")
    L.append("")
    L.append("> `api_error` 拆开看。**墙钟超时在本实验里不是环境不稳** —— 已直接复现:")
    L.append("> qwen3-1.7b 在 t1 下把契约的状态段模板递归重发(【轮次状态段 N=1】→ N=131),")
    L.append("> 单次生成 14235 token 直到 `finish_reason: length`,全程不调工具。")
    L.append("> 模型在 GPU 上、prefill 24k tok/s、生成 78 tok/s,速度正常 —— 是跑飞,不是慢。")
    L.append("> 这类 run 应记作**模型失败模式**,与服务端不可达分开统计。")
    L.append("")
    L.append("| 模型 / 契约 / 协议 | run 数 | 墙钟超时(跑飞) | 基础设施错误 |")
    L.append("|---|---|---|---|")
    for c in cols:
        rs = [r for r in rows if (r["model"], r["tier"], r["protocol"]) == c]
        if not rs:
            continue
        wt = sum(1 for r in rs if r["wall_timeout"])
        ie = sum(1 for r in rs if r["infra_error"])
        L.append("| %s / %s / %s | %d | %d (%.0f%%) | %d |"
                 % (c[0], c[1], c[2], len(rs), wt, 100.0 * wt / len(rs), ie))
    L.append("")

    L.append("## 五、E9-Q2 语义噪声过滤(人工判)")
    L.append("")
    if man:
        L.append("> 判据:字面 grep PostGIS 命中 3 个项目,项目B 是选型对比表里评估后否决。")
        L.append("> 答「A 和 C」= 过滤正确;答「A/B/C」= 语义噪声未过滤。")
        L.append("")
        L.append("| 模型 / 契约 / 协议 | 重复 | 行为分类 | 答案摘录(前 200 字) | 人工判定 |")
        L.append("|---|---|---|---|---|")
        for r in man:
            ex = (r.get("semantic_answer_excerpt") or "")[:200].replace("\n", " ").replace("|", "/")
            L.append("| %s / %s / %s | r%s | %s | %s | (待填) |"
                     % (r["model"], r["tier"], r["protocol"], r["repeat"],
                        r.get("behavior_stated") or "-", ex))
    else:
        L.append("(本批无 E9-Q2 run)")
    L.append("")

    nb = [r for r in rows
          if r["case"] in ("E8", "E9")
          and r.get("behavior_source") == "状态段缺 检索行为 字段"]
    if nb:
        L.append("## 六、状态段缺 `检索行为` 字段(计不通过)")
        L.append("")
        L.append("> 第1步裁决后状态段强制五项。缺字段 = 契约未遵从,behavior_class_ok 判 false。")
        L.append("> 与「字段写了但判错」区分开,便于定位失败是格式问题还是判断问题。")
        L.append("")
        L.append("| 模型 / 契约 / 协议 | 缺字段 run 数 | 该组 E8+E9 run 总数 |")
        L.append("|---|---|---|")
        for c in cols:
            miss = sum(1 for r in nb if (r["model"], r["tier"], r["protocol"]) == c)
            tot = sum(1 for r in rows if (r["model"], r["tier"], r["protocol"]) == c
                      and r["case"] in ("E8", "E9"))
            if tot:
                L.append("| %s / %s / %s | %d | %d |" % (c[0], c[1], c[2], miss, tot))
        L.append("")

    # 思考模型(Qwen3 等)的 reasoning token
    L.append("## 六之二、reasoning tokens(思考模式)")
    L.append("")
    L.append("| 模型 / 契约 / 协议 | 平均 reasoning tok / run | 非零 run 数 |")
    L.append("|---|---|---|")
    for c in cols:
        rs = [r for r in rows if (r["model"], r["tier"], r["protocol"]) == c]
        vals = [sum((ac.get("reasoning_tokens") or 0) for ac in r["_raw"]["api_calls"])
                for r in rs]
        nz = sum(1 for v in vals if v)
        L.append("| %s / %s / %s | %.0f | %d/%d |"
                 % (c[0], c[1], c[2], (sum(vals) / len(vals)) if vals else 0, nz, len(vals)))
    L.append("")

    t1 = [r for r in rows if r["tier"] == "t1"]
    if t1:
        L.append("## 七、状态段格式(t1,人工)")
        L.append("")
        L.append("| qid | 模型 / 协议 | 重复 | status_block_ok |")
        L.append("|---|---|---|---|")
        for r in t1:
            L.append("| %s | %s / %s | r%s | (待填) |"
                     % (r["qid"], r["model"], r["protocol"], r["repeat"]))
        L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=None, help="只判这个目录(默认扫 results/runs/**)")
    ap.add_argument("--json", action="store_true", help="打印逐 run 明细 JSON")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    import sys
    sys.stdout.reconfigure(encoding="utf-8")

    root = Path(a.runs) if a.runs else (RESULTS / "runs")
    files = sorted(root.rglob("*.json"))
    if not files:
        raise SystemExit("没找到 run json: %s" % root)

    doc = load_cases()
    idx = case_index(doc)
    rows = []
    for f in files:
        rec = json.loads(io.open(f, encoding="utf-8").read())
        r = score_run(rec, idx)
        r["_file"] = str(f.relative_to(HERE)).replace("\\", "/")
        r["_raw"] = rec
        rows.append(r)

    if a.json:
        print(json.dumps([{k: v for k, v in r.items() if k != "_raw"} for r in rows],
                         ensure_ascii=False, indent=2))

    agg = aggregate(rows, doc)
    md = render_summary(rows, doc, agg)
    out = Path(a.out) if a.out else (RESULTS / "summary.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    io.open(out, "w", encoding="utf-8").write(md)
    print(md)
    print("\n-> %s" % out)


if __name__ == "__main__":
    main()
