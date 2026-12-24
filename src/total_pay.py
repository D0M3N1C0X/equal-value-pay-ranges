"""
What sits on top of base pay: bonus, commission, allowances and benefits, on the people the ranges are built for.
Every function has a twin in the workbook's Total pay, Package and Executives sheets.

    people()      every employee's total pay, full time: what the payroll shows, plus the illustrative benefits
    package()     the grade's package in each country: base range, target cash range, benefits at the midpoint
    summary()     each part of pay by country, and total cash against the market's total earnings
    gaps()        the women's gap in each grade in base pay and in total pay, and which part of pay adds to it
    sales()       the minimum tested on base pay or on base pay plus target commission: who it changes
    executives()  Italy's executives against their own collective agreement
"""
import math

import numpy as np
import pandas as pd

import config as C

PARTS = ["salary", *C.COMPONENTS, "benefits"]


def benefits(country: str, level: object, salary: float) -> float:
    """A full-time year of benefits in kind and employer contributions, in euro."""
    b = C.BENEFITS[country]
    if country == "IT" and level == C.EXECUTIVE:
        return b["meals"] + math.fsum(C.EXECUTIVE_FUNDS.values())
    health = C.QUADRI_HEALTH if country == "IT" and level == "Quadri" else b["health"]
    return b["meals"] + health + b["pension"] * salary


def people(p: pd.DataFrame, plan: pd.DataFrame, cc: pd.DataFrame, mk: pd.DataFrame) -> pd.DataFrame:
    """One row per employee, full-time amounts in euro. `_2` columns are after the second pay review: bonus and
    commission follow base pay, allowances and flat benefits do not."""
    x = p[["employee_id", "country", "department", "job_level", "gender", "grade", "isco08", "fte", "salary",
           "min", "mid", "max"]].copy()
    extract = pd.read_csv(C.PAYROLL_EXTRACT)
    extract["employee_id"] = "E" + extract["worker_id"].str[1:]
    x = x.merge(extract[["employee_id", *C.COMPONENTS]], on="employee_id", how="left", validate="one_to_one")
    if x[C.COMPONENTS].isna().any().any():
        raise ValueError("an employee is missing from the payroll extract")
    for k in C.COMPONENTS:
        x[k] = x[k] / x["fte"]
    level = x[["department", "job_level"]].merge(cc[["department", "job_level", "ccnl_level"]], how="left",
                                                 on=["department", "job_level"])["ccnl_level"]
    x["ccnl_level"] = np.where(x["country"] == "IT", level, "")
    x["benefits"] = [benefits(c, lv, s) for c, lv, s in zip(x["country"], x["ccnl_level"], x["salary"])]
    x["cash"] = x["salary"] + x["bonus"] + x["commission"] + x["shift_allowance"] + x["car_allowance"]
    x["total"] = x["cash"] + x["benefits"]
    x = x.merge(mk[["country", "isco08", "total_eur"]].rename(columns={"total_eur": "market_total"}),
                on=["country", "isco08"], how="left", validate="many_to_one")
    x["pay_2"] = x["employee_id"].map(plan.set_index("employee_id")[f"pay_{len(C.REVIEWS)}"])
    moved = x["pay_2"] / x["salary"]
    after = [benefits(c, lv, s) for c, lv, s in zip(x["country"], x["ccnl_level"], x["pay_2"])]
    x["total_2"] = x["pay_2"] + (x["bonus"] + x["commission"]) * moved + x["shift_allowance"] + x["car_allowance"] + after
    # pay the job promises at target: the commission at an average territory, whatever was earned
    x["target_commission"] = np.where(x["department"] == C.COMMISSION_FAMILY, C.COMMISSION_TARGET, 0.0) * x["salary"]
    x["with_commission"] = x["salary"] + x["target_commission"]
    return x


def package(st: pd.DataFrame) -> pd.DataFrame:
    """The offer behind each grade: the base range, the same range with the target bonus and the car allowance, and
    the benefits at the midpoint. Italy's benefits follow the agreement: Quadri at F, executives at G."""
    rows = []
    for t in st.itertuples(index=False):
        v = C.BONUS_TARGET[t.grade]
        car = C.CAR_ALLOWANCE[t.country] if t.grade in C.CAR_GRADES else 0
        level = {"F": "Quadri", "G": C.EXECUTIVE}.get(t.grade, "") if t.country == "IT" else ""
        ben = benefits(t.country, level, t.mid)
        rows.append({"country": t.country, "grade": t.grade, "bonus_target": v, "car": car,
                     "cash_min": t.min * (1 + v) + car, "cash_mid": t.mid * (1 + v) + car,
                     "cash_max": t.max * (1 + v) + car, "benefits": ben, "package_mid": t.mid * (1 + v) + car + ben,
                     "on_top": (t.mid * v + car + ben) / t.mid})
    return pd.DataFrame(rows)


