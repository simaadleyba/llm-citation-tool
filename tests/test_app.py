"""Quick checks without calling any model:  python -m unittest"""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app
import objections
import runs
from llm import rules
from llm.citations import number_citations, quote_link, to_domain
from medical import pipeline as medical
from political import pipeline as political


def reply(text, citations=()):
    return {"text": text, "searches": ["a search"], "citations": list(citations), "titles": {}}


def run(pipeline, text, options, model="deepseek", second=None, found="NOT FOUND", verdict="same", edit=""):
    """Runs a pipeline with a made-up model answer. second is what it says when asked again, found is what
    the search for the same fact returns, verdict is how the small model compares the two, and edit is its
    new version of the sentence ("" is unusable, so the plain replacement is used)."""
    answers = [reply(text), reply(second or text)]
    small = lambda prompt: verdict if prompt.startswith("Does source B") else edit if prompt.startswith("Edit") else "When was it?"
    with patch("llm.rules.ask", side_effect=lambda *a, **k: answers.pop(0) if answers else reply(found)) as ask, \
            patch("llm.rules.quick", side_effect=small), patch("llm.rules.small_model", return_value="deepseek"):
        events = list(pipeline.run("A question?", model, options))
    return events[-1]["answer"], ask


class Citations(unittest.TestCase):
    def test_links_become_markers(self):
        text, sources = number_citations(reply(
            "A [GAO review](https://www.gao.gov/a) agrees ([AP](https://apnews.com/b); [GAO](https://www.gao.gov/c))."))
        self.assertEqual(text, "A GAO review[[1.1]] agrees[[2.1]][[1.2]].")
        self.assertEqual([(s["id"], s["cited"]) for s in sources], [("gao.gov", 2), ("apnews.com", 1)])

    def test_tracking_is_ignored_and_brackets_survive(self):
        text, sources = number_citations(reply(
            "One [x y](https://a.com/p?utm_source=openai) two [x z](https://a.com/p). See https://en.wikipedia.org/wiki/A_(b)."))
        self.assertEqual(len(sources[0]["pages"]), 1)
        self.assertEqual(sources[1]["pages"][0]["url"], "https://en.wikipedia.org/wiki/A_(b)")
        self.assertTrue(text.endswith("[[2.1]]."))

    def test_domains(self):
        self.assertEqual(to_domain("https://news.bbc.co.uk/x"), "bbc.co.uk")
        self.assertEqual(to_domain("https://www.nhs.uk/x"), "nhs.uk")

    def test_a_missing_title_comes_from_the_address(self):
        _, sources = number_citations(reply("See https://a.com/world/kerch-bridge-reopens-5eb09f378-2026 now"))
        self.assertEqual(sources[0]["pages"][0]["title"], "Kerch bridge reopens 2026")

    def test_quote_link_leaves_out_a_shortened_ending(self):
        page = {"url": "https://a.com/p", "quote": "one two three four five six seven eight nine ten eleven twelve thir..."}
        self.assertEqual(quote_link(page), "https://a.com/p#:~:text=one%20two%20three%20four%20five")


