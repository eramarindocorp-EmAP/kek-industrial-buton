#!/usr/bin/env python3
"""Validate BIIEH public pages, internal links, HTML structure and public datasets."""
from html.parser import HTMLParser
from pathlib import Path
import json
import sys
from urllib.parse import unquote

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

def main():
    errors = []
    if not HTML_FILES:
        print("FAIL: no root HTML pages found")
        return 1
    all_pages = {}
    for path in HTML_FILES:
        parser = SiteParser(path)
        try:
            parser.feed(path.read_text(encoding="utf-8"))
            parser.close()
        except Exception as exc:
            errors.append(f"{path.relative_to(ROOT)}: parser error: {exc}")
        if parser.stack:
            errors.append(f"{path.relative_to(ROOT)}: unclosed tags: {' > '.join(parser.stack)}")
        errors.extend(f"{path.relative_to(ROOT)}: {item}" for item in parser.errors)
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

    required_pages = {"index.html", "investment-dashboard.html", "project-delivery.html", "project-control.html"}
    missing = required_pages - set(all_pages)
    if missing:
        errors.append("missing required pages: " + ", ".join(sorted(missing)))

    try:
        public_data = json.loads((ROOT / "data/public-dashboard.json").read_text(encoding="utf-8"))
        if len(public_data.get("clusters", [])) != 7:
            errors.append("public dashboard JSON must contain exactly 7 clusters")
        if public_data.get("financial", {}).get("publicFinancialValuesPublished") is not False:
            errors.append("public dashboard must not publish detailed financial values")
        if public_data.get("investorLandscape", {}).get("namedCounterpartiesPublished") is not False:
            errors.append("public dashboard must not publish named counterparties")
    except Exception as exc:
        errors.append(f"public dashboard JSON invalid: {exc}")

    try:
        control = json.loads((ROOT / "data/project-control.json").read_text(encoding="utf-8"))
        if len(control.get("workstreams", [])) != 7:
            errors.append("project-control JSON must contain exactly 7 workstreams")
        if len(control.get("workPackages", [])) != 22:
            errors.append("project-control JSON must contain exactly 22 work packages")
        if len(control.get("kpis", [])) != 13:
            errors.append("project-control JSON must contain exactly 13 KPIs")
        if len(control.get("gates", [])) != 5:
            errors.append("project-control JSON must contain exactly 5 decision gates")
        if any(item.get("actualProgressPct", 0) != 0 for item in control.get("workPackages", [])):
            errors.append("public project progress cannot be >0 without evidence-based status approval")
        if control.get("meta", {}).get("t0", {}).get("date") is not None:
            errors.append("T0 must remain unset until Board authorization is evidenced")
        pc = control.get("projectControls", {})
        for key in ("siteSelected", "kekDesignationConfirmed", "fundingCommitted", "investorCommitmentConfirmed"):
            if pc.get(key) is not False:
                errors.append(f"public project-control flag {key} must remain false until verified")
    except Exception as exc:
        errors.append(f"project-control JSON invalid: {exc}")

    # Validate the shared 13-language pack and the shared theme/language interface.
    try:
        locale_pack = json.loads((ROOT / "data/site-locales.json").read_text(encoding="utf-8"))
        required_locales = {"id", "en", "de", "fr", "es", "pt", "ar", "he", "zh", "ja", "ko", "hi", "ru"}
        languages = locale_pack.get("languages", [])
        codes = {item.get("code") for item in languages}
        if len(languages) != 13 or codes != required_locales:
            errors.append("site locale pack must contain exactly the 13 approved language codes")
        rtl_codes = {item.get("code") for item in languages if item.get("dir") == "rtl"}
        if rtl_codes != {"ar", "he"}:
            errors.append("Arabic and Hebrew must be configured as the RTL locales")
        key_count = len(locale_pack.get("keys", []))
        if key_count < 90:
            errors.append("site locale pack must include the full page-summary translation set")
        for code in required_locales:
            values = locale_pack.get("translations", {}).get(code, [])
            if len(values) != key_count:
                errors.append(f"locale {code} has {len(values)} translations; expected {key_count}")
            if any(not value for value in values):
                errors.append(f"locale {code} contains empty translations")
    except Exception as exc:
        errors.append(f"site locale pack invalid: {exc}")

    try:
        ui_css = (ROOT / "assets/css/site-ui.css").read_text(encoding="utf-8")
        ui_js = (ROOT / "assets/js/site-ui.js").read_text(encoding="utf-8")
        if 'body[data-site-theme="night"]' not in ui_css or 'document.body.dataset.siteTheme=night?"night":"day"' not in ui_js:
            errors.append("day/night theme rules or controller are missing")
        if 'html[dir="rtl"]' not in ui_css or 'new Set(["ar","he"])' not in ui_js:
            errors.append("RTL layout support for Arabic and Hebrew is missing")
        if "localStorage" not in ui_js:
            errors.append("language/theme preferences must persist locally in the visitor's browser")
        for page_name in required_pages:
            content = (ROOT / page_name).read_text(encoding="utf-8")
            if 'assets/css/site-ui.css' not in content or 'assets/js/site-ui.js' not in content:
                errors.append(f"{page_name} is missing the shared language/theme interface")
    except Exception as exc:
        errors.append(f"shared site UI assets invalid: {exc}")

    if errors:
        for error in errors:
            print("ERROR:", error)
        return 1
    print(f"PASS: {len(HTML_FILES)} HTML pages, internal links, tag nesting, public data and project-control integrity validated.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
