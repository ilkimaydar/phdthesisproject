#!/usr/bin/env python3
"""IEEE-style reference strings from DOIs and arXiv numbers.

Usage:
  python tools/make_refs.py <DOI or arXiv number> [...]     one line each: the id, a tab, the reference (italics as *...*)
  python tools/make_refs.py --file ids.txt                  ids from a file, one per line (# starts a comment)
Options:
  --cache FILE   keep the fetched records there and reuse them (default: refs_cache.jsonl in the current folder)
  --offline      use the cache only, no requests
  --json         print the stored records instead of reference lines
  --vocab FILE   text whose lower-case words may be lower-cased in titles (repeatable; default: the catalog CSV files
                 of this repository). Without any vocabulary, titles are printed as the record has them.
Exit code 0 when every id gave a line, 1 when some did not, 3 when a source refused and was stopped.

Records come from Crossref (DOI) and the arXiv API (arXiv number): full author list, volume, pages, month. Titles are
turned into sentence case with a vocabulary heuristic: check acronyms and proper nouns by eye. Requests are paced
(Crossref 1 s, arXiv 3 s). A refusal (HTTP 4xx other than 404) stops that source for the rest of the run; nothing is
retried. Standard library only.
"""
import datetime
import html
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

AGENT = "make-refs/1.0 (python urllib)"
PAUSE = {"api.crossref.org": 1.0, "export.arxiv.org": 3.0}
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"
MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.", "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec."]
SMALL = {"a", "an", "the", "and", "or", "of", "in", "on", "for", "to", "by", "with", "at", "from", "as"}
ABBR = {"Conference": "Conf.", "International": "Int.", "Symposium": "Symp.", "Computer": "Comput.", "Computing": "Comput.", "Vision": "Vis.",
        "Recognition": "Recognit.", "Systems": "Syst.", "System": "Syst.", "Security": "Secur.", "Communications": "Commun.", "Networks": "Netw.",
        "Network": "Netw.", "Intelligent": "Intell.", "Transportation": "Transp.", "Engineering": "Eng.", "Technology": "Technol.",
        "Applications": "Appl.", "Machine": "Mach.", "Learning": "Learn.", "Annual": "Annu.", "Electronics": "Electron.", "Information": "Inf.",
        "Distributed": "Distrib.", "Transactions": "Trans.", "Journal": "J.", "Proceedings": "Proc.", "Robotics": "Robot.",
        "Automation": "Autom.", "Vehicular": "Veh.", "Vehicles": "Veh.", "Conferences": "Conf.", "Advances": "Adv.", "Artificial": "Artif.",
        "Intelligence": "Intell.", "Software": "Softw.", "Analysis": "Anal.", "Processing": "Process.", "Sensors": "Sens.", "Sensor": "Sens.",
        "Measurement": "Meas.", "Reliability": "Reliab.", "Research": "Res.", "Science": "Sci.", "Sciences": "Sci.", "Society": "Soc.",
        "Institute": "Inst.", "National": "Natl.", "European": "Eur.", "Management": "Manage.", "Industrial": "Ind."}


class Refused(Exception):
    pass


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(text or ""))).strip()


def classify(text):
    """("doi", value) or ("arxiv", value) or None."""
    value = text.strip()
    value = re.sub(r"^https?://(dx\.)?doi\.org/|^doi:\s*", "", value, flags=re.I)
    if re.match(r"^10\.\d{4,9}/\S+$", value):
        return "doi", value.lower()
    value = re.sub(r"^https?://arxiv\.org/(abs|pdf)/|^arxiv:\s*", "", value, flags=re.I)
    value = re.sub(r"v\d+$", "", re.sub(r"\.pdf$", "", value, flags=re.I))
    if re.match(r"^(\d{4}\.\d{4,5}|[a-z\-]+(\.[A-Z]{2})?/\d{7})$", value):
        return "arxiv", value
    return None


