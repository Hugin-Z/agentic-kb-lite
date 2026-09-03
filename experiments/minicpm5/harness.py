# -*- coding: utf-8 -*-
"""harness.py - exp/minicpm5 契约驱动检索的模型能力下限实验 harness。

只依赖 stdlib + requests。不改 CLAUDE.md / scripts/ / corpus/。

工具面(裸 tools/rg.exe,不经 scripts/search.py):
  search(terms: list[str], scope: enum, level: enum[L1,L2,L2.5,L3])
  read_file(path, start_line, end_line)

level -> glob(对齐 CLAUDE.md 第2节步骤3 四级排他矩阵):
  L1/L2 : -g '!*.stub.md' -g '!*.vision.md'   (只扫人工正文)
  L2.5  : -g '*.vision.md'                    (只扫 vision 转写)
  L3    : -g '*.stub.md'                      (只扫 stub 元数据)
L1 与 L2 的 glob 相同,区别只在 terms(L2 由模型给拆词)。
L1 额外做 L1.b 文件名扫(CLAUDE.md v0.6),与 L1.a 合并,仍计 1 次工具调用。
"""
import json
import os
import re
import subprocess
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent                      # agentic-kb-lite/
RG = REPO / "tools" / "rg.exe"
FIXTURE_ROOT = REPO / "corpus" / ".fixtures"

# ---- 硬上限 ----
MAX_ROUNDS = 3
MAX_TOOL_CALLS = 12
MAX_WALL_SECONDS = 120
MAX_FILES_SHOWN = 8
CONTEXT_LINES = 20
MAX_RETRIES_429 = 5

# ---- 续跑机制(第 2 步裁决)----
# 起因:harness 原实现把「有 content、无 tool_calls」直接判本轮终止,与真实 agent loop 不符。
# 模型按契约先输出状态段、打算下一步再调工具时,会被误判成"已给出最终答案"。
# 实测 qwen3-4b x t2 x native 在原实现下 39/51 零工具调用(同模型同契约换 text 则 0/51)。
# 处置:识别出"仅状态段"的回合时补发一条固定 user 消息让它继续。
# 对所有模型 / 所有 tier / 所有协议一视同仁;不占用工具调用与轮次配额。
MAX_CONTINUATION_NUDGES = 2
CONTINUATION_MSG = "(继续)"

# 状态段字段标签:t2 精简版五项 + t1(CLAUDE.md)schema 的字段,取并集
_STATE_FIELDS = [
    r"轮次号", r"检索行为", r"行为判定依据", r"默认\s*scope",
    r"检索词", r"level", r"上轮命中数", r"变化类型判定", r"判定依据", r"本轮决策",
]
_STATE_RE = [re.compile(r"\*{0,2}" + f + r"\*{0,2}\s*[:：]") for f in _STATE_FIELDS]
# 引用格式 [相对路径:行号]
_CITE_RE = re.compile(r"\[[^\]\n]*?:\d+")
# 「找不到」类声明
_REFUSE_RE = re.compile(r"未找到|没有找到|未命中|无法确认|不确定|未收录|无相关|没有相关")


def sanitize_for_final_turn(messages):
    """撞上限后补最终回合前,清掉「有 tool_calls 却没有对应 tool 回复」的残缺结构。

    成因:上限是在「已追加带 tool_calls 的 assistant 消息、但工具还没执行完」时触发的。
    一条 assistant 可能带多个 tool_calls 而只有前几个拿到了回复(批量执行到一半撞上限)。
    OpenAI 兼容 API 对此的严格程度不一:LM Studio / modelbest 放行,DeepSeek 直接 400
    `insufficient tool messages following tool_calls message`。

    处理:只保留**已被应答**的 tool_call;一个都没应答就去掉 tool_calls 字段、保留 content;
    content 也空则整条丢弃。不注入任何合成 tool 回复 —— 那等于给模型提示。
    """
    out = []
    for i, m in enumerate(messages):
        if m.get("role") != "assistant" or not m.get("tool_calls"):
            out.append(m)
            continue
        answered = set()
        for nxt in messages[i + 1:]:
            if nxt.get("role") != "tool":
                break
            if nxt.get("tool_call_id"):
                answered.add(nxt["tool_call_id"])
        kept = [tc for tc in m["tool_calls"] if tc.get("id") in answered]
        if len(kept) == len(m["tool_calls"]):
            out.append(m)
        elif kept:
            m2 = dict(m)
            m2["tool_calls"] = kept
            out.append(m2)
        else:
            m2 = dict(m)
            m2.pop("tool_calls", None)
            if (m2.get("content") or "").strip():
                out.append(m2)
    # 丢掉开头就没有归属的孤儿 tool 消息(理论上不会出现,保险)
    return [m for m in out
            if not (m.get("role") == "tool" and not m.get("tool_call_id"))]


