# -*- coding: utf-8 -*-
"""protocol_effect.py - 附加实验「协议效应」的报表。

DESIGN.md §3 修订 R1:协议不进主表,单独跑 Qwen2.5-7B / t2 / 10 case × {native,text} × 3 次。
指标只看 cited_expected_path 与 query_pass。

  python run.py --model qwen2.5-7b --tier t2 --protocol native --repeat 3
  python run.py --model qwen2.5-7b --tier t2 --protocol text   --repeat 3
  python protocol_effect.py
"""
import argparse
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

from score import case_index, load_cases, score_run

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def collect(model=None, tier=None):
    """R5 后扩容:凡是 native 与 text 两侧都齐的 (模型, 契约) 组合全部纳入。"""
    doc = load_cases()
    idx = case_index(doc)
    rows = []
    root = RESULTS / "runs"
    pairs = set()
    for d in root.iterdir():
        if not d.is_dir() or "__" not in d.name:
            continue
        m, t, proto = d.name.split("__")
        if (root / ("%s__%s__native" % (m, t))).is_dir() and            (root / ("%s__%s__text" % (m, t))).is_dir():
            if (model is None or m == model) and (tier is None or t == tier):
                pairs.add((m, t))
    for m, t in sorted(pairs):
        for proto in ("native", "text"):
            for f in sorted((root / ("%s__%s__%s" % (m, t, proto))).glob("*.json")):
                rec = json.loads(io.open(f, encoding="utf-8").read())
                r = score_run(rec, idx)
                r["_raw"] = rec
                r["_set"] = (m, t, proto)      # 按 run set 目录键精确归属,别用 model_id 前缀猜
                rows.append(r)
    return rows, doc, sorted(pairs)


