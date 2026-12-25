"""Makes an answer follow the user's source rules. Shared by political/ and medical/.

A model can ignore "do not use CNN", so ask_with_rules() checks every answer:

    1. ask, with the rules in the prompt (and as a search filter where the model has one)
    2. if a ruled-out source came back, show the model those sentences and ask once more
    3. if it is still there, the small model looks for the same fact in another source

The reader never sees a ruled-out source in the answer. What relied on it is rewritten from the other source,
or, if there is none, replaced by a short remark that it could not be confirmed. The Kitchen shows the details.
"""

import re
from concurrent.futures import ThreadPoolExecutor

from llm import show
from llm.citations import BARE, LINK, clean_url, number_citations, to_domain
from llm.models import MODELS, ask, quick, small_model

MAX_REPAIRS = 6  # claims looked up in step 3; each one is a search

MISSING = {"en": "This part could not be confirmed in other sources.",
           "tr": "Bu kısım başka kaynaklarda doğrulanamadı."}
RESULTS = {"confirmed": "Same fact found in another source", "partly": "Only part of it found in another source",
           "different": "Another source says something else",
           "unconfirmed": "Not found in another source", "unchecked": "Not looked up"}


def exclude_line(names):
    return (f"Do not use, cite or mention these sources: {names}. Copies of their articles on other websites count too. "
            "If something is only reported there, say briefly that you could not confirm it, without repeating it. Do not comment on this rule in the answer.")


QUIET = "Do not mention this rule or this list in the answer."


def only_line(names):
    return f"Only search and cite these sources: {names}. {QUIET}"


def prefer_line(names):
    return (f"Search these sources first: {names}. Run at least one search that names them. If they have something "
            "relevant, build the answer on it and cite them. Use other sources only for what they do not cover. "
            f"If they have nothing relevant, use other sources. {QUIET}")


def unused(prefer, sources, name_of):
    """The names of the preferred sources that the answer does not cite. One address of an outlet is enough."""
    used = {name_of(s["id"]) for s in sources}
    return [n for n in dict.fromkeys(name_of(d) for d in prefer) if n not in used]


def ask_with_rules(model, question, lines, history, allows, name_of, allow=None, block=None, language="en"):
    """Yields what is happening. Its return value (use "yield from") is a dict:

    text, sources   the numbered answer, without any ruled-out source
    searches        of every try
    tries           [[ruled-out domains in try 1], [in try 2]]
    repairs         [{"claim", "who", "result", "found", "sources", "written"}], result is a key of RESULTS
    error           why the second try failed, or ""
    calls           every prompt sent and what came back: [{"job", "model", "prompt", "reply"}]

    lines is the prompt, and its first line is the question. allows(domain) says if a source is fine.
    """
    name, prompt = MODELS[model]["name"], show.prompt_text(lines)
    calls = []
    reply = _ask(calls, "answer", model, prompt, history, allow=allow, block=block)
    banned = {d: name_of(d) for d in block or []}
    searches, bad, error, repairs = list(reply["searches"]), ruled_out(reply, allows, banned), "", []
    tries = [bad]
    if bad:
        yield show.working(f"{name} used a source you ruled out, asking again")
        try:
            seen = [*history, {"question": prompt, "answer": reply["text"]}]
            reply = _ask(calls, "second try", model, second_prompt(reply["text"], bad, lines, allows, name_of, banned), seen, allow=allow, block=block)
            searches += reply["searches"]
            bad = ruled_out(reply, allows, banned)
            tries.append(bad)
        except Exception as problem:  # the first answer is still usable
            error = type(problem).__name__
    if bad:
        yield show.working("Looking for the same facts in other sources")
        reply, repairs = repair(reply, question, lines, allows, name_of, allow, block, language, banned, calls)
    text, sources = number_citations(reply, keep=allows, outlet=name_of)
    return {"text": text, "sources": sources, "searches": list(dict.fromkeys(searches)), "tries": tries,
            "repairs": repairs, "error": error, "calls": calls}


