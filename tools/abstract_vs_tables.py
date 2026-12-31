#!/usr/bin/env python3
"""Where do the numbers of the abstract and the introduction stand in the rest of the paper?

Usage:
  python tools/abstract_vs_tables.py <paper folder | path to paper.md> [...] [--quiet]
Example:
  python tools/abstract_vs_tables.py tools/examples/paper

Every number of the abstract and of the introduction is looked up in the tables (cells, captions, table notes), the figure
captions and the results text of the same paper.md. Status of each number:
  ok       the same value stands in a table, a figure caption or the results text (the places are listed; read them: the
           script compares values, not units or meaning)
  ok?      a whole number found only next to other words ("35 defenses" against "chroma 35"): probably another 35
  cited    the number is missing there, but its sentence cites a source, so it is somebody else's number
  WARN     missing; or only rounded from a value there; or only a data point in charts.json; or only in other text
--quiet prints the warnings only. Exit code 1 if there is a warning. Numbers written as words are listed, not looked up.
Standard library only; reads the Markdown dialect of tools/make_conf_paper.py (see tools/make_conf_paper.py --help).
"""
import json
import pathlib
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from make_conf_paper import ABBREVIATION, cites_in, parse_source  # noqa: E402

NUMBER = re.compile(r"(?<![A-Za-z0-9_.])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?![A-Za-z0-9_])|(?<![A-Za-z0-9_])(\.\d+)(?![A-Za-z0-9_])")
REFERENCE = re.compile(r"\b(?:Figs?\.|Figures?|Tables?|Sections?|Sec\.|Eqs?\.|Equations?)\s*\(?(?:\d+|[IVXL]+\b)(?:\s*(?:,|and|to|-|\u2013)\s*(?:\d+|[IVXL]+\b))*\)?")
CITATION = re.compile(r"\[\d+(?:\s*[,\u2013\-]\s*\d+)*\]")
WORDS = re.compile(r"\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|thousand|half|third|quarter|twice)s?\b", re.I)


def clean(text):
    """Text as printed, without markup, links, references to figures and citation marks."""
    text = re.sub(r"==.*?==", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\^\{[^}]*\}|_\{[^}]*\}", " ", text)
    text = text.replace("**", "").replace("*", "").replace("`", "")
    return re.sub(r"\s+", " ", REFERENCE.sub(" ", text)).strip()


STOP = set("this that with from than then they were have into over under between against about after before each every more most less "
           "only also both which where when while their there these those other same percent point points value values".split())


def words_near(text):
    found = (w.lower() for w in re.findall(r"[A-Za-z]{3,}", text))
    return {w[:-1] if w.endswith("s") else w for w in found if (len(w) > 3 or w in ("tpr", "far")) and w not in STOP}


def values(text, extra=""):
    """[(as written, Decimal, words near it)] of the numbers in cleaned text; citation marks are not numbers."""
    out = []
    text = CITATION.sub(" ", text)
    for m in NUMBER.finditer(text):
        near = " ".join(text[:m.start()].split()[-4:] + text[m.end():].split()[:4])
        out.append((m.group(0), Decimal(m.group(0).replace(",", "")), words_near(near + " " + extra)))
    return out


