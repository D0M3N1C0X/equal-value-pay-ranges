"""The pandas model obeys its own definitions: grades, market pricing, the structure and the positions."""
import numpy as np
import pytest

import config as C
import model
import own_ranges

APPROX = dict(rel=1e-12, abs=1e-6)


def test_sources_are_the_pinned_ones(monkeypatch):
    model.verify_sources()
    monkeypatch.setattr(C, "EVALUATION_SHA256", "0" * 64)
    with pytest.raises(SystemExit):
        model.verify_sources()


def test_grades_match_the_kit_categories(out):
    r = out["roles"]
    assert len(r) == 36
    weights = sum(C.FACTOR_WEIGHTS.values())
    assert weights == 100
    for t in r.itertuples():
        assert t.points == sum(getattr(t, f) * w for f, w in C.FACTOR_WEIGHTS.items())
        assert t.grade == model.grade_for(t.points)
    assert set(r["isco08"]) <= {"OC1", "OC2", "OC3", "OC4", "OC8", "OC9"}


def test_market_is_base_pay_aged_and_premium(out):
    mk, idx = out["market"], out["lci"]
    for t in mk.itertuples():
        regular = t.ern - t.bns               # 13th and 14th-month payments go back from bonuses to base pay
        assert t.base == pytest.approx(max(t.ern - t.bns, min(t.ern, regular * (1 + C.EXTRA_PAYMENTS[t.country] / 12))), **APPROX)
        assert t.local == pytest.approx(t.base * idx.loc[t.country, "aging"] * out["premium"], **APPROX)
        assert t.eur == pytest.approx(t.local / (C.EUR_PLN if t.country == "PL" else 1), **APPROX)
    aging = idx["lci_latest"] / idx["lci_base"] * (idx["lci_latest"] / idx["lci_prev"]) ** C.UPDATE_YEARS
    assert np.allclose(idx["aging"], aging)


def test_premium_is_the_median_of_published_ratios(out):
    t = out["premium_table"]
    assert len(t) == len(C.PREMIUM_COUNTRIES) * len(C.PREMIUM_OCCUPATIONS)
    assert out["premium"] == pytest.approx(t["ratio"].median(), **APPROX)
    assert 1.0 < out["premium"] < 1.2


def test_every_role_is_priced_in_every_country(out):
    e = out["employees"]
    assert e["market"].notna().all() and e["grade"].notna().all()
    assert set(e["country"]) == set(C.ENTITIES)


def test_grade_index_rises_by_at_least_the_minimum_progression(out):
    gi = out["grade_index"]
    assert gi[C.REFERENCE_GRADE] == pytest.approx(1.0)
    steps = gi.values[1:] / gi.values[:-1] - 1
    assert (steps >= C.MIN_PROGRESSION - 1e-12).all()
    assert (gi >= out["raw_index"] - 1e-12).all()


def test_ranges_follow_the_spread_and_rise_with_the_grade(out):
    st = out["structure"]
    assert np.allclose(st["max"] / st["min"] - 1, st["spread"])
    assert np.allclose(st["mid"], (st["min"] + st["max"]) / 2)
    for _, g in st.groupby("country"):
        assert g["min"].is_monotonic_increasing and g["mid"].is_monotonic_increasing and g["max"].is_monotonic_increasing


def test_country_level_reproduces_the_market_for_grades_a_to_e(out):
    e, st = out["employees"], out["structure"].set_index(["country", "grade"])
    for c in C.ENTITIES:
        g = e[(e["country"] == c) & e["grade"].isin(C.LEVEL_GRADES)]
        mids = g["grade"].map(lambda x: st.loc[(c, x), "mid"])
        assert mids.sum() == pytest.approx(C.POSITIONING[c] * g["market"].sum(), rel=1e-12)


def test_polish_ranges_are_above_the_minimum_wage(out):
    st = out["structure"].set_index(["country", "grade"])
    assert st.loc[("PL", "A"), "min_local"] > 4_806 * 12      # 2026 monthly minimum wage, PLN