def _ask(calls, job, model, prompt, *args, **more):
    reply = ask(model, prompt, *args, **more)
    calls.append({"job": job, "model": model, "prompt": prompt, "reply": reply["text"]})
    return reply


def _quick(calls, job, prompt):
    reply = quick(prompt)
    calls.append({"job": job, "model": small_model(), "prompt": prompt, "reply": reply})
    return reply


def finish(steps):
    """Runs ask_with_rules() without showing its progress, for use in a thread."""
    while True:
        try:
            next(steps)
        except StopIteration as end:
            return end.value


def ruled_out(reply, allows, banned=()):
    """The ruled-out domains an answer cites, or names as its source without a link ("CNN reported ...")."""
    cited = [s["id"] for s in number_citations(reply)[1] if not allows(s["id"])]
    named = [d for *_, who in weak_claims(reply["text"], allows, banned) for d in who]
    return list(dict.fromkeys(cited + named))


def second_prompt(text, bad, lines, allows, name_of, banned):
    sentences = "\n".join(f'- "{plain(text[a:b])}"' for a, b, *_ in weak_claims(text, allows, banned))
    names = ", ".join(dict.fromkeys(name_of(d) for d in bad))
    return (f"Your answer used {names}, which I ruled out."
            + (f" These parts relied on it:\n{sentences}\n" if sentences else "\n")
            + "Search for the same information in other sources, and write the whole answer again. "
              "If you cannot find something elsewhere, say briefly that you could not confirm it, without repeating it. "
              "The reader never saw your first answer or this message, so answer the question directly: do not mention "
              "the first answer, what was ruled out, or what you changed.\n"
            + "\n".join(x["text"] for x in lines[1:]))


# ---- step 3: the same fact in another source ----

def repair(reply, question, lines, allows, name_of, allow, block, language, banned, calls):
    text, out, repairs = reply["text"], dict(reply), []
    out["citations"], out["titles"] = list(reply["citations"]), dict(reply["titles"])
    claims = weak_claims(text, allows, banned)

    def search(claim):
        a, b, *_ = claim
        try:
            return look_up(plain(text[a:b]), text[max(0, a - 300):a], question, lines, allows, allow, block, calls)
        except Exception:
            return "unchecked", "", [], None

    with ThreadPoolExecutor(MAX_REPAIRS) as pool:
        results = list(pool.map(search, claims[:MAX_REPAIRS]))
    results += [("unchecked", "", [], None)] * (len(claims) - len(results))
    fixes = []
    for (a, b, links, who), (result, found, urls, extra) in zip(claims, results):
        if extra:
            out["citations"] += extra["citations"]
            out["titles"].update(extra["titles"])
        repairs.append({"claim": plain(text[a:b]), "who": ", ".join(dict.fromkeys(name_of(d) for d in who)), "result": result,
                        "found": found, "sources": [to_domain(u) for u in urls], "written": ""})
        fixes.append({"start": a, "end": b, "links": links, "found": found, "urls": urls, "repair": repairs[-1],
                      "names": {n for d in who for n in spellings(d, name_of(d))}})
    used = [x for f in fixes for x in f["links"]]
    for x in find_links(text):  # another source already backs this one, so it only has to go
        if x not in used and not allows(to_domain(x[3])):
            fixes.append({"start": x[0], "end": x[1], "links": [x], "found": "", "urls": [], "repair": None,
                          "names": set(spellings(to_domain(x[3]), name_of(to_domain(x[3]))))})
    fixes.sort(key=lambda f: (f["start"], f["end"]))
    for a, b in reversed(sentences(text)):
        mine = [f for f in fixes if a <= f["start"] < b]
        if mine:
            new = rewrite(text, a, b, mine, question, language, calls)
            for f in mine:
                if f["repair"]:
                    f["repair"]["written"] = plain(new)
            text = text[:a] + new + text[b:]
    out["text"] = text
    return out, repairs


