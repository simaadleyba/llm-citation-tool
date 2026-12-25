# Medical part: a starter

This already runs. Asking the models, "Ask like a doctor", English and Turkish, excluding sources, and the
comparison all work. What is missing is **your** part: checking the sources. Until then every source is
gray and says "Not checked".

## What to fill in

Open `pipeline.py` and find the three functions marked `TODO`:

| Function | Question it answers | Return |
| --- | --- | --- |
| `check_citation(claim_text, page)` | Does the page support what the answer says? | `("supported", "the exact sentence")`, or `partly`, `unsupported`, `unchecked` |
| `credibility(domain)` | Is this a trustworthy institution? | `"high"`, `"medium"`, `"low"` or `None` |
| `is_readable(page, language)` | Is it free, and in the user's language? | `True`, `False` or `None` |

For example, a very rough first version of the first one:

```python
def check_citation(claim_text, page):
    reply = quick(f"Does this quote support the answer? Reply supported, partly or unsupported.\n\n"
                  f"Quote: {page['quote']}\n\nAnswer: {claim_text}") if page["quote"] else "unchecked"
    return next((g for g in ("unsupported", "partly", "supported") if g in reply.lower()), "unchecked"), page["quote"]
```

`page` has a `url`, a `title` and sometimes a `quote`. Claude sends quotes, and the other models do not, so
for them you need to open the page and find the sentence yourself. `claim_text` is the whole answer.
`[[2.1]]` in it means source 2, page 1.

`sources.csv` is the list behind the dropdown in Settings. Fill in its `credibility` column with `high`,
`medium` or `low`, and `credibility()` already reads it. The current rows are examples.

Then run `python app.py`, ask something medical, and the chart, the bars and the quotes fill up.

## Already have your own pipeline?

Keep it, and replace `run()`. It takes the question and yields these, in this order:

```python
from llm import show

def run(question, model, options):
    yield show.working("Asking the model")                  # what is happening now
    ...
    yield show.step("Asked the model", "with web search")   # a finished step, for the kitchen
    ...
    yield show.answer(text=..., sources=..., groups=GROUPS, verdict="Mostly supported",
                      group="supported", prompts=[{"label": "", "lines": [show.line(question)]}])
```

`llm/show.py` explains every field and everything a step can show: text, prompts with highlights, two
texts side by side, tables, lists and formulas.

`options` holds what the user switched on: `exclude`, `prefer`, `only_preferred`, `history`,
`question_language`, plus one entry for each switch in `SETTINGS`.

To keep the source rules and the run log working in your own `run()`, two things must stay:

- Ask the model with `rules.ask_with_rules()` from `llm/rules.py`. It checks that excluded sources are really gone.
- `yield {"calls": ...}` once, with the `calls` it returns. This saves the prompts and raw replies in `data/runs.jsonl`,
  which you need for `samples/medical` and your notebook (see [samples/README.md](../samples/README.md)).

The current `run()` does both, so copy those lines.

## Changing the screen from here

- `GROUPS`: the columns of the chart. Colors: green, lime, pink, gray, blue, yellow, red.
- `SETTINGS`: the switches on the Medical settings page.
- `ACTIONS`: the buttons under an answer that ask again and compare.

Restart `python app.py` after a change, and run `python -m unittest` before you share it.
