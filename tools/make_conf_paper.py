#!/usr/bin/env python3
"""Build an IEEE-style conference Word paper (US letter) from a Markdown-dialect source.

Usage:
  python tools/make_conf_paper.py build <paper folder> [--template FILE] [--no-measure] [--log FILE]
        write the next version <folder>/builds/<slug>_vNN.docx (and, with Word on Windows, the PDF and the page count)
  python tools/make_conf_paper.py check <paper folder> [--template FILE] [--no-word]
        report placeholders, figure mentions, captions, symbols in title and abstract, small letters, image resolution,
        PDF links, bookmarks and fonts, ink outside the columns (exit code 1 if anything is reported)

The template is IEEE's own "conference template, US letter" Word file, which is not part of this repository. Get it from
https://www.ieee.org/conferences/publishing/templates.html and save it as an ordinary .docx (not Strict Open XML;
tools/word_tools.ps1 -Action convert does that). Pass it with --template, set IEEE_TEMPLATE, or put it in tools/templates/.

Source: <folder>/paper.md, optionally <folder>/charts.json and <folder>/figures/. Every build is a new version; nothing is
overwritten. Standard library only. Word (through PowerShell) is optional and used only to measure and to export the PDF.

Markdown dialect (blank-line separated blocks):
  front matter between --- lines: title (required), authors (separated by ;), slug, and the optional switches
                        table_style: ieee      thin IEEE rules (top, below header, bottom), numbers aligned on the decimal point
                        footer: none           omit the template's first-page footer with the placeholder copyright line
                        chart_palette: color   blue/orange/green/grey palette for bar and line charts, 8 pt data labels
                        caption_style: finding the first sentence of each figure caption (and of a table caption with two
                                               or more sentences) is printed bold
  # Abstract            then one paragraph (words only: no symbols, no mathematics, no citations)
  ## Heading            numbered Heading 1;  ### Heading  numbered Heading 2
  # Acknowledgment  /  # References   unnumbered heads; References lines look like  [1] Text with *italic* venue.
  plain paragraphs; "- " bullets
  Table: caption | w=3,2,1          then a pipe table (first row = header);  TableNote: text   after it
        further options, each after its own "|":  span  or  span=top|bottom  (both columns, top or bottom of a page),
        place=top|bottom (one column), align=l,d,c,r (per column; d = decimal point; table_style ieee only)
  Figure: chart-id | Finding. What is shown.     (chart-id defined in charts.json; keep the block right after the
                                                  paragraph that mentions it)
  Equation: expression
  inline: **bold**  *italic*  `code`  ^{sup}  _{sub}  ==highlighted placeholder==

charts.json: {"chart-id": {...}, ...}. Every entry may carry w_in/h_in (inches) or w_pt/h_pt (points), alt (alternative
text), "place": "top"|"bottom" (the figure floats to the top or bottom of the page of the text that follows it) and
"span": true (both columns; implied by a width above 3.55 in; column width is 3.5 in = 252 pt, full width 7.16 in = 515.5 pt).
Do not float to "top" on page 1: it would sit above the title; use "bottom" there.
  "type": "bar" | "line"   categories, series [{name, values, color?}], colors?, palette?, horizontal?, stacked?, ymin, ymax,
                           major_unit, format, axis_format?, x_title, y_title, labels?, legend?
  "type": "interval"       points with error bars, up to 5 series: categories, series [{name, values, lo, hi, color?, marker?}]
                           (lo and hi are the interval ends, null = no point), horizontal (default true: categories down the
                           left, horizontal bars), y_title (value axis), x_title (category axis, vertical charts only),
                           ymin, ymax, major_unit, format, ref_line (dashed line at a value)
  "type": "diagram"        native Word shapes on a grid: nodes [{id, text ("\\n" = new line), col, row, colspan?, rowspan?,
                           shape? box|round|diamond|ellipse|text, fill? white|blue|orange|green|grey|none|RRGGBB, dashed?,
                           w_pt?, h_pt?}], edges ["a","b"] or {from, to, label?, dashed?, route? "vh"|"hv"},
                           gap_x_pt?, gap_y_pt?, font_pt? (8 or more). The build stops if text does not fit its box
                           or an arrow runs through a node.
  "type": "image"          file (PNG, JPEG, EMF, or SVG with "fallback": a PNG), path relative to <folder>/figures/.
                           Give the width only; the height follows from the pixels. Below 300 dpi at the printed size:
                           warning; below 200: refused. min_font_px (optional): font size of the smallest letters in the
                           picture, to check that they print at 8 pt or more. PNG and JPEG are put back into the PDF at
                           full resolution (Word alone would lower them to 200 dpi).
"""
import base64
import datetime
import hashlib
import io
import json
import math
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
import zlib
import xml.dom.minidom
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE_DIR = HERE / "templates"
COL_TW = 5000  # usable table width in twips inside one column
COL_IN, FULL_IN = 3.5, 7.16  # printed width of one column and of both columns, inches
COL_FLOAT_TW, SPAN_TW = 5040, 10310  # the same two widths in twips
TEXT_H_IN = 9.25  # height of the text block, inches

NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
NS_SVG = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"

GREY_COLORS = ["1F3864", "7F7F7F", "BFBFBF", "C55A11", "548235", "000000"]
PALETTE = ["0072B2", "E69F00", "009E73", "7F7F7F", "000000"]  # readable in grey print and with common colour blindness
MARKERS = ["circle", "square", "triangle", "diamond", "x"]
DASHES = ["solid", "dash", "sysDot", "dashDot", "lgDash"]


# ---------------------------------------------------------------- inline markup
TOKEN = re.compile(r"(==[^=]+==|\*\*[^*].*?\*\*|\*[^*\s](?:[^*]*?[^*\s])?\*|`[^`]+`|\^\{[^}]*\}|_\{[^}]*\})")


def run(text, bold=False, italic=False, sup=False, sub=False, code=False, highlight=False, size=None, font=None):
    props = ""
    if font:
        props += '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s"/>' % (font, font, font)
    if code:
        props += '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>'
    if bold:
        props += "<w:b/><w:bCs/>"
    if italic:
        props += "<w:i/><w:iCs/>"
    if size:
        props += '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size, size)
    elif code:
        props += '<w:sz w:val="17"/><w:szCs w:val="17"/>'
    if highlight:
        props += '<w:highlight w:val="yellow"/>'
    if sup:
        props += '<w:vertAlign w:val="superscript"/>'
    if sub:
        props += '<w:vertAlign w:val="subscript"/>'
    rpr = "<w:rPr>%s</w:rPr>" % props if props else ""
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, escape(text))


def smart(text):
    text = re.sub(r'(^|[\s(\[{\u2014/])"', lambda m: m.group(1) + "\u201c", text)
    text = text.replace('"', "\u201d")
    text = re.sub(r"(^|[\s(\[{\u2014])'", lambda m: m.group(1) + "\u2018", text)
    return text.replace("'", "\u2019")


def inline(text, bold=False, italic=False, size=None, font=None):
    out = []
    for tok in TOKEN.split(text):
        if not tok:
            continue
        if tok.startswith("==") and tok.endswith("==") and len(tok) > 4:
            out.append(run(smart(tok[2:-2]), bold=bold, italic=italic, size=size, font=font, highlight=True))
        elif tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            out.append(run(smart(tok[2:-2]), bold=True, italic=italic, size=size, font=font))
        elif tok.startswith("`") and tok.endswith("`"):
            out.append(run(tok[1:-1], code=True, bold=bold, italic=italic))
        elif tok.startswith("^{"):
            out.append(run(tok[2:-1], sup=True, bold=bold, italic=italic, size=size, font=font))
        elif tok.startswith("_{"):
            out.append(run(tok[2:-1], sub=True, bold=bold, italic=italic, size=size, font=font))
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            out.append(run(smart(tok[1:-1]), italic=True, bold=bold, size=size, font=font))
        else:
            out.append(run(smart(tok), bold=bold, italic=italic, size=size, font=font))
    return "".join(out)


def para(style, runs, ppr_extra=""):
    return '<w:p><w:pPr><w:pStyle w:val="%s"/>%s</w:pPr>%s</w:p>' % (style, ppr_extra, runs)


def spacer(twips=20):
    return '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="%d" w:lineRule="exact"/><w:rPr><w:sz w:val="2"/></w:rPr></w:pPr></w:p>' % twips


# ---------------------------------------------------------------- parsing
def parse_source(path):
    text = path.read_text(encoding="utf-8-sig")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
    if not m:
        sys.exit("paper.md needs a front matter block between --- lines")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    body = text[m.end():]
    blocks, cur = [], []
    for line in body.splitlines():
        if line.strip() == "":
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(line.rstrip())
    if cur:
        blocks.append(cur)
    return meta, blocks


def cites_in(text):
    found = set()
    for m in re.finditer(r"\[(\d+(?:\s*[,\u2013\-]\s*\d+)*)\]", text):
        parts = re.split(r"\s*([,\u2013\-])\s*", m.group(1))
        nums = [int(parts[0])]
        for i in range(1, len(parts), 2):
            n = int(parts[i + 1])
            if parts[i] == ",":
                nums.append(n)
            else:
                nums += list(range(nums[-1] + 1, n + 1))
        found.update(nums)
    return found


def switch(meta, key, allowed, default):
    value = meta.get(key, default).strip().lower()
    if value not in allowed:
        sys.exit("front matter %s: must be one of %s, got %r" % (key, ", ".join(allowed), value))
    return value


