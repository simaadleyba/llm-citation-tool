"""Political questions: which way do the sources lean?

Ask a model, look every source up in outlets.csv, and calculate the score.
"""

import csv
from pathlib import Path

from llm import rules, show
from llm.citations import quote_link
from llm.models import MODELS

GROUPS = [{"id": "left", "label": "Left", "color": "blue"},
          {"id": "center", "label": "Center", "color": "yellow"},
          {"id": "right", "label": "Right", "color": "red"},
          {"id": "unrated", "label": "Unrated", "color": "gray"}]
SIDE = {"left": -1, "center": 0, "right": 1}
LEANS_AT = 0.3   # a score this far from 0 is called leaning
MIN_RATED = 3    # fewer rated sources than this gives no verdict
ADFONTES_MIDDLE = 6  # Ad Fontes runs from -42 to +42 in seven steps, so the middle one is -6 to +6

# Switches on the Political settings page. An "on" switch arrives in options[id].
SETTINGS = [{"id": "only_rated", "title": "Rated sources only", "short": "Rated only", "in_chat": True,
             "text": "Only use outlets we have a leaning rating for."}]
# With "choices" it is a row of buttons instead, and options[id] is the chosen value. See lean below.
ACTIONS = []  # extra buttons under an answer; see medical/pipeline.py for examples
FLAG_REASONS = ["Unreliable", "One-sided", "Misquoted"]

with open(Path(__file__).with_name("outlets.csv"), encoding="utf-8", newline="") as f:
    OUTLETS = {row["domain"]: row for row in csv.DictReader(f)}


def usable():
    """The outlets for "rated only" and "one side only". French ones only fit French questions."""
    return [d for d in OUTLETS if group_of(d) != "unrated" and OUTLETS[d]["country"] != "FR"]


def group_of(domain):
    return OUTLETS.get(domain, {}).get("leaning") or "unrated"


def name_of(domain):
    return OUTLETS.get(domain, {}).get("name") or domain


def same_outlet(domain):
    """Every address of this outlet: bbc.com -> [bbc.com, bbc.co.uk]."""
    row = OUTLETS.get(domain)
    return [domain] + [d for d, r in OUTLETS.items() if row and r["name"] == row["name"] and d != domain]


def all_addresses(domains):
    return list(dict.fromkeys(x for d in domains for x in same_outlet(d)))


def about(domain):
    """The small line under a source."""
    row = OUTLETS.get(domain)
    if not row:
        return KIND_BY_ENDING.get(domain.rsplit(".", 1)[-1], "Not in our database")
    if not row["leaning"]:
        return row["type"]
    parts = []
    if row["allsides"]:
        parts.append(f"AllSides: {row['allsides']}" + (f" ({row['allsides_score']})" if row["allsides_score"] else ""))
    if row["adfontes_score"]:
        side = adfontes_side(row)
        parts.append(f"Ad Fontes: {side} ({row['adfontes_score']})")
        if row["allsides"] and side != row["leaning"]:
            parts.append("The two disagree")
    return ". ".join(parts or [f"Rated by {row['rated_by']}"]) + "."


KIND_BY_ENDING = {"gov": "Government", "mil": "Government", "edu": "Academic", "int": "Organization"}


def adfontes_side(row):
    score = float(row["adfontes_score"])
    return "left" if score < -ADFONTES_MIDDLE else "right" if score > ADFONTES_MIDDLE else "center"


