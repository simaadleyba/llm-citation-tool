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
  small_jobs.py  question type (political or medical) and translation
  show.py        what a pipeline can send to the screen
political/     pipeline.py + outlets.csv, the leaning database
medical/       pipeline.py + sources.csv, the starter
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

Users can exclude or prefer sources, or allow only rated ones. A rule is applied up to three times:

1. It is written into the prompt.
2. GPT and Claude also get it as a filter on the search itself. Qwen and DeepSeek have no such filter here.
3. The answer is checked. If Qwen or DeepSeek broke a rule in a political question, we ask once more. Any citation
   that still breaks a rule is removed, and the answer says so.

## Good to know

- Chats are saved in your browser only.
- The server listens on your own computer only. Do not put it online: anyone could spend your API credit.
- The kitchen (Settings > Kitchen) shows every step behind an answer. It is the best place to look when
  something seems off.
- The earlier experiment (question set, repeated runs, cost tests) is on the `evaluation` branch.
