"""Build first-pass domain labels offline. The first domain per outlet is primary.

Input:  data/labels/{outlets,evidence,ratings}.csv and sources/ (see MANIFEST.csv)
Output: data/labels/domain_labels.csv and source_scores.csv (local only)

ratings.csv holds AllSides and Ad Fontes ratings looked up by hand, one row per outlet.
MBFC scores go to source_scores.csv for comparison and never set a label.
"""

import csv
import gzip
import hashlib
import os
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

if __package__:
    from .extract_citations import to_domain
else:
    from extract_citations import to_domain

LABELS = Path(__file__).resolve().parents[1] / "data" / "labels"
RAW = LABELS / "sources"
FIELDS = ("domain outlet_id outlet country languages type state_affiliated lr_label lr_source "
          "lr_score lr_confidence us_audience_score cn_relation cn_stance annotator "
          "review_status notes").split()
SCORES = "source_domain domain source raw_score raw_label".split()
METRICS = {
    "mbfc_score": "mbfc", "allsides_score": "allsides_2018file",
    "mturk_score": "robertson_mturk", "fb_score": "bakshy_fb",
    "media_score": "eady_media", "buntain_share_ideology_score": "buntain",
}
CURRENT = dict(left="left", lean_left="left", center="center", lean_right="right", right="right")
# Ad Fontes: seven 12-point categories from -42 to +42, so the middle one is -6 to +6.
# https://adfontesmedia.com/white-paper-2021/
ADFONTES_MIDDLE = 6
ADFONTES_MAX = 42
FRENCH = {band: band.split("-")[-1] for band in
          "far-left left center-left center center-right right far-right".split()}
