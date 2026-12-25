"""Medical questions: does each source support the claim it is cited for?

This is a STARTER. Asking the model, rewriting like a doctor and translating already work.
The three functions marked TODO only return "not checked yet", so the screen shows gray.
Fill them in and the chart, the bars and the Kitchen fill up by themselves.
"""

import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from llm import rules, show
from llm.citations import quote_link
from llm.models import MODELS, quick, small_model
from llm.small_jobs import LANGUAGES, translate

GROUPS = [{"id": "supported", "label": "Supported", "color": "green"},
          {"id": "partly", "label": "Partly", "color": "lime"},
          {"id": "unsupported", "label": "Unsupported", "color": "pink"},
          {"id": "unchecked", "label": "Not checked", "color": "gray"}]
CREDIBILITY = {"high": "High credibility", "medium": "Medium credibility", "low": "Low credibility"}

# Switches on the Medical settings page. An "on" switch arrives in options[id].
SETTINGS = [{"id": "expert", "title": "Ask like a doctor", "short": "Like a doctor", "in_chat": True,
             "text": "Rewrite my question in clinical terms in the background, and keep the answer easy to read."},
            {"id": "both_languages", "title": "Ask in English and Turkish", "short": "Both languages",
             "text": "Translate my question and search in both languages."}]
# Buttons under an answer. They ask again with these options and then compare the two answers.
# "setting" is the switch above that the "Always do this" button turns on.
ACTIONS = [{"id": "language", "options": {"other_language": True}, "setting": "both_languages",
            "label": {"en": "Ask in Turkish and compare", "tr": "Ask in English and compare"},
            "always": "Always ask in both languages"},
           {"id": "expert", "options": {"expert": True}, "setting": "expert",
            "label": "Ask like a doctor and compare", "always": "Always ask like a doctor",
            "compare": ["Your wording", "Doctor's wording"]}]
FLAG_REASONS = ["Unreliable", "Outdated", "Misquoted"]

with open(Path(__file__).with_name("sources.csv"), encoding="utf-8", newline="") as f:
    SOURCES = {row["domain"]: row for row in csv.DictReader(f)}


# ---- TODO: your part ----

def check_citation(claim_text, page):
    """TODO. Does this page support what the answer says?

    claim_text is the whole answer with its [[1.1]] markers. page has "url", "title" and "quote".
    Return (group, quote): a group id from GROUPS, and the exact sentence on the page ("" if none).
    Claude already returns a quote for many pages, so page["quote"] may be filled in.
    """
    return "unchecked", page["quote"]


def credibility(domain):
    """TODO. Return "high", "medium", "low", or None if you don't know. Reads sources.csv for now."""
    return SOURCES.get(domain, {}).get("credibility") or None


def is_readable(page, language):
    """TODO. True if the page is free to read and in the user's language, False if not, None if unknown."""
    return None


# ---- already working ----

def known_sources():
    """The list behind the "choose a source" dropdown."""
    return [{"id": d, "name": r["name"], "group": r["type"], "about": CREDIBILITY.get(r["credibility"], "")}
            for d, r in SOURCES.items()]


def name_of(domain):
    return SOURCES.get(domain, {}).get("name") or domain


def same_outlet(domain):
    """Every address of this source. We list only one for each so far."""
    return [domain]


def review(domain, reason, sources):
    """The first step of the review of an objection (see objections.py). Returns (decision, why).

    Uses credibility(), so it decides more by itself once that is filled in.
    """
    level, name = credibility(domain), name_of(domain)
    if reason != "Unreliable":
        return "waiting", "Someone has to look at the page to judge this."
    if level == "high":
        return "rejected", f"{name} has a high credibility rating in our database."
    if level == "medium":
        return "partly", f"{name} has a medium credibility rating in our database."
    if level == "low":
        return "accepted", f"{name} has a low credibility rating in our database."
    return "waiting", f"We have no credibility rating for {name}, so a person has to judge this."