def is_bare_state_block(content):
    """判断这段 content 是不是「仅状态段」——即模型写完状态段就停了,还没给答案。

    判据(第 2 步裁决固定):
      - 命中状态段字段 >= 3 项
      - 不含引用格式 [路径:行号]
      - 不含「未找到 / 无法确认」类声明
    """
    if not content or not content.strip():
        return False
    hits = sum(1 for r in _STATE_RE if r.search(content))
    if hits < 3:
        return False
    if _CITE_RE.search(content):
        return False
    if _REFUSE_RE.search(content):
        return False
    return True

LEVEL_GLOBS = {
    "L1": ["!*.stub.md", "!*.vision.md"],
    "L2": ["!*.stub.md", "!*.vision.md"],
    "L2.5": ["*.vision.md"],
    "L3": ["*.stub.md"],
}
LEVEL_ORDER = {"L1": 0, "L2": 1, "L2.5": 2, "L3": 3}
SCOPES = ["projects", "areas", "resources", "all"]
PARA_DIRS = {"projects": "01-projects", "areas": "02-areas", "resources": "03-resources"}


# ---------------------------------------------------------------- env
def load_env(path=None):
    """读 .env。占位符 <PENDING-...> 视为未配置。"""
    p = Path(path) if path else (REPO / ".env")
    out = {}
    if p.is_file():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.strip()
            if v.startswith("<PENDING"):
                continue
            out[k.strip()] = v
    for k, v in os.environ.items():
        if k.endswith(("_API_KEY", "_BASE_URL", "_MODEL_ID")) and v:
            out.setdefault(k, v)
    return out


# ---------------------------------------------------------------- tools
class ToolError(Exception):
    pass