def sentences(text):
    masked = ABBREVIATION.sub(lambda m: m.group(0).replace(".", "\x00"), text)
    cuts = [0] + [m.end() for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z(\[\"'\u201c0-9=*])", masked)] + [len(text)]
    return [text[a:b].strip() for a, b in zip(cuts, cuts[1:]) if text[a:b].strip()]


def excerpt(sentence, written):
    i = sentence.find(written)
    a, b = max(0, i - 40), min(len(sentence), i + len(written) + 40)
    return ("..." if a else "") + sentence[a:b] + ("..." if b < len(sentence) else "")


def read_paper(path):
    meta, blocks = parse_source(path)
    charts_file = path.with_name("charts.json")
    charts = json.loads(charts_file.read_text(encoding="utf-8-sig")) if charts_file.exists() else {}
    abstract, intro, texts, places, data = [], [], {}, [], []
    section, figures, tables = "", 0, 0
    romans = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV".split()
    for blk in blocks:
        first = blk[0]
        joined = " ".join(l.strip() for l in blk)
        if first.startswith("# "):
            section = first[2:].strip().lower()
            body = " ".join(l.strip() for l in blk[1:])
            if section == "abstract":
                abstract.append(body)
            continue
        if section == "references":
            continue
        if first.startswith("## "):
            section = first[3:].strip().lower()
            joined = " ".join(l.strip() for l in blk[1:])
        elif first.startswith("### "):
            joined = " ".join(l.strip() for l in blk[1:])
        elif first.startswith("Table:"):
            tables += 1
            name = "Table %s" % romans[min(tables, len(romans)) - 1]
            caption = first[6:].split("|")[0]
            places += [(name + " caption", v, w) for _, v, w in values(clean(caption))]
            rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in blk[1:] if not re.match(r"^\s*\|?\s*:?-{2,}", l)]
            for row in rows[1:]:
                for ci, cell in enumerate(row):
                    column = clean(rows[0][ci]) if ci < len(rows[0]) else ""
                    places += [('%s, row "%s", column "%s"' % (name, clean(row[0])[:30], column[:30]), v, w)
                               for _, v, w in values(clean(cell), clean(row[0]) + " " + column + " " + clean(caption))]
            places += [(name + " heading", v, w) for cell in rows[0] for _, v, w in values(clean(cell))] if rows else []
            continue
        elif first.startswith("TableNote:"):
            places += [("note under Table %s" % romans[max(tables, 1) - 1], v, w) for _, v, w in values(clean(joined[10:]))]
            continue
        elif first.startswith("Figure:"):
            figures += 1
            cid, _, caption = joined[7:].partition("|")
            places += [("Fig. %d caption" % figures, v, w) for _, v, w in values(clean(caption))]
            spec = charts.get(cid.strip(), {})
            for s in spec.get("series", []):
                for key in ("values", "lo", "hi"):
                    for i, v in enumerate(s.get(key, [])):
                        if v is not None:
                            cat = spec.get("categories", [])
                            data.append(("Fig. %d data, %s / %s%s" % (figures, s.get("name"), cat[i] if i < len(cat) else i,
                                                                      "" if key == "values" else " (interval end)"), Decimal(str(v)), set()))
            continue
        elif first.startswith(("Equation:", "Keywords:")) or section == "acknowledgment":
            continue
        if not joined:
            continue
        if "introduction" in section:
            intro.append(joined)
        else:
            texts.setdefault(section, []).append(joined)

    results = [s for s in texts if re.search(r"result|finding", s)] or [s for s in texts if re.search(r"evaluation|experiment", s) and not re.search(r"protocol|set-?up|method", s)]
    if not results:
        results = [s for s in texts if not re.search(r"conclusion|method|related|background", s)]
    other = []
    for name, paragraphs in texts.items():
        for p in paragraphs:
            for sentence in sentences(clean(p)):
                label = ('text of "%s": %s', name)
                for written, v, w in values(sentence):
                    (places if name in results else other).append((label[0] % (label[1].title(), excerpt(sentence, written)), v, w))
    return meta, abstract, intro, places, data, other, results


def decimals(v):
    return max(0, -v.as_tuple().exponent)


def listed(labels):
    unique = list(dict.fromkeys(labels))
    return "; ".join(unique[:3]) + (" (+%d more)" % (len(unique) - 3) if len(unique) > 3 else "")


def look_up(value, near_words, sentence, places, data, other):
    exact = [(p, w) for p, v, w in places if v == value]
    if exact:
        kin = [p for p, w in exact if w & near_words]
        if kin or decimals(value):
            return "ok", listed(kin or [p for p, _ in exact])
        if not cites_in(sentence):
            return "ok?", "same value, but no word in common: " + listed([p for p, _ in exact])
    cited = sorted(cites_in(sentence))
    if cited:
        return "cited", "not in tables or results; the sentence cites [%s]" % ", ".join(map(str, cited))
    if len(value.as_tuple().digits) > 1 or decimals(value):
        step = Decimal(1).scaleb(-decimals(value))
        near = [(p, v) for p, v, _ in places + data if decimals(v) > decimals(value) and v.quantize(step, rounding=ROUND_HALF_UP) == value]
        if near:
            return "WARN", "only rounded from %s in %s" % (near[0][1], near[0][0])
    for pool, text in ((data, "only a data point, printed nowhere as a number: %s"), (other, "not in tables or results, only in %s")):
        hits = [p for p, v, _ in pool if v == value]
        if hits:
            return "WARN", text % hits[0]
    return "WARN", "stands in no table, figure caption or results text"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in sys.argv[1:] if a != "--quiet"]
    quiet = "--quiet" in sys.argv
    if not args:
        print(__doc__)
        return 2
    warnings = 0
    for arg in args:
        path = pathlib.Path(arg) if arg.lower().endswith(".md") else pathlib.Path(arg) / "paper.md"
        meta, abstract, intro, places, data, other, results = read_paper(path)
        print("%s: %s" % (meta.get("id", path.resolve().parent.name), meta.get("title", "")))
        print("results text taken from: %s" % (", ".join('"%s"' % r.title() for r in results) or "no section"))
        words = []
        for where, paragraphs in (("abstract", abstract), ("introduction", intro)):
            total = bad = 0
            lines = []
            for p in paragraphs:
                for sentence in sentences(p):
                    shown = clean(sentence)
                    words += ["%s (%s)" % (m.group(0), where) for m in WORDS.finditer(shown)]
                    for written, value, near_words in values(shown):
                        if re.fullmatch(r"(19|20)\d\d", written):
                            continue
                        total += 1
                        status, info = look_up(value, near_words, sentence, places, data, other)
                        bad += status == "WARN"
                        if status == "WARN" or not quiet:
                            lines.append("  %-5s %-8s %s\n          in: %s" % (status, written, info, excerpt(shown, written)))
            print("\n%s: %d numbers, %d warnings" % (where, total, bad))
            print("\n".join(lines) if lines else "  (nothing to show)")
            warnings += bad
        if words:
            print("\nwritten as words, check by hand: %s" % ", ".join(words))
        print()
    print("%d warning(s)" % warnings)
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
