"""Objections: a user says why a source should not be used, and gets a decision with a reason.

Excluding a source works at once and needs no reason. An objection goes further: it is saved, reviewed,
and an accepted one is shown to whoever meets the same source again. The review has two steps:

    1. rules in political/ and medical/ (their review() function) decide what our own data can settle
    2. everything else waits for a person, who can also overrule the rules, always with a reason

The review is simulated: the "person" is someone from our own team, so it is not independent.
Everything is saved in data/objections.json on this computer, and nowhere else.
"""

import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

FILE = Path(__file__).parent / "data" / "objections.json"
DECISIONS = {"accepted": "Accepted", "partly": "Partly accepted", "rejected": "Rejected", "waiting": "Waiting for a person"}
_lock = threading.Lock()


def load():
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []


def _save(items):
    FILE.parent.mkdir(exist_ok=True)
    new = FILE.with_suffix(".tmp")
    new.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(new, FILE)  # never leaves a half-written file


def handle(request, pipelines):
    """One request of the screen. Returns the whole list, newest first."""
    with _lock:
        items = load()
        {"add": add, "outcome": outcome, "decide": decide, "remove": remove}[request["action"]](items, request, pipelines)
        _save(items)
        return items


def add(items, r, pipelines):
    """r: kind, question, model, source, reason, note, answer {"text", "sources": [{"id", "name", "group", "pages"}]}"""
    pipeline = pipelines[r["kind"]]
    source, reason, question = str(r["source"]), str(r["reason"]), str(r["question"]).strip()
    if reason not in pipeline.FLAG_REASONS:
        raise ValueError("Choose a reason first.")
    same = pipeline.same_outlet(source)
    if any(o["source"] in same and o["question"] == question and o["kind"] == r["kind"] for o in items):
        raise ValueError("You already objected to this source for this question.")
    before = _answer(r["answer"])
    if not any(s["id"] in same for s in before["sources"]):
        raise ValueError("This answer does not use that source.")
    decision, why = pipeline.review(source, reason, before["sources"])
    items.insert(0, {
        "id": uuid.uuid4().hex[:12], "time": _now(), "kind": r["kind"], "question": question, "model": str(r["model"]),
        "source": source, "outlet": same[0], "name": pipeline.name_of(source), "reason": reason,
        "note": str(r.get("note") or "").strip()[:500], "before": before, "after": None,
        "decisions": [{"decision": decision, "why": why, "by": "rules", "time": _now()}]})


def outcome(items, r, pipelines):
    """The question was asked again without these sources: what did the objection change?"""
    after = _answer(r["answer"])
    for o in items:
        if o["kind"] == r["kind"] and o["question"] == str(r["question"]).strip():
            same = pipelines[o["kind"]].same_outlet(o["source"])
            if o["source"] in r["exclude"]:
                old = {s["name"] for s in o["before"]["sources"]}
                o["after"] = {**after, "model": str(r["model"]), "time": _now(),
                              "gone": not any(s["id"] in same for s in after["sources"]),
                              "new": list(dict.fromkeys(s["name"] for s in after["sources"] if s["name"] not in old))}


def decide(items, r, pipelines):
    """A person decides. The earlier decisions stay visible."""
    why = str(r.get("why") or "").strip()[:500]
    if r["decision"] not in ("accepted", "partly", "rejected") or not why:
        raise ValueError("Choose a decision and write the reason for it.")
    o = next((o for o in items if o["id"] == r["id"]), None)
    if not o:
        raise ValueError("This objection does not exist any more.")
    o["decisions"].append({"decision": r["decision"], "why": why, "by": "person", "time": _now()})


def remove(items, r, pipelines):
    items[:] = [o for o in items if o["id"] != r["id"]]


def _answer(a):
    """What we keep of an answer. The pages are for the person who compares it with the source."""
    return {"text": str(a["text"]), "sources": [
        {**{k: str(s[k]) for k in ("id", "name", "group")},
         "pages": [{"url": str(p["url"]), "title": str(p.get("title") or "")} for p in s.get("pages", [])]} for s in a["sources"]]}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