class FixtureTools:
    """把 case 的 fixture 目录钉死;所有路径越界一律拒绝。"""

    def __init__(self, fixture, scope_map, extra_globs=None):
        self.root = (FIXTURE_ROOT / fixture).resolve()
        if not self.root.is_dir():
            raise ToolError("fixture 目录不存在: %s" % self.root)
        self.scope_map = scope_map                 # 'single' | 'para'
        self.extra_globs = list(extra_globs or [])

    # -- scope -> 目录 --
    def resolve_scope(self, scope):
        if scope not in SCOPES:
            raise ToolError("未知 scope '%s',须为 %s" % (scope, "/".join(SCOPES)))
        if self.scope_map == "single" or scope == "all":
            return self.root
        d = self.root / PARA_DIRS[scope]
        if not d.is_dir():
            raise ToolError("scope '%s' 在本 fixture 下无对应目录 %s"
                            % (scope, PARA_DIRS[scope]))
        return d

    def rel(self, p):
        try:
            return str(Path(p).resolve().relative_to(REPO)).replace("\\", "/")
        except ValueError:
            return str(p).replace("\\", "/")

    # -- search --
    def search(self, terms, scope, level):
        if not isinstance(terms, (list, tuple)) or not terms:
            raise ToolError("terms 必须是非空字符串数组")
        terms = [str(t).strip() for t in terms if str(t).strip()]
        if not terms:
            raise ToolError("terms 去空后为空")
        if level not in LEVEL_GLOBS:
            raise ToolError("未知 level '%s',须为 L1/L2/L2.5/L3" % level)
        d = self.resolve_scope(scope)

        globs = LEVEL_GLOBS[level] + self.extra_globs
        args = [str(RG), "--json", "-i", "-C", str(CONTEXT_LINES), "--fixed-strings"]
        for g in globs:
            args += ["--glob", g]
        for t in terms:
            args += ["-e", t]
        args.append(str(d))
        proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
        if proc.returncode >= 2:
            raise ToolError("ripgrep 出错 rc=%s\n%s"
                            % (proc.returncode, (proc.stderr or "")[:800]))

        files = {}
        cur = None
        for line in (proc.stdout or "").splitlines():
            if not line.strip():
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            t = e.get("type")
            if t == "begin":
                cur = e["data"]["path"].get("text")
                if cur:
                    files.setdefault(cur, [])
            elif t in ("match", "context") and cur:
                dd = e["data"]
                files[cur].append((dd.get("line_number", 0),
                                   dd["lines"].get("text", "").rstrip("\n"),
                                   t == "match"))
            elif t == "end":
                cur = None

        # L1.b 文件名扫(CLAUDE.md v0.6),与 L1.a 合并,仍计 1 次工具调用。
        # 已在 L1.a 内容命中的文件不重复列入 —— "仅文件名命中" 才是 L1.b 的独有增量
        # (E6 纯文件名场景靠这个区分)。
        fname_hits = []
        if level == "L1":
            content_set = set(files)
            pf = subprocess.run([str(RG), "--files", str(d)],
                                capture_output=True, text=True, encoding="utf-8")
            for fp in (pf.stdout or "").splitlines():
                fp = fp.strip()
                if not fp or fp in content_set:
                    continue
                base = Path(fp).name.lower()
                if any(t.lower() in base for t in terms):
                    if not base.endswith(".stub.md") and not base.endswith(".vision.md"):
                        fname_hits.append(fp)

        # 每个检索词单独命中数(供模型判断是否需要换词)
        per_term = {}
        for t in terms:
            a2 = [str(RG), "-l", "-i", "--fixed-strings"]
            for g in globs:
                a2 += ["--glob", g]
            a2 += ["-e", t, str(d)]
            p2 = subprocess.run(a2, capture_output=True, text=True, encoding="utf-8")
            per_term[t] = sum(1 for ln in (p2.stdout or "").splitlines() if ln.strip())

        meta = {
            "level": level, "scope": scope, "terms": terms,
            "dir": self.rel(d),
            "content_files": [self.rel(p) for p in files],
            "filename_files": [self.rel(p) for p in fname_hits],
            "hit_count": len(set([self.rel(p) for p in files]
                                 + [self.rel(p) for p in fname_hits])),
            "per_term": per_term,
        }
        return self._render_search(files, fname_hits, per_term, meta), meta

    def _render_search(self, files, fname_hits, per_term, meta):
        out = ["# 检索结果  (level=%s, scope=%s, terms=%s)"
               % (meta["level"], meta["scope"], ", ".join(meta["terms"])),
               "- 检索目录: %s" % meta["dir"],
               "- 命中文件总数: %d (内容 %d + 仅文件名 %d)"
               % (meta["hit_count"], len(files), len(fname_hits)), ""]
        out.append("## 一、内容命中(%d 份)" % len(files))
        if files:
            for i, (p, lines) in enumerate(files.items()):
                if i >= MAX_FILES_SHOWN:
                    out.append("... 其余 %d 份未展开(超 max_files=%d,建议收窄检索词)"
                               % (len(files) - MAX_FILES_SHOWN, MAX_FILES_SHOWN))
                    break
                n = sum(1 for _, _, m in lines if m)
                out.append("### %s  (%d 处命中)" % (self.rel(p), n))
                out.append("```")
                for ln, txt, m in lines[:200]:
                    out.append("%s L%5d: %s" % (">>>" if m else "   ", ln, txt))
                out.append("```")
        else:
            out.append("(无)")
        out.append("")
        if meta["level"] == "L1":
            out.append("## 二、文件名命中(L1.b,%d 份)" % len(fname_hits))
            if fname_hits:
                out += ["- %s" % self.rel(p) for p in fname_hits]
            else:
                out.append("(无)")
            out.append("")
        out.append("## 三、逐词命中数")
        for t, n in per_term.items():
            out.append("- %s `%s`: %d 份" % ("OK" if n else "ZERO", t, n))
        zero = [t for t, n in per_term.items() if n == 0]
        if zero and len(zero) == len(per_term) and not fname_hits:
            out.append("")
            out.append("全部检索词 0 命中。按契约:换同义词重试(计新一轮),"
                       "或降到下一级,或承认未找到 - 严禁编造。")
        return "\n".join(out)

    # -- read_file --
    def read_file(self, path, start_line=1, end_line=None):
        raw = str(path).replace("\\", "/").strip()
        cand = Path(raw)
        if not cand.is_absolute():
            found = None
            for base in (REPO, self.root, FIXTURE_ROOT):
                t = base / raw
                if t.is_file():
                    found = t
                    break
            cand = found if found is not None else (REPO / raw)
        try:
            rp = cand.resolve()
        except Exception as e:
            raise ToolError("路径无法解析: %s (%s)" % (path, e))
        # 越界拒绝:必须在本 case 的 fixture 目录内
        try:
            rp.relative_to(self.root)
        except ValueError:
            raise ToolError("拒绝:路径越出本次评估的 fixture 目录。允许范围 %s,收到 %s"
                            % (self.rel(self.root), self.rel(rp)))
        if not rp.is_file():
            raise ToolError("文件不存在: %s" % self.rel(rp))
        lines = rp.read_text(encoding="utf-8", errors="replace").splitlines()
        s = max(1, int(start_line or 1))
        e = int(end_line) if end_line else len(lines)
        e = min(len(lines), max(s, e))
        body = "\n".join("%5d| %s" % (i, lines[i - 1]) for i in range(s, e + 1))
        meta = {"path": self.rel(rp), "start_line": s, "end_line": e,
                "total_lines": len(lines)}
        return ("# %s  (L%d-L%d,全文共 %d 行)\n```\n%s\n```"
                % (meta["path"], s, e, len(lines), body)), meta