class Web:
    def __init__(self):
        self.last, self.stopped = {}, set()

    def get(self, url):
        host = urllib.parse.urlsplit(url).netloc
        if host in self.stopped:
            raise Refused(host)
        wait = self.last.get(host, 0) + PAUSE.get(host, 1.0) - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            if 400 <= error.code < 500:
                self.stopped.add(host)
                print("STOP %s answered %d; not asked again in this run" % (host, error.code), file=sys.stderr)
                raise Refused(host)
            print("%s answered %d" % (host, error.code), file=sys.stderr)
            return None
        except OSError as error:
            print("%s: %s" % (host, error), file=sys.stderr)
            return None
        finally:
            self.last[host] = time.monotonic()


def from_crossref(web, doi):
    body = web.get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    if not body:
        return None
    m = json.loads(body)["message"]
    issued = (m.get("issued") or {}).get("date-parts") or [[None]]
    parts = issued[0] if issued and issued[0] else [None]
    return {"source": "crossref", "doi": m.get("DOI") or doi, "type": m.get("type", ""),
            "authors": [{"given": a.get("given", ""), "family": a.get("family", ""), "name": a.get("name", "")} for a in m.get("author", [])],
            "title": clean((m.get("title") or [""])[0]), "container": clean((m.get("container-title") or [""])[0]),
            "short_container": clean((m.get("short-container-title") or [""])[0]),
            "event": clean((m.get("event") or {}).get("name") or ""),
            "volume": m.get("volume", ""), "issue": m.get("issue", ""), "page": m.get("page", ""),
            "year": parts[0], "month": parts[1] if len(parts) > 1 else None}


def from_arxiv(web, number):
    body = web.get("https://export.arxiv.org/api/query?max_results=1&id_list=" + urllib.parse.quote(number, safe="/"))
    if not body:
        return None
    for entry in ET.fromstring(body).findall(ATOM + "entry"):
        if not entry.findtext(ATOM + "published"):
            return None
        authors = []
        for a in entry.findall(ATOM + "author"):
            bits = clean(a.findtext(ATOM + "name")).split()
            authors.append({"given": " ".join(bits[:-1]), "family": bits[-1] if bits else "", "name": ""})
        published = entry.findtext(ATOM + "published")
        return {"source": "arxiv", "arxiv_id": number, "type": "preprint", "authors": authors,
                "title": clean(entry.findtext(ATOM + "title")), "year": int(published[:4]), "month": int(published[5:7]),
                "doi": (entry.findtext(ARXIV + "doi") or "").lower()}
    return None


def abbreviate(name):
    name = re.sub(r"^\d{4}\s+", "", name.strip())
    name = re.sub(r"^(Proceedings|Proc\.)( of)?( the)?\s+", "", name)
    name = re.sub(r"^\d{4}\s+", "", name)
    return " ".join(ABBR.get(w, w) for w in name.split())


def load_vocab(files):
    words = set()
    for name in files:
        words.update(re.findall(r"(?<![A-Za-z])[a-z][a-z\-]{2,}", pathlib.Path(name).read_text(encoding="utf-8-sig", errors="replace")))
    return words


def sentence_case(title, vocab):
    if not vocab:
        return title
    out, start = [], True
    for token in re.split(r"(\s+)", title.strip()):
        if not token or token.isspace():
            out.append(token)
            continue
        core = re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9]+$", "", token)
        keep = (start or not core or core.isupper() or any(c.isdigit() for c in core) or re.search(r"[a-z][A-Z]", core)
                or (core[0].isupper() and core.lower() not in vocab and core.lower() not in SMALL))
        if keep:
            out.append(token)
        else:
            at = token.index(core)
            out.append(token[:at] + core.lower() + token[at + len(core):])
        start = token.endswith((":", "?", "\u2014"))
    return "".join(out)


def initials(given):
    out = []
    for part in given.split():
        if "-" in part and not part.endswith("."):
            out.append("-".join(x[0].upper() + "." for x in part.split("-") if x))
        elif part.endswith(".") and len(part) <= 3:
            out.append(part if part[0].isupper() else part[0].upper() + ".")
        elif part.isupper() and len(part) <= 3 and part.isalpha():
            out.extend(c + "." for c in part)
        else:
            out.append(part[0].upper() + ".")
    return " ".join(out)


