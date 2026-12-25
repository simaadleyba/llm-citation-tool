"""Political questions: which way do the sources lean?

Ask a model, look every source up in outlets.csv, and calculate the score. Outlets from mainland China,
Hong Kong and Taiwan have their own scale: how close they are to the Chinese state (see CHINA_SCALE.md).
"""

import csv
from pathlib import Path

from llm import rules, show
from llm.citations import quote_link
from llm.models import MODELS

GROUPS = [{"id": "left", "label": "Left", "color": "blue"},
          {"id": "center", "label": "Center", "color": "yellow"},
          {"id": "right", "label": "Right", "color": "red"},
          {"id": "state", "label": "Close to Chinese state", "color": "purple"},
          {"id": "mixed", "label": "Mixed on Chinese state", "color": "pink"},
          {"id": "critical", "label": "Critical of Chinese state", "color": "teal"},
          {"id": "unrated", "label": "Unrated", "color": "gray"}]
SIDE = {"left": -1, "center": 0, "right": 1}
CHINA = {"state": -1, "mixed": 0, "critical": 1}  # a second scale, never added to the first
LEANS_AT = 0.3   # a score this far from 0 is called leaning
MIN_RATED = 3    # fewer rated sources than this gives no verdict
ADFONTES_MIDDLE = 6  # Ad Fontes runs from -42 to +42 in seven steps, so the middle one is -6 to +6

# Switches on the Political settings page. An "on" switch arrives in options[id].
SETTINGS = [{"id": "only_rated", "title": "Rated sources only", "short": "Rated only", "in_chat": True,
             "text": "Only use outlets rated left, center or right."}]
# With "choices" it is a row of buttons instead, and options[id] is the chosen value. See lean below.
ACTIONS = []  # extra buttons under an answer; see medical/pipeline.py for examples
FLAG_REASONS = ["Unreliable", "One-sided", "Misquoted"]

with open(Path(__file__).with_name("outlets.csv"), encoding="utf-8", newline="") as f:
    OUTLETS = {row["domain"]: row for row in csv.DictReader(f)}


def usable():
    """The outlets for "rated only" and "one side only". French ones only fit French questions."""
    return [d for d in OUTLETS if group_of(d) in SIDE and OUTLETS[d]["country"] != "FR"]


def group_of(domain):
    row = OUTLETS.get(domain, {})
    return row.get("leaning") or row.get("china") or "unrated"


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
        return next((KIND_BY_ENDING[x] for x in domain.split(".")[:-3:-1] if x in KIND_BY_ENDING), "Not in our database")  # also mod.gov.cn
    if row["china"]:
        return f"{row['china_note']}. {china_says(row)}."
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


def china_says(row):
    words = {"state": "Close to the Chinese state", "mixed": "Mixed on the Chinese state",
             "critical": "Critical of the Chinese state"}
    return f"{words[row['china']]}, based on {row['china_by']}"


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
    if group in CHINA:
        if group == "mixed":
            return "rejected", f"{china_says(row)}, so our data does not support this."
        same = same_outlet(domain)
        if not any(s["group"] == group and s["id"] not in same for s in sources):
            return "partly", (f"{china_says(row)}. But it was the only such source in this answer, "
                              "so leaving it out removes that side.")
        return "accepted", f"{china_says(row)}, and the answer had other such sources."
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
    rated, china = sum(count[g] for g in SIDE), sum(count[g] for g in CHINA)
    colors = {g["id"]: g for g in GROUPS}
    yield show.step("Looked up the ratings", f"{rated + china} rated, {count['unrated']} unrated", blocks=[
        show.table(["Outlet", "AllSides", "Ad Fontes", *["Chinese state"] * bool(china), "Label"], [
            [s["name"], *ratings(s["id"]), *[OUTLETS.get(s["id"], {}).get("china_by") or "none"] * bool(china), {"text": colors[s["group"]]["label"], "color": colors[s["group"]]["color"]}]
            for s in sources]),
        show.text("AllSides comes first, and Ad Fontes is used if AllSides has no rating. \"Lean left\" counts as left."),
        *([show.text("Outlets from mainland China, Hong Kong and Taiwan have their own scale: how close they are to the Chinese "
                     "state. It is about ownership or stance, not about whether an article is true.")] if china else [])])

    # 5. the score, one for each scale
    value = (count["right"] - count["left"]) / rated if rated else 0
    verdict, group = judge(value, rated, count)
    enough = china >= MIN_RATED
    china_value = (count["critical"] - count["state"]) / china if china else 0
    if enough:
        china_verdict, china_group = judge_china(china_value)
        # with too few outlets on the left-right scale, the Chinese one is the verdict
        verdict, group = (f"{verdict}. {china_verdict}", group) if rated >= MIN_RATED else (china_verdict, china_group)
    yield show.step("Calculated the score", verdict, blocks=[
        show.formula(f"({count['right']} right − {count['left']} left) ÷ {rated} rated =", signed(value)) if rated
        else show.text("None of these sources has a left-right rating." if china else "None of these sources has a rating."),
        show.text(f"−{LEANS_AT} or lower is \"Leans left\", +{LEANS_AT} or higher is \"Leans right\". "
                  f"Unrated sources are left out, and we need at least {MIN_RATED} rated ones."),
        *([show.formula(f"({count['critical']} critical − {count['state']} close) ÷ {china} rated =", signed(china_value)),
           show.text("This is the scale for the Chinese state. It uses the same limits and is never added to the first.")]
          if china else [])])

    missing = f"{count['unrated']} unrated not counted in the score." if count["unrated"] else ""
    scores = []
    if rated >= MIN_RATED:
        scores.append({"value": value, "low": -1, "high": 1, "text": f"Score {signed(value)}", "low_label": "−1 all left",
                       "high_label": "+1 all right", "note": missing})
    if enough:
        scores.append({"value": china_value, "low": -1, "high": 1, "text": f"Chinese state {signed(china_value)}",
                       "low_label": "−1 all close", "high_label": "+1 all critical", "note": "" if scores else missing})
    yield show.answer(
        text=text, sources=sources, groups=shown_groups(count, group), verdict=verdict, group=group,
        note=" ".join(x for x in [f"You asked for {lean} sources only, so this leaning is your choice, not the model's."
                                  if lean else "", rules.note(result, wanted, name_of)] if x),
        prompts=[{"label": "", "lines": lines}],
        score=scores[0] if scores else None, score2=scores[1] if len(scores) > 1 else None)


def shown_groups(count, verdict_group):
    """The columns of the chart: one scale in full. If both are needed, only the groups with sources, to save space."""
    left_right, china = any(count[g] for g in SIDE), any(count[g] for g in CHINA)
    if left_right and china:
        return [g for g in GROUPS if count[g["id"]] or g["id"] == verdict_group]
    return [g for g in GROUPS if g["id"] not in (SIDE if china else CHINA)]


def signed(value):
    return f"{value:+.2f}".replace("-", "−") if value else "0.00"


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


def judge_china(value):
    if value <= -LEANS_AT:
        return "Close to the Chinese state", "state"
    if value >= LEANS_AT:
        return "Critical of the Chinese state", "critical"
    return "Mixed on the Chinese state", "mixed"