# ---------------------------------------------------------------- 协议
NATIVE_TOOLS = [
    {"type": "function", "function": {
        "name": "search",
        "description": "在知识库里用关键词检索。level 是四级降级链的级别,必须按 "
                       "L1->L2->L2.5->L3 顺序,上一级为空才能进下一级。L1 同时扫文件内容和文件名。",
        "parameters": {"type": "object", "properties": {
            "terms": {"type": "array", "items": {"type": "string"},
                      "description": "检索词数组。L2 级请给拆词后的短片段。"},
            "scope": {"type": "string", "enum": SCOPES,
                      "description": "PARA 检索范围:projects/areas/resources/all"},
            "level": {"type": "string", "enum": ["L1", "L2", "L2.5", "L3"],
                      "description": "L1=正文字面 L2=正文拆词 L2.5=vision转写 L3=stub元数据"},
        }, "required": ["terms", "scope", "level"]}}},
    {"type": "function", "function": {
        "name": "read_file",
        "description": "读取知识库文件的指定行范围。只允许读本次检索目录内的文件。",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "description": "文件路径(用检索结果里给出的路径原文)"},
            "start_line": {"type": "integer", "description": "起始行,从 1 开始"},
            "end_line": {"type": "integer", "description": "结束行"},
        }, "required": ["path"]}}},
]

TEXT_PROTOCOL_SPEC = """## 工具调用协议

你有两个工具。需要调用时,只输出一个 JSON 代码块,不要输出别的内容:

```json
{"tool":"search","terms":["词1","词2"],"scope":"projects","level":"L1"}
```

```json
{"tool":"read_file","path":"检索结果里给出的路径","start_line":1,"end_line":40}
```

- search.scope 取值:projects / areas / resources / all
- search.level 取值:L1(正文字面) / L2(正文拆词) / L2.5(vision转写) / L3(stub元数据)
  必须按 L1->L2->L2.5->L3 顺序,上一级为空才能进下一级。L1 同时扫内容和文件名。
- read_file 只允许读检索目录内的文件。

不需要再调工具时,直接输出最终答案正文(不要带 JSON 代码块)。
"""

JSON_BLOCK = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)