class Political(unittest.TestCase):
    def test_score(self):
        answer, _ = run(political, "[a b](https://cnn.com/1) [c d](https://npr.org/1) [e f](https://foxnews.com/1) "
                                   "[g h](https://reuters.com/1) [i j](https://gao.gov/1)", {})
        self.assertEqual(answer["score"]["value"], -0.25)
        self.assertEqual(answer["verdict"], "Mixed sources")

    def test_two_addresses_of_an_outlet_count_once(self):
        answer, _ = run(political, "[a b](https://bbc.com/1) [c d](https://bbc.co.uk/2) [e f](https://cnn.com/1)", {})
        self.assertEqual([(s["id"], s["cited"], len(s["pages"])) for s in answer["sources"]], [("bbc.com", 2, 2), ("cnn.com", 1, 1)])
        self.assertIn("[[1.2]]", answer["text"])
        self.assertEqual(answer["verdict"], "Too few rated sources")  # with three it would lean left
        self.assertEqual(self.xinhua()["verdict"], "Too few rated sources")

    def xinhua(self):
        return run(political, " ".join(f"[a b](https://{d}/1)" for d in ("news.cn", "xinhua.org", "xinhuanet.com")), {})[0]

    def test_a_broken_rule_is_asked_again_then_removed(self):
        text = "[a b](https://cnn.com/1) and [c d](https://gao.gov/1) and [e f](https://apnews.com/1)"
        answer, ask = run(political, text, {"only_rated": True, "exclude": ["cnn.com"]})
        self.assertGreaterEqual(ask.call_count, 2)
        self.assertEqual([s["id"] for s in answer["sources"]], ["apnews.com"])
        self.assertIn("left them out", answer["note"])

    def test_a_good_second_answer_is_used(self):
        answer, _ = run(political, "[a b](https://gao.gov/1)", {"only_rated": True}, second="[a b](https://apnews.com/1)")
        self.assertEqual([s["id"] for s in answer["sources"]], ["apnews.com"])
        self.assertEqual(answer["note"], "")

    def test_nothing_left_to_search(self):
        with self.assertRaises(ValueError):
            run(political, "", {"only_preferred": True, "prefer": ["cnn.com"], "exclude": ["cnn.com"]})


CNN = "The vote was on 5 May, [CNN reported](https://cnn.com/1). It passed, [AP says](https://apnews.com/1)."


class ChinaScale(unittest.TestCase):
    """Outlets from mainland China, Hong Kong and Taiwan have their own scale."""

    def ask(self, *domains):
        return run(political, " ".join(f"[a b](https://{d}/1)" for d in domains), {})[0]

    def test_only_chinese_outlets(self):
        answer = self.ask("xinhuanet.com", "globaltimes.cn", "cgtn.com", "ltn.com.tw", "gao.gov")
        self.assertEqual((answer["verdict"], answer["group"]), ("Close to the Chinese state", "state"))
        self.assertEqual((answer["score"]["value"], answer["score2"]), (-0.5, None))
        self.assertEqual([g["id"] for g in answer["groups"]], ["state", "mixed", "critical", "unrated"])

    def test_two_scales_are_not_mixed(self):
        answer = self.ask("cnn.com", "npr.org", "foxnews.com", "xinhuanet.com", "cgtn.com", "chinadaily.com.cn")
        self.assertEqual(answer["verdict"], "Leans left. Close to the Chinese state")
        self.assertAlmostEqual(answer["score"]["value"], -1 / 3)
        self.assertEqual(answer["score2"]["value"], -1)
        self.assertEqual([g["id"] for g in answer["groups"]], ["left", "right", "state"])  # only columns with sources

    def test_too_few_on_both(self):
        answer = self.ask("cnn.com", "npr.org", "xinhuanet.com", "cgtn.com")
        self.assertEqual((answer["verdict"], answer["score"], answer["score2"]), ("Too few rated sources", None, None))

    def test_other_answers_look_the_same_as_before(self):
        self.assertEqual([g["id"] for g in self.ask("cnn.com")["groups"]], ["left", "center", "right", "unrated"])

    def test_an_outlet_is_on_one_scale_only(self):
        for d, row in political.OUTLETS.items():
            self.assertFalse(row["leaning"] and row["china"], d)
            self.assertIn(row["china"], ("", *political.CHINA))
            self.assertEqual({political.OUTLETS[x]["china"] for x in political.same_outlet(d)}, {row["china"]}, d)

    def test_government_sites_of_other_countries(self):
        self.assertEqual([political.about(d) for d in ("mod.gov.cn", "81.mil.cn", "gao.gov", "example.com")],
                         ["Government", "Government", "Government", "Not in our database"])

    def test_the_left_right_settings_leave_them_out(self):
        self.assertFalse([d for d in political.usable() if political.OUTLETS[d]["china"]])

    def test_objections(self):
        review = lambda d, *others: political.review(d, "One-sided", [{"id": x, "group": political.group_of(x)} for x in (d, *others)])[0]
        self.assertEqual(review("xinhuanet.com"), "accepted")
        self.assertEqual(review("udn.com"), "rejected")
        self.assertEqual(review("ltn.com.tw", "xinhuanet.com"), "partly")
        self.assertEqual(review("chinatimes.com", "xinhuanet.com"), "accepted")
        self.assertEqual(review("scmp.com"), "waiting")


