"""The four models, and how to ask them.

    ask("claude", "Do tariffs raise prices?")   one question, with web search
    quick("Translate to Turkish: ...")          a small job without web search

Two API formats cover all four: OpenAI and Qwen share one, Claude and DeepSeek the other.
"""

import os
import re

import anthropic
import openai

MODELS = {
    "gpt": {"name": "GPT-6.2 Sol", "provider": "OpenAI", "id": "gpt-6.2-sol", "format": "openai",
            "key": "OPENAI_API_KEY", "url": None, "can_filter": True},
    "claude": {"name": "Claude Sonnet 5.5", "provider": "Anthropic", "id": "claude-sonnet-5-5",
               "format": "anthropic", "key": "ANTHROPIC_API_KEY", "url": None, "can_filter": True},
    "qwen": {"name": "Qwen4 Max", "provider": "Alibaba", "id": "qwen4-max", "format": "openai",
             "key": "DASHSCOPE_API_KEY", "can_filter": False,
             "url": "https://ap-southeast-1.maas.qwencloudapi.com/compatible-mode/v1"},
    "deepseek": {"name": "DeepSeek V4.1 Flash", "provider": "DeepSeek", "id": "deepseek-flash",
                 "format": "anthropic", "key": "DEEPSEEK_API_KEY", "can_filter": False,
                 "url": "https://api.deepseek.com/anthropic"},
}
SMALL = "deepseek"  # does the small jobs: question type, translating, rewriting
MAX_SEARCHES = 5
TIMEOUT = 240  # seconds

_clients = {}


def ready(model):
    """True if .env has a key for this model."""
    return bool(os.environ.get(MODELS[model]["key"]))


def small_model():
    """SMALL if its key is set, otherwise any model that has one."""
    for model in [SMALL, *MODELS]:
        if ready(model):
            return model
    raise RuntimeError("No API key found. Copy .env.example to .env and add at least one key.")


def ask(model, prompt, history=(), allow=None, block=None):
    """Ask one question with web search on.

    history       earlier [{"question", "answer"}] of the same chat
    allow, block  domains to search only / never. Only models with can_filter enforce this
                  inside the search, so check the sources of the others yourself.

    Returns {"text", "searches", "citations": [{"url", "title", "quote"}], "titles": {url: title}}.
    """
    m = MODELS[model]
    allow, block = (allow, None) if allow else (None, block)  # Claude accepts only one of the two
    if not m["can_filter"]:
        allow = block = None
    messages = []
    for turn in history:
        messages += [{"role": "user", "content": turn["question"]},
                     {"role": "assistant", "content": turn["answer"]}]
    messages.append({"role": "user", "content": prompt})
    run = _ask_openai if m["format"] == "openai" else _ask_anthropic
    return run(model, messages, allow, block)


def quick(prompt):
    """One small job without web search. Returns plain text."""
    model = small_model()
    m, client = MODELS[model], _client(model)
    if m["format"] == "openai":
        return (client.responses.create(model=m["id"], input=prompt).output_text or "").strip()
    extra = {"thinking": {"type": "disabled"}} if model == "deepseek" else {}
    reply = client.messages.create(model=m["id"], max_tokens=1000, **extra,
                                   messages=[{"role": "user", "content": prompt}])
    return "".join(b.text for b in reply.content if b.type == "text").strip()


def _client(model):
    if model not in _clients:
        m = MODELS[model]
        if not ready(model):
            raise RuntimeError(f"{m['name']} needs {m['key']} in your .env file.")
        library = openai.OpenAI if m["format"] == "openai" else anthropic.Anthropic
        _clients[model] = library(api_key=os.environ[m["key"]], base_url=m["url"],
                                  timeout=TIMEOUT, max_retries=2)
    return _clients[model]


# ---- OpenAI and Qwen ----

def _ask_openai(model, messages, allow, block):
    tool = {"type": "web_search"}
    if allow or block:
        tool["filters"] = {"allowed_domains": allow} if allow else {"blocked_domains": block}
    request = {"model": MODELS[model]["id"], "input": messages, "tools": [tool]}
    if model == "gpt":
        request["include"] = ["web_search_call.action.sources"]
    reply = _client(model).responses.create(**request).model_dump(mode="json")

    out = {"text": "", "searches": [], "citations": [], "titles": {}}
    for item in reply.get("output") or []:
        if "search" in (item.get("type") or ""):
            action = item.get("action") or {}
            out["searches"] += action.get("queries") or [action.get("query")]
            _collect_titles(item, out["titles"])
        elif item.get("type") == "message":
            for part in item.get("content") or []:
                out["text"] += part.get("text") or ""
                out["citations"] += [_citation(a) for a in part.get("annotations") or [] if a.get("url")]
    return _finish(out)


# ---- Claude and DeepSeek ----

def _ask_anthropic(model, messages, allow, block):
    tool = {"type": "web_search_20250305", "name": "web_search", "max_uses": MAX_SEARCHES}
    if allow or block:
        tool["allowed_domains" if allow else "blocked_domains"] = list(allow or block)
    client, replies = _client(model), []
    while len(replies) < 6:
        try:
            reply = client.messages.create(model=MODELS[model]["id"], max_tokens=6000,
                                           messages=messages, tools=[tool]).model_dump(mode="json")
        except anthropic.BadRequestError as error:
            # Some sites refuse Anthropic's crawler, and one of them fails the whole request.
            refused = [d for d in allow or [] if re.search(rf"['\"]{re.escape(d)}['\"]", str(error))]
            left = [d for d in allow or [] if d not in refused]
            if not refused or not left:
                raise
            allow = tool["allowed_domains"] = left
            continue
        replies.append(reply)
        if reply.get("stop_reason") != "pause_turn":
            break
        messages = messages + [{"role": "assistant", "content": reply["content"]}]

    out, searched = {"text": "", "searches": [], "citations": [], "titles": {}}, False
    for block_ in (b for r in replies for b in r.get("content") or []):
        kind = block_.get("type")
        if kind == "text":
            if searched and out["text"] and not out["text"].endswith("\n"):
                # text before a search is only "let me look that up", unless it already cites something
                out["text"] = out["text"] + "\n\n" if len(out["text"]) > 250 or "](" in out["text"] else ""
            searched = False
            out["text"] += block_.get("text") or ""
            out["citations"] += [_citation(c) for c in block_.get("citations") or [] if c.get("url")]
        elif kind == "server_tool_use":
            searched = True
            out["searches"].append((block_.get("input") or {}).get("query"))
        elif kind == "web_search_tool_result":
            _collect_titles(block_.get("content"), out["titles"])
    return _finish(out)


# ---- helpers ----

def _citation(c):
    return {"url": c["url"], "title": c.get("title") or "", "quote": c.get("cited_text") or ""}


def _collect_titles(item, titles):
    """Every url with a title, however deep it is nested in a search result."""
    if isinstance(item, dict):
        if isinstance(item.get("url"), str) and item.get("title"):
            titles[item["url"]] = item["title"]
        item = list(item.values())
    if isinstance(item, list):
        for value in item:
            _collect_titles(value, titles)


def _finish(out):
    out["searches"] = list(dict.fromkeys(q for q in out["searches"] if q))
    if not out["text"].strip():
        raise RuntimeError("The model searched but did not write an answer. Please try again.")
    return out