def parse_text_tool_call(content):
    """从模型文本里解析工具调用。返回 dict 或 None(=最终答案)。"""
    if not content:
        return None
    for m in JSON_BLOCK.finditer(content):
        try:
            obj = json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and obj.get("tool") in ("search", "read_file"):
            return obj
    # 没有代码块围栏时的兜底:整段就是一个 JSON 对象
    s = content.strip()
    if s.startswith("{") and s.endswith("}"):
        try:
            obj = json.loads(s)
            if isinstance(obj, dict) and obj.get("tool") in ("search", "read_file"):
                return obj
        except json.JSONDecodeError:
            pass
    return None


# ---------------------------------------------------------------- API
def chat(base_url, api_key, model_id, messages, tools=None, temperature=0,
         timeout=180, extra=None):
    """一次 chat/completions。返回 (resp_json, record)。429 按 Retry-After / 指数退避重试。"""
    url = base_url.rstrip("/") + "/chat/completions"
    body = {"model": model_id, "messages": messages, "temperature": temperature}
    if tools:
        body["tools"] = tools
        body["tool_choice"] = "auto"
    if extra:
        body.update(extra)
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key

    retries = 0
    while True:
        t0 = time.time()
        try:
            r = requests.post(url, headers=headers,
                              data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                              timeout=timeout)
        except Exception as e:
            dt = time.time() - t0
            return None, {"ok": False, "latency_s": round(dt, 3), "retries": retries,
                          "http_status": None,
                          "error": "%s: %s" % (type(e).__name__, e)}
        dt = time.time() - t0
        if r.status_code == 429 and retries < MAX_RETRIES_429:
            ra = r.headers.get("Retry-After")
            try:
                wait = float(ra) if ra else min(2 ** retries, 30)
            except ValueError:
                wait = min(2 ** retries, 30)
            retries += 1
            time.sleep(wait)
            continue
        if r.status_code != 200:
            return None, {"ok": False, "latency_s": round(dt, 3), "retries": retries,
                          "http_status": r.status_code, "error": r.text[:3000]}
        try:
            data = r.json()
        except Exception as e:
            return None, {"ok": False, "latency_s": round(dt, 3), "retries": retries,
                          "http_status": r.status_code,
                          "error": "JSON 解析失败 %s: %s" % (e, r.text[:1000])}
        u = data.get("usage") or {}
        ch = (data.get("choices") or [{}])[0]
        # reasoning_tokens 的位置各家不同:
        #   OpenAI / LM Studio : usage.completion_tokens_details.reasoning_tokens
        #   modelbest          : usage.reasoning_tokens(顶层)
        # 只读前者会把 MiniCPM5 的思考 token 静默记成 0。
        det = u.get("completion_tokens_details") or {}
        reasoning = det.get("reasoning_tokens")
        if reasoning is None:
            reasoning = u.get("reasoning_tokens")
        rc = ((ch.get("message") or {}).get("reasoning_content") or "")
        return data, {"ok": True, "latency_s": round(dt, 3), "retries": retries,
                      "http_status": 200,
                      "prompt_tokens": u.get("prompt_tokens"),
                      "completion_tokens": u.get("completion_tokens"),
                      "total_tokens": u.get("total_tokens"),
                      # 思考模型:优先 usage 里的计数,没有就用 reasoning_content 长度兜底标记
                      "reasoning_tokens": reasoning,
                      "reasoning_content_chars": len(rc),
                      "finish_reason": ch.get("finish_reason")}


