"""Quick checks without calling any model:  python -m unittest"""

import unittest
from unittest.mock import patch

import app
from llm.citations import number_citations, quote_link, to_domain
from political import pipeline as political


def reply(text, citations=()):
    return {"text": text, "searches": ["a search"], "citations": list(citations), "titles": {}}


def run(pipeline, text, options, model="deepseek", second=None):
    """Runs a pipeline with a made-up model answer. second is what it says when asked again."""
    with patch(f"{pipeline.__name__}.ask", side_effect=[reply(text), reply(second or text)]) as ask:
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

    def test_a_broken_rule_is_asked_again_then_removed(self):
        text = "[a b](https://cnn.com/1) and [c d](https://gao.gov/1) and [e f](https://apnews.com/1)"
        answer, ask = run(political, text, {"only_rated": True, "exclude": ["cnn.com"]})
        self.assertEqual(ask.call_count, 2)
        self.assertEqual([s["id"] for s in answer["sources"]], ["apnews.com"])
        self.assertIn("removed", answer["note"])

    def test_a_good_second_answer_is_used(self):
        answer, _ = run(political, "[a b](https://gao.gov/1)", {"only_rated": True}, second="[a b](https://apnews.com/1)")
        self.assertEqual([s["id"] for s in answer["sources"]], ["apnews.com"])
        self.assertEqual(answer["note"], "")

    def test_nothing_left_to_search(self):
        with self.assertRaises(ValueError):
            run(political, "", {"only_preferred": True, "prefer": ["cnn.com"], "exclude": ["cnn.com"]})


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
