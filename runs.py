"""The run log: every question the app answers becomes one line in data/runs.jsonl.

A line holds everything about one answer: the question, the rules, each prompt and what the model wrote back,
the Kitchen steps, the sources, and the final answer. Asking the same question again adds a new line. It points
to the line before it with "rerun_of", and says what the user changed ("contest") and what that did ("changes").

The file stays on this computer, because it holds whatever was asked. Copy single lines out of it to share them.

    import runs; runs.load()                   all lines, oldest first
    python runs.py                             lists them with their ids
    python runs.py samples/political ID ID     copies these (and the runs they repeat) to a .jsonl and a .csv
"""

import csv
import json
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import objections
from llm.models import MODELS

FILE = Path(__file__).parent / "data" / "runs.jsonl"
RULES = ("exclude", "prefer")
_lock = threading.Lock()


def load():
    if not FILE.exists():
        return []
    out = []
    with open(FILE, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            try:
                out += [json.loads(line)] if line.strip() else []
            except ValueError:  # half-written, for example after a power cut. It must not cost us the others
                print(f"Skipped line {n} of {FILE.name}: it is damaged")
    return out


def record(request, events):
    """Passes the events of one question on to the screen, and saves them as one line at the end."""
    run = {"id": uuid.uuid4().hex[:12], "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "status": "stopped", "kind": None, "language": None, "model": request.get("model"),
           "model_id": MODELS.get(request.get("model"), {}).get("id"), "question": str(request.get("question", "")).strip(),
           "rerun_of": request.get("rerun_of"), "contest": None, "changes": None, "rules": {},
           "history": request.get("history", [])[-2:], "calls": [], "steps": [], "answer": None}
    start = time.time()
    try:
        yield {"run": run["id"]}
        for event in events:
            if "calls" in event:  # only for the log
                run["calls"] += event["calls"]
                continue
            if "kind" in event:
                run["kind"], run["language"] = event["kind"], event["language"]
            if "step" in event:
                run["steps"].append(event["step"])
            if "answer" in event:
                run["answer"], run["status"] = event["answer"], "answered"
            yield event
    except Exception as error:
        run["status"], run["error"] = "failed", f"{type(error).__name__}: {error}"
        raise
    finally:  # also when the user pressed stop
        run["seconds"] = round(time.time() - start, 1)
        try:
            _finish(run, request)
        except Exception as problem:  # a full disk must not cost the user the answer
            print("Could not save this run:", problem)


def _finish(run, request):
    run["rules"] = {k: v for k, v in request.get("options", {}).get(run["kind"], {}).items() if v}
    with _lock:
        before = next((r for r in load() if r["id"] == run["rerun_of"]), None) if run["rerun_of"] else None
        if before:
            run["contest"] = contest(before, run, request.get("reasons") or {})
            if before["answer"] and run["answer"]:
                run["changes"] = changes(before["answer"], run["answer"])
        FILE.parent.mkdir(exist_ok=True)
        with open(FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(run, ensure_ascii=False) + "\n")


def contest(before, run, reasons):
    """What the user changed before asking again, or None if it was only repeated."""
    old, new, out = before["rules"], run["rules"], {}
    for rule in RULES:
        added = [d for d in new.get(rule, []) if d not in old.get(rule, [])]
        removed = [d for d in old.get(rule, []) if d not in new.get(rule, [])]
        if added or removed:
            out[rule] = {"added": added, "removed": removed}
    for rule in sorted((set(old) | set(new)) - set(RULES)):
        if old.get(rule) != new.get(rule):
            out[rule] = {"before": old.get(rule), "after": new.get(rule)}
    if not out:
        return None
    excluded = out.get("exclude", {}).get("added", [])
    return {"changed": out, "reasons": {d: str(w) for d, w in reasons.items() if d in excluded and w},
            "objections": [{k: o[k] for k in ("id", "source", "reason", "note", "decisions")} for o in objections.load()
                           if o["kind"] == run["kind"] and o["question"] == run["question"] and o["source"] in new.get("exclude", [])]}


def changes(a, b):
    old, new = [{s["name"]: s["id"] for s in x["sources"]} for x in (a, b)]  # by name: an outlet can have two addresses
    return {"kept": [d for n, d in new.items() if n in old], "gone": [d for n, d in old.items() if n not in new],
            "new": [d for n, d in new.items() if n not in old], "verdict": [a["verdict"], b["verdict"]]}


# ---- sharing some of them ----

def export(path, ids):
    """Writes path.jsonl with everything, and path.csv with one readable row for each run."""
    runs = {r["id"]: r for r in load()}
    unknown = [i for i in ids if i not in runs]
    if unknown:
        raise SystemExit(f"No run with id {', '.join(unknown)}")
    wanted = set(ids) | {runs[i]["rerun_of"] for i in ids if runs[i]["rerun_of"] in runs}
    chosen = sorted((r for r in runs.values() if r["id"] in wanted),
                    key=lambda r: (r["model"], r["question"], bool(r["rerun_of"]), r["time"]))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(f"{path}.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in chosen)
    rows = [row(r) for r in chosen]
    with open(f"{path}.csv", "w", encoding="utf-8-sig", newline="") as f:  # with a BOM, so Excel shows every letter
        table = csv.DictWriter(f, list(dict.fromkeys(k for r in rows for k in r)))
        table.writeheader()
        table.writerows(rows)
    return chosen


def row(r):
    a, c, d = r["answer"] or {}, r["contest"] or {}, r["changes"] or {}
    sources, objections_ = a.get("sources", []), c.get("objections", [])
    return {"id": r["id"], "rerun_of": r["rerun_of"] or "", "time": r["time"], "model": MODELS[r["model"]]["name"],
            "question": r["question"], "contest": described(c), "reason": "; ".join(c.get("reasons", {}).values()),
            "decision": "; ".join(o["decisions"][-1]["decision"] for o in objections_),
            "decision_why": "; ".join(o["decisions"][-1]["why"] for o in objections_),
            "verdict": a.get("verdict", ""), "score": round(a["score"]["value"], 2) if a.get("score") else "",
            **{g["id"]: sum(s["group"] == g["id"] for s in sources) for g in a.get("groups", [])},
            "sources": ", ".join(s["id"] for s in sources), "kept": ", ".join(d.get("kept", [])),
            "gone": ", ".join(d.get("gone", [])), "new": ", ".join(d.get("new", [])),
            "tries": sum(x["job"] in ("answer", "second try") for x in r["calls"]), "seconds": r["seconds"],
            "note": a.get("note", ""), "prompt": r["calls"][0]["prompt"] if r["calls"] else "", "answer": a.get("text", "")}


def described(contest_):
    """{"exclude": {"added": ["npr.org"]}} -> "exclude npr.org" """
    out = []
    for rule, x in contest_.get("changed", {}).items():
        if rule in RULES:
            out += [f"{rule} {', '.join(x['added'])}"] * bool(x["added"]) + [f"undo {rule} {', '.join(x['removed'])}"] * bool(x["removed"])
        else:
            out.append(f"{rule}: {x['after'] or 'off'}")
    return "; ".join(out)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        print(len(export(sys.argv[1], sys.argv[2:])), "runs saved")
    else:
        for r in load():
            print(r["id"], r["time"][:16], r["model"], "|", r["question"][:60], "|", described(r["contest"] or {}) or "first")
