#!/usr/bin/env python3
"""Finds links inside the site that lead nowhere: missing pages, files and #sections.

  python3 .github/scripts/check_links.py public
"""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

HOST = "hanger.signguysnyc.com"
MADE_BY_SCRIPT = {"/practice/#exam", "/practice/#drills"}      # tabs, not places on the page


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids = [], set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids.update(v for k, v in attrs if v and (k == "id" or (tag == "a" and k == "name")))
        self.links += [a[k] for k in ("href", "src", "poster") if a.get(k)]


def check(root):
    root = Path(root)
    pages = {p: Page(p.read_text(encoding="utf-8")) for p in root.rglob("*.html")}
    links = []
    for p, page in pages.items():
        here = "/" + p.relative_to(root).as_posix().removesuffix("index.html")
        links += [(here, urljoin(f"https://{HOST}{here}", link)) for link in page.links]
    sitemap = root / "sitemap.xml"
    if sitemap.exists():
        links += [("/sitemap.xml", e.text.strip()) for e in ElementTree.parse(sitemap).iter() if e.tag.endswith("}loc")]
    bad, checked = [], 0
    for here, url in links:
        u = urlsplit(url)
        if u.scheme not in ("http", "https") or u.netloc != HOST:
            continue
        checked += 1
        path = unquote(u.path) or "/"
        target = root / path.lstrip("/")
        if target.is_dir():
            target /= "index.html"
        if not target.is_file():
            bad.append(f"{here} links to {path}, which does not exist")
        elif u.fragment and target in pages and f"{path}#{u.fragment}" not in MADE_BY_SCRIPT \
                and unquote(u.fragment) not in pages[target].ids:
            bad.append(f"{here} links to {path}#{u.fragment}, but that page has no such section")
    return sorted(set(bad)), checked, len(pages)


if __name__ == "__main__":
    bad, checked, pages = check(sys.argv[1])
    print("\n".join(bad))
    print(f"{checked} links on {pages} pages, {len(bad)} broken")
    sys.exit(bool(bad) or not checked)
