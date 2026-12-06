"""Paper-search decisions through the three command-line interfaces.

Network responses are fixtures at the HTTP boundary; ranking values in tests
are synthetic policy cases, not a maintained copy of QS rankings.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/paper-search/scripts"


def cli(script, *args, data=None):
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / script), *map(str, args)],
        input=json.dumps(data) if data is not None else None,
        capture_output=True, text=True, encoding="utf-8", timeout=30,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_university_name_alone_does_not_prove_current_qs_eligibility():
    result = cli("match.py", "meta", "-", data=[{
        "id": "example", "title": "Example", "affiliations": ["Stanford University"],
    }])[0]
    assert result["G4"].startswith("unknown")


@pytest.mark.parametrize("affiliation", [
    "City University of Hong Kong",
    "City University of Hong Kong (Dongguan)",
    "Department of Computer Science, City University of Hong Kong",
])
def test_city_university_cannot_use_hku_ranking(tmp_path, affiliation):
    evidence = tmp_path / "qs.json"
    evidence.write_text(json.dumps({
        "edition": 2027, "checked_on": "2026-12-06",
        "ranking": "QS World University Rankings",
        "edition_source": "https://www.topuniversities.com/world-university-rankings",
        "institutions": [{"name": "The University of Hong Kong", "rank": 1,
                          "source": "https://www.topuniversities.com/universities/university-hong-kong"}],
    }), encoding="utf-8")
    result = cli("match.py", "meta", "-", "--qs", evidence, data=[{
        "id": "example", "title": "Example", "affiliations": [affiliation],
    }])[0]
    assert result["institutions"] == []
    assert result["G4"].startswith("unknown")


def test_city_university_and_hku_keep_separate_qs_records(tmp_path):
    evidence = tmp_path / "qs.json"
    evidence.write_text(json.dumps({
        "edition": 2027, "checked_on": "2026-12-06",
        "ranking": "QS World University Rankings",
        "edition_source": "https://www.topuniversities.com/world-university-rankings",
        "institutions": [
            {"name": "City University of Hong Kong", "rank": 199,
             "source": "https://www.topuniversities.com/universities/city-university-hong-kong"},
            {"name": "The University of Hong Kong", "rank": 201,
             "source": "https://www.topuniversities.com/universities/university-hong-kong"},
        ],
    }), encoding="utf-8")
    results = cli("match.py", "inst", "City University of Hong Kong",
                  "The University of Hong Kong", "--qs", evidence)
    assert [(m["name"], m["qs"], m["status"]) for m in results[0]["matches"]] == [
        ("City University of Hong Kong", 199, "pass")]
    assert [(m["name"], m["qs"], m["status"]) for m in results[1]["matches"]] == [
        ("The University of Hong Kong (HKU)", 201, "fail")]


@pytest.mark.parametrize("hku_alias", ["The University of Hong Kong", "University of Hong Kong", "HKU"])
def test_real_hku_affiliation_survives_city_university_exclusion(hku_alias):
    result = cli("match.py", "meta", "-", data=[{
        "id": "example", "title": "Example",
        "affiliations": ["City University of Hong Kong (Dongguan)", hku_alias],
    }])[0]
    assert [(m["name"], m["status"]) for m in result["institutions"]] == [
        ("The University of Hong Kong (HKU)", "unknown")]


@pytest.mark.parametrize("rank,expected", [(199, "pass"), ("=200", "pass"),
                                          (201, "fail"), ("201-250", "fail"),
                                          ("150-250", "unknown"), (None, "unknown")])
def test_qs_top_200_includes_ties_and_handles_bands(tmp_path, rank, expected):
    evidence = tmp_path / "qs.json"
    evidence.write_text(json.dumps({
        "edition": 2027, "checked_on": "2026-12-06",
        "ranking": "QS World University Rankings",
        "edition_source": "https://www.topuniversities.com/world-university-rankings",
        "institutions": [{"name": "Example University", "rank": rank,
                          "source": "https://www.topuniversities.com/universities/example"}],
    }), encoding="utf-8")
    result = cli("match.py", "meta", "-", "--qs", evidence, data=[{
        "id": "example", "title": "Example", "affiliations": ["Example University"],
    }])[0]
    assert result["G4"].startswith(expected)


def test_subject_ranking_cannot_qualify_university(tmp_path):
    evidence = tmp_path / "subject.json"
    evidence.write_text(json.dumps({
        "edition": 2027, "checked_on": "2026-12-06", "ranking": "QS Computer Science",
        "edition_source": "https://www.topuniversities.com/subject-rankings/computer-science",
        "institutions": [{"name": "Stanford University", "rank": 2,
                          "source": "https://www.topuniversities.com/universities/stanford-university"}],
    }), encoding="utf-8")
    result = subprocess.run([sys.executable, str(SCRIPTS / "match.py"),
                             "inst", "Stanford University", "--qs", str(evidence)],
                            capture_output=True, text=True, encoding="utf-8")
    assert result.returncode != 0
    assert "QS World University Rankings" in result.stderr


@pytest.mark.parametrize("code_url", ["https://huggingface.co/ByteDance/Hyper-SD",
                                      "https://gitlab.com/lab/subgroup/method"])
def test_pdf_mode_reads_first_page_only(tmp_path, code_url):
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject

    pdf = tmp_path / "paper.pdf"
    writer = PdfWriter()
    for text in [f"Authors: Alice. Example University {code_url}", "Second page unrelated institution"]:
        page = writer.add_blank_page(width=612, height=792)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"):
            DictionaryObject({NameObject("/F1"): writer._add_object(font)})})
        stream = DecodedStreamObject()
        stream.set_data(f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode())
        page[NameObject("/Contents")] = writer._add_object(stream)
    writer.write(pdf)
    result = cli("arxiv_meta.py", "--pdf", pdf)[0]
    assert "Example University" in result["first_page_text"]
    assert "Second page" not in result["first_page_text"]
    assert result["first_page_status"] == "extracted"
    assert code_url in result["first_page_code_links"]


@pytest.mark.parametrize("target,exists,status", [
    ("authors/future-code", True, "needs_review"),
    ("https://huggingface.co/ByteDance/Hyper-SD", None, "needs_review"),
])
def test_repo_existence_is_not_official_implementation(tmp_path, target, exists, status):
    # Run the real CLI with a fixture at its external HTTP boundary.
    bootstrap = tmp_path / "http_fixture.py"
    bootstrap.write_text('''import io, json, runpy, sys, urllib.request
class Response(io.BytesIO):
    status = 200
    headers = {}
def urlopen(request, **kwargs):
    if request.full_url.endswith('/contents'):
        body = [{"name": "README.md", "type": "file"}, {"name": "LICENSE", "type": "file"}]
    else:
        body = {"full_name": "authors/future-code", "owner": {"type": "Organization"}}
    return Response(json.dumps(body).encode())
urllib.request.urlopen = urlopen
sys.argv = [sys.argv[1], sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
''', encoding="utf-8")
    result = subprocess.run([sys.executable, str(bootstrap), str(SCRIPTS / "check_repo.py"), target],
                            capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert result.returncode == 0, result.stderr
    record = json.loads(result.stdout)[0]
    assert record["exists"] is exists
    assert record["implementation_status"] == status


@pytest.mark.parametrize("alias,canonical", [
    ("USTC", "University of Science and Technology of China"),
    ("NJU", "Nanjing University"),
    ("SCUT", "South China University of Technology"),
    ("BIT", "Beijing Institute of Technology"),
])
def test_researched_alias_identifies_university_without_granting_eligibility(alias, canonical):
    result = cli("match.py", "inst", alias)[0]["matches"]
    assert [(r["name"], r["status"]) for r in result] == [(canonical, "unknown")]


def test_verified_affiliations_override_html_clues_and_preserve_pdf_evidence():
    result = cli("match.py", "meta", "-", data=[{
        "id": "example", "title": "Example", "affiliations": ["Unresolved University"],
        "author_block": "OpenAI", "first_page_text": "Alice, Unresolved University",
        "first_page_source": "https://example.org/paper.pdf",
    }])[0]
    assert result["G4"].startswith("unknown")
    assert result["first_page_text"] == "Alice, Unresolved University"
