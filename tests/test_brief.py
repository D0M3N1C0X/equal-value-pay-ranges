"""The one-page brief: rebuilt from the report's facts, rendered from the current HTML, one page long."""
import hashlib
import re

import pytest

import build_brief
import build_report
import config as C
import robustness

DELIV = C.DELIVERABLES


@pytest.fixture(scope="module")
def page(out):
    committed = (DELIV / "brief.html").read_text(encoding="utf-8")
    report = (C.REPORTS / "report.md").read_text(encoding="utf-8")
    rob = robustness.run()
    try:
        fresh = build_brief.build(out, build_report.write(out, rob), rob)
    finally:
        (DELIV / "brief.html").write_text(committed, encoding="utf-8")
        (C.REPORTS / "report.md").write_text(report, encoding="utf-8")
    return committed, fresh


def test_pdf_was_rendered_from_the_current_brief():
    recorded = (DELIV / "brief.pdf.sha256").read_text().split()[0]
    assert recorded == hashlib.sha256((DELIV / "brief.html").read_bytes()).hexdigest(), (
        "deliverables/brief.html changed: run python tools/render_brief.py")


def test_pdf_is_one_page():
    pdf = (DELIV / "brief.pdf").read_bytes()
    assert len(re.findall(rb"/Type\s*/Page(?!s)", pdf)) == 1


def test_brief_is_rebuilt_byte_for_byte(page):
    committed, fresh = page
    assert fresh == committed


def test_brief_carries_the_report_figures(page, out):
    committed, _ = page
    report = (C.REPORTS / "report.md").read_text(encoding="utf-8")
    q = build_report.plan_facts(out)
    for figure in (build_report.m(out["summary"]["to_min"].sum(), 2), build_report.m(q["catch_up"], 2),
                   f"{out['summary']['below'].sum():,}"):
        assert figure in committed and figure in report, figure