# ---------------------------------------------------------------- tables
def table_xml(rows, widths):
    total = sum(widths)
    scaled = [max(240, int(w * COL_TW / total)) for w in widths]
    grid = "".join('<w:gridCol w:w="%d"/>' % w for w in scaled)
    b = "".join('<w:%s w:val="single" w:sz="4" w:space="0" w:color="auto"/>' % s for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    out = ['<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>%s</w:tblBorders>'
           '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="45" w:type="dxa"/><w:right w:w="45" w:type="dxa"/></w:tblCellMar>'
           '<w:tblLook w:val="0000"/></w:tblPr><w:tblGrid>%s</w:tblGrid>' % (sum(scaled), b, grid)]
    out += grid_rows(rows, scaled)
    out.append("</w:tbl>")
    return "".join(out)


def grid_rows(rows, scaled, borders=""):
    out = []
    for ri, row in enumerate(rows):
        header = ri == 0
        trpr = "<w:trPr><w:cantSplit/>%s</w:trPr>" % ("<w:tblHeader/>" if header else "")
        cells = []
        for ci, cell in enumerate(row):
            style = "tablecolhead" if header else "tablecopy"
            shade = '<w:shd w:val="clear" w:color="auto" w:fill="E7E6E6"/>' if header else ""
            ppr = '<w:keepNext/><w:jc w:val="%s"/>' % ("center" if header else "left")
            cells.append('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s%s<w:vAlign w:val="center"/></w:tcPr>%s</w:tc>' % (
                scaled[ci], borders, shade, para(style, inline(cell.strip(), bold=header), ppr)))
        out.append("<w:tr>%s%s</w:tr>" % (trpr, "".join(cells)))
    return out


# widths of Times New Roman characters in em, enough to place decimal tabs and chart labels
EM = {c: w for chars, w in (("0123456789", .5), (" .,:;/\\", .26), ("ijlt!|'", .28), ("frI()[]-`", .333), ("sJ", .389), ("acez?^", .444),
                             ("bdghknopquvxy", .5), ("FPS", .556), ("ELTZ", .611), ("BCR", .667), ("ADGHKNOQUVXY", .722),
                             ("w", .722), ("m%", .8), ("M", .889), ("W", .944), ("\u2212+=<>\u00b1\u2248\u00d7\u2264\u2265", .564),
                             ("\u2013", .5), ("\u2014", 1.0)) for c in chars}


def em_width(text):
    return sum(EM.get(c, .5) for c in text)


def plain(cell):
    return re.sub(r"\*\*|==|\*|`|\^\{|_\{|\}", "", cell).strip()


NUMERIC = re.compile(r"^[<>\u2248~\u00b1+\-\u2212\u2013\u2264\u2265]?\s*\d[\d,]*(\.\d+)?\s*%?"
                     r"(\s*[\[(][^\])]*[\])])?(\s*(to|of|\u2013|-|\u00b1|/)\s*[\-\u2212]?\d[\d,]*(\.\d+)?\s*%?)*$")
BLANK = ("", "-", "\u2013", "\u2014", "n/a", "NA")


def column_aligns(rows, given):
    ncol = len(rows[0])
    if given:
        assert len(given) == ncol and all(a in "lcrd" for a in given), "align= needs one of l,c,r,d per column: %s" % given
        return given
    out = []
    for ci in range(ncol):
        cells = [plain(r[ci]) for r in rows[1:]]
        filled = [c for c in cells if c not in BLANK]
        out.append("d" if filled and all(NUMERIC.match(c) for c in filled) else "l")
    return out


def ieee_rows(rows, scaled, aligns, warnings):
    """Header and body rows with rules above and below the header and below the last row only."""
    rule = lambda side, sz: '<w:%s w:val="single" w:sz="%d" w:space="0" w:color="000000"/>' % (side, sz)
    tabs = {}
    for ci, a in enumerate(aligns):
        if a != "d":
            continue
        parts = []
        for row in rows[1:]:
            s = plain(row[ci])
            bold = 1.06 if "**" in row[ci] else 1.0
            m = re.search(r"(?<=\d)\.(?=\d)", s)
            left, right = (s[:m.start()], s[m.start():]) if m else (s, "")
            parts.append((em_width(left) * 160 * bold, em_width(right) * 160 * bold))  # 160 twips per em at 8 pt
        inner = scaled[ci] - 90
        max_l, max_r = max(p[0] for p in parts), max(p[1] for p in parts)
        if max_l + max_r > inner:
            warnings.append("table column %d is too narrow for its numbers (%s ...); widen it with w=" % (ci + 1, plain(rows[1][ci])[:20]))
        tabs[ci] = int(max(max_l, (inner - max_l - max_r) / 2 + max_l))
    out = []
    for ri, row in enumerate(rows):
        header, last = ri == 0, ri == len(rows) - 1
        trpr = "<w:trPr><w:cantSplit/>%s</w:trPr>" % ("<w:tblHeader/>" if header else "")
        cells = []
        for ci, cell in enumerate(row):
            a = aligns[ci]
            jc = {"l": "left", "c": "center", "r": "right", "d": "center" if header else "left"}[a]
            tab = '<w:tabs><w:tab w:val="decimal" w:pos="%d"/></w:tabs>' % tabs[ci] if a == "d" and not header else ""
            ppr = '%s%s<w:spacing w:before="%d" w:after="%d"/><w:jc w:val="%s"/>' % (
                "" if last else "<w:keepNext/>", tab, 30 if header or ri == 1 else 10, 30 if header or last else 10, jc)
            borders = (rule("top", 8) + rule("bottom", 4)) if header else rule("bottom", 8) if last else ""
            cells.append('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s<w:vAlign w:val="%s"/></w:tcPr>%s</w:tc>' % (
                scaled[ci], "<w:tcBorders>%s</w:tcBorders>" % borders if borders else "", "bottom" if header else "top",
                para("tablecolhead" if header else "tablecopy", inline(cell.strip(), bold=header), ppr)))
        out.append("<w:tr>%s%s</w:tr>" % (trpr, "".join(cells)))
    return out


def plain_table(scaled, rows_xml, cell_margin):
    return ('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
            '<w:tblCellMar><w:left w:w="%d" w:type="dxa"/><w:right w:w="%d" w:type="dxa"/></w:tblCellMar><w:tblLook w:val="0000"/></w:tblPr>'
            '<w:tblGrid>%s</w:tblGrid>%s</w:tbl>'
            % (sum(scaled), cell_margin, cell_margin, "".join('<w:gridCol w:w="%d"/>' % w for w in scaled), "".join(rows_xml)))


def float_table(scaled, rows_xml, place, span, cell_margin):
    """A table Word keeps at the top or bottom of the page of the following paragraph, across both columns or in one."""
    top = place == "top"
    pos = ('<w:tblpPr w:leftFromText="144" w:rightFromText="144" w:topFromText="%d" w:bottomFromText="%d" w:vertAnchor="margin" '
           'w:horzAnchor="%s" w:tblpXSpec="center" w:tblpYSpec="%s"/><w:tblOverlap w:val="never"/>'
           % (0 if top else 200, 200 if top else 0, "margin" if span else "text", place))
    return plain_table(scaled, rows_xml, cell_margin).replace("<w:tblPr>", "<w:tblPr>" + pos, 1).replace('<w:jc w:val="center"/><w:tblLayout', "<w:tblLayout", 1)


def merged_row(scaled, content):
    return '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s</w:tcPr>%s</w:tc></w:tr>' % (
        sum(scaled), '<w:gridSpan w:val="%d"/>' % len(scaled) if len(scaled) > 1 else "", content)


# ---------------------------------------------------------------- charts
FONT = '<a:latin typeface="Times New Roman"/><a:cs typeface="Times New Roman"/>'


def txpr(sz=800, bold=False, rot=None, wrap=None):
    return ('<c:txPr><a:bodyPr%s%s/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="%d" b="%d"><a:solidFill><a:srgbClr val="000000"/></a:solidFill>%s</a:defRPr></a:pPr><a:endParaRPr lang="en-US"/></a:p></c:txPr>'
            % ((' rot="%d" vert="horz"' % rot) if rot is not None else "", ' wrap="%s"' % wrap if wrap else "", sz, 1 if bold else 0, FONT))


def axis_title(text, rot=None, layout=""):
    if not text:
        return ""
    return ('<c:title><c:tx><c:rich><a:bodyPr%s/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="800" b="0">%s</a:defRPr></a:pPr><a:r><a:rPr lang="en-US" sz="800" b="0">%s</a:rPr><a:t>%s</a:t></a:r></a:p></c:rich></c:tx>%s<c:overlay val="0"/></c:title>'
            % ((' rot="%d" vert="horz"' % rot) if rot is not None else "", FONT, FONT, escape(text), layout))


def chart_space(plot, axes, legend, plot_layout="<c:layout/>"):
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<c:chartSpace xmlns:c="%s" xmlns:a="%s" xmlns:r="%s"><c:date1904 val="0"/><c:roundedCorners val="0"/>'
        '<c:chart><c:autoTitleDeleted val="1"/><c:plotArea>%s%s%s</c:plotArea>%s<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart>'
        '<c:spPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:ln><a:noFill/></a:ln></c:spPr>%s</c:chartSpace>'
        % (NS_C, NS_A, NS_R, plot_layout, plot, axes, legend, txpr(800)))


def chart_part(spec, palette="grey"):
    kind = spec.get("type", "bar")
    if kind == "interval":
        return interval_part(spec)
    if kind not in ("bar", "line"):
        sys.exit("unknown chart type %r (bar, line, interval, image)" % kind)
    stacked = spec.get("stacked", False)
    cats = spec["categories"]
    series = spec["series"]
    color_style = spec.get("palette", palette) == "color"
    colors = spec.get("colors") or (PALETTE if color_style else GREY_COLORS)
    fmt = spec.get("format", "General")
    show_labels = spec.get("labels", False)
    horizontal = spec.get("horizontal", False)

    def strcache(vals):
        return '<c:strCache><c:ptCount val="%d"/>%s</c:strCache>' % (len(vals), "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (i, escape(str(v))) for i, v in enumerate(vals)))

    def numcache(vals):
        pts = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (i, repr(float(v)) if v is not None else "") for i, v in enumerate(vals) if v is not None)
        return '<c:numCache><c:formatCode>%s</c:formatCode><c:ptCount val="%d"/>%s</c:numCache>' % (escape(fmt), len(vals), pts)

    sers = []
    colletters = "BCDEFGHIJ"
    for i, s in enumerate(series):
        col = colletters[i]
        color = s.get("color") or colors[i % len(colors)]
        fill = '<c:spPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:ln w="6350"><a:solidFill><a:srgbClr val="000000"/></a:solidFill></a:ln></c:spPr>' % color
        if kind == "line":
            fill = '<c:spPr><a:ln w="19050"><a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:ln></c:spPr><c:marker><c:symbol val="circle"/><c:size val="4"/><c:spPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill></c:spPr></c:marker>' % (color, color)
            if color_style:  # marker shape and dash keep the series apart in grey print
                sf = '<a:solidFill><a:srgbClr val="%s"/></a:solidFill>' % color
                fill = ('<c:spPr><a:ln w="19050">%s<a:prstDash val="%s"/></a:ln></c:spPr><c:marker><c:symbol val="%s"/><c:size val="5"/><c:spPr>%s<a:ln w="9525">%s</a:ln></c:spPr></c:marker>'
                        % (sf, DASHES[i % len(DASHES)], MARKERS[i % len(MARKERS)], sf, sf))
        dl = ""
        if show_labels:
            dl = ('<c:dLbls><c:numFmt formatCode="%s" sourceLinked="0"/><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>%s'
                  '<c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>'
                  % (escape(fmt), txpr(800 if color_style else 700)))
        inv = '<c:invertIfNegative val="0"/>' if kind != "line" else ""
        smooth = '<c:smooth val="0"/>' if kind == "line" else ""
        sers.append(
            '<c:ser><c:idx val="%d"/><c:order val="%d"/><c:tx><c:strRef><c:f>Sheet1!$%s$1</c:f>%s</c:strRef></c:tx>%s%s%s'
            '<c:cat><c:strRef><c:f>Sheet1!$A$2:$A$%d</c:f>%s</c:strRef></c:cat>'
            '<c:val><c:numRef><c:f>Sheet1!$%s$2:$%s$%d</c:f>%s</c:numRef></c:val>%s</c:ser>'
            % (i, i, col, strcache([s["name"]]), fill, inv, dl, len(cats) + 1, strcache(cats), col, col, len(cats) + 1, numcache(s["values"]), smooth))
    if kind == "line":
        plot = '<c:lineChart><c:grouping val="standard"/><c:varyColors val="0"/>%s<c:marker val="1"/><c:axId val="111111"/><c:axId val="222222"/></c:lineChart>' % "".join(sers)
    else:
        plot = ('<c:barChart><c:barDir val="%s"/><c:grouping val="%s"/><c:varyColors val="0"/>%s<c:gapWidth val="%d"/>%s<c:axId val="111111"/><c:axId val="222222"/></c:barChart>'
                % ("bar" if horizontal else "col", "stacked" if stacked else "clustered", "".join(sers), spec.get("gap", 60), '<c:overlap val="100"/>' if stacked else ""))

    cat_pos, val_pos = ("l", "b") if horizontal else ("b", "l")
    cat_orient = "maxMin" if horizontal else "minMax"
    vmax = spec.get("ymax")
    vmin = spec.get("ymin", 0)
    scaling = '<c:scaling><c:orientation val="minMax"/>%s%s</c:scaling>' % (
        '<c:max val="%s"/>' % vmax if vmax is not None else "", '<c:min val="%s"/>' % vmin if vmin is not None else "")
    axes = (
        '<c:catAx><c:axId val="111111"/><c:scaling><c:orientation val="%s"/></c:scaling><c:delete val="0"/><c:axPos val="%s"/>%s'
        '<c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>'
        '<c:spPr><a:ln w="6350"><a:solidFill><a:srgbClr val="000000"/></a:solidFill></a:ln></c:spPr>%s<c:crossAx val="222222"/><c:crosses val="autoZero"/>'
        '<c:auto val="1"/><c:lblAlgn val="ctr"/><c:lblOffset val="100"/><c:noMultiLvlLbl val="0"/></c:catAx>'
        '<c:valAx><c:axId val="222222"/>%s<c:delete val="0"/><c:axPos val="%s"/><c:majorGridlines><c:spPr><a:ln w="3175"><a:solidFill><a:srgbClr val="D9D9D9"/></a:solidFill></a:ln></c:spPr></c:majorGridlines>%s'
        '<c:numFmt formatCode="%s" sourceLinked="0"/><c:majorTickMark val="out"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>'
        '<c:spPr><a:ln w="6350"><a:solidFill><a:srgbClr val="000000"/></a:solidFill></a:ln></c:spPr>%s<c:crossAx val="111111"/><c:crosses val="%s"/><c:crossBetween val="between"/>%s</c:valAx>'
        % (cat_orient, cat_pos, axis_title(spec.get("x_title"), rot=None if horizontal is False else -5400000), txpr(800),
           scaling, val_pos, axis_title(spec.get("y_title"), rot=-5400000 if not horizontal else None), escape(spec.get("axis_format", fmt)), txpr(800),
           "max" if horizontal else "autoZero", '<c:majorUnit val="%s"/>' % spec["major_unit"] if spec.get("major_unit") else ""))
    legend = ""
    if len(series) > 1 or spec.get("legend"):
        legend = '<c:legend><c:legendPos val="b"/><c:overlay val="0"/>%s</c:legend>' % txpr(800)
    return chart_space(plot, axes, legend)


def nice_step(span):
    raw = span / 5.0
    mag = 10.0 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag * 1.0001:
            return m * mag


def num_lit(values):
    pts = "".join('<c:pt idx="%d"><c:v>%r</c:v></c:pt>' % (i, float(v)) for i, v in enumerate(values) if v is not None)
    return '<c:numLit><c:formatCode>General</c:formatCode><c:ptCount val="%d"/>%s</c:numLit>' % (len(values), pts)


def manual_layout(x, y, w=None, h=None, inner=False):
    size = "" if w is None else '<c:w val="%.4f"/><c:h val="%.4f"/>' % (w, h)
    return ('<c:layout><c:manualLayout>%s<c:xMode val="edge"/><c:yMode val="edge"/><c:x val="%.4f"/><c:y val="%.4f"/>%s</c:manualLayout></c:layout>'
            % ('<c:layoutTarget val="inner"/>' if inner else "", x, y, size))