class SourceRules(unittest.TestCase):
    """What happens when a model keeps using a source the user excluded."""

    def test_every_model_and_both_parts_are_asked_again(self):
        for pipeline in (political, medical):
            for model in ("gpt", "claude", "qwen", "deepseek"):
                with self.subTest(pipeline=pipeline.__name__, model=model):
                    answer, ask = run(pipeline, CNN, {"exclude": ["cnn.com"]}, model, second="Fine [a b](https://apnews.com/1).")
                    self.assertEqual(ask.call_count, 2)
                    self.assertNotIn("left them out", answer["note"])

    def test_the_second_try_sees_its_answer_and_the_sentence(self):
        _, ask = run(political, CNN, {"exclude": ["cnn.com"]})
        _, prompt, history = ask.call_args_list[1].args
        self.assertEqual(history[-1]["answer"], CNN)
        self.assertIn('- "The vote was on 5 May, CNN reported."', prompt)
        self.assertNotIn("It passed", prompt)
        self.assertIn("The reader never saw your first answer", prompt)
        self.assertIn("Do not use, cite or mention these sources: CNN (cnn.com).", prompt)

    def test_a_rule_that_is_followed_costs_one_call(self):
        _, ask = run(political, "Fine [a b](https://apnews.com/1).", {"exclude": ["cnn.com"]})
        self.assertEqual(ask.call_count, 1)

    def test_only_the_other_source_is_shown(self):
        for verdict in ("same", "partly", "different"):
            with self.subTest(verdict):
                answer, _ = run(political, CNN, {"exclude": ["cnn.com"]}, found="On 7 May [Reuters](https://reuters.com/9).", verdict=verdict)
                self.assertEqual([s["id"] for s in answer["sources"]], ["reuters.com", "apnews.com"])
                self.assertEqual(answer["text"], "On 7 May Reuters.[[1.1]] It passed, AP says[[2.1]].")
                self.assertEqual(answer["note"], "")

    def test_the_edit_of_the_small_model_is_used_if_it_is_good(self):
        found = "On 5 May [Reuters](https://reuters.com/9)."
        go = lambda edit, found=found: run(political, CNN, {"exclude": ["cnn.com"]}, found=found, edit=edit)[0]["text"]
        self.assertTrue(go("The vote took place on 5 May ⟦1⟧.").startswith("The vote took place on 5 May[[1.1]]."))
        for bad in ("The vote was on 5 May.", "CNN says 5 May ⟦1⟧.", "It was 5 May ⟦1⟧ ⟦2⟧."):
            with self.subTest(bad):
                self.assertTrue(go(bad).startswith("On 5 May Reuters."))
        self.assertTrue(go("The date of the vote could not be confirmed.", "NOT FOUND").startswith("The date of the vote could"))
        self.assertTrue(go("The vote on 5 May could not be confirmed.", "NOT FOUND").startswith("This part could not"))

    def test_a_claim_after_its_link_is_replaced_too(self):
        text = "[CNN](https://cnn.com/1) says that turnout fell by nine percent, but [AP](https://apnews.com/1) says that it rose."
        answer, _ = run(political, text, {"exclude": ["cnn.com"]})
        self.assertNotIn("nine percent", answer["text"])
        self.assertIn("AP[[1.1]] says that it rose.", answer["text"])

    def test_an_unconfirmed_fact_is_replaced(self):
        for found in ("NOT FOUND", "On 5 May [CNN](https://cnn.com/2).", "On 5 May, I think."):
            with self.subTest(found):
                answer, _ = run(political, CNN, {"exclude": ["cnn.com"]}, found=found)
                self.assertEqual(answer["text"], "This part could not be confirmed in other sources. It passed, AP says[[1.1]].")
                self.assertIn("left them out", answer["note"])

    def test_a_failed_second_try_keeps_the_first_answer(self):
        with patch("llm.rules.ask", side_effect=[reply(CNN), RuntimeError("no answer"), RuntimeError("no answer")]), \
                patch("llm.rules.quick", return_value="When?"), patch("llm.rules.small_model", return_value="deepseek"):
            answer = list(political.run("A question?", "gpt", {"exclude": ["cnn.com"]}))[-1]["answer"]
        self.assertIn("It passed, AP says[[1.1]].", answer["text"])
        self.assertNotIn("CNN", answer["text"])

    def test_a_source_named_without_a_link_counts(self):
        for text in ("CNN reported a rise.", "According to CNN, it rose.", "It rose, per CNN.", "It rose (source: cnn.com)."):
            with self.subTest(text):
                answer, ask = run(political, text, {"exclude": ["cnn.com"]})
                self.assertGreater(ask.call_count, 1)
                self.assertNotIn("CNN", answer["text"])
        _, ask = run(political, "The president sued CNN last week.", {"exclude": ["cnn.com"]})
        self.assertEqual(ask.call_count, 1)

    def test_a_ruled_out_source_next_to_a_good_one_disappears(self):
        text = "It fell ([CNN](https://cnn.com/1); [AP](https://apnews.com/1))."
        self.assertEqual(run(political, text, {"exclude": ["cnn.com"]})[0]["text"], "It fell[[1.1]].")
        named = "CNN called it a rebuke, and AP a loss ([CNN](https://cnn.com/1), [AP](https://apnews.com/1))."
        answer, _ = run(political, named, {"exclude": ["cnn.com"]}, edit="AP called it a loss ⟦1⟧.")
        self.assertEqual(answer["text"], "AP called it a loss[[1.1]].")

    def test_all_addresses_of_an_outlet_are_excluded(self):
        answer, ask = run(political, "X [a b](https://www.bbc.co.uk/1).", {"exclude": ["bbc.com"]})
        self.assertIn("BBC (bbc.com, bbc.co.uk)", ask.call_args_list[0].args[1])
        self.assertEqual(answer["sources"], [])

    def test_a_long_text_is_cut_after_a_whole_sentence(self):
        self.assertEqual(rules.shorten("Prices rose by a lot in the whole country last year. " * 20)[-10:], "last year.")
        self.assertEqual(rules.shorten("Short"), "Short")

    def test_sentences(self):
        ok = lambda d: d != "cnn.com"
        weak = lambda text: [rules.plain(text[a:b]) for a, b, *_ in rules.weak_claims(text, ok)]
        c, a = "[CNN](https://cnn.com/a.b)", "[AP](https://apnews.com/1)"
        self.assertEqual(weak(f"One fell. {c} Two rose. {a}"), ["One fell. CNN"])
        self.assertEqual(weak(f"One fell ({c}; {a}). Two."), [])
        self.assertEqual(weak(f"- The U.S. Senate voted {c}.\n- Two {a}."), ["The U.S. Senate voted CNN."])
        self.assertEqual(weak(f"第一句{c}。第二句{a}。"), ["第一句CNN。"])

    def test_two_claims_in_one_sentence(self):
        text = "Turnout fell by nine percent, [CNN found](https://cnn.com/1), but trust rose, [AP says](https://apnews.com/1)."
        answer, _ = run(political, text, {"exclude": ["cnn.com"]})
        self.assertEqual(answer["text"], "This part could not be confirmed in other sources. but trust rose, AP says[[1.1]].")
        backed = "It fell, say [CNN](https://cnn.com/1) and [AP](https://apnews.com/1)."
        self.assertEqual(rules.weak_claims(backed, lambda d: d != "cnn.com"), [])
        apart = "[AP reports](https://apnews.com/2) and [CNN data says](https://cnn.com/3) and [GAO says](https://gao.gov/4)."
        self.assertEqual(len(rules.weak_claims(apart, lambda d: d != "cnn.com")), 1)

    def test_brackets_and_tables_survive(self):
        text = "One fell ([CNN](https://cnn.com/1); [CNN](https://cnn.com/2)).\n\n| a | b |\n|---|---|\n| x | y [CNN](https://cnn.com/3) |"
        answer, _ = run(political, text, {"exclude": ["cnn.com"]})
        mark = "This part could not be confirmed in other sources."
        self.assertEqual(answer["text"], f"{mark}\n\n| a | b |\n|---|---|\n| x | {mark} |")


