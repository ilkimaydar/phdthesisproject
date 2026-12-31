#!/usr/bin/env python3
"""Turn Markdown files into one plain, good-looking Word document (for plans and reports that are read, not submitted).

Usage:
  python tools/md_to_docx.py out.docx "Document title" in1.md [in2.md ...] [options]
    --font NAME      body font (default Calibri; Aptos is the other good choice)
    --date TEXT      date on the title page (default: today)
    --toc-depth N    heading levels in the table of contents (default 2)
    --no-breaks      do not start each input file on a new page
    --no-word        do not use Word at all (the table of contents then has no page numbers until Word updates it: F9)
    --pdf FILE       also export a PDF through Word
An existing out.docx is not overwritten; the new file gets "_v2", "_v3", ... in its name.

Converts: headings, paragraphs, bold, italic, strikethrough, code, fenced and indented code blocks, bullet, numbered and task
lists (nested), pipe tables, block quotes (line breaks kept, Obsidian callouts), links, images (PNG, JPEG), horizontal rules.
Standard library only. Word is used only, when installed, to put page numbers into the table of contents and for --pdf; it
runs as a separate hidden instance that is closed again.

Example:  python tools/md_to_docx.py report.docx "Tools of this repository" tools/README.md --no-word
"""
import base64
import datetime
import html
import io
import json
import os
import pathlib
import re
import struct
import subprocess
import sys
import zipfile
import xml.dom.minidom
from xml.sax.saxutils import escape

PAGE_W, PAGE_H, MARGIN = 12240, 15840, 1440  # US letter, 1 inch margins (twips)
TEXT_W = PAGE_W - 2 * MARGIN
W_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