def rewrite(text, a, b, fixes, question, language, calls):
    """The sentence text[a:b] with other sources instead of the ruled-out ones."""
    gone = [x for f in fixes for x in f["links"]]
    inside = [x for x in find_links(text) if a <= x[0] < b]
    urls, line = [], text[a:b]
    for x in reversed(inside):  # the model copies short marks more reliably than addresses
        mark = "" if x in gone else f"⟦{len(urls) + 1}⟧"
        urls += [] if x in gone else [x[3]]
        line = line[:x[0] - a] + x[2] + mark + line[x[1] - a:]
    parts = []
    for f in fixes:
        claim = plain(text[f["start"]:f["end"]])
        if not f["repair"]:
            parts.append(f'- "{claim}"\n  Leave this source out, with anything the line credits to it by name. Keep what the others say.')
        elif f["found"]:
            marks = "".join(f"⟦{len(urls) + n + 1}⟧" for n in range(len(f["urls"])))
            urls += f["urls"]
            parts.append(f'- "{claim}"\n  Take it out completely, and say the same point with the facts of this other source: '
                         f'"{f["found"]}" Put {marks} right after it.')
        else:
            parts.append(f'- "{claim}"\n  Say instead, in a few words, that this could not be confirmed in other sources. '
                         "Name the topic only, as an open question: \"How much egg prices rose could not be confirmed in other "
                         "sources.\" Do not repeat its numbers, dates, quotes or conclusions.")
    names = {n for f in fixes for n in f["names"]}
    in_brackets = lambda f: re.search(r"[(（][^()（）]*$", plain(text[a:f["start"]] + "x"))
    credited = any(_credits(plain(line), n) for n in names)
    if not credited and all(not f["repair"] and in_brackets(f) for f in fixes):  # "(CNN; AP)" needs no model
        return _by_hand(text, a, b, fixes, language)
    prompt = ("Edit one line of an answer. Replace the parts listed below and keep everything else, including bullets, bold "
              "text, table bars and every mark like ⟦1⟧. Write naturally: do not paste, summarize the other source so that the "
              "new part is about as long as the old one, and leave out its list of source names. If the sources disagree, only "
              "the other source counts. Use the language of the line. Never name these sources: "
              f"{', '.join(sorted(names))}. Do not say that anything was replaced. Reply with the edited line only.\n\n"
              f"Line: {line.strip()}\n\nParts to replace:\n" + "\n".join(parts))
    for _ in range(2):
        try:
            new = " ".join(_quick(calls, "rewrite a sentence", prompt).split("\n")).strip()
        except Exception:
            new = ""
        if _is_good(new, line, fixes, len(urls), names, question):
            break
    else:
        return _by_hand(text, a, b, fixes, language)
    new = re.sub(r"\s*⟦(\d+)⟧", lambda m: f"[source]({urls[int(m.group(1)) - 1]})", new)
    return re.match(r"[ \t]*", line).group() + new + line[len(line.rstrip()):]


def _is_good(new, line, fixes, marks, names, question):
    """Checks the small model's edit, because it can ignore an instruction too."""
    if not new or sorted(re.findall(r"⟦(\d+)⟧", new), key=int) != [str(n + 1) for n in range(marks)]:
        return False
    if new.count("|") != line.count("|") or any(names_it(new, n) for n in names if not names_it(question, n)):
        return False
    # the old claim must be gone: no eight words in a row, unless the other source says them too
    said = " ".join(plain(f["found"]) for f in fixes if f["repair"])
    for f in fixes:
        words = f["repair"]["claim"].split() if f["repair"] else []
        if any(run in plain(new) and run not in said for run in (" ".join(words[i:i + 8]) for i in range(len(words) - 7))):
            return False
    # nothing found: the numbers of the claim must be gone
    numbers = lambda x: set(re.findall(r"\d+(?:[.,]\d+)*", re.sub(r"⟦\d+⟧", "", x)))
    lost = set().union(*(numbers(f["repair"]["claim"]) for f in fixes if f["repair"] and not f["found"]))
    rest = line
    for f in fixes:
        rest = plain(rest).replace(f["repair"]["claim"], " ") if f["repair"] else rest
    return not (lost - numbers(rest) - numbers(question) - set().union(*(numbers(f["found"]) for f in fixes))) & numbers(new)