class Leaning(unittest.TestCase):
    def test_only_one_side_is_searched(self):
        answer, ask = run(political, "A [a b](https://foxnews.com/1). B [c d](https://cnn.com/1).", {"lean": "right"})
        prompt = ask.call_args_list[0].args[1]
        self.assertIn("Only search and cite these sources: Fox News", prompt)
        self.assertNotIn("CNN", prompt)
        self.assertNotIn("Le Figaro", prompt)
        self.assertEqual([s["id"] for s in answer["sources"]], ["foxnews.com"])
        self.assertIn("your choice", answer["note"])

    def test_it_combines_with_the_other_rules(self):
        _, ask = run(political, "A [a b](https://cnn.com/1).", {"lean": "left", "only_rated": True, "exclude": ["npr.org"]})
        self.assertNotIn("NPR (npr.org),", ask.call_args_list[0].args[1].split("Only search")[1])
        _, ask = run(political, "A [a b](https://cnn.com/1).", {"lean": "left", "prefer": ["cnn.com", "foxnews.com"], "only_preferred": True})
        self.assertIn("Only search and cite these sources: CNN (cnn.com).", ask.call_args_list[0].args[1])
        _, ask = run(political, "A [a b](https://cnn.com/1).", {"only_rated": True, "prefer": ["cnn.com", "gao.gov"], "only_preferred": True})
        self.assertIn("Only search and cite these sources: CNN (cnn.com).", ask.call_args_list[0].args[1])
        with self.assertRaises(ValueError):
            run(political, "", {"lean": "left", "prefer": ["foxnews.com"], "only_preferred": True})