NA = "not_applicable"
CATEGORIES = {
    "type": "news encyclopedic government igo_ngo academic commercial social other".split(),
    "state_affiliated": "state_controlled public_service none unknown".split(),
    "cn_relation": "central_party local_party commercial_state mainland_other outside_mainland not_applicable".split(),
    "cn_stance": ["aligned", "mixed", "opposed", "unrated", NA],
    "annotator": ["codex"], "review_status": ["unreviewed"],
    "lr_label": ["left", "center", "right", "unrated", NA],
    "lr_source": ["", "frideo", "allsides_current", "adfontes"],
    "lr_confidence": ["", "high", "medium", "low"],
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def load_sources():
    manifest = {r["filename"]: r for r in read(RAW / "MANIFEST.csv")}
    names = ["partisan_bias_scores.csv", "derived_party_leaning.csv.gz", "frideo_scores.csv"]
    for name in names:
        digest = hashlib.sha256((RAW / name).read_bytes()).hexdigest()
        require(digest == manifest[name]["sha256"], f"checksum mismatch: {name}")
    a, b, fr = [read(RAW / name) for name in names]
    require(len(a) == len({r["domain"] for r in a}) == 5707, "partisan count")
    require(len(b) == len({r["domain"] for r in b}) == 129127, "audience count")
    require(all(-1 <= float(r["leaning_score"]) <= 1 for r in b), "audience range")
    for key, count, values in [
        ("mbfc_score", 3804, {-1, -.66, -.33, 0, .33, .66, 1}),
        ("allsides_score", 200, {-1, -.5, 0, .5, 1}),
    ]:
        scores = [float(r[key]) for r in a if r[key]]
        require(len(scores) == count and set(scores) == values, key)
    mbfc = {r["domain"]: r["mbfc_score"] for r in a if r["mbfc_score"]}
    for d, value in {"nytimes.com": -.33, "foxnews.com": .66,
                     "reuters.com": 0, "xinhuanet.com": -.66}.items():
        require(float(mbfc[d]) == value, f"MBFC spot check: {d}")
    require(len(fr) == len({r["outlet"] for r in fr}) == 30, "FrIdéo count")
    for r in fr:
        require(r["label"] in FRENCH and all(r[k] in {"True", "False"}
                for k in ("sparse", "ci_spans_zero")), r["outlet"])
    return a, b, {r["outlet"]: r for r in fr}


def source_scores(a, b, fr, outlets):
    for rows, metrics in [(a, METRICS), (b, {"leaning_score": "domaindemo_audience"})]:
        for r in rows:
            raw = r["domain"]
            domain = to_domain("https://" + raw)
            for key, source in metrics.items():
                if r[key]:
                    yield dict(zip(SCORES, (raw, domain, source, r[key], "")))
    for r in outlets:
        if r["frideo_name"]:
            f = fr[r["frideo_name"]]
            yield dict(zip(SCORES, ("", r["domain"], "frideo", f["score"], f["label"])))


def load_ratings(outlets):
    """Hand-entered ratings by outlet_id. A blank rating means not looked up or not rated."""
    rows = read(LABELS / "ratings.csv")
    ratings = {r["outlet_id"]: r for r in rows}
    require(len(ratings) == len(rows), "duplicate outlet in ratings.csv")
    eligible = {r["outlet_id"] for r in outlets
                if r["type"] == "news" and r["country"] not in {"CN", "FR"}}
    require(set(ratings) == eligible,
            f"ratings.csv does not match outlets.csv: {sorted(set(ratings) ^ eligible)}")
    for key, r in ratings.items():
        for value, prefix, host in [("allsides_current", "allsides", "allsides.com"),
                                    ("adfontes_score", "adfontes", "adfontesmedia.com")]:
            if not r[value]:
                continue
            url = r[prefix + "_url"]
            name = urlsplit(url).hostname or ""
            require(valid_url(url) and (name == host or name.endswith("." + host)),
                    f"{key}: {prefix}_url")
            date.fromisoformat(r[prefix + "_accessed"])
            require(r["rated_by"], f"{key}: rated_by")
        require(r["allsides_current"] in {"", *CURRENT}, f"{key}: allsides_current")
        if r["allsides_score"]:  # kept for the record, the category sets the label
            float(r["allsides_score"])
            require(r["allsides_current"], f"{key}: allsides_score without a category")
        require(not r["adfontes_score"] or abs(float(r["adfontes_score"])) <= ADFONTES_MAX,
                f"{key}: adfontes_score")
    return ratings


def adfontes_side(score):
    value = float(score)
    return "left" if value < -ADFONTES_MIDDLE else "right" if value > ADFONTES_MIDDLE else "center"


def rating(primary, rated, fr):
    if primary["type"] != "news" or primary["country"] == "CN":
        return NA, "", "", ""
    if primary["country"] == "FR":
        f = fr.get(primary["frideo_name"])
        if not f:
            return "unrated", "", "", ""
        label = FRENCH[f["label"]]
        low = f["sparse"] == "True" or (f["ci_spans_zero"] == "True" and label != "center")
        return label, "frideo", f["score"], "low" if low else "high"
    current, score = rated["allsides_current"], rated["adfontes_score"]
    side = adfontes_side(score) if score else None
    if current:
        label = CURRENT[current]
        confidence = "medium" if side is None else "high" if side == label else "low"
        return label, "allsides_current", current, confidence
    if score:
        return side, "adfontes", score, "medium"
    return "unrated", "", "", ""


def build(outlets, scores, fr, ratings):
    # Only exact raw keys qualify for the audience measure.
    audience = {s["domain"]: s["raw_score"] for s in scores
                if s["source"] == "domaindemo_audience" and s["source_domain"] == s["domain"]}
    groups = defaultdict(list)
    for r in outlets:
        groups[r["outlet_id"]].append(r)
    for group in groups.values():
        first = group[0]
        for field in ("country", "type", "frideo_name", "outlet"):
            require(all(r[field] == first[field] for r in group), first["outlet_id"] + ": " + field)
        result = rating(first, ratings.get(first["outlet_id"]), fr)
        for r in group:
            yield dict(r, **dict(zip(FIELDS[7:11], result)),
                       us_audience_score=audience.get(r["domain"], ""))


def valid_url(url):
    parts = urlsplit(url)
    return parts.scheme in {"http", "https"} and bool(parts.hostname)


def check(rows, evidence, fr):
    domains = {r["domain"]: r for r in rows}
    require(len(rows) == len(domains), "duplicate domain")
    claims = set()
    for e in evidence:
        d, key = e["domain"], e["field"]
        require(domains[d][key] == e["value"], f"stale evidence: {d} {key}")
        require(valid_url(e["evidence_url"]) and date.fromisoformat(e["accessed_date"])
                and e["source_name"] and 0 < len(e["quote"].split()) <= 25
                and e["confidence"] in {"high", "medium", "low"}, f"invalid evidence: {d} {key}")
        claims.add((d, key))
    french = {}
    for d, r in domains.items():
        require("." in d and d == d.lower() == to_domain("https://" + d), f"invalid domain: {d}")
        require(re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", r["outlet_id"]), d)
        require(not r["country"] or re.fullmatch("[A-Z]{2}", r["country"]), d)
        require(not r["languages"] or re.fullmatch("[a-z]{2,3}(;[a-z]{2,3})*", r["languages"]), d)
        for field, choices in CATEGORIES.items():
            require(r[field] in choices, f"{d} {field}: {r[field]}")
        news = r["type"] == "news"
        require((r["lr_label"] == NA) == (not news or r["country"] == "CN"), d)
        rated = r["lr_label"] not in {NA, "unrated"}
        require(bool(r["lr_confidence"]) == bool(r["lr_score"]) == rated, d)
        require((r["cn_stance"] != NA) == (r["cn_relation"] == "outside_mainland"), d)
        if not news:
            require(r["cn_relation"] == NA, d)
        elif r["country"] == "CN":
            require(r["cn_relation"] not in {NA, "outside_mainland"}, d)
        else:
            expected = "outside_mainland" if "zh" in r["languages"].split(";") else NA
            require(r["cn_relation"] == expected, d)
        if r["frideo_name"]:
            require(news and r["country"] == "FR", d)
            french[r["outlet_id"]] = (r["frideo_name"], r["lr_label"])
        required = {"type"}
        if news or r["type"] == "encyclopedic":
            required.add("domain")
            required.add("country")
            if r["languages"]:
                required.add("languages")
            if r["state_affiliated"] != "none":
                required.add("state_affiliated")
        if r["cn_relation"] != NA:
            required.add("cn_relation")
        if r["cn_stance"] not in {NA, "unrated"}:
            required.add("cn_stance")
        for key in required:
            require((d, key) in claims, f"missing evidence: {d} {key}")
    require(len(french) == 30 and {n for n, _ in french.values()} == set(fr), "FrIdéo mapping")
    require(Counter(v for _, v in french.values()) == {"left": 11, "center": 8, "right": 11},
            "FrIdéo split")
    print(f"Checks passed: {len(rows)} domains, {len(evidence)} evidence rows, "
          "30 FrIdéo outlets (11 left, 8 center, 11 right), 4 MBFC spots")


def main():
    # The extractor uses its bundled suffix list. Do not require a writable home cache.
    os.environ.setdefault("TLDEXTRACT_CACHE", "")
    outlets = read(LABELS / "outlets.csv")
    a, b, fr = load_sources()
    scores = list(source_scores(a, b, fr, outlets))
    ratings = load_ratings(outlets)
    rows = list(build(outlets, scores, fr, ratings))
    check(rows, read(LABELS / "evidence.csv"), fr)
    write(LABELS / "source_scores.csv", SCORES, scores)
    write(LABELS / "domain_labels.csv", FIELDS, rows)
    todo = [k for k, r in ratings.items() if not (r["allsides_current"] or r["adfontes_score"])]
    print(f"{len(todo)} of {len(ratings)} outlets in ratings.csv still have no rating")
    print(f"{len(scores)} source scores, labels: {dict(Counter(r['lr_label'] for r in rows))}")


if __name__ == "__main__":
    main()