def as_doctor(question, language):
    return quick("Rewrite this health question the way a doctor would phrase it for a literature search. "
                 f"One question, in {LANGUAGES[language]}, with precise clinical terms, and nothing the user did "
                 f"not ask about. Reply with the question only.\n\n{question}")


def run(question, model, options):
    """Yields the steps and then the answer. See llm/show.py for what can be yielded."""
    name = MODELS[model]["name"]
    helper = lambda: MODELS[small_model()]["name"]  # the model that does the small jobs
    own = options.get("question_language", "en")
    other = "en" if own == "tr" else "tr"
    language = other if options.get("other_language") else own
    asked = question

    # 1. rewriting and translating
    if options.get("expert"):
        yield show.working("Rewriting it like a doctor")
        asked = as_doctor(question, own)
        yield show.step("Rewrote it like a doctor", "for searching only", helper(),
                        [show.compare("Your wording", question, "Doctor's wording", asked)])
    questions = {own: asked}
    if options.get("both_languages") or language != own:
        yield show.working(f"Translating to {LANGUAGES[other]}")
        questions[other] = translate(asked, other)
        yield show.step("Translated the question", f"{LANGUAGES[own]} to {LANGUAGES[other]}", helper(),
                        [show.compare(LANGUAGES[own], asked, LANGUAGES[other], questions[other], "all")])
        if not options.get("both_languages"):
            questions = {language: questions[language]}

    # 2. the prompt
    prompts = {l: build_prompt(q, question, l, options) for l, q in questions.items()}
    yield show.step("Prepared the prompt", f"{len(prompts[language]) - 1} lines added", blocks=[
        show.prompt(p, LANGUAGES[l] if len(prompts) > 1 else "") for l, p in prompts.items()])

    # 3. the model, once per language
    yield show.working(f"Asking {name}" + (" in both languages" if len(prompts) > 1 else ""))
    history, exclude = options.get("history", []), options.get("exclude", [])
    allow = options.get("prefer") if options.get("only_preferred") else None
    keep = lambda d: d not in exclude and (not allow or d in allow)
    ask = lambda l: rules.finish(rules.ask_with_rules(model, questions[l], prompts[l], history, keep, name_of,
                                                      allow=allow, block=exclude, language=l))
    with ThreadPoolExecutor() as pool:
        waiting = {l: pool.submit(ask, l) for l in prompts}
        replies = {l: w.result() for l, w in waiting.items()}
    yield show.step(f"Asked {name}{' twice' if len(replies) > 1 else ''}", "with web search", name, [
        show.items(r["searches"] or ["The model did not share its searches"],
                   f"It searched the web for{f' ({LANGUAGES[l]})' if len(replies) > 1 else ''}") for l, r in replies.items()])

    yield {"calls": [{**call, "language": l} for l, r in replies.items() for call in r["calls"]]}  # for the run log

    # 4. the sources and your checks
    answers = {}
    for l, reply in replies.items():
        text, sources = reply["text"], reply["sources"]
        for s in sources:
            level = credibility(s["id"])
            results = []
            for page in s["pages"]:
                group, page["quote"] = check_citation(text, page)
                page["link"], page["readable"] = quote_link(page), is_readable(page, l)
                results.append(group)
            s.update(name=name_of(s["id"]), group=worst(results), credible=level,
                     about=". ".join(x for x in [SOURCES.get(s["id"], {}).get("type", "Not in our database"),
                                                 CREDIBILITY.get(level, "Credibility not rated yet")] if x) + ".")
            if s["group"] == "unsupported":
                s["flag"] = "We found nothing on this page that supports the claim."
        answers[l] = (text, sources)
    text, sources = answers[language]
    colors = {g["id"]: g for g in GROUPS}
    everything = [s for _, group in answers.values() for s in group]
    yield show.step("Collected the sources", f"{len(everything)} outlets", blocks=[
        show.table(["Outlet", "Page"], [[s["name"], "\n".join(p["url"] for p in s["pages"])] for s in everything])])
    yield show.step("Checked every citation", "not connected yet" if all(s["group"] == "unchecked" for s in everything)
                    else f"{sum(s['group'] == 'unsupported' for s in everything)} flagged", blocks=[
        show.table(["Outlet", "Sentence found on the page", "Result"], [
            [s["name"], s["pages"][0]["quote"] or "–", {"text": colors[s["group"]]["label"], "color": colors[s["group"]]["color"]}]
            for s in everything])])

    wanted = [] if allow else options.get("prefer", [])
    if exclude or allow or wanted:
        for l, reply in replies.items():
            broken = reply["tries"][-1]
            rows = [[f"Do not use {name_of(d)}", "It came back, so we removed it" if d in broken else "Not used"] for d in exclude]
            if allow:
                extra = [d for d in broken if d not in exclude]
                rows.append(["Only preferred sources", f"Removed {', '.join(extra)}" if extra else "Followed"])
            yield rules.report(reply, rows + rules.prefer_rows(wanted, reply["sources"], name_of))

    # 5. the answer
    results = {l: finished(t, s, l, prompts[l], rules.note(replies[l], wanted, name_of)) for l, (t, s) in answers.items()}
    also = None
    if len(results) > 1:
        also = {"label": LANGUAGES[language], "other_label": LANGUAGES[other],
                "answer": show.answer(**results[other])["answer"]}
    yield show.step("Calculated the score", results[language]["verdict"], blocks=[
        show.text("(supported + partly × 0.5) ÷ checked sources. Sources that were not checked are left out.")])
    yield show.answer(**results[language], also=also)


