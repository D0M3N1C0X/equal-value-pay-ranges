"""
The pay-range model in pandas. Every function has a twin in the Excel workbook built by
build_workbook.py, written with the same order of operations so the two agree.

    roles()       36 roles: job evaluation points, grade, ISCO occupation
    market()      Eurostat earnings by occupation and country, aged to mid-2026, large-employer premium
    grade_index() the current progression between grades, with the family premiums averaged out
    structure()   one range per grade per country: market level x grade index, then the spread
    positions()   every employee against the new range: compa-ratio, status, cost to minimum
    ads()         the range to publish in a job advertisement (Article 5), per role and country
"""
import hashlib
import math

import numpy as np
import pandas as pd

import config as C
import eurostat
from own_ranges import local_text


def verify_sources() -> None:
    for path, digest in ((C.SOURCE_EMPLOYEES, C.SOURCE_SHA256), (C.SOURCE_EVALUATION, C.EVALUATION_SHA256),
                         (C.CCNL_TERZIARIO, C.CCNL_SHA256)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{path} does not match the pinned checksum")


def grade_for(points: float) -> str:
    return [g for floor, g in C.GRADES if points >= floor][-1]


def roles() -> pd.DataFrame:
    r = pd.read_csv(C.SOURCE_EVALUATION)
    r["points"] = sum(r[f] * w for f, w in C.FACTOR_WEIGHTS.items())
    r["grade"] = r["points"].map(grade_for)
    isco = pd.read_csv(C.ISCO_MAP)
    r = r.merge(isco[["department", "job_level", "isco08"]], on=["department", "job_level"], validate="one_to_one")
    r["department"] = pd.Categorical(r["department"], C.DEPARTMENTS, ordered=True)
    r = r.sort_values(["department", "job_level"]).reset_index(drop=True)
    r["department"] = r["department"].astype(str)
    return r[["role", "department", "job_level", *C.FACTORS, "points", "grade", "isco08"]]


# ---- Market -------------------------------------------------------------------------------------

def index_table() -> pd.DataFrame:
    """Labour cost index (wages and salaries), and the factor that ages 2022 earnings to mid-2026."""
    t = eurostat.read(C.INDEX_TABLE).pivot(index="geo", columns="time", values="value")
    t.columns = [int(c) for c in t.columns]
    out = pd.DataFrame({
        "lci_base": t[C.MARKET_YEAR], "lci_prev": t[C.INDEX_LATEST - 1], "lci_latest": t[C.INDEX_LATEST]},
        index=pd.Index(list(C.ENTITIES), name="country"))
    out["growth"] = out["lci_latest"] / out["lci_prev"] - 1
    out["aging"] = out["lci_latest"] / out["lci_base"] * (out["lci_latest"] / out["lci_prev"]) ** C.UPDATE_YEARS
    return out


def earnings(table: str) -> pd.DataFrame:
    e = eurostat.read(table)
    e = e[e["unit"] == "NAC"].pivot_table(index=["geo", "isco08"], columns="indic_se", values="value")
    return e.reset_index()


def premium_table() -> pd.DataFrame:
    """Earnings in enterprises of 1,000+ against 10+, where Eurostat publishes both."""
    small = earnings(C.MARKET_TABLE).set_index(["geo", "isco08"])["ERN"]
    large = earnings(C.SIZE_TABLE).set_index(["geo", "isco08"])["ERN"]
    rows = [{"country": c, "isco08": o, "ern_10": small[(c, o)], "ern_1000": large[(c, o)]}
            for c in C.PREMIUM_COUNTRIES for o in C.PREMIUM_OCCUPATIONS]
    t = pd.DataFrame(rows)
    t["ratio"] = t["ern_1000"] / t["ern_10"]
    return t


def premium() -> float:
    return float(premium_table()["ratio"].median())


def market(r: pd.DataFrame | None = None) -> pd.DataFrame:
    """Market base pay for each occupation the roles use, full time, per year, in euro and local currency."""
    r = roles() if r is None else r
    occupations = sorted(r["isco08"].unique())
    e = earnings(C.MARKET_TABLE)
    e = e[e["geo"].isin(list(C.ENTITIES)) & e["isco08"].isin(occupations)]
    idx = index_table()
    p = premium()
    rows = []
    for c in C.ENTITIES:
        for o in occupations:
            cell = e[(e["geo"] == c) & (e["isco08"] == o)].iloc[0]
            base = cell["ERN"] - cell["BNS"]
            local = base * idx.loc[c, "aging"] * p
            fx = C.EUR_PLN if C.CURRENCY[c] == "PLN" else 1.0
            rows.append({"country": c, "isco08": o, "ern": cell["ERN"], "bns": cell["BNS"], "base": base,
                         "aging": idx.loc[c, "aging"], "premium": p, "local": local, "fx": fx, "eur": local / fx})
    return pd.DataFrame(rows)


# ---- Employees and the current structure -------------------------------------------------------

def employees(r: pd.DataFrame | None = None, mk: pd.DataFrame | None = None) -> pd.DataFrame:
    verify_sources()
    r = roles() if r is None else r
    mk = market(r) if mk is None else mk
    e = pd.read_csv(C.SOURCE_EMPLOYEES, parse_dates=["hire_date", "exit_date"])
    when = pd.Timestamp(C.SNAPSHOT)
    e = e[(e["hire_date"] <= when) & (e["exit_date"].isna() | (e["exit_date"] > when))]
    e = e[e["country"].isin(list(C.ENTITIES))].sort_values("employee_id").reset_index(drop=True)
    e = e.merge(r[["department", "job_level", "points", "grade", "isco08"]], on=["department", "job_level"],
                how="left", validate="many_to_one")
    e = e.merge(mk[["country", "isco08", "eur"]].rename(columns={"eur": "market"}), on=["country", "isco08"],
                how="left", validate="many_to_one")
    return e[["employee_id", "country", "department", "job_level", "gender", "fte", "performance_rating",
              "base_salary_eur", "salary_band_mid_eur", "points", "grade", "isco08", "market"]].rename(
        columns={"base_salary_eur": "salary", "salary_band_mid_eur": "band_mid"})


def current_bands(e: pd.DataFrame) -> pd.DataFrame:
    """The company's band midpoint for each role and country (one value per cell in the HRIS)."""
    b = e.groupby(["country", "department", "job_level", "grade"], observed=True)["band_mid"].agg(["min", "max"])
    assert (b["min"] == b["max"]).all(), "a role has more than one band midpoint in a country"
    return b["min"].rename("band_mid").reset_index()


def grade_index(bands: pd.DataFrame) -> pd.Series:
    """How much each grade's midpoint is above the reference grade's in the current bands, family by
    family averaged out: geometric mean of the role midpoints in the grade, relative to the reference
    grade, per country, then the geometric mean across countries; finally each grade at least
    MIN_PROGRESSION above the one below."""
    b = bands.assign(ln=np.log(bands["band_mid"]))
    g = b.groupby(["country", "grade"])["ln"].mean().unstack()          # ln of the geometric mean
    rel = g.sub(g[C.REFERENCE_GRADE], axis=0)                           # ln ratio to grade D
    grades = [g_ for _, g_ in C.GRADES]
    raw = np.exp(rel[grades].mean())
    smooth = []
    for g_ in grades:
        smooth.append(raw[g_] if not smooth else max(raw[g_], smooth[-1] * (1 + C.MIN_PROGRESSION)))
    return pd.Series(smooth, index=grades, name="index")


def raw_grade_index(bands: pd.DataFrame) -> pd.Series:
    b = bands.assign(ln=np.log(bands["band_mid"]))
    g = b.groupby(["country", "grade"])["ln"].mean().unstack()
    rel = g.sub(g[C.REFERENCE_GRADE], axis=0)
    return np.exp(rel[[g_ for _, g_ in C.GRADES]].mean()).rename("raw")


# ---- New structure ------------------------------------------------------------------------------

def structure(e: pd.DataFrame, index: pd.Series) -> pd.DataFrame:
    """Midpoint = country level x grade index. The country level makes the new midpoints of the
    current non-managerial workforce add up to the large-employer market for the same occupations,
    times the positioning policy."""
    rows = []
    for c in C.ENTITIES:
        g = e[(e["country"] == c) & e["grade"].isin(C.LEVEL_GRADES)]
        level = C.POSITIONING[c] * g["market"].sum() / g["grade"].map(index).sum()
        fx = C.EUR_PLN if C.CURRENCY[c] == "PLN" else 1.0
        for _, grade in C.GRADES:
            s = C.SPREAD[grade]
            mid = level * index[grade]
            lo = mid * 2 / (2 + s)
            rows.append({"country": c, "grade": grade, "level": level, "index": index[grade], "spread": s,
                         "min": lo, "mid": mid, "max": lo * (1 + s),
                         "min_local": lo * fx, "mid_local": mid * fx, "max_local": lo * (1 + s) * fx})
    return pd.DataFrame(rows)


def positions(e: pd.DataFrame, st: pd.DataFrame, idx: pd.DataFrame) -> pd.DataFrame:
    p = e.merge(st[["country", "grade", "min", "mid", "max"]], on=["country", "grade"], validate="many_to_one")
    p = p.sort_values("employee_id").reset_index(drop=True)
    p["compa_current"] = p["salary"] / p["band_mid"]
    p["compa_new"] = p["salary"] / p["mid"]
    p["penetration"] = (p["salary"] - p["min"]) / (p["max"] - p["min"])
    p["status"] = np.where(p["salary"] < p["min"], "Below", np.where(p["salary"] > p["max"], "Above", "Within"))
    p["to_min"] = (p["min"] - p["salary"]).clip(lower=0) * p["fte"]
    p["above_max"] = (p["salary"] - p["max"]).clip(lower=0) * p["fte"]
    growth = p["country"].map(idx["growth"])
    p["years_to_absorb"] = np.where(p["status"] == "Above",
                                    np.log(p["salary"] / p["max"]) / np.log(1 + growth), 0.0)
    return p


def summary(p: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for c in C.ENTITIES:
        g = p[p["country"] == c]
        rows.append({
            "country": c, "headcount": len(g),
            # payroll against market on the non-managerial grades, the basis of the country level
            "payroll": g.loc[g["grade"].isin(C.LEVEL_GRADES), "salary"].sum(),
            "market": g.loc[g["grade"].isin(C.LEVEL_GRADES), "market"].sum(),
            "compa_new": g["compa_new"].mean(), "compa_current": g["compa_current"].mean(),
            "below": (g["status"] == "Below").sum(), "within": (g["status"] == "Within").sum(),
            "above": (g["status"] == "Above").sum(),
            "to_min": g["to_min"].sum(), "above_max": g["above_max"].sum(),
            "below_women": ((g["status"] == "Below") & (g["gender"] == "F")).sum(),
            "women": (g["gender"] == "F").sum(),
            "below_men": ((g["status"] == "Below") & (g["gender"] == "M")).sum(),
            "men": (g["gender"] == "M").sum(),
            "to_min_women": g.loc[g["gender"] == "F", "to_min"].sum(),
        })
    s = pd.DataFrame(rows)
    s["ratio"] = s["payroll"] / s["market"]
    return s


def _mean(s: pd.Series) -> float:
    """An exact, order-free mean (math.fsum): pandas' own sums vary in the last binary digit between CPUs, and a gap
    near a rounding boundary of the stored workbook values would then make the build differ from one machine to
    another."""
    return math.fsum(s) / len(s)


def gap_by_grade(p: pd.DataFrame) -> pd.DataFrame:
    """The women's pay gap in each category of equal value (grade) and country, before and after everyone is brought
    to the new minimum, and what is left split in two:

    - role mix: women and men hold different roles inside the grade (each woman priced at the men's average in her
      own role and country, where men hold it);
    - within role: women paid less than men in the same role.

    The two add up to the gap after the lift. Full-time base pay; cells with fewer than MIN_CELL women or men are
    not reported (gaps left blank)."""
    p = p.assign(after=np.maximum(p["salary"], p["min"]))
    men_role = p[p["gender"] == "M"].groupby(["country", "department", "job_level"])["after"].mean().rename("men_role")
    p = p.join(men_role, on=["country", "department", "job_level"])
    p["men_role"] = p["men_role"].fillna(p["after"])
    rows = []
    for c in C.ENTITIES:
        for _, g in C.GRADES:
            d = p[(p["country"] == c) & (p["grade"] == g)]
            f, m = d[d["gender"] == "F"], d[d["gender"] == "M"]
            row = {"country": c, "grade": g, "women": len(f), "men": len(m),
                   "gap_before": np.nan, "gap_after": np.nan, "role_mix": np.nan, "within_role": np.nan}
            if len(f) >= C.MIN_CELL and len(m) >= C.MIN_CELL:
                row["gap_before"] = 1 - _mean(f["salary"]) / _mean(m["salary"])
                row["gap_after"] = 1 - _mean(f["after"]) / _mean(m["after"])
                row["role_mix"] = 1 - _mean(f["men_role"]) / _mean(m["after"])
                row["within_role"] = (_mean(f["men_role"]) - _mean(f["after"])) / _mean(m["after"])
            rows.append(row)
    t = pd.DataFrame(rows)
    t["flag_before"] = t["gap_before"].abs() >= C.JPA_THRESHOLD
    t["flag_after"] = t["gap_after"].abs() >= C.JPA_THRESHOLD
    return t


def by_family(p: pd.DataFrame) -> pd.DataFrame:
    f = p.groupby(["country", "department"])["compa_new"].mean().unstack("country")
    return f.reindex(index=C.DEPARTMENTS, columns=list(C.ENTITIES))


def family_premium(bands: pd.DataFrame) -> pd.DataFrame:
    """Within each grade and country, the highest current band midpoint over the lowest."""
    g = bands.groupby(["country", "grade"])["band_mid"].agg(["min", "max"])
    g["ratio"] = g["max"] / g["min"]
    return g.reset_index()


# ---- Implementation: two pay reviews ------------------------------------------------------------

def zone(compa: pd.Series) -> pd.Series:
    return pd.Series(np.where(compa < C.ZONE_LOW, 0, np.where(compa <= C.ZONE_HIGH, 1, 2)), index=compa.index)


def implementation(p: pd.DataFrame, idx: pd.DataFrame) -> pd.DataFrame:
    """Every employee through the two reviews of C.REVIEWS. At review k (1, 2): the range moves with the country's
    labour cost growth; the merit increase is budget x matrix multiplier x a country scale that makes the merit spend
    equal the budget exactly; pay that would pass the moved maximum takes the merit as a lump sum instead; then
    anyone below the moved minimum is lifted by CATCH_UP[k] of the remaining gap. Full-time pay; costs x FTE."""
    x = p[["employee_id", "country", "department", "job_level", "gender", "grade", "fte", "performance_rating",
           "salary", "min", "mid", "max"]].copy()
    growth = x["country"].map(idx["growth"])
    budget = x["country"].map(C.MERIT_BUDGET)
    pay = x["salary"]
    for k, share in enumerate(C.CATCH_UP, start=1):
        move = (1 + growth) ** k
        lo, mid, hi = x["min"] * move, x["mid"] * move, x["max"] * move
        x[f"compa_{k}"] = pay / mid
        x[f"zone_{k}"] = zone(x[f"compa_{k}"])
        mult = pd.Series([C.MERIT_MATRIX[r][z] for r, z in zip(x["performance_rating"], x[f"zone_{k}"])],
                         index=x.index)
        x[f"mult_{k}"] = mult
        weighted = (mult * pay * x["fte"]).groupby(x["country"]).sum()
        scale = x["country"].map((pay * x["fte"]).groupby(x["country"]).sum() / weighted)
        x[f"scale_{k}"] = scale
        merit = pay * budget * mult * scale
        # merit stays in base pay up to the moved maximum; beyond it, it is paid as a lump sum
        consolidated = np.where(pay + merit <= hi, merit, np.maximum(hi - pay, 0))
        x[f"merit_{k}"] = merit
        x[f"lump_{k}"] = merit - consolidated
        after_merit = pay + consolidated
        x[f"catch_up_{k}"] = np.maximum(lo - after_merit, 0) * share
        pay = after_merit + x[f"catch_up_{k}"]
        x[f"pay_{k}"] = pay
        x[f"min_{k}"], x[f"max_{k}"] = lo, hi
    return x


def implementation_summary(x: pd.DataFrame) -> pd.DataFrame:
    """Per country and review: what each part costs a year (pay x FTE, then with employer on-costs), and who is
    still outside the range."""
    rows = []
    for c in C.ENTITIES:
        g = x[x["country"] == c]
        prev = g["salary"]
        for k, review in enumerate(C.REVIEWS, start=1):
            f = g["fte"]
            merit_base = ((g[f"merit_{k}"] - g[f"lump_{k}"]) * f).sum()
            row = {"country": c, "review": review, "payroll_before": (prev * f).sum(),
                   "merit": merit_base, "lump_sums": (g[f"lump_{k}"] * f).sum(),
                   "catch_up": (g[f"catch_up_{k}"] * f).sum(),
                   "below_after": int((g[f"pay_{k}"] < g[f"min_{k}"] - 1e-9).sum()),
                   "above_after": int((g[f"pay_{k}"] > g[f"max_{k}"] + 1e-9).sum())}
            row["total"] = row["merit"] + row["lump_sums"] + row["catch_up"]
            row["total_loaded"] = row["total"] * (1 + C.ON_COST[c])
            row["share_of_payroll"] = row["total"] / row["payroll_before"]
            rows.append(row)
            prev = g[f"pay_{k}"]
    return pd.DataFrame(rows)


def gaps_after_plan(x: pd.DataFrame) -> pd.DataFrame:
    """The women's gap in each grade after the second review, on the same rules as gap_by_grade."""
    k = len(C.REVIEWS)
    rows = []
    for c in C.ENTITIES:
        for _, g in C.GRADES:
            d = x[(x["country"] == c) & (x["grade"] == g)]
            f, m = d[d["gender"] == "F"], d[d["gender"] == "M"]
            ok = len(f) >= C.MIN_CELL and len(m) >= C.MIN_CELL
            rows.append({"country": c, "grade": g,
                         "gap_plan": 1 - _mean(f[f"pay_{k}"]) / _mean(m[f"pay_{k}"]) if ok else np.nan})
    t = pd.DataFrame(rows)
    t["flag_plan"] = t["gap_plan"].abs() >= C.JPA_THRESHOLD
    return t


# ---- Legal floors -------------------------------------------------------------------------------

def statutory_floors(st: pd.DataFrame) -> pd.DataFrame:
    """Each country's statutory minimum wage as a full-time year, against the lowest range minimum (grade A)."""
    rows = []
    for c, m in C.STATUTORY_MINIMUM.items():
        annual = m["amount"] * m["periods"]
        lowest = st[(st["country"] == c) & (st["grade"] == C.GRADES[0][1])].iloc[0]
        rows.append({"country": c, "amount": m["amount"], "per": m["per"], "periods": m["periods"],
                     "annual_local": annual, "lowest_min_local": lowest["min_local"],
                     "headroom": lowest["min_local"] / annual - 1})
    return pd.DataFrame(rows)


def ccnl_floors(r: pd.DataFrame, st: pd.DataFrame) -> pd.DataFrame:
    """Italy: every role's range minimum against the CCNL Terziario minimum of the level it would be classified at
    (data/ccnl_map.csv, a judgement), now and at the latest tranche."""
    verify_sources()
    table = pd.read_csv(C.CCNL_TERZIARIO, dtype={"livello": str}).set_index("livello")
    cmap = pd.read_csv(C.CCNL_MAP, dtype={"ccnl_level": str})
    x = r[["role", "department", "job_level", "grade"]].merge(cmap, on=["department", "job_level"],
                                                               validate="one_to_one")
    it = st[st["country"] == "IT"].set_index("grade")
    x["range_min"] = x["grade"].map(it["min"])
    x["ccnl_monthly"] = x["ccnl_level"].map(table[C.CCNL_TRANCHE])
    x["ccnl_annual"] = x["ccnl_monthly"] * C.CCNL_PAYMENTS
    x["ccnl_annual_latest"] = x["ccnl_level"].map(table[C.CCNL_TRANCHE_LATEST]) * C.CCNL_PAYMENTS
    x["headroom"] = x["range_min"] / x["ccnl_annual"] - 1
    x["headroom_latest"] = x["range_min"] / x["ccnl_annual_latest"] - 1
    return x[["role", "department", "job_level", "grade", "ccnl_level", "range_min", "ccnl_monthly", "ccnl_annual",
              "ccnl_annual_latest", "headroom", "headroom_latest"]]


def ccnl_people(p: pd.DataFrame, cc: pd.DataFrame) -> pd.DataFrame:
    """Italian employees against the CCNL minimum of their role's level: who is paid below it today, and what the
    agreement adds to the cost of the new structure where its minimum sits above the range minimum."""
    it = p[p["country"] == "IT"].merge(cc[["department", "job_level", "ccnl_annual"]], on=["department", "job_level"],
                                       validate="many_to_one")
    it["below_ccnl"] = it["salary"] < it["ccnl_annual"]
    it["extra_to_ccnl"] = (it["ccnl_annual"] - np.maximum(it["salary"], it["min"])).clip(lower=0) * it["fte"]
    g = it.groupby(["department", "job_level"]).agg(below_ccnl=("below_ccnl", "sum"),
                                                    extra_to_ccnl=("extra_to_ccnl", "sum")).reset_index()
    return cc[["role", "department", "job_level"]].merge(g, on=["department", "job_level"], how="left").fillna(
        {"below_ccnl": 0, "extra_to_ccnl": 0.0})


# ---- Job advertisements -------------------------------------------------------------------------

def round_out(lo: float, hi: float, step: float) -> tuple[float, float]:
    return math.floor(lo / step) * step, math.ceil(hi / step) * step


def ads(r: pd.DataFrame, st: pd.DataFrame, cc: pd.DataFrame | None = None) -> pd.DataFrame:
    """The range to publish for every role and country: the grade's range rounded outwards. In Italy it never starts
    below the CCNL minimum of the role's level (`floor`): an advertised range has to be payable."""
    rows = []
    s = st.set_index(["country", "grade"])
    floor_it = {} if cc is None else cc.set_index("role")["ccnl_annual"].to_dict()
    for role in r.itertuples(index=False):
        for c in C.ENTITIES:
            x = s.loc[(c, role.grade)]
            cur = C.CURRENCY[c]
            floor = floor_it.get(role.role, 0.0) if c == "IT" else 0.0
            lo_local = max(x["min_local"], floor)
            a_lo, a_hi = round_out(lo_local, x["max_local"], C.AD_STEP[cur])
            m_lo, m_hi = round_out(lo_local / 12, x["max_local"] / 12, C.AD_MONTHLY_STEP)
            monthly = C.AD_PERIOD[c] == "month"
            lo, hi = (m_lo, m_hi) if monthly else (a_lo, a_hi)
            rows.append({"role": role.role, "department": role.department, "job_level": role.job_level,
                         "grade": role.grade, "country": c, "currency": cur, "period": C.AD_PERIOD[c], "floor": floor,
                         "annual_min": a_lo, "annual_max": a_hi, "monthly_min": m_lo, "monthly_max": m_hi,
                         "text": f"{cur} {lo:,.0f} – {hi:,.0f} gross per {C.AD_PERIOD[c]}, full time",
                         "text_local": local_text(c, lo, hi)})
    return pd.DataFrame(rows)


def sample(per_cell: int, seed: int = 7) -> pd.DataFrame:
    """A few employees from every country, department and level, so every formula has data."""
    e = employees()
    parts = [g.sample(n=min(len(g), per_cell), random_state=seed)
             for _, g in e.groupby(["country", "department", "job_level"])]
    return pd.concat(parts).sort_values("employee_id").reset_index(drop=True)


def run(subset: pd.DataFrame | None = None) -> dict:
    """The whole model; pass a subset of employees() to run it on a sample."""
    r = roles()
    mk = market(r)
    idx = index_table()
    e = employees(r, mk) if subset is None else subset.reset_index(drop=True)
    bands = current_bands(e)
    gi = grade_index(bands)
    st = structure(e, gi)
    p = positions(e, st, idx)
    cc = ccnl_floors(r, st)
    return {"roles": r, "market": mk, "lci": idx, "premium_table": premium_table(), "premium": premium(),
            "employees": e, "bands": bands, "grade_index": gi, "raw_index": raw_grade_index(bands), "structure": st, "positions": p,
            "summary": summary(p), "family": by_family(p), "gaps": gap_by_grade(p), "family_premium": family_premium(bands),
            "ads": ads(r, st, cc), "statutory": statutory_floors(st), "ccnl": cc,
            "ccnl_people": ccnl_people(p, cc), "plan": (plan := implementation(p, idx)),
            "plan_summary": implementation_summary(plan), "gaps_plan": gaps_after_plan(plan)}