class Prefer(unittest.TestCase):
    def test_the_user_hears_if_a_preferred_source_was_not_used(self):
        for pipeline, wanted in ((political, "bbc.com"), (medical, "cdc.gov")):
            with self.subTest(pipeline=pipeline.__name__):
                name = pipeline.name_of(wanted)
                answer, ask = run(pipeline, "A [a b](https://apnews.com/1).", {"prefer": [wanted]})
                self.assertIn(f"{name} was not used", answer["note"])
                self.assertIn(f"Search these sources first: {name} ({wanted}", ask.call_args_list[0].args[1])
                self.assertEqual(ask.call_count, 1)
                answer, _ = run(pipeline, f"A [a b](https://{wanted}/1).", {"prefer": [wanted, "apnews.com"]})
                self.assertNotIn("not used", answer["note"])

    def test_another_address_of_the_outlet_counts(self):
        answer, _ = run(political, "A [a b](https://www.bbc.co.uk/1).", {"prefer": ["bbc.com"]})
        self.assertEqual(answer["note"], "")

    def test_the_kitchen_shows_it(self):
        with patch("llm.rules.ask", return_value=reply("A [a b](https://apnews.com/1).")):
            events = list(political.run("Q?", "gpt", {"prefer": ["reuters.com"]}))
        step = next(e["step"] for e in events if e.get("step", {}).get("title") == "Checked your source rules")
        self.assertEqual(step["note"], "preferred source not used")
        self.assertIn(["Prefer Reuters", "Not used"], step["blocks"][0]["rows"])


