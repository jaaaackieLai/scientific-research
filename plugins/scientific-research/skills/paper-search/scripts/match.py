#!/usr/bin/env python3
"""Match venues (G1), institution identities, and current-run QS evidence (G4).

The lists are read directly from the tables in references/venues.md and references/institutions.md;
references/aliases.json only adds aliases and easily confused similar names.

Usage:
  python match.py venue "Accepted to CVPR 2024" "NeurIPS 2023 Workshop"
  python match.py inst "University of Oxford" --qs qs-evidence.json
  python match.py meta meta.json        # read arxiv_meta.py output and decide G1 / G4 per paper
  python arxiv_meta.py 2403.19647 | python match.py meta -
"""
import json
import argparse
import re
import sys
import unicodedata
from pathlib import Path
from datetime import date
from urllib.parse import urlparse

REF = Path(__file__).resolve().parent.parent / "references"


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def norm(s):
    """Lowercase, strip accents, turn non-alphanumeric characters into spaces, and pad with spaces for whole-word matching."""
    s = strip_accents(s).lower()
    s = re.sub(r"[^0-9a-z一-鿿]+", " ", s)
    return " " + " ".join(s.split()) + " "


def md_rows(path, first_header):
    """Return all data rows of markdown tables whose first column header is first_header."""
    rows, active = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            active = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == first_header:
            active = True
            continue
        if active and not set(cells[0]) <= set("-: "):
            rows.append(cells)
    return rows


def auto_aliases(cell):
    """Derive aliases from a table name: drop bracketed notes, split out abbreviations in parentheses and slash-separated names."""
    base = re.sub(r"\[.*?\]", "", cell).strip()
    out = []
    for part in base.split(" / "):
        m = re.match(r"^(.*?)\s*\((.*?)\)\s*$", part)
        names = [m.group(1), m.group(2)] if m else [part]
        for n in names:
            n = n.strip()
            if n:
                out.append(n)
                if n.lower().startswith("the "):
                    out.append(n[4:])
    return out


class Entry:
    def __init__(self, name, aliases, exclude=(), drop=(), **info):
        self.name, self.info = name, info
        drop = set(drop)
        seen, self.aliases = set(), []
        for a in aliases:
            if a and a not in drop and a not in seen:
                seen.add(a)
                self.aliases.append(a)
        self.exclude = [re.compile(re.escape(strip_accents(e)), re.I) for e in exclude]

    def hit(self, text):
        raw = strip_accents(text)
        for ex in self.exclude:
            raw = ex.sub(" ## ", raw)
        n = norm(raw)
        for a in self.aliases:
            if len(a) <= 5:  # short abbreviation: case-sensitive, whole-word match
                if re.search(r"(?<![A-Za-z0-9])" + re.escape(strip_accents(a)) + r"(?![A-Za-z0-9])", raw):
                    return a
            elif norm(a) in n:
                return a
        return None


def load():
    extra = json.loads((REF / "aliases.json").read_text(encoding="utf-8"))
    venues = []
    for abbr, full, kind in md_rows(REF / "venues.md", "Abbreviation"):
        x = extra["venues"].get(abbr, {})
        venues.append(Entry(abbr, [abbr, full] + x.get("aliases", []), x.get("exclude", []), x.get("drop", []), full=full, type=kind))
    insts = []
    for country, name, kind in md_rows(REF / "institutions.md", "Country/Region"):
        x = extra["institutions"].get(name, {})
        insts.append(Entry(name, auto_aliases(name) + x.get("aliases", []), x.get("exclude", []), x.get("drop", []), country=country, kind=kind))
    missing = (set(extra["institutions"]) - {e.name for e in insts}) | (set(extra["venues"]) - {e.name for e in venues})
    if missing:
        print(f"[warn] aliases.json has keys not found in the lists: {sorted(missing)}", file=sys.stderr)
    return venues, insts, extra["venue_exclude"]


VENUES, INSTS, VENUE_EXCLUDE = load()


def match_venue(text):
    """Match clause by clause. When a clause contains words such as workshop, findings, or under review, its hits are listed as excluded."""
    accepted, excluded = [], []
    for clause in re.split(r"[;\n|]|\.\s", text or ""):
        hits = [v.name for v in VENUES if v.hit(clause)]
        if not hits:
            continue
        low = clause.lower()
        reasons = [r for k, r in VENUE_EXCLUDE.items() if k in low]
        for h in hits:
            (excluded if reasons else accepted).append({"venue": h, "clause": clause.strip(), **({"reason": reasons} if reasons else {})})
    return {"accepted": accepted, "excluded": excluded}