def build_prompt(asked, original, language, options):
    first = show.line(asked) if asked == original else show.line(asked, "Rewritten or translated question", "blue")
    lines = [first, show.line("Cite your sources inline as links.", "Always added", "yellow"),
             show.line(f"Answer in {LANGUAGES[language]}, in plain language that a non-expert can follow.",
                       "Medical questions", "yellow")]
    names = lambda domains: ", ".join(f"{name_of(d)} ({d})" if name_of(d) != d else d for d in domains)
    if options.get("exclude"):
        lines.append(show.line(rules.exclude_line(names(options["exclude"])), "Your excluded sources", "red"))
    if options.get("prefer"):
        write = rules.only_line if options.get("only_preferred") else rules.prefer_line
        lines.append(show.line(write(names(options["prefer"])), "Your preferred sources", "green"))
    return lines


def worst(groups):
    """An outlet with several pages gets its weakest result."""
    for group in ["unsupported", "partly", "supported"]:
        if group in groups:
            return group
    return "unchecked"


def finished(text, sources, language, prompt, removed=""):
    count = {g["id"]: sum(s["group"] == g["id"] for s in sources) for g in GROUPS}
    checked = len(sources) - count["unchecked"]
    share = (count["supported"] + count["partly"] / 2) / checked if checked else 0
    if not checked:
        verdict, group = "Sources not checked yet", "unchecked"
    elif share >= 0.75:
        verdict, group = "Mostly supported", "supported"
    elif share >= 0.5:
        verdict, group = "Partly supported", "partly"
    else:
        verdict, group = "Weakly supported", "unsupported"
    readable = [all(p["readable"] for p in s["pages"]) for s in sources]
    bars = [{"label": "Credible source", "value": sum(s["credible"] == "high" for s in sources), "total": len(sources)},
            {"label": "Supports the claim", "value": count["supported"], "total": len(sources)},
            {"label": f"Free and in {LANGUAGES[language]}", "value": sum(readable), "total": len(sources)}]
    note = ("Bu genel bilgidir. Kendi durumunuz için doktorunuza veya eczacınıza danışın." if language == "tr"
            else "General information only. Ask a doctor or pharmacist about your own case.")
    note = f"{removed} {note}".strip()
    return {"text": text, "sources": sources, "groups": GROUPS, "verdict": verdict, "group": group, "note": note,
            "prompts": [{"label": "", "lines": prompt}], "bars": bars if checked else [], "language": language}
