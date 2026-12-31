#!/usr/bin/env python3
"""Check the built website and the Markdown files of the repository. Standard library only.

Usage: python scripts/check_site.py <repository folder> [site folder, default <repository folder>/site]
HTML pages: unclosed or misnested tags, duplicate ids, images without alt text, form controls without a label, links to
missing files or missing anchors, anything loaded from another site, exactly one h1, a language and a title.
Stage 2 (WEB13 section 8, WEB15 catalogue assertions): rel=canonical links are exempt from load checks and validated
(exactly one per real page, none on 404.html, value equals the builder canon() form and the sitemap loc set);
404.html internal hrefs/srcs carry the /phdthesisproject/ prefix and resolve after stripping it, prefixed hrefs on
other pages are findings; sitemap.xml exists with loc set equal to the canonical set and no lastmod/priority/changefreq;
no og:/twitter: meta tags; the mandated status sentence appears byte-identically once on index.html and about.html
and nowhere else; project state cells (div.side inside section#projects on index.html) are in
Running|Planned|Published; exactly one h1 per page including 404.html (stage-1 check, kept).
Stylesheets: every CSS url() target exists in the built site, and every shipped font file is referenced by a CSS url().
Markdown files: relative links that point to a file that does not exist.
Exit code 0 when nothing is found.
"""
import html.parser
import pathlib
import re
import sys
import urllib.parse
import xml.etree.ElementTree

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr",
        "path", "rect", "circle", "ellipse", "line", "stop"}

FONT_SUFFIXES = {".woff2", ".woff", ".ttf", ".otf"}

# Stage-2 constants. SITE_BASE and canon_expected mirror scripts/build_site.py:24 and :53-54
# (index.html -> SITE_BASE with trailing slash, every other page -> SITE_BASE + name).
SITE_BASE = "https://ilkimaydar.github.io/phdthesisproject/"
PROJECT_PREFIX = "/phdthesisproject/"
STATUS_SENTENCE = "Experiments on real recordings are under way; code and results are released together with each paper."
STATUS_PAGES = {"index.html", "about.html"}
ROW_STATES = {"Running", "Planned", "Published"}


def canon_expected(name):
    return SITE_BASE if name == "index.html" else SITE_BASE + name


class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.ids, self.links, self.loads, self.problems = [], [], [], [], []
        self.h1 = self.title = 0
        self.lang = ""
        # Stage 2: canonical links (exempt from loads), og:/twitter: meta, ancestors for
        # project-state cells, and the text of div.side captures inside section#projects.
        self.canonicals, self.social_meta, self.row_states = [], [], []
        self.ancestors = []
        self.side_capture = None

    def _finish_side_capture(self):
        capture, self.side_capture = self.side_capture, None
        if capture is not None and capture["in_projects"]:
            text = " ".join("".join(capture["parts"]).split())
            self.row_states.append((text, capture["line"]))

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
            if "canonical" in (a.get("rel") or "").lower().split():
                self.canonicals.append((a["href"], line))
            else:
                self.loads.append((a["href"], line))
        if tag == "meta":
            for key in ("property", "name"):
                value = (a.get(key) or "").lower()
                if value.startswith("og:") or value.startswith("twitter:"):
                    self.social_meta.append(("%s=%s" % (key, a.get(key)), line))
        if tag == "div" and "side" in (a.get("class") or "").split() and self.side_capture is None:
            in_projects = any(t == "section" and at.get("id") == "projects" for t, at in self.ancestors)
            self.side_capture = {"parts": [], "line": line, "in_projects": in_projects,
                                 "depth": len(self.ancestors)}
        if tag == "img" and "alt" not in a:
            self.problems.append("line %d: image without alt" % line)
        if tag in ("input", "select", "textarea") and a.get("type") != "hidden":
            if not any(t == "label" for t, _ in self.stack) and "aria-label" not in a:
                self.problems.append("line %d: %s without a label" % (line, tag))
        if "style" in a:
            self.problems.append("line %d: style attribute (blocked by the content security policy)" % line)
        if tag not in VOID:
            self.stack.append((tag, line))
            self.ancestors.append((tag, a))

    def handle_data(self, data):
        if self.side_capture is not None:
            self.side_capture["parts"].append(data)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()
            if self.ancestors:
                self.ancestors.pop()
            if self.side_capture is not None and len(self.ancestors) == self.side_capture["depth"]:
                self._finish_side_capture()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.side_capture is not None and tag == "div" and len(self.ancestors) == self.side_capture["depth"] + 1:
            self._finish_side_capture()
        if not self.stack or self.stack[-1][0] != tag:
            open_tag = "%s from line %d" % self.stack[-1] if self.stack else "nothing"
            self.problems.append("line %d: </%s> closes %s" % (self.getpos()[0], tag, open_tag))
            while self.stack and self.stack.pop()[0] != tag:
                pass
            while self.ancestors and self.ancestors.pop()[0] != tag:
                pass
            if self.side_capture is not None and len(self.ancestors) <= self.side_capture["depth"]:
                self._finish_side_capture()
            return
        self.stack.pop()
        if self.ancestors:
            self.ancestors.pop()