class Runs(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for name in ("runs", "objections"):  # never touch the real files
            change = patch(f"{name}.FILE", Path(folder.name) / "data" / name)
            change.start()
            self.addCleanup(change.stop)

    def go(self, text, options=None, **more):
        request = {"question": "Q?", "model": "gpt", "kind": "political", "options": {"political": options or {}}, **more}
        with patch("llm.rules.ask", return_value=reply(text)), patch("app.classify", return_value=("political", "en", "p", "r")), \
                patch("llm.rules.quick", return_value="x"), patch("llm.rules.small_model", return_value="deepseek"):
            return list(runs.record(request, app.respond(request)))

    def test_a_run_and_its_rerun_are_two_linked_lines(self):
        first = self.go("One [a b](https://cnn.com/1). Two [c d](https://apnews.com/1).")[0]["run"]
        events = self.go("Two [c d](https://apnews.com/1).", {"exclude": ["cnn.com"]}, rerun_of=first, reasons={"cnn.com": "One-sided"})
        a, b = runs.load()
        self.assertEqual((a["id"], a["rerun_of"], a["contest"]), (first, None, None))
        self.assertEqual(b["rerun_of"], first)
        self.assertEqual(b["contest"]["changed"], {"exclude": {"added": ["cnn.com"], "removed": []}})
        self.assertEqual(b["contest"]["reasons"], {"cnn.com": "One-sided"})
        self.assertEqual((b["changes"]["gone"], b["changes"]["kept"]), (["cnn.com"], ["apnews.com"]))
        self.assertIn("Do not use", b["calls"][0]["prompt"])
        self.assertNotIn("Do not use", a["calls"][0]["prompt"])
        self.assertFalse(any("calls" in e for e in events))  # the screen does not need them

    def test_every_call_is_kept(self):
        self.go(CNN, {"exclude": ["cnn.com"]})
        run_, = runs.load()
        jobs = [c["job"] for c in run_["calls"]]
        self.assertEqual(jobs[:2], ["answer", "second try"])
        self.assertIn("make a neutral question", jobs)
        checked = next(s for s in run_["steps"] if s["title"] == "Checked your source rules")
        self.assertIn("Sent on the second try", [b.get("label") for b in checked["blocks"]])

    def test_a_repeat_without_changes_is_no_contest(self):
        first = self.go("Two [c d](https://apnews.com/1).")[0]["run"]
        self.go("Two [c d](https://apnews.com/1).", rerun_of=first)
        self.assertIsNone(runs.load()[1]["contest"])

    def test_export_adds_the_run_that_was_repeated(self):
        first = self.go("One [a b](https://cnn.com/1).")[0]["run"]
        again = self.go("Two [c d](https://apnews.com/1).", {"exclude": ["cnn.com"]}, rerun_of=first)[0]["run"]
        self.go("Private question")
        path = runs.FILE.parent / "out" / "political"
        self.assertEqual([r["id"] for r in runs.export(path, [again])], [first, again])
        with open(f"{path}.csv", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["contest"] for r in rows], ["", "exclude cnn.com"])
        self.assertEqual((rows[1]["gone"], rows[1]["new"], rows[1]["left"]), ("cnn.com", "apnews.com", "1"))
        with self.assertRaises(SystemExit):
            runs.export(path, ["nope"])

    def test_a_damaged_line_does_not_cost_the_others(self):
        first = self.go("One [a b](https://cnn.com/1).")[0]["run"]
        with open(runs.FILE, "a", encoding="utf-8") as f:
            f.write('{"id": "half\n')
        with patch("builtins.print"):
            self.go("Two [c d](https://apnews.com/1).", {"exclude": ["cnn.com"]}, rerun_of=first)
            self.assertEqual([r["rerun_of"] for r in runs.load()], [None, first])

    def test_failed_and_stopped_runs_are_kept_too(self):
        with self.assertRaises(ValueError):
            self.go("", question="")
        steps = runs.record({"question": "Q?", "model": "gpt"}, iter([{"working": "x"}, {"working": "y"}]))
        next(steps), next(steps), steps.close()
        self.assertEqual([r["status"] for r in runs.load()], ["failed", "stopped"])