def _by_hand(text, a, b, fixes, language):
    """The plain version, without a model: cut the claim out and put the other source's words there."""
    line, tail = text[a:b], text[a:b][len(text[a:b].rstrip()):]
    say = lambda f: f["found"] + "".join(f"[source]({u})" for u in f["urls"]) if f["found"] else MISSING.get(language, MISSING["en"])
    prefix = lambda x: re.match(r"\s*(?:(?:[-*•]|\d+[.)]|#+)\s+)?", x).group()
    for f in reversed(fixes):
        start, end = f["start"], f["end"]
        if not f["repair"]:
            line = line[:start - a] + line[end - a:]
            line = re.sub(r"[\s;,、；]+([)）])", r"\1", re.sub(r"([(（])[\s;,、；]+", r"\1", line))
            continue
        if "|" in line and f["links"]:  # only the table cell
            start = max(start, text.rfind("|", a, f["links"][0][0]) + 1)
            bar = text.find("|", f["links"][-1][1], b)
            end = bar if bar >= 0 else end
        start += len(prefix(text[start:end]))
        line = line[:start - a] + say(f) + " " + line[end - a:].lstrip(" ,;.")
    return line.rstrip() + tail


def look_up(sentence, before, question, lines, allows, allow, block, calls):
    """Returns (result, what the other source says, its urls, the reply)."""
    neutral = _quick(calls, "make a neutral question", "Turn the claim below into one neutral search question. Ask for every number, date and name that the "
                    "claim is about, but do not give them away: for \"Eggs rose 21.9% and beef 11.6% in 2025\" ask \"By how "
                    "much did egg and beef prices rise in 2025?\". The question must be understood alone, so name the "
                    "place and the event. Use the language of the claim. Reply with the question only.\n\n"
                    f"The user asked: {question}\nText before it: {before}\nClaim: {sentence}")
    rules = "\n".join(x["text"] for x in lines[1:])
    reply = _ask(calls, "look up in other sources", small_model(), f"{neutral}\nAnswer in one or two short sentences, 50 words at most, with the exact "
                               "figures, dates and names. Answer only what was asked, in the language of the question, "
                               "and do not comment on what you did not find. "
                               f"If you find no answer, reply only: NOT FOUND.\n{rules}", allow=allow, block=block)
    links = find_links(reply["text"])
    urls = list(dict.fromkeys(clean_url(x[3]) for x in links))
    if not urls or any(not allows(to_domain(u)) for u in urls) or "NOT FOUND" in reply["text"]:
        return "unconfirmed", "", [], reply  # an answer that needs the same source again confirms nothing
    found = shorten(plain(reply["text"]))
    verdict = _quick(calls, "compare the two sources", "Does source B confirm claim A? Look at the specific facts in A: numbers, dates, names, who did what. "
                    "Be strict. Reply with one word:\n"
                    "same: B states all the main facts of A (small rounding is fine)\n"
                    "partly: B states some of them, and the others are missing\n"
                    "different: B contradicts a fact in A\n"
                    "unclear: B is only about the same topic, and states none of them\n\n"
                    f"Question: {neutral}\nA: {sentence}\nB: {found}").lower()
    for word, result in (("different", "different"), ("partly", "partly"), ("same", "confirmed")):
        if word in verdict:
            return result, found, urls[:2], reply
    return "unconfirmed", "", [], reply


def shorten(text, limit=500):
    """Whole sentences only, so that no answer ends in the middle."""
    if len(text) <= limit:
        return text
    cut = max(text.rfind(mark, 0, limit) for mark in (". ", "! ", "? ", "。")) + 1
    return text[:cut] if cut > 40 else text[:limit].rsplit(" ", 1)[0] + "…"


