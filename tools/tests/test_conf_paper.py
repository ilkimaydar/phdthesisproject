"""make_conf_paper.py: parsing, checks on the text, and a build against a tiny stand-in template.

The real IEEE template is not part of the repository, so the build test makes a small template with the same section
layout. It shows that the document parts are well formed, not how Word lays them out.
"""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
import xml.dom.minidom
import zipfile

TOOLS = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import make_conf_paper as conf  # noqa: E402

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"')
PAPER = """---
title: A small test paper
slug: small
table_style: ieee
---

# Abstract
A test.

## Introduction
The counts are in Table I and Fig. 1 [1].

Figure: counts | Night has more alarms. Invented counts.

Table: Invented counts | w=2,1
| Set | Count |
|---|---|
| Day | 2 |
| Night | 4 |

# References
[1] A reference line.
"""
CHARTS = {"counts": {"type": "bar", "categories": ["Day", "Night"], "series": [{"name": "alarms", "values": [2, 4]}]}}


def template(path):
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    holder = lambda sect: "<w:p><w:pPr>%s</w:pPr></w:p>" % sect
    one = '<w:sectPr><w:cols w:space="708"/></w:sectPr>'
    body = (holder('<w:sectPr><w:footerReference w:type="first" r:id="rId9"/></w:sectPr>') + holder(one) * 4
            + holder('<w:sectPr><w:cols w:num="2" w:space="360"/></w:sectPr>') + one)
    parts = {
        "word/document.xml": head + "<w:document %s><w:body>%s</w:body></w:document>" % (NS, body),
        "[Content_Types].xml": head + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"></Types>',
        "word/_rels/document.xml.rels": head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>',
        "docProps/core.xml": head + ('<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                                     'xmlns:dc="http://purl.org/dc/elements/1.1/"></cp:coreProperties>'),
        "word/settings.xml": head + '<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"></w:settings>',
    }
    with zipfile.ZipFile(path, "w") as package:
        for name, text in parts.items():
            package.writestr(name, text)


class TextTest(unittest.TestCase):
    def test_citation_ranges(self):
        self.assertEqual(conf.cites_in("as in [1], [3-5] and [7, 9]"), {1, 3, 4, 5, 7, 9})

    def test_symbols_in_abstract(self):
        self.assertEqual(conf.symbols_in("Plain words and 12 pictures."), [])
        self.assertIn("%", conf.symbols_in("A rate of 5%."))

    def test_missing_reference_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "paper.md"
            path.write_text("---\ntitle: t\n---\n\n## A\nSee [2].\n\n# References\n[1] One.\n", encoding="utf-8")
            meta, blocks = conf.parse_source(path)
            report = conf.citation_report(blocks, [(1, "One.")])
            self.assertEqual(meta["title"], "t")
            self.assertTrue(any("without reference entry" in p for p in report["problems"]))


class BuildTest(unittest.TestCase):
    def test_build_writes_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            (folder / "paper.md").write_text(PAPER, encoding="utf-8")
            (folder / "charts.json").write_text(json.dumps(CHARTS), encoding="utf-8")
            template(folder / "template.docx")
            with contextlib.redirect_stdout(io.StringIO()):
                first = conf.build(folder, template=folder / "template.docx", measure=False)
                second = conf.build(folder, template=folder / "template.docx", measure=False)
            self.assertEqual((first["version"], second["version"]), (1, 2))
            with zipfile.ZipFile(folder / "builds" / "small_v01.docx") as package:
                names = package.namelist()
                self.assertIn("word/charts/chart1.xml", names)
                for name in names:
                    xml.dom.minidom.parseString(package.read(name))
                document = package.read("word/document.xml").decode("utf-8")
            self.assertIn("A small test paper", document)
            self.assertIn("<w:tbl>", document)


if __name__ == "__main__":
    unittest.main()
