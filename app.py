"""Starts the app:  python app.py   then open http://localhost:8000

The browser never sees the API keys. It asks this small server, which runs political/ or medical/
and sends the steps back one by one, one JSON object per line.
"""

import json
import os
import sys
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

import objections
import runs
from llm import show
from llm.models import MODELS, ready, small_model
from llm.small_jobs import LANGUAGES, classify
from medical import pipeline as medical
from political import pipeline as political

ROOT = Path(__file__).parent
PIPELINES = {"political": political, "medical": medical}
PORT = int(os.environ.get("PORT", 8000))


def config():
    """Everything the screen needs to draw the menus and settings."""
    return {"models": [{"id": k, "name": m["name"], "provider": m["provider"], "ready": ready(k)}
                       for k, m in MODELS.items()],
            "languages": LANGUAGES, "decisions": objections.DECISIONS,
            "kinds": {kind: {"settings": p.SETTINGS, "actions": p.ACTIONS, "groups": p.GROUPS,
                             "flag_reasons": p.FLAG_REASONS, "sources": p.known_sources()}
                      for kind, p in PIPELINES.items()}}


def respond(request):
    """Yields the steps and the answer to one question."""
    question, model = str(request["question"]).strip(), request["model"]
    if not question or model not in MODELS:
        raise ValueError("Type a question and pick a model.")
    yield show.working("Deciding the question type")
    kind, language, prompt, reply = classify(question, request.get("last_kind"))
    if request.get("kind") in PIPELINES:  # asked again, or the user corrected the type
        kind, same = request["kind"], request.get("same_question")
        yield show.step("Decided the question type", kind.capitalize(), "Magpie" if same else "You", [show.text(
            "This is the same question again, so the type stays the same." if same
            else f"You chose {kind}, so the model's own guess was ignored.")])
    else:
        yield show.step("Decided the question type", kind.capitalize(), MODELS[small_model()]["name"],
                        [show.compare("Sent to the model", prompt, "It answered", reply, highlight="none")])
    yield {"kind": kind, "language": language}
    options = {**request.get("options", {}).get(kind, {}), "question_language": language,
               "history": request.get("history", [])[-2:]}
    yield from PIPELINES[kind].run(question, model, options)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            self.send(200, "text/html; charset=utf-8", (ROOT / "ui" / "index.html").read_bytes())
        elif path == "/api/config":
            self.send(200, "application/json", json.dumps(config()).encode())
        elif path == "/api/objections" and self.is_local():
            self.send(200, "application/json", json.dumps(objections.load()).encode())
        else:
            self.send(404, "text/plain", b"Not found")

    def is_local(self):
        return self.headers.get("Host", "").split(":")[0] in ("localhost", "127.0.0.1")

    def do_POST(self):
        # Only our own page may ask: other websites must not be able to spend your credit.
        origin = self.headers.get("Origin")
        if self.path not in ("/api/ask", "/api/objections") or not self.is_local() \
                or (origin and urlsplit(origin).netloc != self.headers.get("Host")) \
                or "application/json" not in self.headers.get("Content-Type", ""):
            return self.send(403, "text/plain", b"Not allowed")
        request = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        if self.path == "/api/objections":
            return self.objection(request)
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            for event in runs.record(request, respond(request)):
                self.wfile.write(json.dumps(event, ensure_ascii=False).encode() + b"\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass  # the page was closed or the question was stopped
        except Exception as error:  # show it in the chat instead of failing silently
            traceback.print_exc()
            self.wfile.write(json.dumps({"error": explain(error)}).encode() + b"\n")

    def objection(self, request):
        try:
            status, body = 200, objections.handle(request, PIPELINES)
        except ValueError as error:
            status, body = 400, {"error": str(error)}
        except (KeyError, TypeError):
            status, body = 400, {"error": "This objection is incomplete."}
        self.send(status, "application/json", json.dumps(body).encode())

    def send(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def explain(error):
    """A message for the user. Details stay in the terminal."""
    if isinstance(error, (ValueError, RuntimeError)):
        return str(error)
    status = getattr(error, "status_code", None)
    if status in (401, 403):
        return "The provider refused the API key. Check it in your .env file."
    if status == 402:
        return "This provider account has no credit left."
    if status == 429:
        return "Too many requests, or no credit left at this provider. Wait a moment or pick another model."
    if "timeout" in type(error).__name__.lower():
        return "The model took too long to answer. Please try again."
    return f"The model could not answer ({type(error).__name__}). The terminal shows the details."


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    missing = [m["key"] for k, m in MODELS.items() if not ready(k)]
    if missing:
        print("No key for:", ", ".join(missing), "(these models are switched off)")
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is in use. Try: PORT=8001 python app.py")
    print(f"Open http://localhost:{PORT}   (Ctrl+C to stop)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(f"http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped")