def rank_status(rank):
    """A band passes only when the whole band is inside the top 200."""
    m = re.fullmatch(r"=?([1-9][0-9]*)(?:-([1-9][0-9]*))?", str(rank).strip())
    if not m:
        return "unknown"
    low, high = int(m[1]), int(m[2] or m[1])
    if low > high:
        return "unknown"
    return "pass" if high <= 200 else "fail" if low > 200 else "unknown"


def read_qs(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("ranking") != "QS World University Rankings":
        raise ValueError("Use QS World University Rankings overall, not subject or regional rankings")
    if not isinstance(data.get("edition"), int) or not data.get("institutions"):
        raise ValueError("QS evidence needs an edition and institution records")
    date.fromisoformat(data["checked_on"])
    sources = [data.get("edition_source", "")] + [r.get("source", "") for r in data["institutions"]]
    if any(urlparse(s).scheme != "https" or urlparse(s).hostname not in {"www.topuniversities.com", "topuniversities.com"} for s in sources):
        raise ValueError("QS evidence needs official topuniversities.com source URLs")
    names = [norm(r["name"]) for r in data["institutions"]]
    if len(set(names)) != len(names):
        raise ValueError("QS evidence contains duplicate institution names")
    return data


def match_inst(text, qs=None):
    found = []
    records = {norm(r["name"]): r for r in (qs or {}).get("institutions", [])}
    entries = list(INSTS)
    for r in records.values():
        if not any(e.hit(r["name"]) for e in entries):
            entries.append(Entry(r["name"], [r["name"]], country=r.get("country", "unconfirmed"), kind="university"))
    for e in entries:
        a = e.hit(text or "")
        if a:
            evidence = records.get(norm(e.name))
            if evidence is None:
                evidence = next((r for r in records.values() if e.hit(r["name"])), None)
            allowed = e.info["kind"] in {"company", "research institute"}
            found.append({"name": e.name, "country": e.info["country"], "matched_on": a,
                          "qs": evidence.get("rank") if evidence else None,
                          "status": "pass" if allowed else rank_status(evidence.get("rank")) if evidence else "unknown",
                          "basis": "non-university allowlist" if allowed else "QS World University Rankings",
                          **({"qs_edition": qs["edition"], "checked_on": qs["checked_on"], "source": evidence["source"]} if evidence else {})})
    return found


def judge_meta(p, qs=None):
    venue_text = "\n".join(x for x in [p.get("journal_ref"), p.get("comments")] if x)
    v = match_venue(venue_text)
    if v["accepted"]:
        g1 = "pass"
    elif v["excluded"]:
        g1 = "fail: only excluded venues (" + ", ".join(x["venue"] for x in v["excluded"]) + "); still search for another formal version"
    else:
        g1 = "unknown: the arXiv page states no accepted venue; search for a formal version"
    inst_text = "\n".join(p.get("affiliations") or [])
    insts = match_inst(inst_text, qs) if inst_text.strip() else []
    if any(i["status"] == "pass" for i in insts):
        g4 = "pass"
    elif p.get("affiliations") and all(
        (matches := match_inst(aff, qs)) and all(i["status"] == "fail" for i in matches)
        for aff in p["affiliations"]
    ):
        g4 = "fail: all resolved universities are outside QS top 200"
    else:
        g4 = "unknown: verify first-page affiliations and current QS World University Rankings"
    return {
        **p,
        "id": p.get("id"),
        "title": p.get("title"),
        "first_submitted": p.get("first_submitted"),
        "G1": g1,
        "venues": v,
        "G4": g4,
        "institutions": insts,
        "affiliations": p.get("affiliations"),
        "code_links": p.get("code_links"),
        "code_links_in_paper": p.get("code_links_in_paper"),
    }


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 2 or argv[0] not in {"venue", "inst", "meta"}:
        print(__doc__)
        return 1
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["venue", "inst", "meta"])
    parser.add_argument("values", nargs="+")
    parser.add_argument("--qs", help="Current-run QS evidence JSON; see references/institutions.md")
    options = parser.parse_args(argv)
    cmd, args = options.command, options.values
    try:
        qs = read_qs(options.qs) if options.qs else None
    except (ValueError, KeyError, OSError) as e:
        parser.error(str(e))
    if cmd == "venue":
        out = [{"input": t, **match_venue(t)} for t in args]
    elif cmd == "inst":
        out = [{"input": t, "matches": match_inst(t, qs)} for t in args]
    else:
        raw = sys.stdin.buffer.read().decode("utf-8") if args[0] == "-" else Path(args[0]).read_text(encoding="utf-8")
        out = [judge_meta(p, qs) for p in json.loads(raw)]
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
