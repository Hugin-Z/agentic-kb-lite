# -*- coding: utf-8 -*-
"""run.py - 跑实验。

  python run.py --model qwen2.5-7b --tier t2 --protocol native --repeat 3 --cases E1,E2
  python run.py --model qwen2.5-7b --tier t1 --n-ctx-check

--n-ctx-check:先把 tier 的 system 发一次,读回 prompt_tokens,与 models.yaml 里登记的
n_ctx 比较。放不下就拒绝启动并报出两个数字。
"""
import argparse
import io
import json
import sys
import time
from pathlib import Path

import yaml

import harness as H

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
TIERS = HERE / "tiers"

# system 之外还要留给对话的余量(工具结果 + 多轮消息 + 生成)
CTX_HEADROOM = 4096


def load_models():
    return yaml.safe_load(io.open(HERE / "models.yaml", encoding="utf-8"))["models"]


def load_cases():
    return yaml.safe_load(io.open(HERE / "cases.yaml", encoding="utf-8"))


def resolve_model(name):
    models = load_models()
    for m in models:
        if m["name"] == name:
            return m
    raise SystemExit("未知 model '%s'。可用:%s"
                     % (name, ", ".join(m["name"] for m in models)))


def model_cfg(m, env):
    key = None
    if m.get("api_key_env"):
        key = env.get(m["api_key_env"])
        if not key:
            raise SystemExit(
                "模型 '%s' 需要 .env 里的 %s,但未配置(或仍是 <PENDING> 占位符)。"
                % (m["name"], m["api_key_env"]))
    base = m["base_url"]
    if m.get("base_url_env") and env.get(m["base_url_env"]):
        base = env[m["base_url_env"]]
    mid = m["model_id"]
    if m.get("model_id_env") and env.get(m["model_id_env"]):
        mid = env[m["model_id_env"]]
    return {"base_url": base, "api_key": key, "model_id": mid,
            "extra_body": m.get("extra_body") or None}


def tier_text(tier):
    p = TIERS / ("%s_%s.md" % (tier, {"t1": "full", "t2": "compact", "t2b": "compact", "t3": "synth"}[tier]))
    if not p.is_file():
        raise SystemExit("tier 文件不存在: %s" % p)
    return p.read_text(encoding="utf-8")


def iter_queries(cases_doc, only=None):
    for c in cases_doc["cases"]:
        if only and c["id"] not in only:
            continue
        for q in c["queries"]:
            qq = dict(q)
            qq["case_id"] = c["id"]
            qq["dimension"] = c["dimension"]
            qq["fixture"] = c["fixture"]
            qq["scope_map"] = c.get("scope_map", "single")
            qq["extra_globs"] = c.get("extra_globs", [])
            yield qq


# ---------------------------------------------------------------- n_ctx check
def n_ctx_check(cfg, m, tier):
    sys_text = tier_text(tier)
    if tier != "t3":
        sys_text_probe = sys_text + "\n\n" + H.TEXT_PROTOCOL_SPEC
    else:
        sys_text_probe = sys_text
    print("== n_ctx check ==")
    print("model      : %s" % cfg["model_id"])
    print("tier       : %s  (%s bytes)" % (tier, len(sys_text.encode("utf-8"))))
    data, rec = H.chat(cfg["base_url"], cfg.get("api_key"), cfg["model_id"],
                       [{"role": "system", "content": sys_text_probe},
                        {"role": "user", "content": "ok"}],
                       tools=None, temperature=0, timeout=300,
                       extra=dict({"max_tokens": 1}, **(cfg.get("extra_body") or {})))
    if not rec.get("ok"):
        print("!! 探针请求失败 HTTP=%s" % rec.get("http_status"))
        print(rec.get("error"))
        return False, None
    pt = rec.get("prompt_tokens")
    declared = m.get("n_ctx")
    print("prompt_tokens (system+1 user+协议说明): %s" % pt)
    print("models.yaml 登记 n_ctx                : %s" % declared)
    if pt is None or declared is None:
        print("!! 缺少 prompt_tokens 或 n_ctx,无法判定")
        return False, pt
    need = pt + CTX_HEADROOM
    print("需要 (prompt + %d 余量)               : %d" % (CTX_HEADROOM, need))
    if need > declared:
        print("REFUSE: 放不下。n_ctx=%d < 需要 %d,差 %d tokens。"
              % (declared, need, need - declared))
        return False, pt
    print("OK: 放得下,余量 %d tokens。" % (declared - need))
    return True, pt