def test_positions_are_consistent(out):
    p = out["positions"]
    below, above = p["salary"] < p["min"], p["salary"] > p["max"]
    assert ((p["status"] == "Below") == below).all() and ((p["status"] == "Above") == above).all()
    assert np.allclose(p["to_min"], (p["min"] - p["salary"]).clip(lower=0) * p["fte"])
    assert (p.loc[~below, "to_min"] == 0).all() and (p.loc[~above, "above_max"] == 0).all()
    assert (p.loc[above, "years_to_absorb"] > 0).all()
    assert np.allclose(p["compa_new"], p["salary"] / p["mid"])


def test_summary_adds_up(out):
    s, p = out["summary"], out["positions"]
    assert s["headcount"].sum() == len(p)
    assert (s["below"] + s["within"] + s["above"] == s["headcount"]).all()
    assert s["to_min"].sum() == pytest.approx(p["to_min"].sum(), **APPROX)
    assert (s["below_women"] + s["below_men"] == s["below"]).all()


def test_advertised_ranges_contain_the_real_ones(out):
    a, st = out["ads"], out["structure"].set_index(["country", "grade"])
    for t in a.itertuples():
        x = st.loc[(t.country, t.grade)]
        lo = max(x["min_local"], t.floor)
        assert t.annual_min <= lo <= x["max_local"] <= t.annual_max
        assert t.monthly_min * 12 <= lo and t.monthly_max * 12 >= x["max_local"]
        assert (t.floor > 0) == (t.country in ("IT", "ES"))
        assert t.annual_min % C.AD_STEP[t.currency] == 0 and t.monthly_min % C.AD_MONTHLY_STEP == 0
    assert len(a) == 36 * len(C.ENTITIES)


def test_advert_text_in_the_local_language_states_the_same_range(out):
    a = out["ads"].set_index(["role", "country"])
    assert a.loc[("Customer Service L1", "IT"), "text_local"] == "RAL 29.500 – 39.000 € lordi annui, tempo pieno"
    assert a.loc[("Customer Service L1", "PL"), "text_local"] == "6 400 – 8 500 zł brutto miesięcznie, pełny etat"
    assert a.loc[("Customer Service L1", "DE"), "text_local"] == "41.500 – 54.500 € brutto pro Jahr, Vollzeit"
    assert a.loc[("Customer Service L1", "ES"), "text_local"] == "27.500 – 36.500 € brutos anuales, jornada completa"
    for (_, c), t in a.iterrows():
        lo, hi = (t.monthly_min, t.monthly_max) if t.period == "month" else (t.annual_min, t.annual_max)
        digits = [int(x.replace(C.AD_LOCAL[c]["sep"], "")) for x in t.text_local.removeprefix(
            C.AD_LOCAL[c]["prefix"]).removesuffix(C.AD_LOCAL[c]["suffix"]).split(" – ")]
        assert digits == [lo, hi]
    assert own_ranges.local_text("FR", 1, 2) is None


def test_current_bands_carry_family_premiums_the_new_structure_removes(out):
    fp = out["family_premium"]
    assert (fp["ratio"] > 1.1).all()          # every grade mixes families on different bands today
    st = out["structure"]
    assert st.groupby(["country", "grade"]).size().eq(1).all()   # one range per grade and country


def test_model_runs_on_a_sample():
    o = model.run(model.sample(1, seed=3))
    assert len(o["positions"]) == len(o["employees"])
    assert o["structure"]["mid"].gt(0).all()


def test_gap_by_grade_splits_into_role_mix_and_within_role(out):
    t = out["gaps"]
    assert len(t) == len(C.ENTITIES) * len(C.GRADES)
    shown = t["gap_after"].notna()
    assert (shown == ((t["women"] >= C.MIN_CELL) & (t["men"] >= C.MIN_CELL))).all()
    assert np.allclose(t.loc[shown, "role_mix"] + t.loc[shown, "within_role"], t.loc[shown, "gap_after"])
    assert (t["flag_after"] == (t["gap_after"].abs() >= C.JPA_THRESHOLD)).all()