# ---------------------------------------------------------------- Markdown blocks
FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})\s*([^`]*)$")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?:\s+(.*?))?(?:\s+#+)?\s*$")
RULE = re.compile(r"^ {0,3}([-*_])\s*(?:\1\s*){2,}$")
LIST = re.compile(r"^(\s*)([-*+]|\d{1,9}[.)])(\s+|$)(.*)$")
DIVIDER = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")


def indent_of(line):
    expanded = line.expandtabs(4)
    return len(expanded) - len(expanded.lstrip(" "))


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells, cur, ticks, i = [], "", False, 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur, i = cur + "|", i + 2
            continue
        if c == "`":
            ticks = not ticks
        if c == "|" and not ticks:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += c
        i += 1
    cells.append(cur.strip())
    return cells


def is_table(lines, i):
    return "|" in lines[i] and i + 1 < len(lines) and "|" in lines[i + 1] + "" and "-" in lines[i + 1] and DIVIDER.match(lines[i + 1]) is not None


def starts_block(lines, i):
    line = lines[i]
    return bool(FENCE.match(line) or HEADING.match(line) or RULE.match(line) or LIST.match(line) or line.lstrip().startswith(">") or is_table(lines, i))


def parse(lines, keep_breaks=False):
    blocks, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        m = FENCE.match(line)
        if m:
            indent, fence, body = len(m.group(1)), m.group(2), []
            i += 1
            while i < n and not re.match(r"^ {0,3}%s{%d,}\s*$" % (re.escape(fence[0]), len(fence)), lines[i]):
                body.append(lines[i][min(indent, indent_of(lines[i])):])
                i += 1
            i += 1
            blocks.append(("code", body))
            continue
        m = HEADING.match(line)
        if m:
            blocks.append(("heading", len(m.group(1)), m.group(2) or ""))
            i += 1
            continue
        if RULE.match(line):
            blocks.append(("rule",))
            i += 1
            continue
        if is_table(lines, i):
            header = split_row(line)
            aligns = []
            for spec in split_row(lines[i + 1]):
                aligns.append("center" if spec.startswith(":") and spec.endswith(":") else "right" if spec.endswith(":") else "left" if spec.startswith(":") else None)
            i += 2
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i] and not FENCE.match(lines[i]):
                rows.append(split_row(lines[i]))
                i += 1
            blocks.append(("table", header, aligns, rows))
            continue
        if line.lstrip().startswith(">"):
            body = []
            while i < n and lines[i].strip() and (lines[i].lstrip().startswith(">") or not starts_block(lines, i)):
                body.append(re.sub(r"^\s*> ?", "", lines[i]))
                i += 1
            title = None
            m = re.match(r"^\[!(\w+)\][+-]?\s*(.*)$", body[0].strip()) if body else None
            if m:
                title, body = m.group(2) or m.group(1).title(), body[1:]
            blocks.append(("quote", title, parse(body, keep_breaks=True)))
            continue
        if LIST.match(line):
            items, indents = [], []
            while i < n:
                m = LIST.match(lines[i])
                if not m or RULE.match(lines[i]):
                    break
                indent = len(m.group(1).expandtabs(4))
                column = indent + len(m.group(2)) + max(1, min(len(m.group(3)), 4))
                body = [m.group(4)]
                i += 1
                while i < n:
                    cur = lines[i]
                    if not cur.strip():
                        j = i + 1
                        while j < n and not lines[j].strip():
                            j += 1
                        if j < n and indent_of(lines[j]) >= column and not LIST.match(lines[j]):
                            body.append("")
                            i += 1
                            continue
                        break
                    if LIST.match(cur):
                        break
                    if indent_of(cur) > indent:
                        body.append(cur.expandtabs(4)[min(column, indent_of(cur)):])
                    elif not starts_block(lines, i) and body[-1].strip():
                        body.append(cur.strip())
                    else:
                        break
                    i += 1
                while indents and indent < indents[-1]:
                    indents.pop()
                if not indents or indent > indents[-1]:
                    indents.append(indent)
                marker = m.group(2)
                items.append({"level": min(len(indents) - 1, 8), "ordered": marker[0].isdigit(),
                              "number": int(marker[:-1]) if marker[0].isdigit() else None, "blocks": parse(body, keep_breaks)})
                j = i
                while j < n and not lines[j].strip():
                    j += 1
                if j < n and LIST.match(lines[j]) and not RULE.match(lines[j]):
                    i = j
                    continue
                break
            blocks.append(("list", items))
            continue
        if indent_of(line) >= 4:
            body = []
            while i < n and (not lines[i].strip() or indent_of(lines[i]) >= 4):
                body.append(lines[i].expandtabs(4)[4:])
                i += 1
            while body and not body[-1].strip():
                body.pop()
            blocks.append(("code", body))
            continue
        body = [line]
        i += 1
        while i < n and lines[i].strip() and not starts_block(lines, i):
            body.append(lines[i])
            i += 1
        text = ""
        for j, part in enumerate(body):
            hard = part.endswith("  ") or part.endswith("\\")
            piece = part.strip().rstrip("\\").rstrip()
            text += piece
            if j < len(body) - 1:
                label = re.match(r"^\s*(To|From|Cc|Subject|Date):\s", body[j + 1])
                text += "\n" if hard or keep_breaks or label else " "
        blocks.append(("para", text))
    return blocks


# ---------------------------------------------------------------- inline markup
INLINE = re.compile(
    r"(?P<tick>`+)(?P<code>.+?)(?P=tick)(?!`)"
    r"|\\(?P<esc>[\\`*_{}\[\]()#+\-.!|<>~])"
    r"|!\[(?P<alt>[^\]]*)\]\((?P<src>[^)\s]+)[^)]*\)"
    r"|\[(?P<ltext>(?:[^\[\]]|\[[^\]]*\])+)\]\((?P<url>(?:[^()\s]|\([^()\s]*\))+)(?:\s+\"[^\"]*\")?\)"
    r"|\[\[(?P<wiki>[^\]|]+)(?:\|(?P<walias>[^\]]+))?\]\]"
    r"|<(?P<aurl>(?:https?://|mailto:)[^>\s]+)>"
    r"|(?P<bare>https?://[^\s<>()\[\]`]*[^\s<>()\[\].,;:!?'\"`*])"
    r"|(?P<br><br\s*/?>|\n)"
    r"|(?P<comment><!--.*?-->)"
    r"|\*\*\*(?P<bi>(?=\S).+?(?<=\S))\*\*\*"
    r"|\*\*(?P<bold>(?=\S).+?(?<=\S))\*\*"
    r"|(?<![A-Za-z0-9_])__(?P<bold2>(?=\S).+?(?<=\S))__(?![A-Za-z0-9_])"
    r"|~~(?P<strike>(?=\S).+?(?<=\S))~~"
    r"|(?<!\*)\*(?P<ital>(?=[^\s*]).+?(?<=[^\s*]))\*(?!\*)"
    r"|(?<![A-Za-z0-9_])_(?P<ital2>(?=[^\s_]).+?(?<=[^\s_]))_(?![A-Za-z0-9_])")


class Document:
    def __init__(self, depth):
        self.body = []
        self.links = {}
        self.media = []
        self.nums = []  # start values of the numbered lists
        self.headings = []  # (level, plain text, bookmark)
        self.depth = depth
        self.base = pathlib.Path(".")
        self.warnings = []

    # ---- runs
    def run(self, text, style):
        props = ""
        if style.get("link"):
            props += '<w:rStyle w:val="Hyperlink"/>'
        if style.get("code"):
            props += '<w:rStyle w:val="CodeChar"/>' if not style.get("link") else '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
        if style.get("b"):
            props += "<w:b/><w:bCs/>"
        if style.get("i"):
            props += "<w:i/><w:iCs/>"
        if style.get("s"):
            props += "<w:strike/>"
        out = []
        for k, part in enumerate(text.split("\t")):
            if k:
                out.append("<w:r><w:tab/></w:r>")
            if part:
                out.append('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % ("<w:rPr>%s</w:rPr>" % props if props else "", escape(clean_xml(part))))
        return "".join(out)

    def link(self, url, inner):
        rid = self.links.setdefault(url, "rIdLink%d" % (len(self.links) + 1))
        return '<w:hyperlink r:id="%s" w:history="1">%s</w:hyperlink>' % (rid, inner)

    def inline(self, text, **style):
        out, last = [], 0
        for m in INLINE.finditer(text):
            if m.start() > last:
                out.append(self.run(html.unescape(text[last:m.start()]), style))
            last = m.end()
            if m.group("code") is not None:
                code = m.group("code")
                if code.startswith(" ") and code.endswith(" ") and code.strip():
                    code = code[1:-1]
                out.append(self.run(code, dict(style, code=True)))
            elif m.group("esc") is not None:
                out.append(self.run(m.group("esc"), style))
            elif m.group("src") is not None:
                out.append(self.image(m.group("src"), m.group("alt"), style))
            elif m.group("url") is not None:
                url, label = m.group("url"), m.group("ltext")
                if re.match(r"(https?|mailto):", url) and not style.get("link"):
                    out.append(self.link(url, self.inline(label, **dict(style, link=True))))
                else:
                    out.append(self.inline(label, **style))
            elif m.group("wiki") is not None:
                out.append(self.run(m.group("walias") or m.group("wiki"), style))
            elif m.group("aurl") is not None or m.group("bare") is not None:
                url = m.group("aurl") or m.group("bare")
                out.append(self.run(url, style) if style.get("link") else self.link(url, self.run(url, dict(style, link=True))))
            elif m.group("br") is not None:
                out.append("<w:r><w:br/></w:r>")
            elif m.group("comment") is not None:
                pass
            elif m.group("bi") is not None:
                out.append(self.inline(m.group("bi"), **dict(style, b=True, i=True)))
            elif m.group("bold") is not None or m.group("bold2") is not None:
                out.append(self.inline(m.group("bold") or m.group("bold2"), **dict(style, b=True)))
            elif m.group("strike") is not None:
                out.append(self.inline(m.group("strike"), **dict(style, s=True)))
            else:
                out.append(self.inline(m.group("ital") or m.group("ital2"), **dict(style, i=True)))
        if last < len(text):
            out.append(self.run(html.unescape(text[last:]), style))
        return "".join(out)

    def image(self, src, alt, style):
        path = (self.base / src).resolve() if not re.match(r"\w+://", src) else None
        data = path.read_bytes() if path and path.is_file() and path.suffix.lower() in (".png", ".jpg", ".jpeg") else None
        size = picture_size(data) if data else None
        if not size:
            self.warnings.append("image not embedded: %s" % src)
            return self.run("[image: %s]" % (alt or src), dict(style, i=True))
        n = len(self.media) + 1
        ext = path.suffix.lower().lstrip(".")
        self.media.append(("rIdImg%d" % n, "media/image%d.%s" % (n, ext), data))
        width = min(TEXT_W / 1440.0, size[0] / 150.0)
        height = width * size[1] / size[0]
        if height > 8.0:
            width, height = width * 8.0 / height, 8.0
        cx, cy = int(width * 914400), int(height * 914400)
        return ('<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:docPr id="%d" name="Picture %d" descr="%s"/>'
                '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="%d" name="image%d"/><pic:cNvPicPr/></pic:nvPicPr>'
                '<pic:blipFill><a:blip r:embed="rIdImg%d"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
                % (cx, cy, n, n, escape(alt, {'"': "&quot;"}), n, n, n, cx, cy))

    # ---- blocks
    def para(self, style, runs, extra=""):
        head = '<w:pStyle w:val="%s"/>' % style if style else ""
        return "<w:p><w:pPr>%s%s</w:pPr>%s</w:p>" % (head, extra, runs)

    def render(self, blocks, quote=0, indent=0, page_break=False):
        for block in blocks:
            kind = block[0]
            brk = "<w:pageBreakBefore/>" if page_break else ""
            if page_break and kind != "heading":
                self.body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
                brk = ""
            page_break = False
            left = indent + 567 * quote
            ind = '<w:ind w:left="%d"/>' % left if left else ""
            if kind == "heading":
                level, text = min(block[1], 4), block[2]
                runs = self.inline(text)
                if level <= self.depth and not quote:
                    name = "_Toc%06d" % (len(self.headings) + 1)
                    self.headings.append((level, plain_text(runs), name))
                    runs = '<w:bookmarkStart w:id="%d" w:name="%s"/>%s<w:bookmarkEnd w:id="%d"/>' % (len(self.headings), name, runs, len(self.headings))
                self.body.append(self.para("Heading%d" % level, runs, brk + ind))
            elif kind == "para":
                self.body.append(self.para("Quote" if quote else None, self.inline(block[1]), ind if quote > 1 or indent else ""))
            elif kind == "rule":
                self.body.append(self.para(None, "", '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="A6A6A6"/></w:pBdr><w:spacing w:before="120" w:after="200"/>' + ind))
            elif kind == "code":
                for line in block[1] or [""]:
                    self.body.append(self.para("CodeBlock", self.run(line.expandtabs(4), {}), '<w:ind w:left="%d"/>' % (left + 144) if left else ""))
                self.body.append(self.para("Spacer", ""))
            elif kind == "quote":
                if block[1]:
                    self.body.append(self.para("Quote", self.inline(block[1], b=True), ind if quote or indent else ""))
                self.render(block[2], quote=quote + 1, indent=indent)
            elif kind == "list":
                self.list(block[1], quote, indent)
            elif kind == "table":
                self.table(block[1], block[2], block[3], left)

    def list(self, items, quote, indent):
        current = {}  # level -> num id of the numbered list running there
        for item in items:
            level = item["level"]
            for deeper in [k for k in current if k > level]:
                del current[deeper]
            first = item["blocks"][0] if item["blocks"] and item["blocks"][0][0] == "para" else None
            text = first[1] if first else ""
            task = re.match(r"^\[([ xX])\]\s+(.*)$", text, flags=re.S)
            if task:
                text = ("\u2612 " if task.group(1) != " " else "\u2610 ") + task.group(2)
            if item["ordered"]:
                if level not in current:
                    self.nums.append((level, item["number"]))
                    current[level] = len(self.nums) + 1  # numId 1 is the bullet list
                num = current[level]
            else:
                current.pop(level, None)
                num = 1
            left = 720 + 360 * level + indent + 567 * quote
            extra = '<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="%d"/></w:numPr>' % (level, num)
            if quote or indent:
                extra += '<w:ind w:left="%d" w:hanging="360"/>' % left
            self.body.append(self.para("ListParagraph", self.inline(text), extra))
            rest = item["blocks"][1 if first else 0:]
            if rest:
                self.render(rest, quote=quote, indent=720 + 360 * level + indent)

    def table(self, header, aligns, rows, left):
        ncol = len(header)
        rows = [r[:ncol] + [""] * (ncol - len(r[:ncol])) for r in rows]
        aligns = (aligns + [None] * ncol)[:ncol]
        everything = [header] + rows
        shown = [[visible(c) for c in r] for r in everything]
        mono = [[1.15 if "`" in c else 1.0 for c in r] for r in everything]
        natural = [int(max(text_width(r[c], ri == 0) * mono[ri][c] for ri, r in enumerate(shown))) + 320 for c in range(ncol)]
        minimum = [min(int(max(text_width(w, ri == 0) * mono[ri][c] for ri, r in enumerate(shown) for w in (r[c].split() or [""]))) + 320, 4200)
                   for c in range(ncol)]
        avail = TEXT_W - left
        if sum(natural) <= avail:
            widths = natural
            if sum(widths) > 0.6 * avail:
                widths = [w * avail / sum(natural) for w in widths]
        elif sum(minimum) >= avail:
            # only the columns with very long words (file paths) give way: one common upper limit for all
            low, high = 0.0, float(max(minimum))
            for _ in range(40):
                mid = (low + high) / 2
                low, high = (low, mid) if sum(min(m, mid) for m in minimum) > avail else (mid, high)
            widths = [min(m, low) for m in minimum]
        else:
            # short columns keep their text on one line; the rest share what remains in proportion to their length
            widths = [None] * ncol
            open_cols = set(range(ncol))
            free = avail
            while True:
                share = free / len(open_cols)
                short = [c for c in open_cols if natural[c] <= min(share, 2200)]
                if not short or len(short) == len(open_cols):
                    break
                for c in short:
                    widths[c] = natural[c]
                    free -= natural[c]
                    open_cols.discard(c)
            base = sum(minimum[c] for c in open_cols)
            weight = {c: max(natural[c] - minimum[c], 1) for c in open_cols}
            if base <= free:
                for c in open_cols:
                    widths[c] = minimum[c] + (free - base) * weight[c] / sum(weight.values())
            else:
                widths = [w * avail / sum(minimum) for w in minimum]
        widths = [max(360, int(w)) for w in widths]
        for c in range(ncol):
            if aligns[c] is None:
                filled = [r[c] for r in shown[1:] if r[c] not in ("", "-", "\u2013", "n/a")]
                if filled and all(re.match(r"^[<>~\u2248+\-\u2212]?\s*\d[\d,. ]*\s*%?$", v) for v in filled):
                    aligns[c] = "right"
        edge = lambda side: '<w:%s w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>' % side
        out = ['<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/>%s<w:tblBorders>%s</w:tblBorders><w:tblLayout w:type="fixed"/>'
               '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>'
               '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>%s</w:tblGrid>'
               % (sum(widths), '<w:tblInd w:w="%d" w:type="dxa"/>' % left if left else "",
                  "".join(edge(s) for s in ("top", "left", "bottom", "right", "insideH", "insideV")),
                  "".join('<w:gridCol w:w="%d"/>' % w for w in widths))]
        for ri, row in enumerate(everything):
            head = ri == 0
            out.append("<w:tr><w:trPr>%s</w:trPr>" % ("<w:cantSplit/><w:tblHeader/>" if head else "<w:cantSplit/>"))
            for c, cell in enumerate(row):
                shade = '<w:shd w:val="clear" w:color="auto" w:fill="DCE6F2"/>' if head else ""
                align = aligns[c] or "left"
                extra = ("<w:keepNext/>" if head or (ri == 1 and len(everything) < 6) else "") + '<w:jc w:val="%s"/>' % align
                out.append('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s</w:tcPr>%s</w:tc>' % (
                    widths[c], shade, self.para("TableText", self.inline(cell, b=True) if head else self.inline(cell), extra)))
            out.append("</w:tr>")
        out.append("</w:tbl>")
        self.body.append("".join(out))
        self.body.append(self.para("Spacer", ""))


def clean_xml(text):
    return re.sub("[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]", "", text)


def plain_text(runs):
    return html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", runs)))


def visible(cell):
    """Roughly the text a table cell will show (for column widths)."""
    cell = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", cell)
    cell = re.sub(r"<br\s*/?>", " ", cell)
    return html.unescape(re.sub(r"\*\*|__|~~|`|(?<!\w)\*|\*(?!\w)", "", cell)).strip()


def text_width(text, bold=False):
    """Approximate width in twips of 10 pt Calibri."""
    total = 0.0
    for ch in text:
        total += 0.27 if ch in "ijl.,:;'|!()[] I" else 0.82 if ch in "mwMW%@" else 0.66 if ch.isupper() else 0.52 if ch.isdigit() else 0.50
    return int(total * 200 * (1.09 if bold else 1.03))


def picture_size(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker == 0xFF:
                i += 1
                continue
            if marker == 0x01 or 0xD0 <= marker <= 0xD9:
                i += 2
                continue
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


# ---------------------------------------------------------------- package parts
def style(sid, name, ppr="", rpr="", based="Normal", kind="paragraph", next_="", extra=""):
    return ('<w:style w:type="%s" w:styleId="%s"><w:name w:val="%s"/>%s%s%s<w:qFormat/>%s%s</w:style>'
            % (kind, sid, name, '<w:basedOn w:val="%s"/>' % based if based else "", '<w:next w:val="%s"/>' % next_ if next_ else "", extra,
               "<w:pPr>%s</w:pPr>" % ppr if ppr else "", "<w:rPr>%s</w:rPr>" % rpr if rpr else ""))


def styles_xml(font):
    size = lambda pt: '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (pt * 2, pt * 2)
    color = lambda c: '<w:color w:val="%s"/>' % c
    mono = '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
    bold = "<w:b/><w:bCs/>"
    heading = lambda level, pt, before, after, hue: style(
        "Heading%d" % level, "heading %d" % level,
        '<w:keepNext/><w:keepLines/><w:spacing w:before="%d" w:after="%d" w:line="240" w:lineRule="auto"/><w:outlineLvl w:val="%d"/>' % (before, after, level - 1),
        bold + color(hue) + size(pt), next_="Normal")
    toc = lambda level, left, rpr: style("TOC%d" % level, "toc %d" % level,
                                        '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="%d"/></w:tabs><w:spacing w:before="%d" w:after="20" w:line="240" w:lineRule="auto"/><w:ind w:left="%d" w:right="567"/>'
                                        % (TEXT_W - 10, 100 if level == 1 else 0, left), rpr, next_="Normal")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles %s><w:docDefaults><w:rPrDefault><w:rPr>'
            '<w:rFonts w:ascii="%s" w:eastAsia="%s" w:hAnsi="%s" w:cs="%s"/>%s<w:lang w:val="en-US" w:eastAsia="en-US" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>'
            '<w:pPrDefault><w:pPr><w:spacing w:after="140" w:line="259" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>' % (W_NS, font, font, font, font, size(11))
            + '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
            + style("Title", "Title", '<w:spacing w:before="2880" w:after="240" w:line="240" w:lineRule="auto"/>', bold + color("1F3864") + size(28))
            + style("Subtitle", "Subtitle", '<w:spacing w:after="120"/>', color("595959") + size(12))
            + heading(1, 17, 360, 200, "1F3864") + heading(2, 13, 280, 120, "1F3864") + heading(3, 12, 220, 80, "2E5597") + heading(4, 11, 180, 60, "2E5597")
            + style("ListParagraph", "List Paragraph", '<w:spacing w:after="60"/><w:ind w:left="720"/>')
            + style("Quote", "Quote", '<w:pBdr><w:left w:val="single" w:sz="18" w:space="10" w:color="8EAADB"/></w:pBdr><w:spacing w:after="80"/><w:ind w:left="567" w:right="284"/>',
                    color("404040"))
            + style("CodeBlock", "Code Block", '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/><w:spacing w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="144" w:right="144"/>',
                    mono + size(9))
            + style("TableText", "Table Text", '<w:spacing w:after="0" w:line="240" w:lineRule="auto"/>', size(10))
            + style("Spacer", "Spacer", '<w:spacing w:after="80" w:line="200" w:lineRule="exact"/>', size(4))
            + style("TOCHeading", "Contents Heading", '<w:spacing w:before="0" w:after="200"/>', bold + color("1F3864") + size(17))
            + toc(1, 0, bold) + toc(2, 284, "") + toc(3, 567, size(10)) + toc(4, 851, size(10))
            + style("Footer", "footer", '<w:spacing w:after="0"/><w:jc w:val="center"/>', color("595959") + size(9))
            + style("CodeChar", "Code Char", rpr=mono + size(10) + '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>', based=None, kind="character")
            + style("Hyperlink", "Hyperlink", rpr=color("0563C1") + '<w:u w:val="single"/>', based=None, kind="character")
            + "</w:styles>")


def numbering_xml(nums):
    def level(i, fmt, text, extra=""):
        return ('<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="%s"/><w:lvlText w:val="%s"/><w:lvlJc w:val="left"/>'
                '<w:pPr><w:ind w:left="%d" w:hanging="360"/></w:pPr>%s</w:lvl>' % (i, fmt, text, 720 + 360 * i, extra))
    bullets = "".join(level(i, "bullet", "\u2022\u2013\u25e6"[i % 3]) for i in range(9))
    numbers = "".join(level(i, ("decimal", "lowerLetter", "lowerRoman")[i % 3], "%%%d." % (i + 1)) for i in range(9))
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering %s>' % W_NS,
           '<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>%s</w:abstractNum>' % bullets,
           '<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="hybridMultilevel"/>%s</w:abstractNum>' % numbers,
           '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>']
    for i, (lvl, start) in enumerate(nums):
        out.append('<w:num w:numId="%d"><w:abstractNumId w:val="1"/><w:lvlOverride w:ilvl="%d"><w:startOverride w:val="%d"/></w:lvlOverride></w:num>' % (i + 2, lvl, start))
    out.append("</w:numbering>")
    return "".join(out)


def toc_xml(headings, pages):
    char = lambda kind: '<w:r><w:fldChar w:fldCharType="%s"/></w:r>' % kind
    instr = lambda text: '<w:r><w:instrText xml:space="preserve"> %s </w:instrText></w:r>' % text
    out = []
    depth = max([h[0] for h in headings] or [1])
    for i, (level, text, name) in enumerate(headings):
        begin = char("begin") + instr('TOC \\o "1-%d" \\h \\z \\u' % depth) + char("separate") if i == 0 else ""
        number = ""
        if pages:
            number = ("<w:r><w:tab/></w:r>" + char("begin") + instr("PAGEREF %s \\h" % name) + char("separate")
                      + "<w:r><w:t>%d</w:t></w:r>" % pages[i] + char("end"))
        end = char("end") if i == len(headings) - 1 else ""
        out.append('<w:p><w:pPr><w:pStyle w:val="TOC%d"/></w:pPr>%s<w:hyperlink w:anchor="%s" w:history="1"><w:r><w:t xml:space="preserve">%s</w:t></w:r>%s</w:hyperlink>%s</w:p>'
                   % (level, begin, name, escape(text), number, end))
    return "".join(out)


def write_docx(out, doc, title, date, sources, font, pages):
    head = [doc.para("Title", doc.run(title, {})), doc.para("Subtitle", doc.run(date, {})),
            doc.para("Subtitle", doc.run("From: " + ", ".join(sources), {}), '<w:spacing w:before="240"/>'),
            '<w:p><w:r><w:br w:type="page"/></w:r></w:p>']
    if doc.headings:
        head += [doc.para("TOCHeading", doc.run("Contents", {})), toc_xml(doc.headings, pages), '<w:p><w:r><w:br w:type="page"/></w:r></w:p>']
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/><w:footerReference w:type="first" r:id="rIdFirst"/>'
            '<w:pgSz w:w="%d" w:h="%d"/><w:pgMar w:top="%d" w:right="%d" w:bottom="%d" w:left="%d" w:header="708" w:footer="708" w:gutter="0"/>'
            '<w:cols w:space="708"/><w:titlePg/></w:sectPr>' % (PAGE_W, PAGE_H, MARGIN, MARGIN, MARGIN, MARGIN))
    document = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document %s><w:body>%s%s%s</w:body></w:document>' % (W_NS, "".join(head), "".join(doc.body), sect)
    xml_head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    footer = (xml_head + '<w:ftr %s><w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
              '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r>'
              '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>' % W_NS)
    first = xml_head + '<w:ftr %s><w:p/></w:ftr>' % W_NS
    wml = "application/vnd.openxmlformats-officedocument.wordprocessingml."
    types = (xml_head + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
             '<Default Extension="png" ContentType="image/png"/><Default Extension="jpg" ContentType="image/jpeg"/><Default Extension="jpeg" ContentType="image/jpeg"/>'
             '<Override PartName="/word/document.xml" ContentType="%sdocument.main+xml"/><Override PartName="/word/styles.xml" ContentType="%sstyles+xml"/>'
             '<Override PartName="/word/numbering.xml" ContentType="%snumbering+xml"/><Override PartName="/word/settings.xml" ContentType="%ssettings+xml"/>'
             '<Override PartName="/word/footer1.xml" ContentType="%sfooter+xml"/><Override PartName="/word/footer2.xml" ContentType="%sfooter+xml"/>'
             '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>'
             % (wml, wml, wml, wml, wml, wml))
    rel = lambda rid, kind, target, ext=False: '<Relationship Id="%s" Type="%s/%s" Target="%s"%s/>' % (
        rid, REL, kind, escape(target, {'"': "&quot;"}), ' TargetMode="External"' if ext else "")
    wrap = lambda body: xml_head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % body
    root_rels = wrap(rel("rId1", "officeDocument", "word/document.xml")
                     + '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>')
    doc_rels = wrap(rel("rIdStyles", "styles", "styles.xml") + rel("rIdNumbering", "numbering", "numbering.xml") + rel("rIdSettings", "settings", "settings.xml")
                    + rel("rIdFooter", "footer", "footer1.xml") + rel("rIdFirst", "footer", "footer2.xml")
                    + "".join(rel(rid, "hyperlink", url, True) for url, rid in doc.links.items())
                    + "".join(rel(rid, "image", target) for rid, target, _ in doc.media))
    settings = (xml_head + '<w:settings %s><w:defaultTabStop w:val="720"/><w:characterSpacingControl w:val="doNotCompress"/>'
                '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>' % W_NS)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    core = (xml_head + '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" '
            'xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>%s</dc:title>'
            '<dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created></cp:coreProperties>' % (escape(title), now))
    parts = {"[Content_Types].xml": types, "_rels/.rels": root_rels, "word/document.xml": document, "word/styles.xml": styles_xml(font),
             "word/numbering.xml": numbering_xml(doc.nums), "word/settings.xml": settings, "word/footer1.xml": footer, "word/footer2.xml": first,
             "word/_rels/document.xml.rels": doc_rels, "docProps/core.xml": core}
    for name, text in parts.items():
        xml.dom.minidom.parseString(text.encode("utf-8"))
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in parts.items():
            z.writestr(name, text.encode("utf-8"))
        for _, target, data in doc.media:
            z.writestr("word/" + target, data)
    out.write_bytes(buffer.getvalue())


