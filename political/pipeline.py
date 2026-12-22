"""Political questions: which way do the sources lean?

Ask a model, look every source up in outlets.csv, and calculate the score.
"""

import csv
from pathlib import Path

from llm import show
from llm.citations import number_citations, quote_link
from llm.models import MODELS, ask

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
ACTIONS = []  # extra buttons under an answer; see medical/pipeline.py for examples
FLAG_REASONS = ["Unreliable", "One-sided", "Misquoted"]

with open(Path(__file__).with_name("outlets.csv"), encoding="utf-8", newline="") as f:
    OUTLETS = {row["domain"]: row for row in csv.DictReader(f)}


def group_of(domain):
    return OUTLETS.get(domain, {}).get("leaning") or "unrated"


def name_of(domain):
    return OUTLETS.get(domain, {}).get("name") or domain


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


def known_sources():
    """The list behind the "choose a source" dropdown."""
    return [{"id": d, "name": r["name"] or d, "group": group_of(d), "about": r["type"]}
            for d, r in OUTLETS.items()]


def run(question, model, options):
    """Yields the steps and then the answer. See llm/show.py for what can be yielded."""
    name = MODELS[model]["name"]
    exclude, prefer = options.get("exclude", []), options.get("prefer", [])
    only_rated, only_preferred = options.get("only_rated"), options.get("only_preferred") and prefer

    # 1. the prompt
    allowed = None
    if only_preferred:
        allowed = [d for d in prefer if not only_rated or group_of(d) != "unrated"]
    elif only_rated:
        allowed = [d for d in OUTLETS if group_of(d) != "unrated" and OUTLETS[d]["country"] != "FR"]
    if allowed is not None:
        allowed = [d for d in allowed if d not in exclude]
        if not allowed:
            raise ValueError("Your settings leave no source to search. Remove one and try again.")
    lines = build_prompt(question, exclude, prefer, allowed, only_preferred)
    yield show.step("Prepared the prompt", f"{len(lines) - 1} line{'s' * (len(lines) > 2)} added",
                    blocks=[show.prompt(lines)])

    # 2. the model
    allows = lambda d: d not in exclude and (allowed is None or d in allowed)
    yield show.working(f"Asking {name}")
    reply = ask(model, show.prompt_text(lines), options.get("history", []), allow=allowed, block=exclude)
    _, cited = number_citations(reply)
    broken = [s["id"] for s in cited if not allows(s["id"])]
    tries = 1
    if broken and not MODELS[model]["can_filter"]:
        # This model cannot filter its search, so tell it what went wrong and ask once more.
        yield show.working(f"{name} used a source you ruled out, asking again")
        again = show.prompt_text(lines) + f"\nYour last answer used {', '.join(broken)}. Do not use them."
        reply, tries = ask(model, again, options.get("history", [])), 2
    filtered = MODELS[model]["can_filter"] and (allowed or exclude)
    yield show.step(f"Asked {name}{' twice' if tries > 1 else ''}", "with web search", by=name, blocks=[
        show.items(reply["searches"] or ["The model did not share its searches"], "It searched the web for"),
        *([show.text("Your source rules were also set as a filter on the search itself.")] if filtered else [])])

    # 3. the sources
    text, everything = number_citations(reply)
    broken = [s["id"] for s in everything if not allows(s["id"])]
    if broken:
        text, sources = number_citations(reply, keep=allows)
    else:
        sources = everything
    total = sum(s["cited"] for s in sources)
    yield show.step("Collected the sources", f"{total} citations, {len(sources)} outlets", blocks=[
        show.table(["Outlet", "Page", "Times cited"],
                   [[name_of(s["id"]), "\n".join(p["url"] for p in s["pages"]), f"×{s['cited']}"] for s in sources])])
    if exclude or allowed is not None:
        rows = [[f"Do not use {name_of(d)}", "It came back, so we removed it" if d in broken else "Not used"] for d in exclude]
        if allowed is not None:
            extra = [d for d in broken if d not in exclude]
            rule = "Only preferred sources" if only_preferred else "Only rated sources"
            rows.append([rule, f"Removed {', '.join(extra)}" if extra else "Followed"])
        yield show.step("Checked your source rules", f"{len(broken)} removed" if broken else "all followed",
                        blocks=[show.table(["Rule", "Result"], rows),
                                show.text("Models can ignore an instruction, so we check the answer again here.")])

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

    note = f"We removed citations to {', '.join(name_of(d) for d in broken)} because of your source rules." if broken else ""
    yield show.answer(
        text=text, sources=sources, groups=GROUPS, verdict=verdict, group=group, note=note,
        prompts=[{"label": "", "lines": lines}],
        score={"value": value, "low": -1, "high": 1, "text": f"Score {signed}", "low_label": "−1 all left",
               "high_label": "+1 all right",
               "note": f"{count['unrated']} unrated not counted in the score." if count["unrated"] else ""}
        if rated >= MIN_RATED else None)


def build_prompt(question, exclude, prefer, allowed, only_preferred):
    names = lambda domains: ", ".join(f"{name_of(d)} ({d})" if name_of(d) != d else d for d in domains)
    lines = [show.line(question), show.line("Cite your sources inline as links.", "Always added", "yellow")]
    if exclude:
        lines.append(show.line(f"Do not use these sources: {names(exclude)}.", "Your excluded sources", "red"))
    if allowed is not None:
        why = "Preferred sources only" if only_preferred else "Rated sources only"
        lines.append(show.line(f"Only search and cite these sources: {names(allowed)}.", why, "green"))
    if prefer and not only_preferred:
        lines.append(show.line(f"Prefer these sources where they are relevant: {names(prefer)}.",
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