class Objections(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        change = patch("objections.FILE", Path(folder.name) / "data" / "objections.json")  # never touch the real file
        change.start()
        self.addCleanup(change.stop)

    def send(self, action, **more):
        return objections.handle({"action": action, **more}, app.PIPELINES)

    def answer(self, *domains, pipeline=political):
        return {"text": "Text", "sources": [{"id": d, "name": pipeline.name_of(d), "group": political.group_of(d)} for d in domains]}

    def add(self, source, reason="One-sided", others=(), question="Q?", kind="political"):
        return self.send("add", kind=kind, question=question, model="gpt", source=source, reason=reason, note=" why ",
                         answer=self.answer(source, *others))[0]

    def test_the_rules_can_say_yes_partly_no_and_ask_a_person(self):
        for source, reason, others, expected in (
                ("cnn.com", "One-sided", ["npr.org"], "accepted"), ("cnn.com", "One-sided", ["reuters.com"], "partly"),
                ("reuters.com", "One-sided", [], "rejected"), ("gao.gov", "One-sided", [], "waiting"),
                ("cgtn.com", "Unreliable", [], "accepted"), ("cnn.com", "Unreliable", [], "waiting"),
                ("cgtn.com", "Misquoted", [], "waiting")):
            with self.subTest(source=source, reason=reason, others=others):
                decision = self.add(source, reason, others, question=f"{source} {reason} {others}")["decisions"][0]
                self.assertEqual(decision["decision"], expected)
                self.assertTrue(decision["why"])

    def test_another_address_of_the_same_outlet_is_not_another_side(self):
        self.assertEqual(self.add("apnews.com", others=["ap.org"])["decisions"][0]["decision"], "partly")

    def test_medical_uses_the_credibility_rating(self):
        for level, expected in (("high", "rejected"), ("medium", "partly"), ("low", "accepted"), (None, "waiting")):
            with self.subTest(level), patch("medical.pipeline.credibility", return_value=level):
                self.assertEqual(medical.review("cdc.gov", "Unreliable", [])[0], expected)

    def test_outcome(self):
        self.add("bbc.com")
        after = lambda *d: self.send("outcome", kind="political", question="Q?", model="gpt", exclude=["bbc.com", "bbc.co.uk"],
                                     answer=self.answer(*d))[0]["after"]
        self.assertFalse(after("bbc.co.uk")["gone"])
        self.assertTrue(after("reuters.com")["gone"])
        self.assertEqual(after("reuters.com", "reutersconnect.com")["new"], ["Reuters"])

    def test_the_links_are_kept_for_the_person_who_decides(self):
        answer = self.answer("cnn.com")
        answer["sources"][0]["pages"] = [{"url": "https://cnn.com/1", "title": "Vote", "quote": "not kept"}]
        item = self.send("add", kind="political", question="Q?", model="gpt", source="cnn.com", reason="Misquoted", answer=answer)[0]
        self.assertEqual(item["before"]["sources"][0]["pages"], [{"url": "https://cnn.com/1", "title": "Vote"}])

    def test_another_address_is_not_a_new_source(self):
        self.add("cnn.com", others=["bbc.com"])
        item = self.send("outcome", kind="political", question="Q?", model="qwen", exclude=["cnn.com"], answer=self.answer("bbc.co.uk"))[0]
        self.assertEqual((item["after"]["new"], item["after"]["model"], item["model"]), ([], "qwen", "gpt"))

    def test_a_person_can_overrule_but_must_say_why(self):
        item = self.add("reuters.com")
        with self.assertRaises(ValueError):
            self.send("decide", id=item["id"], decision="accepted", why=" ")
        decisions = self.send("decide", id=item["id"], decision="accepted", why="It is.")[0]["decisions"]
        self.assertEqual([(d["by"], d["decision"]) for d in decisions], [("rules", "rejected"), ("person", "accepted")])
        self.assertEqual(self.send("remove", id=item["id"]), [])

    def test_bad_objections_are_refused(self):
        self.add("cnn.com")
        with self.assertRaises(ValueError):
            self.add("cnn.com", "Misquoted")  # twice for the same question
        with self.assertRaises(ValueError):
            self.add("npr.org", "I hate it")
        self.assertEqual(len(objections.load()), 1)


class Contract(unittest.TestCase):
    """Both parts must return what the screen reads."""

    def test_answers_are_complete(self):
        for name, pipeline in app.PIPELINES.items():
            with self.subTest(name):
                answer, _ = run(pipeline, "Yes [a b](https://apnews.com/1).", {})
                groups = {g["id"] for g in answer["groups"]}
                self.assertIn(answer["group"], groups)
                for source in answer["sources"]:
                    self.assertIn(source["group"], groups)
                    self.assertTrue(source["name"] and source["about"] and source["pages"][0]["link"])

    def test_menus_are_complete(self):
        for kind in app.config()["kinds"].values():
            self.assertTrue(kind["sources"] and kind["flag_reasons"])
            settings = {s["id"] for s in kind["settings"]}
            self.assertTrue(all(a["setting"] in settings for a in kind["actions"]))


if __name__ == "__main__":
    unittest.main()