# ---- claims and links in a model's answer ----

def find_links(text):
    """[(start, end, label, url)] for [label](url) and for bare addresses."""
    links = [(m.start(), m.end(), m.group(1).strip(), m.group(2)) for m in LINK.finditer(text)]
    for m in BARE.finditer(text):
        if not any(a <= m.start() < b for a, b, *_ in links):
            url = m.group(1).rstrip(".,;:!?")
            links.append((m.start(), m.end() - (len(m.group(1)) - len(url)), "", url))
    return sorted(links)


# The end of a sentence, together with links right behind it: "It fell. [CNN](url) Courts disagree."
_ABBREVIATION = r"(?<![\s.(][A-Z]\.)(?<!Mr\.)(?<!Ms\.)(?<!Dr\.)(?<!vs\.)(?<!No\.)"
_END = re.compile(rf"\n+|(?<=[。！？])|(?<=[.!?]){_ABBREVIATION}(?:[\s()（）;,]*\0[\0\s()（）;,]*\s(?=[A-Z\"“])|\s+)")


def sentences(text):
    """[(start, end)] of every sentence. Dots inside links do not count."""
    links, hidden = find_links(text), list(text)
    for a, b, *_ in links:
        hidden[a:b] = "\0" * (b - a)
    hidden, spans, start = "".join(hidden), [], 0
    for m in [*_END.finditer(hidden), None]:
        end = m.end() if m else len(text)
        inside = [x for x in links if start <= x[0] < end]
        only_links = inside and not re.search(r"\w", hidden[start:end]) and all(len(x[2].split()) <= 6 for x in inside)
        if only_links and spans and "\n" not in text[spans[-1][0]:start]:
            spans[-1] = (spans[-1][0], end)
        elif text[start:end].strip():
            spans.append((start, end))
        start = end
    return spans


def weak_claims(text, allows, banned=()):
    """[(start, end, links, domains)] of the claims that have only ruled-out sources.

    A claim is a sentence, or its part up to a link if other links in the sentence back other parts:
    "[CNN](url) says it fell, but [AP](url) says it rose" holds two claims. A sentence without any link
    counts if it names a banned source ({domain: name}) as its origin: "CNN reported that ...".
    """
    links, out = find_links(text), []
    for a, b in sentences(text):
        groups = []
        for x in (x for x in links if a <= x[0] < b):
            if groups and _together(text, groups[-1][-1], x):
                groups[-1].append(x)
            else:
                groups.append([x])
        if not groups:
            named = [d for d in banned if any(_credits(text[a:b], n) for n in spellings(d, banned[d]))]
            if named:
                out.append((a, b, [], named))
        for n, group in enumerate(groups):
            if any(allows(to_domain(x[3])) for x in group):
                continue
            start = groups[n - 1][-1][1] if n else a
            end = b if n == len(groups) - 1 else group[-1][1]
            if n < len(groups) - 1 and len(plain(text[start:end]).split()) < 4:
                end = groups[n + 1][0][0]  # "[CNN](url) said that ...": the claim comes after the link
            if out and out[-1][1] > start:
                start = min(out[-1][1], group[0][0])
            out.append((start, end, group, list(dict.fromkeys(to_domain(x[3]) for x in group))))
    return out


def spellings(domain, name):
    """How a text can name a source: Associated Press, AP, apnews.com."""
    capitals = "".join(w[0] for w in re.sub(r"^The ", "", name).split() if w[0].isupper())
    return [name, domain, *([capitals] if len(capitals) > 1 else [])]


def names_it(text, name):
    return re.search(rf"(?<![\w.]){re.escape(name)}(?!\w)", text) is not None


