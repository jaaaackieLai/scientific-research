"""figure-smith keeps one drawing style per project by reading and writing the project's figures/AGENTS.md.

Without this record, every new figure starts again from the skill's templates and one project ends up
with figures in several styles.
"""
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "figure-smith"
SKILL_MD = SKILL_DIR / "SKILL.md"
RECORD = "`figures/AGENTS.md`"
RECORD_TEMPLATE = "references/figures-agents.md"


def headings(path):
    return [line.lstrip("#").strip() for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("## ")]


def test_skill_reads_the_project_record_before_choosing_a_template():
    text = SKILL_MD.read_text(encoding="utf-8")

    assert RECORD in text
    assert text.index(RECORD) < text.index("## Templates"), "read the record before picking a template"


def test_checklist_checks_the_figure_against_the_project_record():
    assert RECORD in (SKILL_DIR / "references" / "checklist.md").read_text(encoding="utf-8")


def test_record_template_holds_conventions_and_a_figure_list():
    assert f"`{RECORD_TEMPLATE}`" in SKILL_MD.read_text(encoding="utf-8")
    assert headings(SKILL_DIR / RECORD_TEMPLATE) == ["Conventions", "Figures"]
