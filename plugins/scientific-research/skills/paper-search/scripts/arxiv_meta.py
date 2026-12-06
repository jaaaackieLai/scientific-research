#!/usr/bin/env python3
"""Batch-fetch basic metadata of arXiv papers for paper-search to decide G1 / G3 / G4.

Reads two web pages and the PDF first page per paper:
  - arxiv.org/abs/ID : title, authors, first public date, Comments field, Journal-ref, DOI, abstract
  - arxiv.org/html/ID: author block (with institutions), GitHub links in the paper (older papers may have no HTML version)
  - arxiv.org/pdf/ID: first-page text and links, to verify authors and affiliations

Usage:
  python arxiv_meta.py 2403.19647 2309.08600 https://arxiv.org/abs/2406.04093 > meta.json
  python arxiv_meta.py --pdf paper.pdf https://openreview.net/pdf?id=EXAMPLE
  python arxiv_meta.py 2403.19647 | python match.py meta -

All pages are fetched concurrently, waiting at most TOTAL_TIMEOUT seconds for the whole batch; timed-out fields are marked error and do not block the batch.
"""
import html
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, wait

PER_REQUEST_TIMEOUT = 20
TOTAL_TIMEOUT = 45
WORKERS = 6
UA = "Mozilla/5.0 (paper-search skill; metadata lookup)"
MAX_PDF_BYTES = 50 * 1024 * 1024

ID_RE = re.compile(r"(\d{4}\.\d{4,5}|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})(v\d+)?")
REPOSITORY_RE = re.compile(r"https?://(?:www\.)?(github\.com|gitlab\.com|huggingface\.co)/([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)")
IGNORE_GITHUB_OWNERS = {"arxiv", "brucemiller"}  # links belonging to arXiv and LaTeXML themselves
FOOTNOTE_RE = re.compile(r"contribut|equal|joint first|corresponding author|core infrastructure", re.I)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=PER_REQUEST_TIMEOUT) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # timeout, connection error
        return None, f"{type(e).__name__}: {e}"


def first_page(source):
    """Extract evidence, not an automatic author/affiliation decision.

PDF readers may download the complete file to reach its cross-reference table;
only page zero is extracted. No PDF is executed and nothing is persisted.
"""
    base = {"first_page_source": source}
    try:
        from pypdf import PdfReader
        if source.startswith(("https://", "http://")):
            req = urllib.request.Request(source, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=PER_REQUEST_TIMEOUT) as response:
                raw = response.read(MAX_PDF_BYTES + 1)
        else:
            with Path(source).open("rb") as stream:
                raw = stream.read(MAX_PDF_BYTES + 1)
        if len(raw) > MAX_PDF_BYTES:
            raise ValueError("PDF exceeds 50 MiB; inspect page 1 manually")
        page = PdfReader(io.BytesIO(raw)).pages[0]
        text = page.extract_text() or ""
        links = []
        for ref in page.get("/Annots", []):
            action = ref.get_object().get("/A")
            if action:
                url = action.get_object().get("/URI")
                if url and str(url).startswith(("http://", "https://")):
                    links.append(str(url))
        links.extend(re.findall(r"https?://[^\s<>]+", text))
        return {**base, "first_page_status": "extracted" if text.strip() else "needs_visual_review",
                "first_page_text": text, "first_page_links": list(dict.fromkeys(links)),
                "first_page_code_links": repository_links(text, " ".join(links))}
    except Exception as e:
        return {**base, "first_page_status": "unknown", "first_page_error": f"{type(e).__name__}: {e}"}


def text_of(fragment):
    s = re.sub(r"<[^>]+>", " ", fragment)
    return " ".join(html.unescape(s).split())


def meta_tags(page, name):
    return [html.unescape(m) for m in re.findall(rf'<meta name="{name}" content="([^"]*)"', page)]


def table_cell(page, cls):
    m = re.search(rf'<td class="tablecell {cls}[^"]*">(.*?)</td>', page, re.S)
    return text_of(m.group(1)) if m else None


def repository_links(*chunks):
    out = []
    for chunk in chunks:
        for host, path in REPOSITORY_RE.findall(chunk or ""):
            parts = path.split("/")
            if host == "github.com":
                parts = parts[:2]
            elif host == "huggingface.co":
                parts = parts[:3 if parts[0] in {"spaces", "datasets"} else 2]
            parts[-1] = re.sub(r"(\.git|[.,;)]+)$", "", parts[-1])
            if (host == "github.com" and parts[0].lower() in IGNORE_GITHUB_OWNERS) or not parts[-1]:
                continue
            url = f"https://{host}/{'/'.join(parts)}"
            if url not in out:
                out.append(url)
    return out


def parse_abs(page):
    comments_html = re.search(r'<td class="tablecell comments[^"]*">(.*?)</td>', page, re.S)
    comments_html = comments_html.group(1) if comments_html else ""
    abstract = (meta_tags(page, "citation_abstract") or [""])[0]
    date = (meta_tags(page, "citation_date") or [""])[0].replace("/", "-")
    hrefs = " ".join(re.findall(r'href="([^"]+)"', comments_html))
    return {
        "title": (meta_tags(page, "citation_title") or [None])[0],
        "authors": meta_tags(page, "citation_author"),
        "first_submitted": date or None,
        "comments": text_of(comments_html) or None,
        "journal_ref": table_cell(page, "jref"),
        "doi": (meta_tags(page, "citation_doi") or [None])[0] or table_cell(page, "doi"),
        "abstract": abstract[:600],
        "_code_from_abs": repository_links(hrefs, comments_html, abstract),
    }