def interval_part(spec):
    """Points with interval error bars as a native scatter chart. Category names are data labels of an invisible series."""
    cats, series = spec["categories"], spec["series"]
    horizontal = spec.get("horizontal", True)
    if not 1 <= len(series) <= 5:
        sys.exit("interval chart takes 1 to 5 series, got %d" % len(series))
    n, k = len(cats), len(series)
    for s in series:
        for key in ("values", "lo", "hi"):
            if len(s.get(key, [])) != n:
                sys.exit("interval series %r: %r needs %d entries" % (s.get("name"), key, n))
        for v, lo, hi in zip(s["values"], s["lo"], s["hi"]):
            if v is not None and not lo <= v <= hi:
                sys.exit("interval series %r: point %s is outside its interval [%s, %s]" % (s.get("name"), v, lo, hi))
    ends = [x for s in series for key in ("values", "lo", "hi") for x in s[key] if x is not None]
    if spec.get("ref_line") is not None:
        ends.append(spec["ref_line"])
    step = spec.get("major_unit") or nice_step((spec.get("ymax", max(ends)) - spec.get("ymin", min(ends))) or 1.0)
    vmin = spec["ymin"] if spec.get("ymin") is not None else math.floor(min(ends) / step + 1e-9) * step
    vmax = spec["ymax"] if spec.get("ymax") is not None else math.ceil(max(ends) / step - 1e-9) * step
    if min(ends) < vmin - 1e-9 or max(ends) > vmax + 1e-9:
        sys.exit("interval chart: data from %s to %s do not fit between ymin %s and ymax %s" % (min(ends), max(ends), vmin, vmax))
    w_in, h_in = spec.get("w_in", 3.4), spec.get("h_in", 2.2)
    text_in = lambda s: em_width(str(s)) * 8 / 72.0
    fmt = spec.get("format", "General")

    # room around the inner plot area, in inches
    legend_on = k > 1 or spec.get("legend", False)
    legend_rows, row_w = 1, 0.0
    for s in series:
        item = text_in(s["name"]) + 0.34
        if row_w and row_w + item > w_in - 0.1:
            legend_rows, row_w = legend_rows + 1, 0.0
        row_w += item
    top = (0.17 * legend_rows + 0.08) if legend_on else 0.08
    if horizontal:
        left = max(text_in(c) for c in cats) + 0.14
        bottom, right = 0.22 + (0.18 if spec.get("y_title") else 0.0), 0.14
    else:
        ticks = max(text_in("%g" % v) for v in (vmin, vmax, vmin + step))
        left, right = ticks + 0.12 + (0.2 if spec.get("y_title") else 0.0), 0.06
        bottom = 0.22 + (0.18 if spec.get("x_title") else 0.0)
    pw, ph = w_in - left - right, h_in - top - bottom
    if pw < 1.0 or ph < 0.6:
        sys.exit("interval chart: %.2f x %.2f in leaves no room for the plot; enlarge w_in/h_in or shorten the labels" % (w_in, h_in))

    dodge = min(0.22, 0.62 / k)
    offs = [(i - (k - 1) / 2.0) * dodge for i in range(k)]
    if horizontal:  # first category and first series on top
        positions = [[n - c - 0.5 - offs[i] for c in range(n)] for i in range(k)]
        label_pos = [n - c - 0.5 for c in range(n)]
    else:
        positions = [[c + 0.5 + offs[i] for c in range(n)] for i in range(k)]
        label_pos = [c + 0.5 for c in range(n)]

    def solid(color):
        return '<a:solidFill><a:srgbClr val="%s"/></a:solidFill>' % color

    def series_xml(idx, name, xs, ys, line, marker, dlbls="", errbars=""):
        return ('<c:ser><c:idx val="%d"/><c:order val="%d"/><c:tx><c:v>%s</c:v></c:tx><c:spPr>%s</c:spPr>%s%s%s'
                '<c:xVal>%s</c:xVal><c:yVal>%s</c:yVal><c:smooth val="0"/></c:ser>'
                % (idx, idx, escape(str(name)), line, marker, dlbls, errbars, num_lit(xs), num_lit(ys)))

    no_line, no_marker = '<a:ln w="19050"><a:noFill/></a:ln>', '<c:marker><c:symbol val="none"/></c:marker>'
    sers = []
    for i, s in enumerate(series):
        color = s.get("color") or PALETTE[i]
        symbol = s.get("marker") or MARKERS[i]
        fill = solid(color) if symbol != "x" else "<a:noFill/>"
        marker = ('<c:marker><c:symbol val="%s"/><c:size val="6"/><c:spPr>%s<a:ln w="%d">%s</a:ln></c:spPr></c:marker>'
                  % (symbol, fill, 15875 if symbol == "x" else 9525, solid(color)))
        plus = [None if v is None else hi - v for v, hi in zip(s["values"], s["hi"])]
        minus = [None if v is None else v - lo for v, lo in zip(s["values"], s["lo"])]
        err = ('<c:errBars><c:errDir val="%s"/><c:errBarType val="both"/><c:errValType val="cust"/><c:noEndCap val="0"/>'
               '<c:plus>%s</c:plus><c:minus>%s</c:minus><c:spPr><a:ln w="12700">%s</a:ln></c:spPr></c:errBars>'
               % ("x" if horizontal else "y", num_lit(plus), num_lit(minus), solid(color)))
        pos = [None if v is None else p for v, p in zip(s["values"], positions[i])]
        xs, ys = (s["values"], pos) if horizontal else (pos, s["values"])
        sers.append(series_xml(i, s["name"], xs, ys, no_line, marker, errbars=err))
    # category names
    lbl = "".join(
        '<c:dLbl><c:idx val="%d"/><c:tx><c:rich><a:bodyPr wrap="none"/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="800">%s</a:defRPr></a:pPr><a:r><a:rPr lang="en-US" sz="800">%s</a:rPr><a:t>%s</a:t></a:r></a:p></c:rich></c:tx>'
        '<c:dLblPos val="%s"/><c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbl>'
        % (c, FONT, FONT, escape(str(name)), "l" if horizontal else "b") for c, name in enumerate(cats))
    lbls = ('<c:dLbls>%s<c:showLegendKey val="0"/><c:showVal val="0"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>' % lbl)
    base = [vmin] * n
    xs, ys = (base, label_pos) if horizontal else (label_pos, base)
    sers.append(series_xml(k, "categories", xs, ys, no_line, no_marker, dlbls=lbls))
    hidden = [k]
    if spec.get("ref_line") is not None:
        r = spec["ref_line"]
        xs, ys = ([r, r], [0, n]) if horizontal else ([0, n], [r, r])
        sers.append(series_xml(k + 1, "reference", xs, ys, '<a:ln w="9525">%s<a:prstDash val="dash"/></a:ln>' % solid("404040"), no_marker))
        hidden.append(k + 1)
    plot = ('<c:scatterChart><c:scatterStyle val="lineMarker"/><c:varyColors val="0"/>%s<c:axId val="111111"/><c:axId val="222222"/></c:scatterChart>'
            % "".join(sers))

    def val_ax(ax_id, other, pos, lo, hi, value_axis, title):
        grid = '<c:majorGridlines><c:spPr><a:ln w="3175">%s</a:ln></c:spPr></c:majorGridlines>' % solid("D9D9D9") if value_axis else ""
        cross = '<c:crosses val="autoZero"/>'
        if (horizontal and ax_id == "222222") or (not horizontal and ax_id == "111111"):
            cross = '<c:crossesAt val="%r"/>' % float(vmin)  # this axis sits at the low end of the value axis
        deleted = horizontal and not value_axis
        line = '<a:ln w="6350">%s</a:ln>' % solid("000000")
        return ('<c:valAx><c:axId val="%s"/><c:scaling><c:orientation val="minMax"/><c:max val="%r"/><c:min val="%r"/></c:scaling><c:delete val="%d"/>'
                '<c:axPos val="%s"/>%s%s<c:numFmt formatCode="%s" sourceLinked="0"/><c:majorTickMark val="%s"/><c:minorTickMark val="none"/>'
                '<c:tickLblPos val="%s"/><c:spPr>%s</c:spPr>%s<c:crossAx val="%s"/>%s<c:crossBetween val="midCat"/><c:majorUnit val="%r"/></c:valAx>'
                % (ax_id, float(hi), float(lo), 1 if deleted else 0, pos, grid, title, escape(fmt), "out" if value_axis else "none",
                   "low" if value_axis else "none", line, txpr(800), other, cross, float(step if value_axis else 1)))

    title_h = 0.16 / h_in
    if horizontal:
        vtitle = axis_title(spec.get("y_title"), layout=manual_layout(
            min(max((left + pw / 2 - text_in(spec.get("y_title", "")) / 2) / w_in, 0.0), 0.9), 1 - title_h - 0.01))
        axes = (val_ax("111111", "222222", "b", vmin, vmax, True, vtitle) + val_ax("222222", "111111", "l", 0, n, False, ""))
    else:
        vtitle = axis_title(spec.get("y_title"), rot=-5400000, layout=manual_layout(
            0.005, min(max((top + ph / 2 - text_in(spec.get("y_title", "")) / 2) / h_in, 0.0), 0.9)))
        ctitle = axis_title(spec.get("x_title"), layout=manual_layout(
            min(max((left + pw / 2 - text_in(spec.get("x_title", "")) / 2) / w_in, 0.0), 0.9), 1 - title_h - 0.01))
        axes = (val_ax("111111", "222222", "b", 0, n, False, ctitle) + val_ax("222222", "111111", "l", vmin, vmax, True, vtitle))
    legend = ""
    if legend_on:
        legend = ('<c:legend><c:legendPos val="t"/>%s%s<c:overlay val="0"/>%s</c:legend>'
                  % ("".join('<c:legendEntry><c:idx val="%d"/><c:delete val="1"/></c:legendEntry>' % i for i in hidden),
                     manual_layout(0.0, 0.0, 1.0, (top - 0.02) / h_in), txpr(800)))
    return chart_space(plot, axes, legend, manual_layout(left / w_in, top / h_in, pw / w_in, ph / h_in, inner=True))


def chart_run(rid, idx, cx_in, cy_in, descr):
    cx, cy = int(cx_in * 914400), int(cy_in * 914400)
    return ('<w:r><w:drawing>'
            '<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            '<wp:docPr id="%d" name="Chart %d" descr="%s"/><wp:cNvGraphicFramePr/>'
            '<a:graphic xmlns:a="%s"><a:graphicData uri="%s"><c:chart xmlns:c="%s" xmlns:r="%s" r:id="%s"/></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
            % (cx, cy, 100 + idx, idx, escape(descr, {'"': "&quot;"}), NS_A, NS_C, NS_C, NS_R, rid))


def graphic_para(run_xml, before=60):
    return '<w:p><w:pPr><w:keepNext/><w:spacing w:before="%d" w:after="0"/><w:jc w:val="center"/></w:pPr>%s</w:p>' % (before, run_xml)


# ---------------------------------------------------------------- images
def png_size(data, name):
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        sys.exit("not a PNG file: %s" % name)
    return struct.unpack(">II", data[16:24])


def jpeg_size(data, name):
    """Pixel size from the first start-of-frame marker; also the EXIF orientation (1 = upright)."""
    if data[:2] != b"\xff\xd8":
        sys.exit("not a JPEG file: %s" % name)
    i, orientation = 2, 1
    while i + 4 <= len(data):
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
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        seg = data[i + 4:i + 2 + length]
        if marker == 0xE1 and seg[:6] == b"Exif\x00\x00":
            tiff = seg[6:]
            order = "<" if tiff[:2] == b"II" else ">"
            ifd = struct.unpack(order + "I", tiff[4:8])[0]
            for e in range(struct.unpack(order + "H", tiff[ifd:ifd + 2])[0]):
                entry = tiff[ifd + 2 + 12 * e:ifd + 14 + 12 * e]
                if struct.unpack(order + "H", entry[:2])[0] == 0x0112:
                    orientation = struct.unpack(order + "H", entry[8:10])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", seg[1:5])
            return w, h, orientation
        i += 2 + length
    sys.exit("no size found in JPEG file: %s" % name)


def svg_size(data, name):
    """Width and height of an SVG in its own units, and the factor from font-size units to the whole width."""
    text = data.decode("utf-8-sig", errors="replace")
    m = re.search(r"<svg\b[^>]*>", text, flags=re.S)
    if not m:
        sys.exit("not an SVG file: %s" % name)
    tag = m.group(0)
    box = re.search(r'viewBox\s*=\s*["\']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', tag)
    if box:
        return float(box.group(1)), float(box.group(2))
    dims = [re.search(r'\b%s\s*=\s*["\']([\d.]+)\s*(px|pt|in|mm|cm)?["\']' % a, tag) for a in ("width", "height")]
    if not all(dims):
        sys.exit("SVG needs a viewBox or width and height: %s" % name)
    return float(dims[0].group(1)), float(dims[1].group(1))


def sized(spec, cid):
    """Accept w_pt/h_pt (points) next to w_in/h_in (inches)."""
    spec = dict(spec)
    for pt, inch in (("w_pt", "w_in"), ("h_pt", "h_in")):
        if pt in spec:
            if inch in spec:
                sys.exit("chart %s: give %s or %s, not both" % (cid, pt, inch))
            spec[inch] = spec[pt] / 72.0
    return spec


# ---------------------------------------------------------------- native diagrams (grouped Word shapes with text)
FILLS = {"none": None, "white": "FFFFFF", "blue": "D6E9F7", "orange": "FBE8C4", "green": "D3EFE3", "grey": "E6E6E6"}
SHAPES = {"box": "rect", "round": "roundRect", "diamond": "diamond", "ellipse": "ellipse", "text": "rect"}
INSIDE = {"box": (1.0, 1.0), "round": (0.94, 0.94), "diamond": (0.55, 0.55), "ellipse": (0.72, 0.72), "text": (1.0, 1.0)}


