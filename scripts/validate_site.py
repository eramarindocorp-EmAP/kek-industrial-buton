#!/usr/bin/env python3
"""Validate BIIEH's static public site before GitHub Pages deployment."""
from html.parser import HTMLParser
from pathlib import Path
import json
import sys
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parents[1]
HTML_FILES = sorted(ROOT.glob("*.html"))
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

class SiteParser(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.stack = []
        self.errors = []
        self.ids = set()
        self.links = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            if attrs["id"] in self.ids:
                self.errors.append(f"duplicate id #{attrs['id']}")
            self.ids.add(attrs["id"])
        for attr in ("href", "src"):
            if attrs.get(attr):
                self.links.append((attr, attrs[attr]))
        if tag not in VOID:
            self.stack.append(tag)
    def handle_startendtag(self, tag, attrs):
        pass
    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"unexpected closing tag </{tag}>")
            return
        if self.stack[-1] != tag:
            self.errors.append(f"closing </{tag}> while <{self.stack[-1]}> is open")
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()
            return
        self.stack.pop()

def fail(message):
    print(f"FAIL: {message}")
    return 1

def main():
    if not HTML_FILES:
        return fail("No root HTML pages found")
    all_pages = {}
    errors = []
    for path in HTML_FILES:
        parser = SiteParser(path)
        try:
            parser.feed(path.read_text(encoding="utf-8"))
            parser.close()
        except Exception as exc:
            errors.append(f"{path.relative_to(ROOT)}: parser error: {exc}")
        if parser.stack:
            errors.append(f"{path.relative_to(ROOT)}: unclosed tags: {' > '.join(parser.stack)}")
        for attr, value in parser.links:
            if value.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
                continue
            target = unquote(value.split("#", 1)[0].split("?", 1)[0])
            if not target:
                continue
            target_path = (path.parent / target).resolve()
            try:
                target_path.relative_to(ROOT)
            except ValueError:
                errors.append(f"{path.relative_to(ROOT)}: link escapes repository: {value}")
                continue
            if not target_path.exists():
                errors.append(f"{path.relative_to(ROOT)}: missing {attr} target: {value}")
        all_pages[path.name] = parser
    data_path = ROOT / "data/public-dashboard.json"
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
        if len(data.get("clusters", [])) != 7:
            errors.append("public dashboard JSON must contain exactly 7 clusters")
        if data.get("financial", {}).get("publicFinancialValuesPublished") is not False:
            errors.append("public dashboard must not publish detailed financial values")
        if data.get("investorLandscape", {}).get("namedCounterpartiesPublished") is not False:
            errors.append("public dashboard must not publish named counterparties")
    except Exception as exc:
        errors.append(f"public dashboard JSON invalid: {exc}")
    required = {"index.html", "investment-dashboard.html", "project-delivery.html", "project-control.html"}
    missing = required - set(all_pages)
    if missing:
        errors.append("missing required pages: " + ", ".join(sorted(missing)))
    if errors:
        for item in errors:
            print("ERROR:", item)
        return 1
    print(f"PASS: {len(HTML_FILES)} HTML pages, internal links, tag nesting and public JSON validated.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
