"""The Excel model reproduces the pandas model, formula by formula.

Evaluating the full workbook takes minutes in pure Python, so this test builds a sample
workbook and calculates it with the `formulas` package. CI also recalculates the full
workbook with LibreOffice (see .github/workflows/ci.yml).
"""
import pytest

formulas = pytest.importorskip("formulas")

import build_workbook  # noqa: E402
import check_workbook  # noqa: E402
import model  # noqa: E402
from deterministic import same_content  # noqa: E402


@pytest.fixture(scope="module")
def sample_model(tmp_path_factory):
    path = tmp_path_factory.mktemp("wb") / "sample.xlsx"
    m = build_workbook.build(model.run(model.sample(2, seed=11)), path)
    return m, path


@pytest.fixture(scope="module")
def sample_values(sample_model):
    """The sample workbook calculated once. Parsing its formulas is the slow step, so the tests share it."""
    _, path = sample_model
    return check_workbook.values_from_formulas(path)


def test_every_reconciliation_row_matches_and_nothing_errors(sample_model, sample_values, capsys):
    m, _ = sample_model
    assert check_workbook.check(sample_values, m.wb.sheetnames, len(m.checks)) == 0, capsys.readouterr().out


def test_a_wrong_python_value_is_caught(sample_model, sample_values, capsys):
    """One Python value off by a part in a million. The row's own Match formula, read from the workbook and
    evaluated by the same engine, must turn to "No", and the check must report exactly that one mismatch."""
    from openpyxl import load_workbook
    m, path = sample_model
    ws = load_workbook(path)["Reconciliation"]
    row = next(r for r in range(7, 7 + len(m.checks)) if isinstance(ws[f"D{r}"].value, float))
    sheet = next(k[0] for k in sample_values if k[0].upper() == "RECONCILIATION")
    match = formulas.Parser().ast(ws[f"G{row}"].value)[1].compile()
    wrong = ws[f"D{row}"].value * (1 + 1e-6)
    inputs = {f"D{row}": wrong, f"E{row}": sample_values[(sheet, f"E{row}")]}
    assert match(*(inputs[k] for k in match.inputs)) == "No"
    assert match(*(sample_values[(sheet, k)] for k in match.inputs)) == "Yes"
    broken = dict(sample_values)
    broken[(sheet, f"D{row}")], broken[(sheet, f"G{row}")] = wrong, "No"
    assert check_workbook.check(broken, m.wb.sheetnames, len(m.checks)) == 1
    capsys.readouterr()


def test_every_calculating_sheet_is_reconciled(sample_model):
    m, _ = sample_model
    areas = {area for area, *_ in m.checks}
    assert set(m.wb.sheetnames) - areas == {"Cover", "Settings", "Reconciliation"}


def test_the_workbook_is_reproducible(sample_model, tmp_path):
    """Built twice, the same bytes once normalised. CI also rebuilds the full workbook and compares it with the
    committed one (deterministic.py --check)."""
    m, _ = sample_model
    a, b = tmp_path / "a.xlsx", tmp_path / "b.xlsx"
    build_workbook.build(m.o, a)
    build_workbook.build(m.o, b)
    assert same_content(a.read_bytes(), b.read_bytes())