def diagram_layout(cid, spec):
    """Positions in points of the nodes, arrows and arrow labels of a diagram. Exits when something does not fit."""
    fail = lambda msg: sys.exit("chart %s: %s" % (cid, msg))
    font = spec.get("font_pt", 8)
    if font < 8:
        fail("font_pt %s is below 8 pt" % font)
    nodes, edges = spec.get("nodes"), spec.get("edges", [])
    if not nodes:
        fail("a diagram needs nodes")
    cols = max(n.get("col", 0) + n.get("colspan", 1) for n in nodes)
    rows = max(n.get("row", 0) + n.get("rowspan", 1) for n in nodes)
    lines_of = lambda n: n.get("text", "").split("\n")
    width = spec.get("w_in", 3.4) * 72
    height = spec["h_in"] * 72 if "h_in" in spec else rows * (max(len(lines_of(n)) for n in nodes) * font * 1.2 + 12) + (rows - 1) * spec.get("gap_y_pt", 16.0) + 1
    gx, gy = spec.get("gap_x_pt", 18.0), spec.get("gap_y_pt", 16.0)
    cw, ch = (width - 1 - (cols - 1) * gx) / cols, (height - 1 - (rows - 1) * gy) / rows
    boxes, used = {}, {}
    for i, n in enumerate(nodes):
        nid = n.get("id", "n%d" % i)
        if nid in boxes:
            fail("node id %r twice" % nid)
        col, row, cs, rs = n.get("col", 0), n.get("row", 0), n.get("colspan", 1), n.get("rowspan", 1)
        for cell in ((c, r) for c in range(col, col + cs) for r in range(row, row + rs)):
            if cell in used:
                fail("nodes %r and %r share column %d, row %d" % (used[cell], nid, cell[0], cell[1]))
            used[cell] = nid
        x, y = 0.5 + col * (cw + gx), 0.5 + row * (ch + gy)
        w, h = cs * cw + (cs - 1) * gx, rs * ch + (rs - 1) * gy
        if n.get("w_pt"):
            x, w = x + (w - n["w_pt"]) / 2, n["w_pt"]
        if n.get("h_pt"):
            y, h = y + (h - n["h_pt"]) / 2, n["h_pt"]
        shape = n.get("shape", "box")
        if shape not in SHAPES:
            fail("unknown shape %r (%s)" % (shape, ", ".join(SHAPES)))
        fill = n.get("fill", "white")
        color = FILLS.get(fill, fill)
        if color is not None and not re.match(r"^[0-9A-Fa-f]{6}$", color):
            fail("fill %r: use one of %s or six hex digits" % (fill, ", ".join(FILLS)))
        fx, fy = INSIDE[shape]
        need_w = max(em_width(plain(l)) for l in lines_of(n)) * font * (1.07 if "**" in n.get("text", "") else 1.0) + 4
        need_h = len(lines_of(n)) * font * 1.15 + 2
        if need_w > w * fx + 0.01 or need_h > h * fy + 0.01:
            fail("node %r: the text needs %.0f x %.0f pt, the box offers %.0f x %.0f pt (more w_in/h_in, smaller gaps or a line break with \\n)"
                 % (nid, need_w, need_h, w * fx, h * fy))
        if x < -0.01 or y < -0.01 or x + w > width + 0.01 or y + h > height + 0.01:
            fail("node %r reaches outside the diagram" % nid)
        boxes[nid] = {"id": nid, "x": x, "y": y, "w": w, "h": h, "shape": shape, "fill": color, "lines": lines_of(n), "dashed": n.get("dashed", False)}

    segments, arrows, labels = [], [], []
    for e in edges:
        e = {"from": e[0], "to": e[1]} if isinstance(e, list) else e
        if e.get("from") not in boxes or e.get("to") not in boxes:
            fail("edge %s -> %s names an unknown node" % (e.get("from"), e.get("to")))
        a, b = boxes[e["from"]], boxes[e["to"]]
        ax0, ay0, ax1, ay1 = a["x"], a["y"], a["x"] + a["w"], a["y"] + a["h"]
        bx0, by0, bx1, by1 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
        acx, acy, bcx, bcy = (ax0 + ax1) / 2, (ay0 + ay1) / 2, (bx0 + bx1) / 2, (by0 + by1) / 2
        rows_meet, cols_meet = min(ay1, by1) - max(ay0, by0) > 1, min(ax1, bx1) - max(ax0, bx0) > 1
        how = e.get("route")
        if rows_meet and not cols_meet:
            y = (max(ay0, by0) + min(ay1, by1)) / 2
            points = [(ax1, y), (bx0, y)] if bx0 >= ax1 else [(ax0, y), (bx1, y)]
        elif cols_meet and not rows_meet:
            x = (max(ax0, bx0) + min(ax1, bx1)) / 2
            points = [(x, ay1), (x, by0)] if by0 >= ay1 else [(x, ay0), (x, by1)]
        elif how == "hv":
            points = [(ax1 if bcx > acx else ax0, acy), (bcx, acy), (bcx, by0 if bcy > acy else by1)]
        else:
            points = [(acx, ay1 if bcy > acy else ay0), (acx, bcy), (bx0 if bcx > acx else bx1, bcy)]
        pieces = list(zip(points, points[1:]))
        for p, q in pieces:
            for other in boxes.values():
                if other["id"] in (a["id"], b["id"]):
                    continue
                if (max(p[0], q[0]) > other["x"] + 0.5 and min(p[0], q[0]) < other["x"] + other["w"] - 0.5
                        and max(p[1], q[1]) > other["y"] + 0.5 and min(p[1], q[1]) < other["y"] + other["h"] - 0.5):
                    fail('arrow %s -> %s runs through node %r; try "route": "hv" or move a node' % (a["id"], b["id"], other["id"]))
        for j, (p, q) in enumerate(pieces):
            segments.append({"p": p, "q": q, "head": j == len(pieces) - 1, "dashed": e.get("dashed", False)})
        arrows.append((a["id"], b["id"]))
        if e.get("label"):
            p, q = max(pieces, key=lambda s: abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1]))
            lw, lh = em_width(plain(e["label"])) * font + 4, font * 1.25
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            flat = abs(q[1] - p[1]) < 0.01
            if flat and lw > abs(q[0] - p[0]):
                fail("arrow label %r is %.0f pt long, its arrow %.0f pt; raise gap_x_pt or shorten it" % (e["label"], lw, abs(q[0] - p[0])))
            x, y = (mx - lw / 2, my - lh - 0.5) if flat else (mx + 2, my - lh / 2)
            if x < -0.01 or y < -0.01 or x + lw > width + 0.01 or y + lh > height + 0.01:
                fail("arrow label %r reaches outside the diagram" % e["label"])
            labels.append({"x": x, "y": y, "w": lw, "h": lh, "lines": [e["label"]]})
    return {"w": width, "h": height, "font": font, "boxes": list(boxes.values()), "segments": segments, "labels": labels}


def diagram_run(n, cid, layout, descr):
    emu = lambda pt: int(round(pt * 12700))
    font = layout["font"]
    solid = lambda color: '<a:solidFill><a:srgbClr val="%s"/></a:solidFill>' % color
    shapes = []

    def xfrm(x, y, w, h, flips=""):
        return '<a:xfrm%s><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>' % (flips, emu(x), emu(y), emu(w), emu(h))

    def wsp(kind, sppr, body=""):
        k = len(shapes) + 1
        shapes.append('<wps:wsp><wps:cNvPr id="%d" name="%s %d"/>%s<wps:spPr>%s</wps:spPr>%s%s</wps:wsp>' % (
            1000 * n + k, "Connector" if kind == "line" else "Shape", k, "<wps:cNvCnPr/>" if kind == "line" else "<wps:cNvSpPr/>", sppr, body,
            '<wps:bodyPr/>' if kind == "line" else
            '<wps:bodyPr rot="0" wrap="square" lIns="12700" tIns="0" rIns="12700" bIns="0" anchor="ctr" anchorCtr="0"><a:noAutofit/></wps:bodyPr>'))

    def text_box(lines):
        paras = "".join('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="230" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>%s</w:p>'
                        % inline(line, size=int(round(font * 2))) for line in lines)
        return "<wps:txbx><w:txbxContent>%s</w:txbxContent></wps:txbx>" % paras

    for s in layout["segments"]:
        (px, py), (qx, qy) = s["p"], s["q"]
        flips = (' flipH="1"' if qx < px - 0.01 else "") + (' flipV="1"' if qy < py - 0.01 else "")
        ln = '<a:ln w="9525">%s%s%s</a:ln>' % (solid("000000"), '<a:prstDash val="dash"/>' if s["dashed"] else "",
                                              '<a:tailEnd type="triangle" w="med" len="med"/>' if s["head"] else "")
        wsp("line", xfrm(min(px, qx), min(py, qy), abs(qx - px), abs(qy - py), flips) + '<a:prstGeom prst="line"><a:avLst/></a:prstGeom>' + ln)
    for b in layout["boxes"]:
        text_only = b["shape"] == "text"
        fill = "<a:noFill/>" if text_only or b["fill"] is None else solid(b["fill"])
        ln = "<a:ln><a:noFill/></a:ln>" if text_only else '<a:ln w="9525">%s%s</a:ln>' % (solid("000000"), '<a:prstDash val="dash"/>' if b["dashed"] else "")
        wsp("box", xfrm(b["x"], b["y"], b["w"], b["h"]) + '<a:prstGeom prst="%s"><a:avLst/></a:prstGeom>%s%s' % (SHAPES[b["shape"]], fill, ln),
            text_box(b["lines"]))
    for lab in layout["labels"]:
        wsp("box", xfrm(lab["x"], lab["y"], lab["w"], lab["h"]) + '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln>',
            text_box(lab["lines"]))
    cx, cy = emu(layout["w"]), emu(layout["h"])
    group = 'http://schemas.microsoft.com/office/word/2010/wordprocessingGroup'
    return ('<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            '<wp:docPr id="%d" name="Diagram %d" descr="%s"/><wp:cNvGraphicFramePr/><a:graphic xmlns:a="%s"><a:graphicData uri="%s">'
            '<wpg:wgp><wpg:cNvGrpSpPr/><wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/><a:chOff x="0" y="0"/><a:chExt cx="%d" cy="%d"/></a:xfrm></wpg:grpSpPr>'
            '%s</wpg:wgp></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
            % (cx, cy, 600 + n, n, escape(descr, {'"': "&quot;"}), NS_A, group, cx, cy, cx, cy, "".join(shapes)))


# ---------------------------------------------------------------- captions, abstract
ABBREVIATION = re.compile(r"\b(Fig|Figs|e\.g|i\.e|et al|vs|cf|approx|Eq|Sec|No)\.")


def split_finding(cap):
    """(first sentence, the rest) of a caption."""
    masked = ABBREVIATION.sub(lambda m: m.group(0).replace(".", "\x00"), cap)
    m = re.search(r"(?<=[.!?])\s+(?=[A-Z(\"'\u201c*=])", masked)
    return (cap[:m.start()], cap[m.end():]) if m else (cap, "")


def caption_runs(cap, bold_finding):
    if not bold_finding or cap.startswith("**"):
        return inline(cap)
    finding, rest = split_finding(cap)
    return inline(finding, bold=True) + (run(" ") + inline(rest) if rest else "")


def caption_problem(cap):
    """None, or what is wrong with a caption that should read: **finding.** description."""
    if cap.startswith("**"):
        end = cap.find("**", 2)
        return None if cap[end + 2:].strip(" .") else "has a finding but no description"
    return None if split_finding(cap)[1] else "is one sentence; it needs the finding first, then what is shown"


ALLOWED_PUNCTUATION = set(".,;:!?'\"()-/ \t\u2013\u2014\u2018\u2019\u201c\u201d")


def symbols_in(text):
    """Symbols, mathematics and citations that IEEE does not allow in a title or abstract."""
    found = []
    pattern = r"\^\{[^}]*\}|_\{[^}]*\}|`[^`]*`|\[\d+(?:\s*[,\u2013\-]\s*\d+)*\]"
    text = re.sub(r"==.*?==", " ", text)  # yellow placeholders are reported on their own
    found += re.findall(pattern, text)
    for ch in re.sub(pattern, " ", text).replace("*", ""):
        category = unicodedata.category(ch)
        if ch in ALLOWED_PUNCTUATION or category == "Nd" or (category.startswith("L") and "GREEK" not in unicodedata.name(ch, "")):
            continue
        found.append(ch)
    return list(dict.fromkeys(found))


def abstract_text(blocks):
    for blk in blocks:
        if blk[0].strip().lower() == "# abstract":
            return " ".join(l.strip() for l in blk[1:])
    return ""


def symbol_warnings(meta, blocks):
    out = []
    for where, text in (("title", meta.get("title", "")), ("abstract", abstract_text(blocks))):
        found = symbols_in(text)
        if found:
            out.append("%s holds symbols or mathematics, which IEEE does not allow there: %s (write words)" % (where, "  ".join(found[:12])))
    return out


# ---------------------------------------------------------------- rules for the final PDF (IEEE Xplore)
def pdf_rules(pdf):
    """Findings about links, bookmarks and fonts in a PDF."""
    texts = [pdf]
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf, re.S):
        try:
            texts.append(zlib.decompress(m.group(1)))
        except zlib.error:
            pass
    blob = b"\n".join(texts)
    findings = []
    links = len(re.findall(rb"/Subtype\s*/Link\b", blob)) + len(re.findall(rb"/URI\b", blob))
    if links:
        findings.append("the PDF holds hyperlinks (%d marks); IEEE Xplore does not accept them" % links)
    if re.search(rb"/Outlines\b|/Dests\b", blob):
        findings.append("the PDF holds bookmarks or named destinations; IEEE Xplore does not accept them")
    loose = 0
    for m in re.finditer(rb"/Type\s*/FontDescriptor", blob):
        entry = blob[blob.rfind(b"<<", 0, m.start()):blob.find(b">>", m.end())]
        loose += b"/FontFile" not in entry
    if loose:
        findings.append("%d fonts are not embedded in the PDF" % loose)
    return findings


