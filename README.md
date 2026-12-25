# LLM citation tool

A chat that shows where every answer comes from. Ask a question, and it asks one of four models
(GPT, Claude, Qwen, DeepSeek) with web search on, collects the sources, and shows what we know about them.

- **Political questions:** which way the sources lean (left, center, right).
- **Medical questions:** whether each source supports the claim it is cited for. *This part is a starter.*

Built for CS540 by Group 6.

## Start it

You need Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then add at least one API key to .env
python app.py
```

It opens http://localhost:8000. Models without a key are switched off in the menu.
A DeepSeek key is the cheapest way to start, at about 1 cent per question. The other models cost about
6 to 8 cents. An answer usually takes 15 to 70 seconds.

## What is where

```
app.py         a small local server. The browser never sees the API keys.
ui/            the screen (one file, no build step)
llm/           shared by both parts
  models.py      ask() one of the four models, quick() for small jobs
  citations.py   turns links in an answer into numbered sources
  rules.py       makes an answer follow the excluded and preferred sources
  small_jobs.py  question type (political or medical) and translation
  show.py        what a pipeline can send to the screen
political/     pipeline.py + outlets.csv, the leaning database
medical/       pipeline.py + sources.csv, the starter
objections.py  saves objections to a source, and reviews them
tests/         quick checks that call no model: python -m unittest
```

**Working on the medical part?** Read [medical/README.md](medical/README.md). You only need that folder.

**Changing the leaning database?** Read [political/README.md](political/README.md).

## How a question travels

1. `app.py` asks the small model whether the question is political or medical, and in which language.
2. It calls `run(question, model, options)` in `political/pipeline.py` or `medical/pipeline.py`.
3. `run` yields steps while it works, and the answer at the end. The screen draws both.

The screen knows nothing about politics or medicine. Groups, colors, switches and buttons all come from
the two pipeline files, so you can change them without touching `ui/`.

## Source rules

Users can exclude or prefer sources, or allow only rated ones. `llm/rules.py` makes both parts follow this:

1. The rule is written into the prompt. GPT and Claude also get it as a filter on the search itself.
2. The answer is checked. If a ruled-out source came back, the model sees the parts that relied on it
   and is asked once more.
3. If it is still there, the small model looks for the same fact in another source, for up to 6 claims.
   It gets a neutral question, not the claim.

The answer never shows a ruled-out source. What relied on it is rewritten from the other source, or replaced by a
short remark that it could not be confirmed. The kitchen shows what was replaced and why.

Excluding one address of an outlet in `political/outlets.csv` excludes all of them (bbc.com and bbc.co.uk).

## Objections

Excluding a source works at once and needs no reason. A user who also picks a reason can send it as an objection:

1. It is saved with the question, the answer and the reason in `data/objections.json`. Git ignores this file.
2. `review()` in the political or medical `pipeline.py` accepts, partly accepts or rejects it, with a reason, if our
   data can settle it. For example, "one-sided" is rejected for an outlet rated center, and only partly accepted if
   the outlet was the only one from its side.
3. Everything else waits for a person. Settings > Objections groups all objections by source. There a person decides,
   or overrules the rules, and has to write why.

The user sees the decision next to the source, and whether the new answer still uses it. An accepted objection is
also shown when the same source appears under another question. A rejected one does not undo the user's own exclusion.

The review is simulated. The person is one of us, so it is not independent.

## Good to know

- Chats are saved in your browser only. Objections are saved in `data/` on your computer.
- The server listens on your own computer only. Do not put it online: anyone could spend your API credit.
- The kitchen (Settings > Kitchen) shows every step behind an answer. It is the best place to look when
  something seems off.
- The earlier experiment (question set, repeated runs, cost tests) is on the `evaluation` branch.