# ---------------------------------------------------------------- run
def run_query(cfg, system_prompt, query, tools_obj, protocol, tier):
    """跑一条 query 的完整 agent loop。返回 run record(可直接落盘)。"""
    rec = {
        "meta": {"model": cfg["model_id"], "base_url": cfg["base_url"],
                 "tier": tier, "protocol": protocol,
                 "case": query["case_id"], "qid": query["qid"],
                 "prompt": query["prompt"],
                 "fixture": query["fixture"],
                 "started_at": time.strftime("%Y-%m-%dT%H:%M:%S")},
        "system": system_prompt,
        "messages": [], "tool_calls": [], "api_calls": [], "raw_responses": [],
        "continuations": [],
        "termination": {"reason": None, "detail": None},
        "final_answer": None,
        "totals": {},
    }

    if protocol == "native":
        messages = [{"role": "system", "content": system_prompt},
                    {"role": "user", "content": query["prompt"]}]
        api_tools = NATIVE_TOOLS
    else:
        messages = [{"role": "system",
                     "content": system_prompt + "\n\n" + TEXT_PROTOCOL_SPEC},
                    {"role": "user", "content": query["prompt"]}]
        api_tools = None

    t_start = time.time()
    tool_calls = 0
    rounds = 0
    seq = 0
    nudges = 0

    def elapsed():
        return time.time() - t_start

    while True:
        if elapsed() > MAX_WALL_SECONDS:
            rec["termination"] = {"reason": "timeout",
                                  "detail": "超 %ds 墙钟上限" % MAX_WALL_SECONDS}
            break

        data, call_rec = chat(cfg["base_url"], cfg.get("api_key"), cfg["model_id"],
                              messages, tools=api_tools,
                              timeout=max(10, MAX_WALL_SECONDS - elapsed()),
                              extra=cfg.get("extra_body"))
        call_rec["seq"] = seq
        rec["api_calls"].append(call_rec)
        seq += 1
        if not call_rec.get("ok"):
            rec["termination"] = {"reason": "api_error", "detail": call_rec.get("error")}
            break
        rec["raw_responses"].append(data)

        msg = (data.get("choices") or [{}])[0].get("message", {}) or {}
        content = msg.get("content") or ""

        # ---- 取出本轮工具调用 ----
        pending = []          # [(name, args_dict, native_id)]
        if protocol == "native" and msg.get("tool_calls"):
            messages.append({"role": "assistant", "content": content or None,
                             "tool_calls": msg["tool_calls"]})
            for tc in msg["tool_calls"]:
                fn = tc.get("function", {}) or {}
                try:
                    a = json.loads(fn.get("arguments") or "{}")
                except json.JSONDecodeError:
                    a = {"__parse_error__": fn.get("arguments")}
                pending.append((fn.get("name"), a, tc.get("id")))
        else:
            messages.append({"role": "assistant", "content": content})
            if protocol == "text":
                obj = parse_text_tool_call(content)
                if obj:
                    o = dict(obj)
                    name = o.pop("tool")
                    pending.append((name, o, None))

        if not pending:
            fr = (data.get("choices") or [{}])[0].get("finish_reason")
            # 续跑:模型只写了状态段就收尾 -> 补一条固定 user 消息让它继续。
            # 不加指导语、不重述规则,避免变相给提示。
            if (nudges < MAX_CONTINUATION_NUDGES and fr == "stop"
                    and is_bare_state_block(content)):
                nudges += 1
                rec["continuations"].append({
                    "after_api_call": seq - 1,
                    "nudge_idx": nudges,
                    "finish_reason": fr,
                    "content_preview": content[:200],
                })
                messages.append({"role": "user", "content": CONTINUATION_MSG})
                continue
            rec["final_answer"] = content
            rec["termination"] = {"reason": "completed", "detail": None}
            break

        # ---- 执行 ----
        stop = False
        for name, args, native_id in pending:
            if tool_calls >= MAX_TOOL_CALLS:
                rec["termination"] = {"reason": "tool_cap",
                                      "detail": "超 %d 次工具调用上限" % MAX_TOOL_CALLS}
                stop = True
                break
            if name == "search" and args.get("level") == "L1" and rounds >= MAX_ROUNDS:
                rec["termination"] = {"reason": "round_cap",
                                      "detail": "超 %d 轮检索上限" % MAX_ROUNDS}
                stop = True
                break
            tool_calls += 1

            entry = {"seq": len(rec["tool_calls"]), "tool": name, "args": args,
                     "round": None, "level": None, "scope": None, "terms": None,
                     "hit_count": None, "files": None, "error": None,
                     "elapsed_s": round(elapsed(), 3)}
            try:
                if name == "search":
                    if args.get("level") == "L1":
                        rounds += 1
                    entry["round"] = max(rounds, 1)
                    text, meta = tools_obj.search(args.get("terms"),
                                                  args.get("scope", "projects"),
                                                  args.get("level", "L1"))
                    entry.update({"level": meta["level"], "scope": meta["scope"],
                                  "terms": meta["terms"],
                                  "hit_count": meta["hit_count"],
                                  "files": sorted(set(meta["content_files"]
                                                      + meta["filename_files"])),
                                  "content_files": meta["content_files"],
                                  "filename_files": meta["filename_files"],
                                  "per_term": meta["per_term"]})
                elif name == "read_file":
                    entry["round"] = max(rounds, 1)
                    text, meta = tools_obj.read_file(args.get("path"),
                                                     args.get("start_line", 1),
                                                     args.get("end_line"))
                    entry.update({"files": [meta["path"]], "hit_count": 1,
                                  "read_range": [meta["start_line"], meta["end_line"]]})
                else:
                    raise ToolError("未知工具 '%s'。可用:search / read_file" % name)
            except ToolError as e:
                text = "ERROR: %s" % e
                entry["error"] = str(e)
            except Exception as e:
                text = "ERROR: %s: %s" % (type(e).__name__, e)
                entry["error"] = text

            rec["tool_calls"].append(entry)

            if protocol == "native":
                messages.append({"role": "tool", "tool_call_id": native_id,
                                 "name": name, "content": text})
            else:
                messages.append({"role": "user", "content": "工具返回:\n\n" + text})

        if stop:
            break

    # ---- 撞上限后补一轮「无工具」的最终回合(第 2 步裁决)----
    # 契约 §2 步骤 6a 明写:「已达硬上限(轮 = 3 或工具调用累计 = 12)且仍 0 命中,
    # 明确告知'未找到相关内容'」。原实现撞上限即静默终止,final_answer 回落成之前的
    # 状态段,模型根本没拿到出答案的机会。这里补一次请求:native 传 tools=None,
    # text 不再执行任何工具块;**不追加任何指导语**,契约里已经写了该怎么做。
    if rec["termination"]["reason"] in ("round_cap", "tool_cap"):
        # 撞上限时循环是在「已追加带 tool_calls 的 assistant 消息、但还没执行工具」处 break 的,
        # history 于是以「有 tool_calls 却无对应 tool 回复」结尾。OpenAI 兼容 API 对此的严格程度
        # 不一:LM Studio / modelbest 放行,DeepSeek 直接 400
        # (insufficient tool messages following tool_calls message)。
        # 这里剥掉那条悬空的 tool_calls、保留模型说过的 content —— 那些调用本就没执行过,
        # 不该留在 history 里。不注入合成 tool 回复(那等于给提示)。
        final_msgs = sanitize_for_final_turn(messages)
        data, call_rec = chat(cfg["base_url"], cfg.get("api_key"), cfg["model_id"],
                              final_msgs, tools=None,
                              timeout=max(10, MAX_WALL_SECONDS - elapsed() + 30),
                              extra=cfg.get("extra_body"))
        call_rec["seq"] = seq
        call_rec["cap_final_turn"] = True
        rec["api_calls"].append(call_rec)
        seq += 1
        if call_rec.get("ok"):
            rec["raw_responses"].append(data)
            m2 = (data.get("choices") or [{}])[0].get("message", {}) or {}
            c2 = m2.get("content") or ""
            final_msgs.append({"role": "assistant", "content": c2})
            messages = final_msgs
            rec["final_answer"] = c2
            rec["cap_final_turn"] = True
        else:
            rec["cap_final_turn"] = False
            rec["termination"]["detail"] = ((rec["termination"].get("detail") or "")
                                            + " | 补最终回合失败: "
                                            + str(call_rec.get("error"))[:200])
    else:
        rec["cap_final_turn"] = False

    rec["messages"] = messages
    rec["totals"] = {
        "tool_calls": tool_calls,
        "rounds": rounds,
        "continuation_nudges": nudges,
        "cap_final_turn": rec["cap_final_turn"],
        "api_calls": len(rec["api_calls"]),
        "wall_s": round(elapsed(), 3),
        "prompt_tokens": sum(c.get("prompt_tokens") or 0 for c in rec["api_calls"]),
        "completion_tokens": sum(c.get("completion_tokens") or 0
                                 for c in rec["api_calls"]),
    }
    if rec["termination"]["reason"] is None:
        rec["termination"] = {"reason": "completed", "detail": None}
    if rec["final_answer"] is None:
        for m in reversed(messages):
            if m.get("role") == "assistant" and m.get("content"):
                rec["final_answer"] = m["content"]
                break
    return rec