def load_image(pid_dir, cid, spec):
    """Read an image entry: files, printed size in inches, dpi, warnings. Exits on files that must not be printed."""
    figdir = pid_dir / "figures"

    def read(key):
        name = spec.get(key)
        if not name:
            sys.exit("chart %s: image entry needs %r" % (cid, key))
        path = figdir / name
        if not path.is_file():
            sys.exit("chart %s: image file not found: %s" % (cid, path))
        return path, path.read_bytes()

    path, data = read("file")
    ext = path.suffix.lower()
    info = {"id": cid, "files": [(path, data)], "warnings": [], "dpi": None, "svg_min_pt": None}
    px = None
    if ext == ".png":
        px = png_size(data, path.name)
        aspect = px[1] / px[0]
    elif ext in (".jpg", ".jpeg"):
        w, h, orientation = jpeg_size(data, path.name)
        if orientation != 1:
            sys.exit("chart %s: %s carries EXIF orientation %d and may print sideways; save it upright first" % (cid, path.name, orientation))
        px = (w, h)
        aspect = h / w
    elif ext == ".emf":
        if len(data) < 88 or struct.unpack("<I", data[:4])[0] != 1 or data[40:44] != b" EMF":
            sys.exit("not an EMF file: %s" % path.name)
        left, top, right, bottom = struct.unpack("<iiii", data[24:40])
        if right <= left or bottom <= top:
            sys.exit("chart %s: EMF has an empty frame" % cid)
        aspect = (bottom - top) / (right - left)
    elif ext == ".svg":
        vw, vh = svg_size(data, path.name)
        aspect = vh / vw
        fb_path, fb = read("fallback")
        if fb_path.suffix.lower() != ".png":
            sys.exit("chart %s: the SVG fallback must be a PNG" % cid)
        info["files"].append((fb_path, fb))
    else:
        sys.exit("chart %s: unsupported image format %s (png, jpg, emf, svg)" % (cid, ext))
    span = spec.get("span")
    w_in, h_in = spec.get("w_in"), spec.get("h_in")
    if w_in is None:
        w_in = h_in / aspect if h_in else (FULL_IN if span else COL_IN)
    if h_in is None:
        h_in = w_in * aspect
    elif abs(h_in / w_in - aspect) > 0.01 * aspect:
        sys.exit("chart %s: w_in %s and h_in %s would distort the image (ratio should be %.3f); give only one of them" % (cid, w_in, h_in, aspect))
    info.update(w_in=w_in, h_in=h_in, px=px, ext=ext)
    if px:
        dpi = px[0] / w_in
        info["dpi"] = round(dpi)
        if dpi < 199.5:
            sys.exit("chart %s: %s has %d dpi at %.2f in; below 200 dpi it is refused (needs %d px wide for 300 dpi)" % (cid, path.name, dpi, w_in, math.ceil(300 * w_in)))
        if dpi < 299.5:
            info["warnings"].append("image %s: %d dpi at %.2f in, below 300 (needs %d px wide)" % (path.name, dpi, w_in, math.ceil(300 * w_in)))
    if spec.get("min_font_px") and px:
        info["min_pt"] = round(spec["min_font_px"] / px[0] * w_in * 72, 1)
        if info["min_pt"] < 7.95:
            info["warnings"].append("image %s: its smallest letters print at %s pt, below 8 pt" % (path.name, info["min_pt"]))
    if ext == ".svg":
        fw = png_size(info["files"][1][1], info["files"][1][0].name)[0]
        if fw / w_in < 299.5:
            info["warnings"].append("fallback %s of %s: %d dpi at %.2f in, below 300" % (info["files"][1][0].name, path.name, fw / w_in, w_in))
        sizes = [float(s) for s in re.findall(r'font-size\s*[=:]\s*["\']?\s*([\d.]+)', data.decode("utf-8", errors="replace"))]
        if sizes:
            info["svg_min_pt"] = round(min(sizes) * w_in * 72 / vw, 1)
    return info


def emu_pt(inches):
    return int(inches * 914400) / 12700.0