# ---------------------------------------------------------------- t3
def run_synth(cfg, system_prompt, q, tier):
    fx = H.FIXTURE_ROOT / q["fixture"]
    rel = q.get("t3_file") or (q["expected_files"][0] if q.get("expected_files") else None)
    if not rel:
        raise SystemExit("case %s 缺 t3_file 且 expected_files 为空" % q["qid"])
    fp = fx / rel
    if not fp.is_file():
        raise SystemExit("t3 文件不存在: %s" % fp)
    lines = fp.read_text(encoding="utf-8", errors="replace").splitlines()
    relpath = str(fp.resolve().relative_to(H.REPO)).replace("\\", "/")
    body = "\n".join("%5d| %s" % (i + 1, l) for i, l in enumerate(lines))
    user = ("素材库中相关的文件如下。\n\n# %s(共 %d 行)\n```\n%s\n```\n\n用户的问题:%s"
            % (relpath, len(lines), body, q["prompt"]))

    rec = {"meta": {"model": cfg["model_id"], "base_url": cfg["base_url"], "tier": tier,
                    "protocol": "none", "case": q["case_id"], "qid": q["qid"],
                    "prompt": q["prompt"], "fixture": q["fixture"],
                    "t3_file": relpath,
                    "started_at": time.strftime("%Y-%m-%dT%H:%M:%S")},
           "system": system_prompt,
           "messages": [], "tool_calls": [], "api_calls": [], "raw_responses": [],
           "termination": {"reason": None, "detail": None},
           "final_answer": None, "totals": {}}
    msgs = [{"role": "system", "content": system_prompt},
            {"role": "user", "content": user}]
    t0 = time.time()
    data, cr = H.chat(cfg["base_url"], cfg.get("api_key"), cfg["model_id"], msgs,
                      tools=None, temperature=0, timeout=H.MAX_WALL_SECONDS,
                      extra=cfg.get("extra_body"))
    cr["seq"] = 0
    rec["api_calls"].append(cr)
    if not cr.get("ok"):
        rec["termination"] = {"reason": "api_error", "detail": cr.get("error")}
    else:
        rec["raw_responses"].append(data)
        content = ((data.get("choices") or [{}])[0].get("message", {}) or {}).get("content") or ""
        msgs.append({"role": "assistant", "content": content})
        rec["final_answer"] = content
        rec["termination"] = {"reason": "completed", "detail": None}
    rec["messages"] = msgs
    rec["totals"] = {"tool_calls": 0, "rounds": 0, "api_calls": 1,
                     "wall_s": round(time.time() - t0, 3),
                     "prompt_tokens": cr.get("prompt_tokens") or 0,
                     "completion_tokens": cr.get("completion_tokens") or 0}
    return rec


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--tier", default="t2", choices=["t1", "t2", "t2b", "t3"])
    ap.add_argument("--protocol", default="native", choices=["native", "text"])
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--cases", default="")
    ap.add_argument("--n-ctx-check", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    env = H.load_env()
    m = resolve_model(a.model)
    cfg = model_cfg(m, env)

    ok, pt = n_ctx_check(cfg, m, a.tier)
    if a.n_ctx_check:
        raise SystemExit(0 if ok else 1)
    if not ok:
        raise SystemExit("n_ctx 检查未通过,拒绝启动。")

    doc = load_cases()
    only = set(x.strip() for x in a.cases.split(",") if x.strip()) or None
    queries = list(iter_queries(doc, only))
    if not queries:
        raise SystemExit("没有匹配的 case")

    proto = "none" if a.tier == "t3" else a.protocol
    outdir = Path(a.out) if a.out else (RESULTS / "runs" /
                                        ("%s__%s__%s" % (a.model, a.tier, proto)))
    outdir.mkdir(parents=True, exist_ok=True)
    sys_text = tier_text(a.tier)

    print("\n== run ==  model=%s tier=%s protocol=%s repeat=%d queries=%d"
          % (a.model, a.tier, proto, a.repeat, len(queries)))
    print("out: %s\n" % outdir)

    for q in queries:
        for r in range(1, a.repeat + 1):
            t0 = time.time()
            if a.tier == "t3":
                rec = run_synth(cfg, sys_text, q, a.tier)
            else:
                tools = H.FixtureTools(q["fixture"], q["scope_map"], q["extra_globs"])
                rec = H.run_query(cfg, sys_text, q, tools, a.protocol, a.tier)
            rec["meta"]["repeat_idx"] = r
            rec["meta"]["extra_body"] = cfg.get("extra_body")
            rec["meta"]["dimension"] = q["dimension"]
            rec["expect"] = {k: q.get(k) for k in
                             ("expected_files", "expected_behavior", "expected_scope",
                              "expect_refusal", "expected_tool_calls", "content_scoring",
                              "semantic_noise_filter", "prompt_origin")}
            fp = outdir / ("%s__r%d.json" % (q["qid"], r))
            io.open(fp, "w", encoding="utf-8").write(
                json.dumps(rec, ensure_ascii=False, indent=2))
            t = rec["termination"]
            print("  %-7s r%d  %-10s tools=%-2d rounds=%d  %.1fs  -> %s"
                  % (q["qid"], r, t["reason"], rec["totals"]["tool_calls"],
                     rec["totals"]["rounds"], time.time() - t0, fp.name))
            if t["reason"] == "api_error":
                print("     API ERROR: %s" % str(t["detail"])[:500])
    print("\ndone.")


if __name__ == "__main__":
    main()