def _credits(text, name):
    n = rf"(?<![\w.])\W?{re.escape(name)}\W?"
    return re.search(rf"\b([Aa]ccording to|[Pp]er|[Rr]eported by|[Cc]ited by|[Ss]ource:)\s+([Tt]he\s+)?{n}(?!\w)|"
                     rf"{n}(['’]s)?\s+(also\s+)?(\w+\s+){{0,3}}(report|sa(id|ys)|f(ound|inds)|wr(ote|ites)|note[ds]|call(ed|s)|describe[ds]|show(ed|s)|estimate[ds])|{n}['’]?\w*\s+göre", text) is not None


def _together(text, x, y):
    """True if two links back the same words: "([CNN](url); [AP](url))" or "[CNN](url) and [AP](url)"."""
    between = text[x[1]:y[0]].strip(" \t,;、，；")
    # "AP and Reuters" are names, "AP reports" and "CDC data says" are two claims
    names = not any(w[0].islower() and w not in ("of", "the") for w in (x[2] + " " + y[2]).split())
    return not between or names and between.lower() in ("and", "or", "ve", "veya", "&")


def plain(text):
    for a, b, label, _ in reversed(find_links(text)):
        text = text[:a] + label + text[b:]
    text = re.sub(r"^\s*(?:[-*•]|\d+[.)]|#+)\s+", "", text)
    text = re.sub(r"\s+", " ", re.sub(r"[*_`|]|[(（][\s;,]*[)）]", " ", text)).strip(" ,;")
    return re.sub(r"^(and|but|while|ve|ama)\s+", "", text)


# ---- what the user sees ----

def note(result, prefer=(), name_of=str):
    """One or two lines under the answer, or ""."""
    names, not_used = list(dict.fromkeys(name_of(d) for d in prefer)), unused(prefer, result["sources"], name_of)
    ignored = f"{name_list(names)} {'was' if len(names) == 1 else 'were'} not used, although you prefer " \
              f"{'it' if len(names) == 1 else 'them'}. The model found nothing useful there, or the site blocks it." \
        if names and len(not_used) == len(names) else ""
    missing = any(not r["found"] for r in result["repairs"])
    left_out = "Some parts could not be confirmed in the sources you allow, so we left them out." if missing else ""
    return " ".join(x for x in [ignored, left_out] if x)


def name_list(names):
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def prefer_rows(prefer, sources, name_of):
    """Rows for report()."""
    not_used = unused(prefer, sources, name_of)
    return [[f"Prefer {n}", "Not used" if n in not_used else "Used"] for n in dict.fromkeys(name_of(d) for d in prefer)]


def report(result, rows):
    """The Kitchen step. rows is [[rule, result]] from the pipeline."""
    tries, found = result["tries"], lambda bad: "Still used " + ", ".join(bad) if bad else "Followed"
    blocks = [show.table(["Rule", "Result"], rows),
              show.table(["Try", "Result"], [[f"{i + 1}", found(bad)] for i, bad in enumerate(tries)])]
    names = {"second try": "Sent on the second try", "look up in other sources": "Searched for in other sources",
             "rewrite a sentence": "Sent to rewrite the sentence"}
    for call in result["calls"]:
        if call["job"] in names:
            blocks.append(show.prompt([show.line(call["prompt"], MODELS[call["model"]]["name"])], names[call["job"]]))
    if result["error"]:
        blocks.append(show.text(f"The second try failed ({result['error']}), so we kept the first answer."))
    if result["repairs"]:
        blocks.append(show.table(["Relied on it", "Result", "Other source", "Written instead"], [
            [r["claim"], RESULTS[r["result"]], ", ".join(dict.fromkeys(r["sources"])) or "–", r["written"]]
            for r in result["repairs"]]))
    blocks.append(show.text("Models can ignore an instruction, so we check the answer again here."))
    last = "all followed" if not any(tries) else "followed on the second try" if not tries[-1] else f"{len(tries[-1])} removed"
    preferred = [r[1] for r in rows if r[0].startswith("Prefer ")]
    if preferred and "Used" not in preferred:
        last = "preferred source not used" if len(rows) == len(preferred) else f"{last}, preferred source not used"
    return show.step("Checked your source rules", last, blocks=blocks)
