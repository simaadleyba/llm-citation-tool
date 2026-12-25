"""Turn a model's answer into numbered citations.

The models cite with links: "A [GAO review](https://gao.gov/x) found ...". number_citations()
replaces each link with a marker like [[2.1]], meaning source 2, page 1, and lists the sources.
"""

import re
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit, urlunsplit

import tldextract

_extract = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)  # works offline

URL = r"https?://(?:[^\s()<>\]]|\([^\s()<>]*\))+"
LINK = re.compile(rf"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(<?({URL})>?(?:\s+\"[^\"]*\")?\)")
BARE = re.compile(rf"<?({URL})>?")
MARK = r"\[\[\d+\.\d+\]\]"


def to_domain(url):
    """https://www.bbc.co.uk/news -> bbc.co.uk"""
    host = urlsplit(url if "//" in url else "//" + url).hostname or ""
    return (_extract(host).top_domain_under_public_suffix or host).removeprefix("www.")  # www.nhs.uk


def clean_url(url):
    """Drop tracking parameters, so the same page counts once."""
    parts = urlsplit(url.rstrip(".,;:!?"))
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query) if not k.startswith("utm_")])
    fragment = "" if parts.fragment.startswith(":~:") else parts.fragment
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, fragment))


def number_citations(reply, keep=lambda domain: True, outlet=lambda domain: domain):
    """reply is what ask() returned. Returns (text, sources).

    sources is a list of {"id": domain, "cited": n, "pages": [{"url", "title", "quote"}]}.
    keep(domain) can refuse a source: its citations are removed from the text.
    outlet(domain) says whose address it is. bbc.com and bbc.co.uk become one source, with the first address as id.
    """
    known = {}
    for c in reply["citations"]:
        page = known.setdefault(clean_url(c["url"]), {"title": "", "quote": ""})
        page["title"] = page["title"] or c["title"]
        page["quote"] = page["quote"] or " ".join(c["quote"].split())
    titles = {clean_url(u): t for u, t in reply["titles"].items()}
    text = reply["text"]
    sources = []

    def cite(url, label=""):
        url = clean_url(url)
        domain = to_domain(url)
        if not keep(domain):
            return ""
        source = next((s for s in sources if outlet(s["id"]) == outlet(domain)), None)
        if not source:
            source = {"id": domain, "pages": []}
            sources.append(source)
        page = next((p for p in source["pages"] if p["url"] == url), None)
        if not page:
            found = known.get(url, {})
            label = _plain(label) if len(label.split()) > 2 else ""  # "NYT" says less than the address does
            title = found.get("title") or titles.get(url) or label or _title_from(url)
            page = {"url": url, "title": title, "quote": found.get("quote", "")}
            source["pages"].append(page)
        return f"[[{sources.index(source) + 1}.{source['pages'].index(page) + 1}]]"

    def link(match):
        label, url = match.group(1).strip(), match.group(2)
        mark = cite(url, label)
        # a label that only names the source adds nothing next to the marker: "... in May. [Reuters](url)"
        is_name = re.fullmatch(r"[\w.-]+\.[a-z]{2,}(/\S*)?|\d+|source|link", label, re.I)
        before = re.sub(rf"(\s|{MARK})+$", "", text[:match.start()])
        after = LINK.sub("", text[match.end():].split("\n")[0]).strip(" .,;|")
        is_alone = before.endswith((".", "!", "?", ".”", '."', ")")) and not after and len(label.split()) <= 6
        return mark if is_name or is_alone else label + mark

    # "([GAO, 2014](url); [Brennan](url))": the brackets only hold sources, so keep just the markers
    group = re.compile(rf"\s*[(（]\s*(?:{LINK.pattern}[\s,;、，；]*(?:and\s+)?)+[)）]")
    text = group.sub(lambda m: "".join(cite(x.group(2), x.group(1)) for x in LINK.finditer(m.group(0))),
                     text)
    text = LINK.sub(link, text)  # link() reads the text from before this line
    text = BARE.sub(lambda m: cite(m.group(1)) + _tail(m.group(1)), text)
    text = re.sub(rf"({MARK})(?:\s*\1)+", r"\1", text)  # the same page twice in a row
    text = re.sub(r"[ \t]+([.,;:])", r"\1", re.sub(r"[(（]\s*[)）]", "", text))
    return _in_reading_order(text.strip(), sources)


def _in_reading_order(text, sources):
    """Renumber, so that the first source in the text is 1, and count the citations."""
    order, pages = [], {}
    for s, p in re.findall(r"\[\[(\d+)\.(\d+)\]\]", text):
        if s not in order:
            order.append(s)
        if p not in pages.setdefault(s, []):
            pages[s].append(p)
    renumber = lambda m: f"[[{order.index(m.group(1)) + 1}.{pages[m.group(1)].index(m.group(2)) + 1}]]"
    result = [{"id": sources[int(s) - 1]["id"], "cited": len(re.findall(rf"\[\[{s}\.", text)),
               "pages": [sources[int(s) - 1]["pages"][int(p) - 1] for p in pages[s]]} for s in order]
    return re.sub(r"\[\[(\d+)\.(\d+)\]\]", renumber, text), result


def quote_link(page):
    """The page's address, opening at the quoted sentence where the browser supports it."""
    cut = page["quote"].rstrip().endswith(("...", "…"))  # shortened, so its last words may not exist
    words = page["quote"].split()
    if len(words) < 4 or "#" in page["url"]:
        return page["url"]
    escape = lambda ws: re.sub(r"[-&,]", lambda m: f"%{ord(m.group()):02X}", urlencode({"": " ".join(ws)})[1:].replace("+", "%20"))
    return f"{page['url']}#:~:text={escape(words[:5])}" + (f",{escape(words[-4:])}" if len(words) > 12 and not cut else "")


def _plain(label):
    return re.sub(r"[*_`]", "", label).strip()


def _tail(url):
    return url[len(url.rstrip(".,;:!?")):]


def _title_from(url):
    last = [p for p in unquote(urlsplit(url).path).split("/") if p]
    words = re.sub(r"\.\w{2,5}$", "", last[-1]) if last else ""
    words = re.sub(r"[-_+]+", " ", words).split()
    words = [w for w in words if not re.fullmatch(r"\d{5,}|(?=\w*\d)[\da-f]{4,}", w) or re.fullmatch(r"(19|20)\d\d", w)]
    title = " ".join(words)
    return title[:1].upper() + title[1:] if len(words) > 1 and re.search(r"[^\W\d]{3}", title) else to_domain(url)