def summary(x: pd.DataFrame) -> pd.DataFrame:
    """A year of each part of pay by country (amounts x FTE), and total cash against the market's total earnings,
    bonuses included on both sides, for grades A to E."""
    rows = []
    for c in C.ENTITIES:
        g = x[x["country"] == c]
        w = g[g["grade"].isin(C.LEVEL_GRADES)]
        row = {"country": c, **{k: math.fsum(g[k] * g["fte"]) for k in PARTS}}
        row["total"] = math.fsum(row[k] for k in PARTS)
        row["cash_level"], row["market_level"] = math.fsum(w["cash"]), math.fsum(w["market_total"])
        row["ratio"] = row["cash_level"] / row["market_level"]
        rows.append(row)
    return pd.DataFrame(rows)


def gaps(x: pd.DataFrame) -> pd.DataFrame:
    """The women's gap in each category of equal value, in base pay and in total pay. The total gap splits into what
    each part of pay contributes, (men's mean - women's mean) of the part over men's mean total: they add up to it."""
    mean = lambda s: math.fsum(s) / len(s)
    rows = []
    for c in C.ENTITIES:
        for _, g in C.GRADES:
            d = x[(x["country"] == c) & (x["grade"] == g)]
            f, m = d[d["gender"] == "F"], d[d["gender"] == "M"]
            row = {"country": c, "grade": g, "women": len(f), "men": len(m), "base": np.nan, "total": np.nan,
                   "after": np.nan, **{f"from_{k}": np.nan for k in PARTS}}
            if len(f) >= C.MIN_CELL and len(m) >= C.MIN_CELL:
                top = mean(m["total"])
                row.update(base=1 - mean(f["salary"]) / mean(m["salary"]), total=1 - mean(f["total"]) / top,
                           after=1 - mean(f["total_2"]) / mean(m["total_2"]),
                           **{f"from_{k}": (mean(m[k]) - mean(f[k])) / top for k in PARTS})
            rows.append(row)
    t = pd.DataFrame(rows)
    for k in ("base", "total", "after"):
        t[f"flag_{k}"] = t[k].abs() >= C.JPA_THRESHOLD
    return t


def sales(x: pd.DataFrame) -> pd.DataFrame:
    """Sales in each country against the minimum of its grade, on base pay and with the commission at target counted
    in. The difference is what the choice of pay the minimum is tested on is worth."""
    s = x[x["department"] == C.COMMISSION_FAMILY]
    rows = []
    for c in C.ENTITIES:
        g = s[s["country"] == c]
        rows.append({"country": c, "people": len(g), "below_base": int((g["salary"] < g["min"]).sum()),
                     "below_with": int((g["with_commission"] < g["min"]).sum()),
                     "to_min_base": math.fsum((g["min"] - g["salary"]).clip(lower=0) * g["fte"]),
                     "to_min_with": math.fsum((g["min"] - g["with_commission"]).clip(lower=0) * g["fte"]),
                     "above_base": int((g["salary"] > g["max"]).sum()),
                     "above_with": int((g["with_commission"] > g["max"]).sum())})
    return pd.DataFrame(rows)


def executives(x: pd.DataFrame) -> pd.DataFrame:
    """Italy's executives against the agreement's minimum at each date. Its rises go on actual pay and an employer
    cannot net them against pay above the minimum, so each costs the rise x 14 payments for everyone."""
    e = x[(x["country"] == "IT") & (x["ccnl_level"] == C.EXECUTIVE)]
    t = pd.read_csv(C.CCNL_DIRIGENTI).set_index("from")
    rows, raised = [], 0.0
    for k, date in enumerate(C.EXECUTIVE_DATES):
        floor = t.loc[date, "monthly_minimum"] * C.CCNL_PAYMENTS
        rise = t.loc[date, "increase_on_actual_pay"] * C.CCNL_PAYMENTS if k else 0.0   # 2026's is in today's pay
        raised += rise
        rows.append({"date": date, "monthly": t.loc[date, "monthly_minimum"], "annual": floor, "people": len(e),
                     "below_today": int((e["salary"] < floor).sum()),
                     "below_with_rises": int((e["salary"] + raised < floor).sum()),
                     "rise": rise, "cost": rise * math.fsum(e["fte"]),
                     "merit": C.MERIT_BUDGET["IT"] * math.fsum(e["salary"] * e["fte"])})
    return pd.DataFrame(rows)