def format_authors(authors):
    names = []
    for a in authors:
        if a.get("family"):
            names.append((initials(a.get("given", "")) + " " + a["family"]).strip())
        elif a.get("name"):
            names.append(a["name"])
    if not names:
        return ""
    if len(names) > 6:
        return names[0] + " et al."
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def format_reference(record, vocab=frozenset()):
    who = format_authors(record["authors"])
    who = who + ", " if who else ""
    title = sentence_case(record["title"], vocab).rstrip(".")
    year = record.get("year")
    month = MONTHS[record["month"] - 1] if record.get("month") else ""
    date = ("%s %s" % (month, year)).strip() if year else ""
    if record["source"] == "arxiv":
        return '%s"%s," arXiv:%s, %s.' % (who, title, record["arxiv_id"], year)
    short = record.get("short_container") or abbreviate(record.get("container") or "")
    page = record.get("page", "")
    pages = ""
    if page:
        pages = ("pp. " + re.sub(r"\s*-+\s*", "\u2013", page)) if re.match(r"^\d+\s*-+\s*\d+$", page) else "Art. no. " + page
    doi = ", doi: %s" % record["doi"] if record.get("doi") else ""
    if record.get("type") == "proceedings-article":
        venue = abbreviate(record.get("container") or "") or abbreviate(record.get("event") or "")
        parts = ["in *Proc. %s*" % venue if venue else "", date, pages]
    elif record.get("type") == "posted-content":
        parts = [short or "preprint", date]
    else:
        parts = ["*%s*" % short if short else "",
                 "vol. %s" % record["volume"] if record.get("volume") else "",
                 "no. %s" % record["issue"] if record.get("issue") else "", pages, date]
    return '%s"%s," %s%s.' % (who, title, ", ".join(p for p in parts if p), doi)


def load_cache(path):
    records = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                records[record["id"]] = record
    return records


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    argv = list(sys.argv[1:] if argv is None else argv)
    ids, vocab_files, cache_path, offline, as_json = [], [], pathlib.Path("refs_cache.jsonl"), False, False
    while argv:
        a = argv.pop(0)
        if a in ("--cache", "--file", "--vocab"):
            if not argv:
                sys.exit("%s needs a value" % a)
            value = argv.pop(0)
            if a == "--cache":
                cache_path = pathlib.Path(value)
            elif a == "--vocab":
                vocab_files.append(value)
            else:
                ids += [line.split("#")[0].strip() for line in pathlib.Path(value).read_text(encoding="utf-8-sig").splitlines()
                        if line.split("#")[0].strip()]
        elif a == "--offline":
            offline = True
        elif a == "--json":
            as_json = True
        elif a.startswith("--"):
            print(__doc__)
            return 2
        else:
            ids.append(a)
    if not ids:
        print(__doc__)
        return 2
    vocab = load_vocab(vocab_files or sorted((pathlib.Path(__file__).resolve().parent.parent / "catalog").glob("*.csv")))
    cache, web, missing, refused = load_cache(cache_path), Web(), 0, False
    for text in ids:
        found = classify(text)
        if not found:
            print("%s\tNOT A DOI OR ARXIV NUMBER" % text)
            missing += 1
            continue
        kind, value = found
        key = kind + ":" + value
        record = cache.get(key)
        if record is None and not offline:
            try:
                record = (from_crossref if kind == "doi" else from_arxiv)(web, value)
            except Refused:
                refused = True
            if record:
                record = dict(record, id=key, fetched=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
                cache[key] = record
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                with open(cache_path, "a", encoding="utf-8", newline="\n") as handle:
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        if record is None:
            print("%s\tNO RECORD" % text)
            missing += 1
            continue
        print(json.dumps(record, ensure_ascii=False, indent=1) if as_json else "%s\t%s" % (text, format_reference(record, vocab)))
    return 3 if refused else 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
