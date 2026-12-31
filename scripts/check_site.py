#!/usr/bin/env python3
"""Check the built website and the Markdown files of the repository. Standard library only.

Usage: python scripts/check_site.py <repository folder> [site folder, default <repository folder>/site]
HTML pages: unclosed or misnested tags, duplicate ids, images without alt text, form controls without a label, links to
missing files or missing anchors, anything loaded from another site, exactly one h1, a language and a title.
Markdown files: relative links that point to a file that does not exist.
Exit code 0 when nothing is found.
"""
import html.parser
import pathlib
import re
import sys
import urllib.parse

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr",
        "path", "rect", "circle", "ellipse", "line", "stop"}


class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.ids, self.links, self.loads, self.problems = [], [], [], [], []
        self.h1 = self.title = 0
        self.lang = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if tag == "html":
            self.lang = a.get("lang", "")
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.title += 1
        if tag == "a" and "href" in a:
            self.links.append((a["href"], line))
        if tag in ("img", "script", "source", "iframe") and a.get("src"):
            self.loads.append((a["src"], line))
        if tag == "link" and a.get("href"):
            self.loads.append((a["href"], line))
        if tag == "img" and "alt" not in a:
            self.problems.append("line %d: image without alt" % line)
        if tag in ("input", "select", "textarea") and a.get("type") != "hidden":
            if not any(t == "label" for t, _ in self.stack) and "aria-label" not in a:
                self.problems.append("line %d: %s without a label" % (line, tag))
        if "style" in a:
            self.problems.append("line %d: style attribute (blocked by the content security policy)" % line)
        if tag not in VOID:
            self.stack.append((tag, line))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            open_tag = "%s from line %d" % self.stack[-1] if self.stack else "nothing"
            self.problems.append("line %d: </%s> closes %s" % (self.getpos()[0], tag, open_tag))
            while self.stack and self.stack.pop()[0] != tag:
                pass
            return
        self.stack.pop()


def check_site(site):
    problems, pages = [], {}
    for path in sorted(site.glob("*.html")):
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        page.close()
        pages[path.name] = page
    if not pages:
        return ["no HTML pages in %s" % site], 0
    links = 0
    for name, page in pages.items():
        found = list(page.problems)
        found += ["<%s> from line %d is never closed" % item for item in page.stack]
        found += ["duplicate id %s" % i for i in sorted({i for i in page.ids if page.ids.count(i) > 1})]
        if page.h1 != 1:
            found.append("%d h1 headings (want 1)" % page.h1)
        if not page.lang or not page.title:
            found.append("no lang attribute or no title")
        for url, line in page.loads:
            if re.match(r"^([a-z]+:)?//", url):
                found.append("line %d: loads from another site: %s" % (line, url))
            elif not (site / urllib.parse.unquote(url.split("#")[0])).is_file():
                found.append("line %d: missing file %s" % (line, url))
        for url, line in page.links:
            links += 1
            if re.match(r"^[a-z]+:", url):
                if not url.startswith("https://"):
                    found.append("line %d: link is not https: %s" % (line, url))
                continue
            target, _, fragment = url.partition("#")
            target = target or name
            if not (site / urllib.parse.unquote(target)).is_file():
                found.append("line %d: link to missing file %s" % (line, url))
            elif fragment and "=" not in fragment and target in pages and fragment not in pages[target].ids:
                found.append("line %d: link to missing anchor %s" % (line, url))
        problems += ["%s: %s" % (name, f) for f in found]
    return problems, links


def check_markdown(root):
    problems, links = [], 0
    for path in sorted(root.rglob("*.md")):
        if ".git" in path.relative_to(root).parts:
            continue
        text = re.sub(r"```.*?```|`[^`\n]*`", "", path.read_text(encoding="utf-8"), flags=re.S)
        for url in re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'<img[^>]+src="([^"]+)"', text):
            if re.match(r"^[a-z]+:", url) or url.startswith("#"):
                continue
            links += 1
            target = urllib.parse.unquote(url.split("#")[0])
            if not (path.parent / target).exists():
                problems.append("%s: link to missing file %s" % (path.relative_to(root).as_posix(), url))
    return problems, links


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2
    root = pathlib.Path(sys.argv[1]).resolve()
    site = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) == 3 else root / "site"
    site_problems, site_links = check_site(site)
    md_problems, md_links = check_markdown(root)
    for problem in site_problems + md_problems:
        print("FIND " + problem)
    print("checked %d links in the pages and %d relative links in Markdown files; %d findings"
          % (site_links, md_links, len(site_problems) + len(md_problems)))
    return 1 if site_problems or md_problems else 0


if __name__ == "__main__":
    sys.exit(main())