def test_gap_by_grade_matches_a_direct_count(out):
    p = out["positions"]
    d = p[(p["country"] == "IT") & (p["grade"] == "B")]
    after = np.maximum(d["salary"], d["min"])
    f, m = d["gender"] == "F", d["gender"] == "M"
    row = out["gaps"].set_index(["country", "grade"]).loc[("IT", "B")]
    assert row["gap_before"] == pytest.approx(1 - d.loc[f, "salary"].mean() / d.loc[m, "salary"].mean(), **APPROX)
    assert row["gap_after"] == pytest.approx(1 - after[f].mean() / after[m].mean(), **APPROX)
    assert row["gap_after"] < row["gap_before"]          # lifting to the minimum helps women in this grade


def test_statutory_minimum_wages_sit_below_every_range(out):
    t = out["statutory"].set_index("country")
    assert t.loc["DE", "annual_local"] == pytest.approx(13.90 * 40 * 52)
    assert t.loc["ES", "annual_local"] == pytest.approx(1_221 * 14)
    assert t.loc["PL", "annual_local"] == pytest.approx(4_806 * 12)
    assert (t["headroom"] > 0).all()


def test_ccnl_floors_use_the_pinned_table_and_the_level_of_each_role(out):
    cc = out["ccnl"].set_index("role")
    assert len(cc) == 36
    assert cc.loc["Customer Service L1", "ccnl_level"] == "4"
    assert cc.loc["Customer Service L1", "ccnl_annual"] == pytest.approx(1781.68 * 14)   # 4th level, Nov 2025
    assert cc.loc["Tech L1", "headroom"] < 0              # grade A starts below the 3rd level's minimum
    assert (cc["headroom_latest"] < cc["headroom"]).all()  # the 2027 tranche only raises the floor


def test_italian_adverts_never_start_below_the_ccnl(out):
    a = out["ads"]
    it = a[a["country"] == "IT"].set_index("role")
    cc = out["ccnl"].set_index("role")
    assert (it["annual_min"] >= cc["ccnl_annual"].reindex(it.index) - C.AD_STEP["EUR"]).all()
    assert it.loc["Tech L1", "annual_min"] >= cc.loc["Tech L1", "ccnl_annual"] - C.AD_STEP["EUR"]
    assert (a.loc[a["country"].isin(["PL", "DE"]), "floor"] == 0).all()


def test_ccnl_people_add_up(out):
    x = out["ccnl_people"]
    p = out["positions"]
    assert x["below_floor"].sum() <= (p["country"] == "IT").sum()
    assert (x["extra_to_floor"] >= 0).all()
    assert x.loc[x["role"] == "Sales L1", "extra_to_floor"].iloc[0] > 0


def test_merit_spend_equals_the_budget_and_nobody_stays_below_the_minimum(out):
    x, s = out["plan"], out["plan_summary"]
    for c in C.ENTITIES:
        g = x[x["country"] == c]
        assert (g["merit_1"] * g["fte"]).sum() == pytest.approx(C.MERIT_BUDGET[c] * (g["salary"] * g["fte"]).sum())
        assert (g["merit_2"] * g["fte"]).sum() == pytest.approx(C.MERIT_BUDGET[c] * (g["pay_1"] * g["fte"]).sum())
    last = s[s["review"] == C.REVIEWS[-1]]
    assert (last["below_after"] == 0).all()                 # the second review closes the whole gap
    assert np.allclose(s["total"], s["merit"] + s["lump_sums"] + s["catch_up"])


def test_pay_never_goes_down_and_lump_sums_only_above_the_maximum(out):
    x = out["plan"]
    assert (x["pay_1"] >= x["salary"] - 1e-9).all() and (x["pay_2"] >= x["pay_1"] - 1e-9).all()
    for k in (1, 2):
        prev = x["salary"] if k == 1 else x["pay_1"]
        lump = x[f"lump_{k}"] > 1e-9
        assert (prev[lump] + x.loc[lump, f"merit_{k}"] > x.loc[lump, f"max_{k}"]).all()
        assert (x[f"pay_{k}"] <= np.maximum(x[f"max_{k}"], prev) + 1e-6).all()


def test_the_plan_closes_more_category_gaps_than_the_lift(out):
    g = out["gaps"].merge(out["gaps_plan"], on=["country", "grade"])
    assert g["flag_plan"].sum() < g["flag_after"].sum() <= g["flag_before"].sum()