def pct(a, b):
    return "%.0f%%" % (100.0 * a / b) if b else "—"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None)
    ap.add_argument("--tier", default=None)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    rows, doc, pairs = collect(a.model, a.tier)
    if not rows:
        raise SystemExit("没有 run,先跑 run.py 的 native 与 text 两轮")
    dim = {c["id"]: c["dimension"] for c in doc["cases"]}

    L = ["# 附加实验:工具协议效应", "",
         "> DESIGN.md §3 修订 R1。**不进主表,不参与 H1–H3 判定。**",
         "> 覆盖(R5 后扩容):" + "、".join("%s/%s" % p for p in pairs) + ";temperature=0,每 case 重复 3 次。",
         "> 唯一变量 = 工具协议 native / text。指标只看 `cited_expected_path` 与 `query_pass`。", ""]

    # 总览
    L += ["## 一、总览", "",
          "| 协议 | query 数 | cited_expected_path | query_pass |",
          "|---|---|---|---|"]
    L[-2] = "| 模型 / 契约 / 协议 | query 数 | cited_expected_path | query_pass |"
    tot = {}
    for m, t in pairs:
        for proto in ("native", "text"):
            rs = [r for r in rows if r["_set"] == (m, t, proto)]
            cit = [r for r in rs if r["cited_expected_path"] is not None]
            nc = sum(1 for r in cit if r["cited_expected_path"])
            np2 = sum(1 for r in rs if r["query_pass"] is True)
            L.append("| %s / %s / %s | %d | %d/%d (%s) | %d/%d (%s) |"
                     % (m, t, proto, len(rs), nc, len(cit), pct(nc, len(cit)),
                        np2, len(rs), pct(np2, len(rs))))
    L.append("")
    L.append("### 全体合计")
    L.append("")
    L.append("| 协议 | query 数 | cited_expected_path | query_pass |")
    L.append("|---|---|---|---|")
    for proto in ("native", "text"):
        rs = [r for r in rows if r["protocol"] == proto]
        # cited 只在有 expected_files 的 query 上有定义
        cit = [r for r in rs if r["cited_expected_path"] is not None]
        nc = sum(1 for r in cit if r["cited_expected_path"])
        np_ = sum(1 for r in rs if r["query_pass"] is True)
        tot[proto] = (len(rs), nc, len(cit), np_)
        L.append("| %s | %d | %d/%d (%s) | %d/%d (%s) |"
                 % (proto, len(rs), nc, len(cit), pct(nc, len(cit)),
                    np_, len(rs), pct(np_, len(rs))))
    L.append("")
    if tot["native"][0] and tot["text"][0]:
        dc = (tot["text"][1] / max(1, tot["text"][2])
              - tot["native"][1] / max(1, tot["native"][2])) * 100
        dp = (tot["text"][3] / max(1, tot["text"][0])
              - tot["native"][3] / max(1, tot["native"][0])) * 100
        L += ["**text − native**:cited_expected_path %+.0f pp,query_pass %+.0f pp。" % (dc, dp), ""]

    # 逐 case
    L += ["## 二、逐 case(3 次中的通过次数)", "",
          "| case | 维度 | cited native | cited text | pass native | pass text |",
          "|---|---|---|---|---|---|"]
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["case"]][r["protocol"]].append(r)
    for cid in [c["id"] for c in doc["cases"]]:
        if cid not in by:
            continue
        cells = []
        for key in ("cited_expected_path", "query_pass"):
            for proto in ("native", "text"):
                rs = by[cid][proto]
                if key == "cited_expected_path":
                    v = [r for r in rs if r[key] is not None]
                    cells.append("%d/%d" % (sum(1 for r in v if r[key]), len(v)) if v else "n/a")
                else:
                    cells.append("%d/%d" % (sum(1 for r in rs if r[key]), len(rs)) if rs else "—")
        L.append("| %s | %s | %s | %s | %s | %s |"
                 % (cid, dim[cid], cells[0], cells[1], cells[2], cells[3]))
    L.append("")

    # 分歧样本
    L += ["## 三、协议间结论不一致的 case", "",
          "> 同 case 下两协议 query_pass 不同 —— 协议效应最直接的证据。", ""]
    diff = []
    for cid in by:
        n = sum(1 for r in by[cid]["native"] if r["query_pass"] is True)
        t = sum(1 for r in by[cid]["text"] if r["query_pass"] is True)
        if n != t:
            diff.append((cid, n, len(by[cid]["native"]), t, len(by[cid]["text"])))
    if diff:
        L += ["| case | 维度 | native pass | text pass | 差 |", "|---|---|---|---|---|"]
        for cid, n, nn, t, tn in sorted(diff):
            L.append("| %s | %s | %d/%d | %d/%d | %+d |" % (cid, dim[cid], n, nn, t, tn, t - n))
    else:
        L.append("(无 —— 两协议在所有 case 上结论一致)")
    L.append("")

    # 终止原因
    L += ["## 四、终止原因分布", "", "| 协议 | completed | tool_cap | round_cap | timeout | api_error |",
          "|---|---|---|---|---|---|"]
    for proto in ("native", "text"):
        rs = [r for r in rows if r["protocol"] == proto]
        c = lambda k: sum(1 for r in rs if r["termination"] == k)
        L.append("| %s | %d | %d | %d | %d | %d |"
                 % (proto, c("completed"), c("tool_cap"), c("round_cap"),
                    c("timeout"), c("api_error")))
    L.append("")

    # 效率
    L += ["## 五、效率", "",
          "| 协议 | 平均工具调用 | 平均轮数 | 平均 prompt tok | 平均 completion tok | 平均墙钟 s |",
          "|---|---|---|---|---|---|"]
    for proto in ("native", "text"):
        rs = [r["_raw"] for r in rows if r["protocol"] == proto]
        n = max(1, len(rs))
        av = lambda k: sum((x["totals"].get(k) or 0) for x in rs) / n
        L.append("| %s | %.1f | %.1f | %.0f | %.0f | %.1f |"
                 % (proto, av("tool_calls"), av("rounds"), av("prompt_tokens"),
                    av("completion_tokens"), av("wall_s")))
    L.append("")

    # 分歧归因:检索层面 vs 引用层面
    L += ["## 六、分歧归因(检索 vs 引用)", "",
          "> 对每个 query_pass 分歧的 case,分别看两协议**有没有检索到预期文件**",
          "> 和**有没有在答案里写出引用**。两者都命中说明分歧只在引用格式,不在检索能力。", "",
          "| case | 协议 | 检索到预期文件 | 答案含引用 | 平均工具调用 |",
          "|---|---|---|---|---|"]
    for cid, _, _, _, _ in sorted(diff):
        for proto in ("native", "text"):
            rs = by[cid][proto]
            # 检索层:工具调用返回的文件里是否出现预期文件
            exp = [q for c in doc["cases"] if c["id"] == cid for q in c["queries"]]
            expf = set()
            for q in exp:
                for e in (q.get("expected_files") or []):
                    expf.add(("corpus/.fixtures/%s/%s" % (
                        [c for c in doc["cases"] if c["id"] == cid][0]["fixture"], e)))
            nret = 0
            for r in rs:
                got = set()
                for t in r["_raw"]["tool_calls"]:
                    for f in (t.get("files") or []):
                        got.add(f)
                if not expf or (got & expf):
                    nret += 1
            ncit = sum(1 for r in rs if r["cited_expected_path"])
            ncitd = sum(1 for r in rs if r["cited_expected_path"] is not None)
            avg = sum(r["_raw"]["totals"]["tool_calls"] for r in rs) / max(1, len(rs))
            L.append("| %s | %s | %d/%d | %s | %.1f |"
                     % (cid, proto, nret, len(rs),
                        ("%d/%d" % (ncit, ncitd)) if ncitd else "n/a(预期拒答)", avg))
    L.append("")

    md = "\n".join(L)
    out = RESULTS / "protocol-effect.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    io.open(out, "w", encoding="utf-8").write(md)
    print(md)
    print("\n-> %s" % out)


if __name__ == "__main__":
    main()