# ---------------------------------------------------------------- Word (optional)
WORD_PS = r"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$word = New-Object -ComObject Word.Application
if ($word.Documents.Count -ne 0) { throw 'this Word instance holds documents of someone else; not touching it' }
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($env:MD_DOCX, $false, $true)
    $doc.Repaginate()
    $pages = @()
    if ($env:MD_NAMES) { $pages = @($env:MD_NAMES.Split(',') | ForEach-Object { [int]$doc.Bookmarks.Item($_).Range.Information(3) }) }
    if ($env:MD_PDF) { $doc.ExportAsFixedFormat($env:MD_PDF, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1) }
    $total = $doc.ComputeStatistics(2)
    $doc.Close($false)
    Write-Output ('RESULT ' + (@{ pages = @($pages); total = $total } | ConvertTo-Json -Compress))
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
"""


def run_word(docx, names=(), pdf=None):
    env = dict(os.environ, MD_DOCX=str(docx.resolve()), MD_NAMES=",".join(names), MD_PDF=str(pdf.resolve()) if pdf else "")
    cmd = ["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", base64.b64encode(WORD_PS.encode("utf-16-le")).decode("ascii")]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300, env=env)
    except (OSError, subprocess.TimeoutExpired) as e:
        print("Word step skipped: %s" % e, file=sys.stderr)
        return None
    for line in r.stdout.splitlines():
        if line.startswith("RESULT "):
            return json.loads(line[7:])
    print("Word step failed: %s" % (r.stderr or r.stdout)[-500:], file=sys.stderr)
    return None


def free_name(path):
    n, out = 1, path
    while out.exists():
        n += 1
        out = path.with_name("%s_v%d%s" % (path.stem, n, path.suffix))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args, options, flags = [], {"--font": "Calibri", "--date": None, "--toc-depth": "2", "--pdf": None}, set()
    it = iter(sys.argv[1:])
    for a in it:
        if a in options:
            options[a] = next(it, None)
        elif a in ("--no-breaks", "--no-word"):
            flags.add(a)
        elif a.startswith("--"):
            sys.exit("unknown option %s" % a)
        else:
            args.append(a)
    if len(args) < 3 or not args[0].lower().endswith(".docx"):
        print(__doc__)
        return 2
    out, title, inputs = pathlib.Path(args[0]), args[1], [pathlib.Path(a) for a in args[2:]]
    missing = [str(p) for p in inputs if not p.is_file()]
    if missing:
        sys.exit("no such file: %s" % ", ".join(missing))
    today = datetime.date.today()
    date = options["--date"] or "%s %d, %d" % (today.strftime("%B"), today.day, today.year)
    doc = Document(int(options["--toc-depth"]))
    for n, path in enumerate(inputs):
        text = path.read_text(encoding="utf-8-sig")
        text = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", text, flags=re.S)
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        doc.base = path.parent
        doc.render(parse(text.split("\n")), page_break=n > 0 and "--no-breaks" not in flags)
    out.parent.mkdir(parents=True, exist_ok=True)
    out = free_name(out)
    names = [p.name for p in inputs]
    write_docx(out, doc, title, date, names, options["--font"], None)
    total = None
    pdf = free_name(pathlib.Path(options["--pdf"])) if options["--pdf"] else None
    if "--no-word" not in flags:
        first = run_word(out, [h[2] for h in doc.headings])
        if first:
            if doc.headings:
                write_docx(out, doc, title, date, names, options["--font"], first["pages"])  # same layout, now with page numbers
            total = first["total"]
            if pdf:
                pdf.parent.mkdir(parents=True, exist_ok=True)
                second = run_word(out, pdf=pdf)
                total = second["total"] if second else total
    elif pdf:
        print("--pdf needs Word; not written with --no-word", file=sys.stderr)
    for w in doc.warnings:
        print("warning: " + w)
    print("written %s (%d headings in contents%s%s)" % (out, len(doc.headings), ", %d pages" % total if total else "",
                                                      ", PDF %s" % pdf if pdf and pdf.exists() else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
