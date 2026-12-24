"""Total pay, the executives and the Spanish agreement: the parts add up, and the rules hold."""
import numpy as np
import pandas as pd
import pytest

import config as C
import total_pay


def test_the_parts_add_up_to_the_gap(out):
    g = out["pay_gaps"]
    shown = g["total"].notna()
    assert np.allclose(g.loc[shown, [f"from_{k}" for k in total_pay.PARTS]].sum(axis=1), g.loc[shown, "total"])
    base = out["gaps"].set_index(["country", "grade"])["gap_before"]
    assert np.allclose(g["base"], base.reindex(pd.MultiIndex.from_frame(g[["country", "grade"]])), equal_nan=True)


def test_paid_amounts_are_the_payrolls(out):
    raw = pd.read_csv(C.PAYROLL_EXTRACT)
    x = out["pay"]
    assert len(raw) == len(x)
    for k in C.COMPONENTS:
        assert (x[k] * x["fte"]).sum() == pytest.approx(raw[k].sum())
    assert np.allclose((x["salary"] * x["fte"]).sum(), raw["base_pay"].sum())


def test_the_bonus_already_follows_the_grade(out):
    level_grades = out["roles"].groupby("job_level")["grade"].unique()
    assert [list(level_grades[lv]) for lv in ("L3", "L4", "L5", "L6")] == [["D"], ["E"], ["F"], ["G"]]


def test_benefits_follow_the_italian_agreement():
    b = C.BENEFITS["IT"]
    assert total_pay.benefits("IT", "4", 30_000) == b["meals"] + b["health"] + b["pension"] * 30_000
    assert total_pay.benefits("IT", "Quadri", 0) == b["meals"] + C.QUADRI_HEALTH
    assert total_pay.benefits("IT", C.EXECUTIVE, 100_000) == pytest.approx(b["meals"] + sum(C.EXECUTIVE_FUNDS.values()))


def test_executives_against_their_agreement(out):
    e = out["executives"].set_index("date")
    assert list(e["annual"]) == [4_660 * 14, 4_920 * 14, 5_140 * 14]
    assert e.loc["2027-01-01", "rise"] == 260 * 14
    assert (e["below_with_rises"] <= e["below_today"]).all()
    assert (out["ccnl"].query("job_level == 'L6'")["ccnl_level"] == C.EXECUTIVE).all()


def test_counting_the_commission_never_adds_people_below(out):
    s = out["sales"]
    assert (s["below_with"] <= s["below_base"]).all() and (s["to_min_with"] <= s["to_min_base"]).all()


def test_spanish_agreement_never_binds_the_ranges(out):
    es = out["convenio"]
    assert len(es) == 36 and (es["headroom"] > 0).all()
    assert (out["convenio_people"]["extra_to_floor"] == 0).all()


def test_adverts_name_the_agreement_where_the_law_asks(out):
    a = out["ads"].set_index(["role", "country"])["package_local"]
    assert a[("Sales L4", "IT")] == "premio obiettivo 8%; provvigioni a obiettivo 15%; CCNL Terziario Confcommercio, livello 1"
    assert a[("HR L6", "IT")].endswith("CCNL Dirigenti Terziario")
    assert a.xs("ES", level="country").str.contains("contact center, nivel").all()
    assert a[("HR L1", "DE")] == ""