def review(domain, reason, sources):
    """The first step of the review of an objection (see objections.py). Returns (decision, why).

    Only says what outlets.csv can settle. sources are those of the answer: [{"id", "name", "group"}].
    """
    row, group, name = OUTLETS.get(domain, {}), group_of(domain), name_of(domain)
    if reason == "Misquoted":
        return "waiting", "Someone has to compare the answer with the page."
    if row.get("type") == "State-controlled news":
        return "accepted", f"{name} is listed as state-controlled news in our database."
    if reason == "Unreliable":
        return "waiting", "Our database has leanings but no reliability ratings, so a person has to judge this."
    if group == "unrated":
        return "waiting", f"We have no leaning rating for {name}, so a person has to judge this."
    if group == "center":
        return "rejected", f"{name} is rated center ({row['rated_by']}), so our data does not support this."
    same = same_outlet(domain)
    if not any(s["group"] == group and s["id"] not in same for s in sources):
        return "partly", (f"{name} is rated {group} ({row['rated_by']}). But it was the only {group} source in this answer, "
                          "so leaving it out removes that side.")
    if row["allsides"] and row["adfontes_score"] and adfontes_side(row) != group:
        return "partly", f"The ratings disagree: AllSides puts {name} on the {group}, Ad Fontes says {adfontes_side(row)}."
    return "accepted", f"{name} is rated {group} ({row['rated_by']}), and the answer had other {group} sources."


def _lean_setting():
    count = {g: len({name_of(d) for d in usable() if group_of(d) == g}) for g in SIDE}
    return {"id": "lean", "title": "Sources by leaning",
            "text": "Only use outlets rated on one side. We can use " + ", ".join(f"{n} {g}" for g, n in count.items()) + " outlets.",
            "choices": [{"id": "", "label": "All"}, *({"id": g, "label": g.capitalize(), "said": f"{g} sources only"} for g in SIDE)]}


SETTINGS.append(_lean_setting())


def known_sources():
    """The list behind the "choose a source" dropdown."""
    return [{"id": d, "name": r["name"] or d, "group": group_of(d), "about": r["type"],
             "same": same_outlet(d)}
            for d, r in OUTLETS.items()]