def parse_html(page):
    if "ltx_authors" not in page:
        return {"html_available": False}
    i = page.find('class="ltx_authors"')
    j = page.find("ltx_abstract", i)
    block = page[i : j if j > 0 else i + 8000]
    affs = []
    for m in re.findall(r'<span class="ltx_contact ltx_role_(?:affiliation|address)">(.*?)</span>\s*</span>', block, re.S):
        for piece in re.split(r"Affiliation:", text_of(m)):
            piece = re.split(r"Email:|Correspondence to|\S+@\S+|\[", piece)[0].strip(" ,;")
            if not piece or piece.startswith((",", ":")) or FOOTNOTE_RE.search(piece):
                continue  # leftover names or footnotes like "equal contribution", not institutions
            if piece not in affs:
                affs.append(piece)
    # first page (author block + abstract) up to the first section: authors usually put their own repo here
    first_sec = page.find('class="ltx_section"', i)
    front = page[i : first_sec if first_sec > 0 else i + 20000]
    refs = page.find('class="ltx_bibliography')
    body = page[len(front) + i : refs if refs > 0 else len(page)]
    front_links = repository_links(front)
    return {
        "html_available": True,
        "affiliations": affs,
        # clues when the author block lists no institution, e.g. g.harvard.edu; for reference only, not used in the G4 decision
        "email_domains": sorted({d.lower() for d in re.findall(r"@([A-Za-z0-9.-]+\.[A-Za-z]{2,})", text_of(block))}),
        "author_block": text_of(block)[:2500],
        "_code_from_front": front_links,
        "code_links_in_paper": [u for u in repository_links(body) if u not in front_links],
    }


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    if argv and argv[0] == "--pdf":
        if len(argv) == 1:
            print("--pdf requires PDF paths or URLs", file=sys.stderr)
            return 1
        pool = ThreadPoolExecutor(max_workers=WORKERS)
        jobs = [(s, pool.submit(first_page, s)) for s in argv[1:]]
        wait([f for _, f in jobs], timeout=TOTAL_TIMEOUT)
        results = [f.result() if f.done() else {"first_page_source": s, "first_page_status": "unknown", "first_page_error": "timeout"} for s, f in jobs]
        print(json.dumps(results, ensure_ascii=False, indent=1))
        sys.stdout.flush()
        os._exit(0)
    ids = []
    for a in argv:
        m = ID_RE.search(a)
        if m and m.group(1) not in ids:
            ids.append(m.group(1))
    if not ids:
        print(__doc__)
        return 1

    pool = ThreadPoolExecutor(max_workers=WORKERS)
    jobs = {}
    for i in ids:
        jobs[(i, "abs")] = pool.submit(fetch, f"https://arxiv.org/abs/{i}")
        jobs[(i, "html")] = pool.submit(fetch, f"https://arxiv.org/html/{i}")
        jobs[(i, "pdf")] = pool.submit(first_page, f"https://arxiv.org/pdf/{i}")
    wait(jobs.values(), timeout=TOTAL_TIMEOUT)

    results = []
    for i in ids:
        rec = {"id": i, "url": f"https://arxiv.org/abs/{i}"}
        errors = []
        fp = jobs[(i, "pdf")]
        rec.update(fp.result() if fp.done() else {"first_page_source": f"https://arxiv.org/pdf/{i}",
                                                "first_page_status": "unknown", "first_page_error": "timeout"})
        fa, fh = jobs[(i, "abs")], jobs[(i, "html")]
        if fa.done() and fa.result()[0] == 200:
            rec.update(parse_abs(fa.result()[1]))
        else:
            errors.append("abs: " + ("timeout" if not fa.done() else str(fa.result()[0] or fa.result()[1])))
        if fh.done() and fh.result()[0] == 200:
            rec.update(parse_html(fh.result()[1]))
        elif fh.done() and fh.result()[0] == 404:
            rec["html_available"] = False
        else:
            errors.append("html: " + ("timeout" if not fh.done() else str(fh.result()[0] or fh.result()[1])))
        # code_links: links from arXiv Comments, the abstract, and the paper's first page, usually the authors' own repo
        # code_links_in_paper: links elsewhere in the body, possibly citing other people's tools; confirm manually
        rec["code_links"] = repository_links(" ".join(rec.pop("_code_from_abs", []) + rec.pop("_code_from_front", []) + rec.get("first_page_code_links", [])))
        rec["code_links_in_paper"] = [u for u in rec.get("code_links_in_paper", []) if u not in rec["code_links"]]
        if errors:
            rec["error"] = "; ".join(errors)
        results.append(rec)

    print(json.dumps(results, ensure_ascii=False, indent=1))
    sys.stdout.flush()
    os._exit(0)  # do not wait for unfinished connections


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
