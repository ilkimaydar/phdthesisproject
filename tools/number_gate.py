#!/usr/bin/env python3
"""Number gate for a paper written in Markdown: every numeric token of the text must be listed in a ledger.

Usage:   python tools/number_gate.py <paper folder>
Example: python tools/number_gate.py tools/examples/paper

The folder holds paper.md and ledger.tsv (UTF-8, tab separated, header row: token, meaning, source, locator):
  token    the number as written in the paper (commas and a trailing percent sign are ignored when matching;
           several tokens of one row are separated by ";")
  meaning  what the number is, in a few words
  source   the file or reference the number comes from
  locator  section, table row, JSON key or the command that recomputes it

Skipped: front matter, the References section, citation numbers [n], "Table I", "Fig. 2", "Section III", equation
numbers, years 1900-2099 and the width list of a "Table:" line. Exit code 0 only when no token is missing.

Limit: it checks that a number is listed, not that the listed source really says so. Standard library only.
"""
import csv
import pathlib
import re
import sys

NUM = re.compile(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?")
SKIP = [
    re.compile(r"\[\d+(?:\s*[,\u2013\-]\s*\d+)*\]"),
    re.compile(r"\b(?:Table|TABLE|Fig\.|Figs\.|Figure|Section|Sections|Sec\.|Eq\.|Eqs\.|Equation|Appendix)\s+[IVXivx]+\b"),
    re.compile(r"\b(?:Table|Fig\.|Figs\.|Figure|Section|Sections|Sec\.|Eq\.|Eqs\.|Equation)\s+\d+(?:\.\d+)*(?:\s*(?:and|to|\u2013|-|,)\s*\d+)*"),
    re.compile(r"\((\d+)\)"),
    re.compile(r"\b(?:19|20)\d\d\b"),
]


def norm(token):
    """Commas, percent signs and leading zeros do not matter; decimals keep their digits."""
    token = token.replace(",", "").rstrip("%")
    return token if token == "0" or token.startswith("0.") else token.lstrip("0")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 2
    folder = pathlib.Path(sys.argv[1])
    raw = (folder / "paper.md").read_text(encoding="utf-8-sig")
    front = re.match(r"^---\s*\n.*?\n---\s*\n", raw, flags=re.S)
    body = raw[front.end():] if front else raw
    cut = re.search(r"^# References\s*$", body, flags=re.M)
    if cut:
        body = body[: cut.start()]
    listed = set()
    ledger = folder / "ledger.tsv"
    if ledger.exists():
        with open(ledger, encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                for token in re.split(r"\s*;\s*", (row.get("token") or "").strip()):
                    if token:
                        listed.add(norm(token.replace(" ", "")))
    missing, used = {}, set()
    for number, line in enumerate(body.splitlines(), 1):
        if line.startswith("Table:"):
            line = line.split("|")[0]
        if line.lstrip().startswith("|") and set(line.strip()) <= set("|-: "):
            continue
        for pattern in SKIP:
            line = pattern.sub(" ", line)
        for match in NUM.finditer(line):
            token = norm(match.group(0))
            if token in listed:
                used.add(token)
            else:
                missing.setdefault(token, []).append((number, line.strip()[:110]))
    print("ledger tokens", len(listed), " distinct numeric tokens in the text that are not in the ledger:", len(missing))
    for token, where in sorted(missing.items(), key=lambda item: item[1][0][0]):
        print("MISSING", token, "first at body line", where[0][0], "x%d" % len(where), "|", where[0][1])
    unused = sorted(listed - used)
    if unused:
        print("ledger tokens not found in the text (check for typos):", ", ".join(unused[:40]), "..." if len(unused) > 40 else "")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
