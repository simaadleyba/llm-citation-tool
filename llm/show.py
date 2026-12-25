"""What a pipeline can send to the screen.

A pipeline is a function that yields these, in order:

    yield working("Asking Claude")                  what is happening right now
    yield step("Asked Claude", "with web search")   a finished step, shown in the Kitchen
    yield answer(...)                               the answer, always last

A step can hold any number of blocks: text, prompt, compare, table, items, formula.
"""


def working(text):
    return {"working": text}


def step(title, note="", by="Magpie", blocks=()):
    return {"step": {"title": title, "note": note, "by": by, "blocks": list(blocks)}}


def answer(*, text, sources, groups, verdict, prompts, group, score=None, bars=(), note="",
           language="en", also=None, score2=None):
    """The finished answer.

    text      markdown with [[2.1]] markers (source 2, page 1), from number_citations()
    sources   from number_citations(), each with these added:
                name, about (one line), group (an id from groups), flag (optional warning)
    groups    [{"id", "label", "color"}], the columns of the chart, in order
    verdict   the short summary, e.g. "Leans left"; group is the group id that colors it
    prompts   what was sent: [{"label", "lines": [line(...), ...]}]
    score     optional {"value", "low", "high", "low_label", "high_label", "note"}
    score2    optional second score, for sources on another scale
    bars      optional [{"label", "value", "total"}]
    also      optional second answer to compare with: {"label", "other_label", "answer"}
    """
    return {"answer": {"text": text, "sources": sources, "groups": groups, "verdict": verdict,
                       "group": group, "prompts": prompts, "score": score, "score2": score2, "bars": list(bars),
                       "note": note, "language": language, "also": also}}


# ---- blocks for a step ----

def text(value):
    return {"type": "text", "text": value}


def line(value, why="Original question", color=None):
    """One line of a prompt. color highlights it: red, green, yellow or blue."""
    return {"text": value, "why": why, "color": color}


def prompt(lines, label=""):
    return {"type": "prompt", "label": label, "lines": lines}


def compare(left_label, left, right_label, right, highlight="words"):
    """Two texts side by side. highlight: 'words' marks new words, 'all' the whole right side."""
    return {"type": "compare", "left": {"label": left_label, "text": left},
            "right": {"label": right_label, "text": right}, "highlight": highlight}


def table(head, rows):
    """A cell is text, or {"text", "color"} for a colored square in front of it."""
    return {"type": "table", "head": head, "rows": rows}


def items(values, label=""):
    return {"type": "items", "label": label, "items": list(values)}


def formula(value, result):
    return {"type": "formula", "text": value, "result": result}


def prompt_text(lines):
    """The prompt as the model gets it."""
    return "\n".join(x["text"] for x in lines)