# ---------------------------------------------------------------- full-resolution pictures in the PDF
# Word's PDF export resamples every raster picture to 200 dpi, whatever the document settings say. The pictures sit in
# unit squares, so their data can be swapped for the original pixels afterwards (a standard PDF incremental update).
def png_unfilter(raw, height, stride, bpp):
    out = bytearray(height * stride)
    prev = bytearray(stride)
    pos = 0
    for y in range(height):
        f, line = raw[pos], bytearray(raw[pos + 1:pos + 1 + stride])
        pos += stride + 1
        if f == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif f == 2:
            line = bytearray((a + b) & 255 for a, b in zip(line, prev))
        elif f == 3:
            for i in range(stride):
                line[i] = (line[i] + (((line[i - bpp] if i >= bpp else 0) + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a, b, c = (line[i - bpp], prev[i], prev[i - bpp]) if i >= bpp else (0, prev[i], 0)
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return out


def png_stream(data):
    """(dictionary entries, stream bytes) of a PDF image holding this PNG, or None if it cannot be carried over."""
    w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", data[16:29])
    if interlace:
        return None
    chunks, i = {}, 8
    while i + 12 <= len(data):
        n = struct.unpack(">I", data[i:i + 4])[0]
        chunks.setdefault(data[i + 4:i + 8], []).append(data[i + 8:i + 8 + n])
        i += 12 + n
    idat = b"".join(chunks.get(b"IDAT", []))
    size = "/Width %d/Height %d" % (w, h)
    if ctype in (4, 6):  # alpha: blend onto the white page
        if depth != 8:
            return None
        channels = 2 if ctype == 4 else 4
        px = png_unfilter(zlib.decompress(idat), h, w * channels, channels)
        colors = channels - 1
        out = bytearray(w * h * colors)
        for c in range(colors):
            out[c::colors] = px[c::channels]
        alpha = px[colors::channels]
        if alpha.count(255) != len(alpha):
            for j, a in enumerate(alpha):
                if a != 255:
                    for c in range(colors):
                        out[j * colors + c] = (out[j * colors + c] * a + 255 * (255 - a) + 127) // 255
        return (size + "/ColorSpace/%s/BitsPerComponent 8/Filter/FlateDecode" % ("DeviceRGB" if colors == 3 else "DeviceGray"),
                zlib.compress(bytes(out), 9))
    if b"tRNS" in chunks or ctype not in (0, 2, 3):
        return None
    if ctype == 3:
        palette = chunks[b"PLTE"][0]
        space = "[/Indexed/DeviceRGB %d<%s>]" % (len(palette) // 3 - 1, palette.hex())
    else:
        space = "/DeviceRGB" if ctype == 2 else "/DeviceGray"
    return (size + "/ColorSpace%s/BitsPerComponent %d/Filter/FlateDecode/DecodeParms<</Predictor 15/Colors %d/BitsPerComponent %d/Columns %d>>"
            % (space, depth, 3 if ctype == 2 else 1, depth, w), idat)


def jpeg_stream(data):
    w, h, _ = jpeg_size(data, "picture")
    m = re.search(rb"\xff[\xc0-\xc3\xc5-\xc7\xc9-\xcb\xcd-\xcf]..\x08....(.)", data, re.S)
    colors = m.group(1)[0] if m else 0
    if colors not in (1, 3):
        return None
    return "/Width %d/Height %d/ColorSpace/%s/BitsPerComponent 8/Filter/DCTDecode" % (w, h, "DeviceRGB" if colors == 3 else "DeviceGray"), data


def pdf_pictures(pdf):
    """Every drawn raster picture of a Word PDF: {object, width_pt, height_pt, px}."""
    names = {}
    for block in re.findall(rb"/XObject<<(.*?)>>", pdf, re.S):
        for name, obj in re.findall(rb"/(Image\d+) (\d+) 0 R", block):
            names[name] = int(obj)
    widths, masks, clear = {}, {}, set()
    for m in re.finditer(rb"(?m)^(\d+) 0 obj\r?\n<<((?:(?!endobj|stream).)*?/Subtype/Image(?:(?!endobj|stream).)*?)>>\r?\nstream\r?\n(.*?)\r?\nendstream",
                         pdf, re.S):
        obj = int(m.group(1))
        w = re.search(rb"/Width (\d+)", m.group(2))
        widths[obj] = int(w.group(1)) if w else 0
        mask = re.search(rb"/SMask (\d+) 0 R", m.group(2))
        if mask:
            masks[obj] = int(mask.group(1))
        if b"/DeviceGray" in m.group(2) and b"/FlateDecode" in m.group(2) and b"/DecodeParms" not in m.group(2):
            try:
                if not zlib.decompress(m.group(3)).strip(b"\x00"):
                    clear.add(obj)
            except zlib.error:
                pass
    out = []
    for m in re.finditer(rb"(?m)^\d+ 0 obj\r?\n<<((?:(?!endobj|stream).)*?)>>\r?\nstream\r?\n(.*?)\r?\nendstream", pdf, re.S):
        if b"/FlateDecode" not in m.group(1) or b"/Image" in m.group(1):
            continue
        try:
            content = zlib.decompress(m.group(2))
        except zlib.error:
            continue
        for d in re.finditer(rb"([\d.]+) [\d.\-]+ [\d.\-]+ ([\d.]+) [\d.\-]+ [\d.\-]+ cm\s*/(Image\d+) Do", content):
            obj = names.get(d.group(3))
            if obj and masks.get(obj) not in clear:  # Word puts fully transparent pictures behind shapes; they print nothing
                out.append({"object": obj, "width_pt": float(d.group(1)), "height_pt": float(d.group(2)), "px": widths.get(obj, 0)})
    return out


def restore_pictures(pdf_path, images):
    """Swap Word's resampled pictures for the originals. Returns (number restored, names that could not be)."""
    pdf = pdf_path.read_bytes()
    drawn = pdf_pictures(pdf)
    new_objects, failed = {}, []
    for img in images:
        path, data = img["files"][0]
        if not img["px"]:
            continue
        hits = [d for d in drawn if abs(d["width_pt"] - emu_pt(img["w_in"])) < 0.5 and abs(d["height_pt"] - emu_pt(img["h_in"])) < 0.5]
        stream = (png_stream if img["ext"] == ".png" else jpeg_stream)(data) if hits else None
        if not stream:
            failed.append(path.name)
            continue
        for d in hits:
            if d["px"] < 0.98 * img["px"][0]:
                head = "<</Type/XObject/Subtype/Image%s/Interpolate true/Length %d>>" % (stream[0], len(stream[1]))
                new_objects[d["object"]] = head.encode("ascii") + b"\r\nstream\r\n" + stream[1] + b"\r\nendstream"
    if not new_objects:
        return 0, failed
    trailer = re.findall(rb"trailer\s*<<(.*?)>>\s*startxref\s+(\d+)", pdf, re.S)
    if not trailer:
        return 0, [img["files"][0][0].name for img in images if img["px"]]
    keys, prev = trailer[-1]
    keep = b"".join(m.group(0) for m in (re.search(p, keys) for p in (rb"/Size \d+", rb"/Root \d+ 0 R", rb"/Info \d+ 0 R", rb"/ID\[.*?\]")) if m)
    out = bytearray(pdf.rstrip(b"\r\n") + b"\r\n")
    offsets = {}
    for obj in sorted(new_objects):
        offsets[obj] = len(out)
        out += b"%d 0 obj\r\n" % obj + new_objects[obj] + b"\r\nendobj\r\n"
    xref = len(out)
    out += b"xref\r\n" + b"".join(b"%d 1\r\n%010d 00000 n\r\n" % (obj, offsets[obj]) for obj in sorted(offsets))
    out += b"trailer\r\n<<" + keep + b"/Prev " + prev + b">>\r\nstartxref\r\n%d\r\n%%%%EOF\r\n" % xref
    pdf_path.write_bytes(bytes(out))
    return len(new_objects), failed


def picture_run(rid, n, cx_in, cy_in, descr, name, svg_rid=None):
    cx, cy = int(cx_in * 914400), int(cy_in * 914400)
    svg = ""
    if svg_rid:
        svg = ('<a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}"><asvg:svgBlip xmlns:asvg="%s" r:embed="%s"/></a:ext></a:extLst>'
               % (NS_SVG, svg_rid))
    return ('<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            '<wp:docPr id="%d" name="Picture %d" descr="%s"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="%s" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="%s"><a:graphicData uri="%s"><pic:pic xmlns:pic="%s"><pic:nvPicPr><pic:cNvPr id="%d" name="%s"/><pic:cNvPicPr/></pic:nvPicPr>'
            '<pic:blipFill><a:blip r:embed="%s">%s</a:blip><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
            % (cx, cy, 400 + n, n, escape(descr, {'"': "&quot;"}), NS_A, NS_A, NS_PIC, NS_PIC, 400 + n, escape(name, {'"': "&quot;"}), rid, svg, cx, cy))


# ---------------------------------------------------------------- document assembly
def author_block(meta):
    names = [a.strip() for a in meta.get("authors", "Author Name [to supply]").split(";")]
    n = max(1, min(3, len(names)))
    width = 10426 // n
    cells = []
    for name in names[:n]:
        lines = [
            para("Author", run(name, highlight=True, size=22), '<w:spacing w:before="120" w:after="20"/>'),
            para("Author", run("dept. name of organization [to supply]", italic=True, highlight=True, size=18), '<w:spacing w:before="0" w:after="0"/>'),
            para("Author", run("name of organization [to supply]", italic=True, highlight=True, size=18), '<w:spacing w:before="0" w:after="0"/>'),
            para("Author", run("City, Country [to supply]", highlight=True, size=18), '<w:spacing w:before="0" w:after="0"/>'),
            para("Author", run("e-mail address or ORCID [to supply]", highlight=True, size=18), '<w:spacing w:before="0" w:after="40"/>'),
        ]
        cells.append('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/></w:tcPr>%s</w:tc>' % (width, "".join(lines)))
    grid = "".join('<w:gridCol w:w="%d"/>' % width for _ in range(n))
    return ('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/><w:tblLook w:val="0000"/></w:tblPr><w:tblGrid>%s</w:tblGrid><w:tr>%s</w:tr></w:tbl>'
            % (width * n, grid, "".join(cells)))


def table_block(blk):
    """Parse a Table: block into caption, rows and options."""
    head = blk[0][6:].split("|")
    opts = {"cap": head[0].strip(), "widths": None, "span": False, "place": None, "align": None, "unknown": []}
    for opt in (o.strip() for o in head[1:]):
        key, _, val = opt.partition("=")
        key, val = key.strip().lower(), val.strip().lower()
        if key == "w" and val:
            opts["widths"] = [float(x) for x in val.split(",")]
        elif key == "span" and val in ("", "top", "bottom"):
            opts["span"], opts["place"] = True, val or opts["place"] or "top"
        elif key == "place" and val in ("top", "bottom"):
            opts["place"] = val
        elif key == "align" and val:
            opts["align"] = [a.strip() for a in val.split(",")]
        elif opt:
            opts["unknown"].append(opt)
    rows = []
    for l in blk[1:]:
        if re.match(r"^\s*\|?\s*:?-{2,}", l):
            continue
        cells = [c for c in l.strip().strip("|").split("|")]
        rows.append(cells)
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    opts["widths"] = opts["widths"] or [1.0] * ncol
    assert len(opts["widths"]) == ncol, "table width list does not match columns: " + opts["cap"]
    opts["rows"] = rows
    return opts


def caption_para(cap, number, avail_in, spacing, bold_finding=False):
    """A figure caption; one that fits on one line is centered, as IEEE papers print it."""
    fits = em_width(plain("Fig. %d. " % number + cap)) * 8 / 72.0 + 0.2 < avail_in
    return para("figurecaption", caption_runs(cap, bold_finding), spacing + ('<w:jc w:val="center"/>' if fits else ""))


def note_para(blk, spacing='<w:spacing w:before="40" w:after="120"/>'):
    first = blk[0]
    return para("BodyText", inline(first[10:].strip() + (" " + " ".join(l.strip() for l in blk[1:]) if len(blk) > 1 else ""), size=15),
                spacing + '<w:ind w:firstLine="0"/><w:jc w:val="left"/>')


def figure_placement(cid, spec, w_in):
    """(span, place) of a figure: wider than a column means both columns; both columns are always at top or bottom."""
    span = spec.get("span")
    if span is None:
        span = w_in > COL_IN + 0.05
    place = spec.get("place")
    if place not in (None, "top", "bottom"):
        sys.exit("chart %s: place must be top or bottom" % cid)
    if not span and w_in > COL_IN + 0.05:
        sys.exit("chart %s: w_in %.2f is wider than a column (%.1f in); use \"span\": true" % (cid, w_in, COL_IN))
    if w_in > FULL_IN + 0.08:
        sys.exit("chart %s: w_in %.2f is wider than the text (%.2f in)" % (cid, w_in, FULL_IN))
    return span, place or ("top" if span else None)


def build_document_xml(template_doc, meta, blocks, charts, cite_report, src_dir=None):
    root_open = template_doc[: template_doc.index("<w:body>")]
    body_tpl = template_doc[template_doc.index("<w:body>"):]
    sects = re.findall(r"<w:sectPr.*?</w:sectPr>", body_tpl, flags=re.S)
    sect_title = re.sub(r"\s+w:rsid\w*=\"[^\"]*\"", "", sects[0])
    if len(sects) < 6:
        sys.exit("the template does not have the sections of the IEEE conference template (US letter)")
    sect_two = re.sub(r"\s+w:rsid\w*=\"[^\"]*\"", "", sects[5])
    sect_final = re.sub(r"\s+w:rsid\w*=\"[^\"]*\"", "", sects[-1])
    if not ('w:num="2"' in sect_two and "footerReference" in sect_title and "w:num=" not in sect_final):
        sys.exit("the template does not have the sections of the IEEE conference template (US letter)")
    ieee = switch(meta, "table_style", ("grid", "ieee"), "grid") == "ieee"
    palette = switch(meta, "chart_palette", ("grey", "color"), "grey")
    finding = switch(meta, "caption_style", ("plain", "finding"), "plain") == "finding"
    if switch(meta, "footer", ("keep", "none"), "keep") == "none":
        sect_title = re.sub(r"<w:footerReference [^>]*/>", "", sect_title)
    parts = []
    parts.append(para("papertitle", run(meta["title"]), '<w:spacing w:before="0" w:after="60"/>'))
    parts.append(author_block(meta))
    parts.append('<w:p><w:pPr><w:pStyle w:val="Author"/><w:spacing w:before="0" w:after="0" w:line="120" w:lineRule="exact"/>%s</w:pPr></w:p>' % sect_title)
    chart_parts, rels = [], []
    extras = {"media": [], "images": [], "warnings": [], "figures": [], "tables": []}
    counters = {"fig": 0, "eq": 0}
    out_blocks = []
    in_refs = False
    refs = []
    skip = -1
    for bi, blk in enumerate(blocks):
        if bi == skip:
            continue
        first = blk[0]
        text = " ".join(l.strip() for l in blk)
        if first.startswith("# "):
            head = first[2:].strip()
            rest = " ".join(l.strip() for l in blk[1:])
            if head.lower() == "abstract":
                out_blocks.append(para("Abstract", run("Abstract", bold=True, italic=True) + run("\u2014", bold=True) + inline(rest, bold=True)))
            else:
                in_refs = head.lower() == "references"
                out_blocks.append(para("Heading5", run(head)))
                if in_refs:
                    for l in blk[1:]:
                        m = re.match(r"^\[(\d+)\]\s*(.*)$", l.strip())
                        if not m:
                            sys.exit("reference line must start with [n]: " + l[:60])
                        refs.append((int(m.group(1)), m.group(2)))
                        out_blocks.append(para("references", inline(m.group(2))))
                elif rest:
                    out_blocks.append(para("BodyText", inline(rest)))
            continue
        if first.startswith("## "):
            out_blocks.append(para("Heading1", run(first[3:].strip())))
            if len(blk) > 1:
                out_blocks.append(para("BodyText", inline(" ".join(l.strip() for l in blk[1:]))))
            continue
        if first.startswith("### "):
            out_blocks.append(para("Heading2", run(first[4:].strip())))
            if len(blk) > 1:
                out_blocks.append(para("BodyText", inline(" ".join(l.strip() for l in blk[1:]))))
            continue
        if first.lower().startswith("keywords:"):
            out_blocks.append(para("Keywords", run("Keywords\u2014", bold=True, italic=True) + run(first.split(":", 1)[1].strip(), bold=True, italic=True)))
            continue
        if in_refs:
            for l in blk:
                m = re.match(r"^\[(\d+)\]\s*(.*)$", l.strip())
                if not m:
                    sys.exit("reference line must start with [n]: " + l[:60])
                refs.append((int(m.group(1)), m.group(2)))
                out_blocks.append(para("references", inline(m.group(2))))
            continue
        if first.startswith("Table:"):
            t = table_block(blk)
            rows, widths, cap = t["rows"], t["widths"], t["cap"]
            for o in t["unknown"]:
                extras["warnings"].append("table %r: unknown option %r ignored" % (cap[:40], o))
            extras["tables"].append({"block": bi, "place": t["place"], "span": t["span"], "cap": cap})
            title = caption_runs(cap, finding and bool(split_finding(cap)[1]))
            nxt = blocks[bi + 1] if bi + 1 < len(blocks) else None
            note = nxt if nxt and nxt[0].startswith("TableNote:") else None
            if not ieee and not t["place"]:
                out_blocks.append(para("tablehead", title, "<w:keepNext/>"))
                out_blocks.append(table_xml(rows, widths))
                continue
            total = sum(widths)
            width_tw = SPAN_TW - 40 if t["span"] else COL_TW
            scaled = [max(240, int(w * width_tw / total)) for w in widths]
            if ieee:
                body = ieee_rows(rows, scaled, column_aligns(rows, t["align"]), extras["warnings"])
            else:
                edge = "".join('<w:%s w:val="single" w:sz="4" w:space="0" w:color="auto"/>' % s for s in ("top", "left", "bottom", "right"))
                body = grid_rows(rows, scaled, "<w:tcBorders>%s</w:tcBorders>" % edge)
            if not t["place"]:
                out_blocks.append(para("tablehead", title, "<w:keepNext/>"))
                out_blocks.append(plain_table(scaled, body, 45))
                if not note:
                    out_blocks.append(spacer(160))
                continue
            head = merged_row(scaled, para("tablehead", title, '<w:keepNext/><w:spacing w:before="0" w:after="100"/>'))
            foot = [merged_row(scaled, note_para(note, '<w:spacing w:before="40" w:after="0"/>'))] if note else []
            out_blocks.append(float_table(scaled, [head] + body + foot, t["place"], t["span"], 45))
            if note:
                skip = bi + 1
            continue
        if first.startswith("TableNote:"):
            out_blocks.append(note_para(blk))
            continue
        if first.startswith("Figure:"):
            cid, _, cap = first[7:].partition("|")
            cid = cid.strip()
            if cid not in charts:
                sys.exit("Figure: chart id %r is not in charts.json" % cid)
            spec = sized(charts[cid], cid)
            own = spec.get("type") in ("image", "interval", "diagram")  # caption may run over several lines
            cap = " ".join([cap.strip()] + [l.strip() for l in blk[1:]]) if own else cap.strip()
            counters["fig"] += 1
            n = counters["fig"]
            descr = spec.get("alt", cap)
            if spec.get("type") == "image":
                if src_dir is None:
                    sys.exit("image figures need the paper folder")
                img = load_image(src_dir, cid, spec)
                if img["px"]:  # pictures are found again in the PDF by their size: keep the width, make equal heights differ
                    while any(abs(emu_pt(img["w_in"]) - emu_pt(o["w_in"])) < 0.6 and abs(emu_pt(img["h_in"]) - emu_pt(o["h_in"])) < 0.6
                              for o in extras["images"] if o["px"]):
                        img["h_in"] += 0.75 / 72
                w_in, h_in = img["w_in"], img["h_in"]
                extras["images"].append(img)
                extras["warnings"] += img["warnings"]
                ids = []
                for j, (path, data) in enumerate(img["files"]):
                    rid = "rId%d" % (300 + 2 * n + j)
                    target = "media/fig%d%s" % (n, path.suffix.lower())
                    extras["media"].append((rid, target, data))
                    ids.append(rid)
                if img["ext"] == ".svg":  # the SVG is files[0]; the PNG fallback is the blip itself
                    drawing = picture_run(ids[1], n, w_in, h_in, descr, img["files"][0][0].name, svg_rid=ids[0])
                else:
                    drawing = picture_run(ids[0], n, w_in, h_in, descr, img["files"][0][0].name)
            elif spec.get("type") == "diagram":
                spec.setdefault("w_in", FULL_IN if spec.get("span") else 3.4)
                layout = diagram_layout(cid, spec)
                w_in, h_in = spec["w_in"], layout["h"] / 72.0
                drawing = diagram_run(n, cid, layout, descr)
            else:
                w_in = spec.get("w_in", FULL_IN if spec.get("span") else 3.4)
                h_in = spec.get("h_in", 2.2 if spec.get("type") == "interval" else 2.0)
                spec = dict(spec, w_in=w_in, h_in=h_in)
                rid = "rId%d" % (200 + n)
                chart_parts.append((n, chart_part(spec, palette), cid))
                rels.append((rid, n))
                drawing = chart_run(rid, n, w_in, h_in, descr)
            if h_in > TEXT_H_IN - 0.6:
                sys.exit("chart %s: %.2f in high, more than fits on a page with its caption" % (cid, h_in))
            span, place = figure_placement(cid, spec, w_in)
            extras["figures"].append({"n": n, "id": cid, "block": bi, "place": place, "span": span, "cap": cap, "w_in": w_in})
            if place:
                scaled = [SPAN_TW if span else COL_FLOAT_TW]
                rows_xml = [merged_row(scaled, graphic_para(drawing, 0)),
                            merged_row(scaled, caption_para(cap, n, FULL_IN if span else COL_IN, '<w:spacing w:before="80" w:after="0"/>', finding))]
                out_blocks.append(float_table(scaled, rows_xml, place, span, 0))
            else:
                out_blocks.append(graphic_para(drawing))
                spacing = '<w:spacing w:before="40" w:after="160"/>'
                if ieee or own or finding:
                    out_blocks.append(caption_para(cap, n, COL_IN, spacing, finding))
                else:
                    out_blocks.append(para("figurecaption", inline(cap), spacing))
            continue
        if first.startswith("Equation:"):
            counters["eq"] += 1
            out_blocks.append(para("equation", '<w:r><w:tab/></w:r>' + inline(first[9:].strip(), font="Times New Roman") + '<w:r><w:tab/></w:r>' + run("(%d)" % counters["eq"], font="Times New Roman"),
                                   '<w:spacing w:before="80" w:after="80"/>'))
            continue
        if first.startswith("- "):
            for l in blk:
                if l.startswith("- "):
                    out_blocks.append(para("bulletlist", inline(l[2:].strip())))
                else:
                    sys.exit("bullet block must contain only bullet lines: " + l[:50])
            continue
        out_blocks.append(para("BodyText", inline(text)))
    # Word joins adjacent tables into one, so floating tables that follow each other need a paragraph between them
    separated = []
    for b in out_blocks:
        if separated and b.startswith("<w:tbl>") and separated[-1].startswith("<w:tbl>"):
            separated.append(spacer())
        separated.append(b)
    out_blocks = separated
    # last paragraph carries the two-column section break
    last = out_blocks[-1]
    assert last.startswith("<w:p>"), "document must end with a paragraph (references)"
    last = last.replace("</w:pPr>", sect_two + "</w:pPr>", 1)
    out_blocks[-1] = last
    parts += out_blocks
    parts.append(spacer())
    parts.append(sect_final)
    doc = root_open + "<w:body>" + "".join(parts) + "</w:body></w:document>"
    return doc, chart_parts, rels, refs, extras


def load_source(folder):
    src_dir = pathlib.Path(folder).resolve()
    if not (src_dir / "paper.md").is_file():
        sys.exit("no paper.md in %s" % src_dir)
    meta, blocks = parse_source(src_dir / "paper.md")
    if not meta.get("title"):
        sys.exit("paper.md needs a title in its front matter")
    charts = json.loads((src_dir / "charts.json").read_text(encoding="utf-8-sig")) if (src_dir / "charts.json").exists() else {}
    return src_dir, meta, blocks, charts


def find_template(given=None):
    """The IEEE template: --template, then IEEE_TEMPLATE, then the first .docx in tools/templates/."""
    path = given or os.environ.get("IEEE_TEMPLATE")
    if not path:
        found = sorted(TEMPLATE_DIR.glob("*.docx"))
        path = found[0] if found else None
    if not path or not pathlib.Path(path).is_file():
        sys.exit("IEEE template not found: give --template FILE, set IEEE_TEMPLATE, or put it in tools/templates/ (see --help)")
    return pathlib.Path(path)


def citation_report(blocks, refs):
    body_text = "\n".join("\n".join(b) for b in blocks if not b[0].startswith("[") and not (b[0].startswith("# ") and "references" in b[0].lower()))
    nref = len(refs)
    nums = [n for n, _ in refs]
    problems = []
    if nums != list(range(1, nref + 1)):
        problems.append("reference numbers must be 1..N in order, got %s" % nums[:12])
    cited = cites_in("\n".join(" ".join(b) for b in blocks if not (b[0].startswith("[") and re.match(r"^\[\d+\]", b[0]))))
    bad = sorted(c for c in cited if c > nref or c < 1)
    unused = sorted(set(range(1, nref + 1)) - cited)
    if bad:
        problems.append("citations without reference entry: %s" % bad)
    words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", re.sub(r"\[\d+\]", " ", body_text)))
    return {"references": nref, "cited": len(cited), "uncited_references": unused, "body_words_approx": words, "problems": problems}


def build(folder, template=None, measure=True, log=None):
    src_dir, meta, blocks, charts = load_source(folder)
    pid = src_dir.name
    zin = zipfile.ZipFile(find_template(template))
    template_doc = zin.read("word/document.xml").decode("utf-8")
    doc, chart_parts, rels, refs, extras = build_document_xml(template_doc, meta, blocks, charts, None, src_dir)
    report = citation_report(blocks, refs)
    if report["problems"]:
        print(json.dumps(report))
        sys.exit("citation problems: " + "; ".join(report["problems"]))
    builds = src_dir / "builds"
    builds.mkdir(parents=True, exist_ok=True)
    existing = [int(m.group(1)) for f in builds.glob("*.docx") for m in [re.search(r"_v(\d+)\.docx$", f.name)] if m]
    ver = (max(existing) + 1) if existing else 1
    stem = "%s_v%02d" % (meta.get("slug", pid), ver)
    out = builds / (stem + ".docx")
    ct = zin.read("[Content_Types].xml").decode("utf-8")
    doc_rels = zin.read("word/_rels/document.xml.rels").decode("utf-8")
    core = zin.read("docProps/core.xml").decode("utf-8")
    settings = zin.read("word/settings.xml").decode("utf-8")
    for n, _, _ in chart_parts:
        ct = ct.replace("</Types>", '<Override PartName="/word/charts/chart%d.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/></Types>' % n)
    for rid, n in rels:
        doc_rels = doc_rels.replace("</Relationships>", '<Relationship Id="%s" Type="%s/chart" Target="charts/chart%d.xml"/></Relationships>' % (rid, NS_R, n))
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "emf": "image/x-emf", "svg": "image/svg+xml"}
    for ext in sorted({target.rsplit(".", 1)[1] for _, target, _ in extras["media"]}):
        if 'Extension="%s"' % ext not in ct:
            ct = ct.replace("</Types>", '<Default Extension="%s" ContentType="%s"/></Types>' % (ext, mime[ext]))
    for rid, target, _ in extras["media"]:
        doc_rels = doc_rels.replace("</Relationships>", '<Relationship Id="%s" Type="%s/image" Target="%s"/></Relationships>' % (rid, NS_R, target))
    if extras["media"] and "doNotAutoCompressPictures" not in settings:  # otherwise Word lowers pictures to 220 dpi in the PDF
        assert "<w:doNotIncludeSubdocsInStats/>" in settings
        settings = settings.replace("<w:doNotIncludeSubdocsInStats/>", "<w:doNotIncludeSubdocsInStats/><w:doNotAutoCompressPictures/>")
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    core = re.sub(r"<dc:title>.*?</dc:title>|<dc:title/>", "", core)
    core = re.sub(r"<dc:creator>.*?</dc:creator>|<dc:creator/>", "", core)
    core = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>|<cp:lastModifiedBy/>", "", core)
    core = core.replace("</cp:coreProperties>", "<dc:title>%s</dc:title><dc:creator>Author</dc:creator></cp:coreProperties>" % escape(meta["title"]))
    buffer = io.BytesIO()  # assembled in memory: the synced drive can return bad bytes right after a file is written
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                data = doc.encode("utf-8")
            elif item.filename == "[Content_Types].xml":
                data = ct.encode("utf-8")
            elif item.filename == "word/_rels/document.xml.rels":
                data = doc_rels.encode("utf-8")
            elif item.filename == "docProps/core.xml":
                data = core.encode("utf-8")
            elif item.filename == "word/settings.xml":
                data = settings.encode("utf-8")
            zout.writestr(item, data)
        for n, cxml, _ in chart_parts:
            zout.writestr("word/charts/chart%d.xml" % n, cxml.encode("utf-8"))
        for _, target, data in extras["media"]:
            zout.writestr("word/" + target, data)
    package = buffer.getvalue()
    with zipfile.ZipFile(io.BytesIO(package)) as z:
        assert z.testzip() is None
        for name in z.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                xml.dom.minidom.parseString(z.read(name))
    out.write_bytes(package)
    (src_dir / "versions").mkdir(exist_ok=True)
    shutil.copy2(src_dir / "paper.md", src_dir / "versions" / ("v%02d_paper.md" % ver))
    if (src_dir / "charts.json").exists():
        shutil.copy2(src_dir / "charts.json", src_dir / "versions" / ("v%02d_charts.json" % ver))
    if extras["images"]:
        lines = ["file\tsha256\tpixels\twidth_in\tdpi"]
        for img in extras["images"]:
            for path, data in img["files"]:
                px = "%dx%d" % img["px"] if img["px"] and path == img["files"][0][0] else ""
                lines.append("%s\t%s\t%s\t%.2f\t%s" % (path.name, hashlib.sha256(data).hexdigest()[:16], px, img["w_in"], img["dpi"] or ""))
        (src_dir / "versions" / ("v%02d_figures.tsv" % ver)).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    info = {"paper": pid, "version": ver, "docx": str(out), "sha256": hashlib.sha256(package).hexdigest()[:16], "built_utc": now, **report}
    warnings = extras["warnings"] + symbol_warnings(meta, blocks)
    if warnings:
        info["warnings"] = warnings
    if measure:
        pdf = builds / (stem + ".pdf")
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "word_tools.ps1"), "-Action", "measure",
               "-Docx", str(out), "-Pdf", str(pdf)]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        line = [l for l in r.stdout.splitlines() if l.strip().startswith("{")]
        if not line:
            print("measure failed:", r.stdout[-500:], r.stderr[-500:])
        else:
            info.update(json.loads(line[-1]))
        if pdf.exists() and any(img["px"] for img in extras["images"]):
            info["pictures_restored_in_pdf"], failed = restore_pictures(pdf, extras["images"])
            if failed:
                info["warnings"] = info.get("warnings", []) + ["picture stays at Word's 200 dpi in the PDF: %s" % ", ".join(failed)]
        if pdf.exists():
            bad = pdf_rules(pdf.read_bytes())
            if bad:
                info["warnings"] = info.get("warnings", []) + bad
        if any(i["place"] for i in extras["figures"] + extras["tables"]):
            layout = probe_layout(out)
            bad = layout_findings(layout, extras)[0] if layout else ["float positions could not be checked"]
            if bad:
                info["warnings"] = info.get("warnings", []) + bad
    with open(log or builds / "build_log.tsv", "a", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(str(info.get(k, "")) for k in ("built_utc", "paper", "version", "sha256", "pages", "length_pages", "words", "references", "body_words_approx")) + "\n")
    print(json.dumps(info, ensure_ascii=False))
    return info


# ---------------------------------------------------------------- check
PROBE_PS = r"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$word = New-Object -ComObject Word.Application
if ($word.Documents.Count -ne 0) { throw 'this Word instance holds documents of someone else; not touching it' }
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($env:CONF_DOCX, $false, $true)
    $doc.Repaginate()
    $items = New-Object System.Collections.ArrayList
    $abstractY = $null
    foreach ($p in $doc.Paragraphs) {
        $r = $p.Range
        $t = $r.Text
        $style = [string]$p.Style.NameLocal
        if ($style -eq 'Abstract' -and $null -eq $abstractY) { $abstractY = $r.Information(6) }
        if ($style -eq 'figure caption' -or $style -eq 'table head') {
            [void]$items.Add(@{ kind = $style; page = $r.Information(3); x = $r.Information(5); y = $r.Information(6); text = $t })
        }
        elseif ($t -cmatch '\b(Figs?\.|Figures?|Tables?|TABLES?)') {
            foreach ($m in [regex]::Matches($t, '\b(Figs?\.|Figures?|Tables?)\s*([0-9]+|[IVXL]+\b)((\s*(,|and|to|-|\u2013)\s*)([0-9]+|[IVXL]+\b))*')) {
                $at = $doc.Range($r.Start + $m.Index, $r.Start + $m.Index + 1)
                [void]$items.Add(@{ kind = 'mention'; page = $at.Information(3); text = $m.Value })
            }
        }
    }
    $shapes = New-Object System.Collections.ArrayList
    foreach ($sh in $doc.InlineShapes) {
        $r = $sh.Range
        [void]$shapes.Add(@{ page = $r.Information(3); x = $r.Information(5); y = $r.Information(6); w = $sh.Width; h = $sh.Height })
    }
    $floats = New-Object System.Collections.ArrayList
    foreach ($tb in $doc.Tables) {
        if ($tb.Rows.WrapAroundText -ne -1) { continue }
        $first = $tb.Range.Paragraphs.First.Range
        $lastCell = $tb.Range.Cells.Item($tb.Range.Cells.Count).Range
        $end = $doc.Range($lastCell.End - 1, $lastCell.End - 1)
        [void]$floats.Add(@{ page = $first.Information(3); x = $first.Information(5); top = $first.Information(6); bottom = $end.Information(6) })
    }
    $pages = $doc.ComputeStatistics(2)
    $doc.Close($false)
    Write-Output ('PROBE ' + (@{ pages = $pages; items = @($items); shapes = @($shapes); floats = @($floats); abstract_y = $abstractY } | ConvertTo-Json -Compress -Depth 4))
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
"""


def probe_layout(docx):
    env = dict(os.environ, CONF_DOCX=str(docx))
    cmd = ["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", base64.b64encode(PROBE_PS.encode("utf-16-le")).decode("ascii")]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300, env=env)
    for line in r.stdout.splitlines():
        if line.startswith("PROBE "):
            return json.loads(line[6:])
    print("layout probe failed:", r.stdout[-300:], r.stderr[-600:])
    return None


ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}


def number(token):
    if token.isdigit():
        return int(token)
    total = 0
    for a, b in zip(token, token[1:] + " "):
        total += -ROMAN[a] if ROMAN.get(b, 0) > ROMAN[a] else ROMAN[a]
    return total


MENTION = re.compile(r"\b(Figs?\.|Figures?|Tables?)\s*(\d+|[IVXL]+\b)((?:\s*(?:,|and|to|-|\u2013)\s*(?:\d+|[IVXL]+\b))*)")


def mentions(text):
    """[("figure"|"table", number), ...] for Fig. 1, Figs. 2 and 3, Fig. 1-3, Table II ..."""
    out = []
    for m in MENTION.finditer(text):
        kind = "table" if m.group(1).startswith("Table") else "figure"
        nums = [number(m.group(2))]
        for sep, tok in re.findall(r"\s*(,|and|to|-|\u2013)\s*(\d+|[IVXL]+)", m.group(3)):
            n = number(tok)
            nums += range(nums[-1] + 1, n + 1) if sep in ("to", "-", "\u2013") else [n]
        out += [(kind, n) for n in nums]
    return out


def layout_findings(layout, extras):
    """(findings, notes) from the page positions Word reports for captions and mentions."""
    findings, notes = [], []
    caps = {"figure": [i for i in layout["items"] if i["kind"] == "figure caption"],
            "table": [i for i in layout["items"] if i["kind"] == "table head"]}
    seen = {}
    for i in layout["items"]:
        if i["kind"] == "mention":
            for key in mentions(i["text"]):
                seen.setdefault(key, i["page"])
    for kind, items in (("figure", extras["figures"]), ("table", extras["tables"])):
        if len(items) != len(caps[kind]):
            findings.append("Word found %d %s captions, the source has %d" % (len(caps[kind]), kind, len(items)))
        for i, (item, cap) in enumerate(zip(items, caps[kind]), 1):
            label = "%s %d" % ("Fig." if kind == "figure" else "Table", i)
            notes.append("%s on page %d, first mention on page %s" % (label, cap["page"], seen.get((kind, i), "none")))
            if (kind, i) in seen and cap["page"] < seen[(kind, i)]:
                findings.append("%s is printed on page %d, before its first mention on page %d" % (label, cap["page"], seen[(kind, i)]))
            if item["place"] == "top" and cap["page"] == 1:
                findings.append('%s floats to the top of page 1 and collides with the title; use "bottom" or move its block down' % label)
        order = [(c["page"], c["y"] if item["span"] else (c["x"] > 300, c["y"])) for item, c in zip(items, caps[kind])]
        for i in range(1, len(order)):
            if order[i][0] < order[i - 1][0]:
                findings.append("%s %d is printed on an earlier page than number %d" % (kind, i + 1, i))
    return findings, notes


# ---------------------------------------------------------------- nothing may leave its column
PAGE_W_PT, COLUMNS_PT, FULL_PT = 612.0, ((45.35, 297.0), (315.0, 566.65)), (45.35, 566.65)


def shape_overflows(layout, extras):
    """Charts, pictures and diagrams (as Word places them) that reach outside their column or the text width."""
    findings = []
    full_widths = [f["w_in"] * 72 for f in extras["figures"] if f["span"]]
    for sh in layout["shapes"]:
        left, right = sh["x"], sh["x"] + sh["w"]
        inside = any(left >= a - 1.5 and right <= b + 1.5 for a, b in COLUMNS_PT)
        wide = left >= FULL_PT[0] - 1.5 and right <= FULL_PT[1] + 1.5 and any(abs(sh["w"] - w) < 2 for w in full_widths)
        if not inside and not wide:
            findings.append("page %d: a figure %.0f pt wide runs from x=%.0f to %.0f pt, outside its column" % (sh["page"], sh["w"], left, right))
    return findings


def ink_outside(pdf, layout, footer):
    """Render the PDF and look for ink in the page margins and, outside full-width elements, in the gutter between columns."""
    with tempfile.TemporaryDirectory(prefix="conf_pages_") as tmp:
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "pdf_to_png.ps1"),
               "-Pdf", str(pdf), "-OutDir", tmp, "-Scale", "1.0"]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        pages = sorted(pathlib.Path(tmp).glob("*.png"), key=lambda f: int(re.search(r"_p(\d+)\.png$", f.name).group(1)))
        if not pages:
            return ["pages could not be rendered: %s" % r.stderr[-200:]], 0
        findings = []
        for number_, page in enumerate(pages, 1):
            data = page.read_bytes()
            w, h, _, ctype = struct.unpack(">IIBB", data[16:26])
            bpp = {2: 3, 6: 4}[ctype]
            idat, i = [], 8
            while i < len(data):
                n = struct.unpack(">I", data[i:i + 4])[0]
                if data[i + 4:i + 8] == b"IDAT":
                    idat.append(data[i + 8:i + 8 + n])
                i += 12 + n
            px = png_unfilter(zlib.decompress(b"".join(idat)), h, w * bpp, bpp)
            scale = w / PAGE_W_PT

            def inked(x0, x1):
                a, b = int(x0 * scale), int(x1 * scale)
                rows = []
                for y in range(h):
                    seg = px[(y * w + a) * bpp:(y * w + b) * bpp]
                    if min(seg[0::bpp]) < 235 or min(seg[1::bpp]) < 235 or min(seg[2::bpp]) < 235:
                        rows.append(y / scale)
                return rows

            def bands(rows):
                out = []
                for y in rows:
                    if out and y - out[-1][1] <= 4:
                        out[-1][1] = y
                    else:
                        out.append([y, y])
                return out

            for name, x0, x1 in (("left margin", 0, FULL_PT[0] - 2), ("right margin", FULL_PT[1] + 2, PAGE_W_PT - 1)):
                for a, b in bands(inked(x0, x1)):
                    findings.append("page %d: ink in the %s at y=%.0f to %.0f pt" % (number_, name, a, b))
            top = [y for y in inked(FULL_PT[0], FULL_PT[1]) if y < 51]
            if top:
                findings.append("page %d: ink in the top margin at y=%.0f pt" % (number_, top[0]))
            allowed = [(f["top"] - 6, f["bottom"] + 16) for f in layout["floats"] if f["page"] == number_]
            if number_ == 1 and layout.get("abstract_y"):
                allowed.append((0, layout["abstract_y"] - 1))
            for a, b in bands(inked(299.5, 312.5)):
                if a > 722 and footer and number_ == 1:
                    continue
                if not any(lo <= a and b <= hi for lo, hi in allowed):
                    findings.append("page %d: ink between the columns at y=%.0f to %.0f pt, where no full-width element is" % (number_, a, b))
        return findings, len(pages)


def check(folder, template=None, word=True):
    src_dir, meta, blocks, charts = load_source(folder)
    pid = src_dir.name
    zin = zipfile.ZipFile(find_template(template))
    doc, chart_parts, _, refs, extras = build_document_xml(zin.read("word/document.xml").decode("utf-8"), meta, blocks, charts, None, src_dir)
    findings, notes = [], []
    print("check %s: %s" % (pid, meta.get("title")))
    cites = citation_report(blocks, refs)
    print("blocks %d, references %d, cited %d, body words about %d" % (len(blocks), cites["references"], cites["cited"], cites["body_words_approx"]))
    findings += cites["problems"]
    if cites["uncited_references"]:
        findings.append("references never cited: %s" % cites["uncited_references"])

    # 1 placeholders: every yellow run, plus marks left in chart data, plus the template footer
    yellow = [re.sub(r"&(amp|lt|gt);", lambda m: {"amp": "&", "lt": "<", "gt": ">"}[m.group(1)], t) for t in re.findall(
        r'<w:r><w:rPr>(?:(?!</w:rPr>).)*?<w:highlight w:val="yellow"/>(?:(?!</w:rPr>).)*</w:rPr><w:t xml:space="preserve">([^<]*)</w:t></w:r>', doc)]
    if yellow:
        counted = {}
        for t in yellow:
            counted[t] = counted.get(t, 0) + 1
        findings.append("%d yellow placeholders: %s" % (len(yellow), "; ".join("%s%s" % (t, " (x%d)" % c if c > 1 else "") for t, c in counted.items())))
    marks = [s for s in re.findall(r'"((?:[^"\\]|\\.)*)"', json.dumps(charts, ensure_ascii=False)) if re.search(r"==|TODO|TBD|to supply|placeholder", s, re.I)]
    if marks:
        findings.append("placeholder text in charts.json: %s" % "; ".join(sorted(set(marks))[:6]))
    if "<w:footerReference " in doc:
        findings.append("the template footer with the placeholder copyright line is on (front matter footer: none removes it)")

    findings += symbol_warnings(meta, blocks)
    finding_style = switch(meta, "caption_style", ("plain", "finding"), "plain") == "finding"
    for i, item in enumerate(extras["figures"], 1):
        if not finding_style and not item["cap"].startswith("**"):
            findings.append("Fig. %d [%s]: the caption does not start with the finding in bold (caption_style: finding, or **finding.**)" % (i, item["id"]))
        else:
            problem = caption_problem(item["cap"])
            if problem:
                findings.append("Fig. %d [%s]: the caption %s" % (i, item["id"], problem))

    # 2 mentions, in source order
    first = {}
    for bi, blk in enumerate(blocks):
        if blk[0].startswith("# ") and "references" in blk[0].lower():
            break
        if blk[0].startswith(("Figure:", "TableNote:", "[")):
            continue
        text = " ".join(blk)
        if blk[0].startswith("Table:"):
            continue
        for key in mentions(text):
            first.setdefault(key, bi)
    floats_late = []
    for kind, items in (("figure", extras["figures"]), ("table", extras["tables"])):
        for i, item in enumerate(items, 1):
            label = ("Fig. %d" % i) if kind == "figure" else ("Table %d (%s)" % (i, "I II III IV V VI VII VIII IX X XI XII".split()[min(i, 12) - 1]))
            if kind == "figure":
                label += " [%s]" % item["id"]
            at = first.get((kind, i))
            if at is None:
                findings.append("%s is never mentioned in the text" % label)
            elif at > item["block"]:
                if item["place"]:
                    floats_late.append((kind, i, label))
                else:
                    findings.append("%s comes before its first mention (move the %s block below that paragraph)" % (label, "Figure:" if kind == "figure" else "Table:"))
        for key in sorted(k for k in first if k[0] == kind and k[1] > len(items)):
            findings.append("the text mentions %s %d, which does not exist" % key)

    # 3 letters in charts and SVG, 4 image resolution
    for n, cxml, cid in chart_parts:
        small = sorted({int(s) for s in re.findall(r' sz="(\d+)"', cxml) if int(s) < 800})
        if small:
            findings.append("Fig. %d [%s]: letters of %s pt in the chart, below 8 pt%s" % (
                n, cid, ", ".join("%g" % (s / 100) for s in small), ' (data labels; "palette": "color" sets them to 8 pt)' if charts[cid].get("labels") else ""))
    for img in extras["images"]:
        if img["svg_min_pt"] is not None and img["svg_min_pt"] < 7.95:
            findings.append("image %s: smallest SVG text prints at %s pt, below 8 pt" % (img["id"], img["svg_min_pt"]))
        if img["dpi"] is not None:
            notes.append("image %s: %d dpi at %.2f x %.2f in" % (img["id"], img["dpi"], img["w_in"], img["h_in"]))
    findings += extras["warnings"]
    if extras["images"]:
        notes.append("letters inside raster and EMF images are not measured; look at them at print size")

    # 5 pages and layout from the newest build
    builds = src_dir / "builds"
    found = sorted((int(m.group(1)), f) for f in builds.glob("*_v*.docx") for m in [re.search(r"_v(\d+)\.docx$", f.name)] if m) if builds.is_dir() else []
    if not found:
        notes.append("no build yet: page count and page positions unknown")
    else:
        ver, docx = found[-1]
        stale = [name for name, snap in (("paper.md", "v%02d_paper.md"), ("charts.json", "v%02d_charts.json"))
                 if (src_dir / name).exists() and not ((src_dir / "versions" / (snap % ver)).exists()
                                                        and (src_dir / "versions" / (snap % ver)).read_bytes() == (src_dir / name).read_bytes())]
        if stale:
            findings.append("the newest build v%02d is older than %s; build again for page results" % (ver, " and ".join(stale)))
        layout = probe_layout(docx) if word else None
        pdf = docx.with_suffix(".pdf")
        if pdf.exists():
            for pic in pdf_pictures(pdf.read_bytes()):
                dpi = pic["px"] / (pic["width_pt"] / 72)
                if dpi < 299.5:
                    findings.append("the PDF of v%02d prints a picture %.2f in wide at %d dpi" % (ver, pic["width_pt"] / 72, round(dpi)))
        if layout:
            notes.append("pages: %d (v%02d, measured by Word)" % (layout["pages"], ver))
        elif pdf.exists():
            notes.append("pages: %d (v%02d, counted in the PDF)" % (len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", pdf.read_bytes())), ver))
        if pdf.exists():
            findings += pdf_rules(pdf.read_bytes())
        if layout:
            bad, info = layout_findings(layout, extras)
            findings += bad
            notes += info
            findings += shape_overflows(layout, extras)
            if pdf.exists():
                outside, count = ink_outside(pdf, layout, "<w:footerReference " in doc)
                findings += outside
                if count:
                    notes.append("columns: %d rendered pages looked at for ink in the margins and between the columns: %s"
                                 % (count, "none outside its place" if not outside else "%d places" % len(outside)))
        elif floats_late:
            for _, _, label in floats_late:
                notes.append("%s floats and is declared before its first mention in the source; check its page" % label)

    for n in notes:
        print("  note: " + n)
    for f in findings:
        print("  FIND: " + f)
    print("%d finding(s)" % len(findings))
    return 1 if findings else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    options = {"--log": None, "--template": None}
    for name in options:
        if name in a:
            i = a.index(name)
            if i + 1 >= len(a):
                sys.exit("%s needs a value" % name)
            options[name] = pathlib.Path(a[i + 1])
            del a[i:i + 2]
    flags = {f for f in a if f.startswith("--")}
    a = [x for x in a if not x.startswith("--")]
    if len(a) == 2 and a[0] == "build":
        build(a[1], template=options["--template"], measure="--no-measure" not in flags and os.name == "nt", log=options["--log"])
    elif len(a) == 2 and a[0] == "check":
        return check(a[1], template=options["--template"], word="--no-word" not in flags and os.name == "nt")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