def check_css(site):
    problems, referenced = [], set()
    root = site.resolve()
    for css in sorted(site.rglob("*.css")):
        css_rel = css.relative_to(site).as_posix()
        for url in re.findall(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", css.read_text(encoding="utf-8")):
            url = url.strip()
            if not url or url.startswith("#") or url.lower().startswith("data:"):
                continue
            if re.match(r"^([a-z][a-z0-9+.-]*:)?//", url, re.I) or re.match(r"^[a-z][a-z0-9+.-]*:", url, re.I):
                problems.append("%s: CSS url() loads from outside the site: %s" % (css_rel, url))
                continue
            rel = urllib.parse.unquote(url.split("#")[0].split("?")[0])
            if not rel:
                continue
            target = (root / rel.lstrip("/")).resolve() if rel.startswith("/") else (css.parent / rel).resolve()
            referenced.add(target)
            if not target.is_file():
                try:
                    shown = target.relative_to(root).as_posix()
                except ValueError:
                    shown = str(target)
                problems.append("%s: CSS url() target missing: %s (resolved %s)" % (css_rel, url, shown))
    for font in sorted(p for p in site.rglob("*") if p.is_file() and p.suffix.lower() in FONT_SUFFIXES):
        if font.resolve() not in referenced:
            problems.append("orphan font shipped but never referenced by CSS: %s" % font.relative_to(site).as_posix())
    return problems


def check_site(site):
    problems, pages, texts = [], {}, {}
    for path in sorted(site.glob("*.html")):
        text = path.read_text(encoding="utf-8")
        page = Page()
        page.feed(text)
        page.close()
        pages[path.name] = page
        texts[path.name] = text
    if not pages:
        return ["no HTML pages in %s" % site], 0

    def check_prefixed_404(url, line, found, kind):
        stripped = url[len(PROJECT_PREFIX):] if url.startswith(PROJECT_PREFIX) else ""
        target, _, fragment = stripped.partition("#")
        rel = urllib.parse.unquote(target.split("?")[0]) or "index.html"
        if not (site / rel).is_file():
            found.append("line %d: 404 %s with %s prefix targets missing file %s (resolved %s)"
                         % (line, kind, PROJECT_PREFIX, url, rel))
        elif fragment and "=" not in fragment and rel in pages and fragment not in pages[rel].ids:
            found.append("line %d: 404 %s with %s prefix targets missing anchor %s"
                         % (line, kind, PROJECT_PREFIX, url))

    # Stage 2: sitemap.xml (existence, XML parse, forbidden elements, duplicate locs).
    sitemap_problems, sitemap_locs, sitemap_parsed = [], [], False
    sitemap_path = site / "sitemap.xml"
    if not sitemap_path.is_file():
        sitemap_problems.append("sitemap.xml: missing sitemap.xml")
    else:
        try:
            sitemap_root = xml.etree.ElementTree.fromstring(sitemap_path.read_text(encoding="utf-8"))
        except xml.etree.ElementTree.ParseError as exc:
            sitemap_problems.append("sitemap.xml: does not parse as XML: %s" % exc)
        else:
            sitemap_parsed = True
            for elem in sitemap_root.iter():
                local = elem.tag.rsplit("}", 1)[-1] if isinstance(elem.tag, str) else ""
                if local in ("lastmod", "priority", "changefreq"):
                    sitemap_problems.append("sitemap.xml: forbidden <%s> element" % local)
                if local == "loc":
                    sitemap_locs.append((elem.text or "").strip())
            if len(sitemap_locs) != len(set(sitemap_locs)):
                sitemap_problems.append("sitemap.xml: duplicate <loc> values")

    links = 0
    canonical_set = set()
    for name, page in pages.items():
        found = list(page.problems)
        found += ["<%s> from line %d is never closed" % item for item in page.stack]
        found += ["duplicate id %s" % i for i in sorted({i for i in page.ids if page.ids.count(i) > 1})]
        if page.h1 != 1:
            found.append("%d h1 headings (want 1)" % page.h1)
        if not page.lang or not page.title:
            found.append("no lang attribute or no title")
        # Stage 2 (1): canonical links, exempt from the generic load checks below.
        if name == "404.html":
            if page.canonicals:
                found.append("canonical present on 404.html (want none): %s"
                             % ", ".join(href for href, _ in page.canonicals))
        else:
            canonical_set.update(href for href, _ in page.canonicals)
            if len(page.canonicals) != 1:
                found.append("%d canonical links (want 1)" % len(page.canonicals))
            elif page.canonicals[0][0] != canon_expected(name):
                found.append("line %d: canonical %s (want %s)"
                             % (page.canonicals[0][1], page.canonicals[0][0], canon_expected(name)))
        # Stage 2 (4): no og:/twitter: meta tags anywhere.
        for value, line in page.social_meta:
            found.append("line %d: og:/twitter: meta tag forbidden: %s" % (line, value))
        # Stage 2 (5): mandated status sentence, byte-identical counts.
        want_status = 1 if name in STATUS_PAGES else 0
        got_status = texts[name].count(STATUS_SENTENCE)
        if got_status != want_status:
            found.append("mandated status sentence count %d (want %d)" % (got_status, want_status))
        got_released = texts[name].count("released together")
        if got_released != want_status:
            found.append("'released together' count %d (want %d, only inside the mandated status sentence)"
                         % (got_released, want_status))
        # Stage 2 (6): project state cells inside section#projects on index.html.
        for state, line in page.row_states:
            if state not in ROW_STATES:
                found.append("line %d: project state cell %r (want Running|Planned|Published)" % (line, state))
        for url, line in page.loads:
            if url.startswith(PROJECT_PREFIX) or url == PROJECT_PREFIX.rstrip("/"):
                if name == "404.html":
                    check_prefixed_404(url, line, found, "load")
                else:
                    found.append("line %d: %s-prefixed load on a non-404 page: %s" % (line, PROJECT_PREFIX, url))
                continue
            if name == "404.html" and url and not url.startswith("#") and not url.startswith("//") \
                    and not re.match(r"^[a-z]+:", url):
                found.append("line %d: 404 internal load without %s prefix: %s" % (line, PROJECT_PREFIX, url))
                continue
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
            # Stage 2 (2): prefixed hrefs resolve on 404.html and are findings elsewhere.
            if url.startswith(PROJECT_PREFIX) or url == PROJECT_PREFIX.rstrip("/"):
                if name == "404.html":
                    check_prefixed_404(url, line, found, "link")
                else:
                    found.append("line %d: %s-prefixed link on a non-404 page: %s" % (line, PROJECT_PREFIX, url))
                continue
            if name == "404.html" and url and not url.startswith("#") and not url.startswith("//"):
                found.append("line %d: 404 internal link without %s prefix: %s" % (line, PROJECT_PREFIX, url))
                continue
            target, _, fragment = url.partition("#")
            target = target or name
            if not (site / urllib.parse.unquote(target)).is_file():
                found.append("line %d: link to missing file %s" % (line, url))
            elif fragment and "=" not in fragment and target in pages and fragment not in pages[target].ids:
                found.append("line %d: link to missing anchor %s" % (line, url))
        problems += ["%s: %s" % (name, f) for f in found]
    problems += sitemap_problems
    if "404.html" not in pages:
        problems.append("404.html: missing 404.html")
    # Stage 2 (1)+(3): sitemap loc set equals both the canonical set and the builder canon() set.
    if sitemap_parsed:
        if canon_expected("404.html") in sitemap_locs:
            problems.append("sitemap.xml: 404.html must be excluded from the sitemap")
        if set(sitemap_locs) != canonical_set:
            problems.append("sitemap.xml: loc set differs from canonical set (sitemap only: %s; canonical only: %s)"
                            % (sorted(set(sitemap_locs) - canonical_set), sorted(canonical_set - set(sitemap_locs))))
        expected_set = {canon_expected(n) for n in pages if n != "404.html"}
        if set(sitemap_locs) != expected_set:
            problems.append("sitemap.xml: loc set differs from builder canon() set for emitted pages "
                            "(sitemap only: %s; expected only: %s)"
                            % (sorted(set(sitemap_locs) - expected_set), sorted(expected_set - set(sitemap_locs))))
    problems += check_css(site)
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