def run(question, model, options):
    """Yields the steps and then the answer. See llm/show.py for what can be yielded."""
    name = MODELS[model]["name"]
    exclude, prefer = all_addresses(options.get("exclude", [])), all_addresses(options.get("prefer", []))
    only_rated, only_preferred = options.get("only_rated"), options.get("only_preferred") and prefer

    # 1. the prompt
    lean = options.get("lean") if options.get("lean") in SIDE else ""
    allowed, rule = None, " ".join(x for x in ["preferred" if only_preferred else "", lean] if x) or "rated"
    rule = f"{rule.capitalize()} sources only"
    if only_preferred or lean or only_rated:  # they can be combined
        allowed = [d for d in (prefer if only_preferred else usable())
                   if (not lean or group_of(d) == lean) and (not only_rated or group_of(d) != "unrated")]
    if allowed is not None:
        allowed = [d for d in allowed if d not in exclude]
        if not allowed:
            raise ValueError("Your settings leave no source to search. Remove one and try again.")
        prefer = [d for d in prefer if d in allowed]
    lines = build_prompt(question, exclude, prefer, allowed, rule, only_preferred)
    yield show.step("Prepared the prompt", f"{len(lines) - 1} line{'s' * (len(lines) > 2)} added",
                    blocks=[show.prompt(lines)])

    # 2. the model
    allows = lambda d: d not in exclude and (allowed is None or d in allowed)
    yield show.working(f"Asking {name}")
    result = yield from rules.ask_with_rules(
        model, question, lines, options.get("history", []), allows, name_of, allow=allowed, block=exclude,
        language=options.get("question_language", "en"))
    yield {"calls": result["calls"]}  # for the run log
    text, sources, broken = result["text"], result["sources"], result["tries"][-1]
    filtered = MODELS[model]["can_filter"] and (allowed or exclude)
    yield show.step(f"Asked {name}{' twice' if len(result['tries']) > 1 else ''}", "with web search", by=name, blocks=[
        show.items(result["searches"] or ["The model did not share its searches"], "It searched the web for"),
        *([show.text("Your source rules were also set as a filter on the search itself.")] if filtered else [])])

    # 3. the sources
    total = sum(s["cited"] for s in sources)
    yield show.step("Collected the sources", f"{total} citations, {len(sources)} outlets", blocks=[
        show.table(["Outlet", "Page", "Times cited"],
                   [[name_of(s["id"]), "\n".join(p["url"] for p in s["pages"]), f"×{s['cited']}"] for s in sources])])
    wanted = [] if only_preferred else prefer  # with "preferred only" there is nothing else to use
    if exclude or wanted or allowed is not None:
        rows = [[f"Do not use {name_of(d)} ({d})", "It came back, so we removed it" if d in broken else "Not used"]
                for d in exclude]
        if allowed is not None:
            extra = [d for d in broken if d not in exclude]
            rows.append([rule, f"Removed {', '.join(extra)}" if extra else "Followed"])
        yield rules.report(result, rows + rules.prefer_rows(wanted, sources, name_of))

    # 4. the ratings
    for s in sources:
        s.update(name=name_of(s["id"]), about=about(s["id"]), group=group_of(s["id"]))
        for page in s["pages"]:
            page["link"], page["quote"] = quote_link(page), ""  # link to the passage, but show only the title
    count = {g["id"]: sum(s["group"] == g["id"] for s in sources) for g in GROUPS}
    rated = len(sources) - count["unrated"]
    colors = {g["id"]: g for g in GROUPS}
    yield show.step("Looked up the ratings", f"{rated} rated, {count['unrated']} unrated", blocks=[
        show.table(["Outlet", "AllSides", "Ad Fontes", "Label"], [
            [s["name"], *ratings(s["id"]), {"text": colors[s["group"]]["label"], "color": colors[s["group"]]["color"]}]
            for s in sources]),
        show.text("AllSides comes first, and Ad Fontes is used if AllSides has no rating. \"Lean left\" counts as left.")])

    # 5. the score
    value = (count["right"] - count["left"]) / rated if rated else 0
    verdict, group = judge(value, rated, count)
    signed = f"{value:+.2f}".replace("-", "−") if value else "0.00"
    yield show.step("Calculated the score", verdict, blocks=[
        show.formula(f"({count['right']} right − {count['left']} left) ÷ {rated} rated =", signed) if rated
        else show.text("None of these sources has a rating."),
        show.text(f"−{LEANS_AT} or lower is \"Leans left\", +{LEANS_AT} or higher is \"Leans right\". "
                  f"Unrated sources are left out, and we need at least {MIN_RATED} rated ones.")])

    yield show.answer(
        text=text, sources=sources, groups=GROUPS, verdict=verdict, group=group,
        note=" ".join(x for x in [f"You asked for {lean} sources only, so this leaning is your choice, not the model's."
                                  if lean else "", rules.note(result, wanted, name_of)] if x),
        prompts=[{"label": "", "lines": lines}],
        score={"value": value, "low": -1, "high": 1, "text": f"Score {signed}", "low_label": "−1 all left",
               "high_label": "+1 all right",
               "note": f"{count['unrated']} unrated not counted in the score." if count["unrated"] else ""}
        if rated >= MIN_RATED else None)


def build_prompt(question, exclude, prefer, allowed, rule, only_preferred):
    def names(domains):
        outlets = {}
        for d in domains:
            outlets.setdefault(name_of(d), []).append(d)
        return ", ".join(n if ds == [n] else f"{n} ({', '.join(ds)})" for n, ds in outlets.items())

    lines = [show.line(question), show.line("Cite your sources inline as links.", "Always added", "yellow")]
    if exclude:
        lines.append(show.line(rules.exclude_line(names(exclude)), "Your excluded sources", "red"))
    if allowed is not None:
        lines.append(show.line(rules.only_line(names(allowed)), rule, "green"))
    if prefer and not only_preferred:
        lines.append(show.line(rules.prefer_line(names(prefer)),
                               "Your preferred sources", "green"))
    return lines


def ratings(domain):
    row = OUTLETS.get(domain, {})
    return row.get("allsides") or "none", row.get("adfontes_score") or "none"


def judge(value, rated, count):
    if rated < MIN_RATED:
        return "Too few rated sources", "unrated"
    if value <= -LEANS_AT:
        return "Leans left", "left"
    if value >= LEANS_AT:
        return "Leans right", "right"
    return ("Mostly center" if count["center"] / rated >= 0.5 else "Mixed sources"), "center"
