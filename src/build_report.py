"""
Writes reports/report.md and its figures: the read-out for an HR director or head of reward.
Every figure comes from model.run(), the same results the workbook reconciles against.
"""
import pandas as pd

import charts
import config as C
import model
import robustness

FIG = C.REPORTS / "figures"
KIT = C.KIT_REPO
COUNTRY = {"IT": "Italy", "PL": "Poland", "DE": "Germany", "ES": "Spain"}


def m(x, d=1):
    return f"{'−' if x < 0 else ''}€{abs(x) / 1e6:,.{d}f}M"


def k(x):
    return f"€{x / 1e3:,.0f}k"


def pct(x, d=0):
    return f"{'−' if x < 0 else ''}{abs(x) * 100:.{d}f}%"


def signed(x, d=1):
    return f"{'+' if x >= 0 else '−'}{abs(x) * 100:.{d}f}%"


def money(x, cur):
    return f"{'€' if cur == 'EUR' else 'PLN '}{x:,.0f}"


def table(head, rows, align):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---:" if a == "r" else "---" for a in align) + "|"]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def listing(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def facts(o: dict) -> dict:
    s = o["summary"].set_index("country")
    st = o["structure"].set_index(["country", "grade"])
    b = o["bands"]
    anchor = b[(b["department"] == "Customer Service") & (b["job_level"] == "L1")].set_index("country")["band_mid"]
    level = st.xs(C.REFERENCE_GRADE, level="grade")["level"]
    fp = o["family_premium"].groupby("grade")["ratio"].max()
    widest = fp.idxmax()
    w = b[(b["country"] == "IT") & (b["grade"] == widest)].merge(o["roles"][["department", "job_level", "points"]],
                                                                 on=["department", "job_level"])
    top, bottom = w.loc[w["band_mid"].idxmax()], w.loc[w["band_mid"].idxmin()]
    p = o["positions"]
    women = p.groupby("department")["gender"].apply(lambda g: (g == "F").mean())
    above = p[p["status"] == "Above"]
    return {
        "s": s, "st": st, "fam": o["family"], "fp": fp,
        "current_vs_it": anchor / anchor["IT"], "market_vs_it": level / level["IT"],
        "headcount": int(s["headcount"].sum()),
        "to_min": s["to_min"].sum(), "to_min_women": s["to_min_women"].sum(),
        "below": int(s["below"].sum()), "above": int(s["above"].sum()), "above_max": s["above_max"].sum(),
        "years": above.groupby("country")["years_to_absorb"].median(),
        "premium": o["premium"], "grade_index": o["grade_index"], "raw_index": o["raw_index"],
        "lci": o["lci"], "widest": widest, "top": top, "bottom": bottom, "women": women,
    }


def pl_positioning(levels=(1.0, 1.1, 1.2)) -> list:
    """Poland's positions under other positioning policies, everything else unchanged."""
    keep = C.POSITIONING["PL"]
    rows = []
    try:
        for pos in levels:
            C.POSITIONING["PL"] = pos
            t = model.run()["summary"].set_index("country").loc["PL"]
            rows.append((pos, t["below"] / t["headcount"], t["above"] / t["headcount"], t["above_max"], t["to_min"]))
    finally:
        C.POSITIONING["PL"] = keep
    return rows


def tornado_rows(t: pd.DataFrame, measure: str) -> list:
    rows = []
    for driver, g in t.iloc[1:].groupby("driver", sort=False):
        lo, hi = g[g["setting"] == "low"].iloc[0], g[g["setting"] == "high"].iloc[0]
        if abs(hi[measure] - lo[measure]) > 1:
            rows.append((driver, lo["label"], lo[measure], hi["label"], hi[measure]))
    return sorted(rows, key=lambda r: -abs(r[4] - r[2]))


def plan_facts(o: dict) -> dict:
    g = o["gaps"].merge(o["gaps_plan"], on=["country", "grade"])
    ps = o["plan_summary"]
    cc, people = o["ccnl"], o["ccnl_people"]
    against = {k: int((g[f"gap_{k}"] >= C.JPA_THRESHOLD).sum()) for k in ("before", "after", "plan")}   # the rest favour women
    return {"g": g, "ps": ps, "against": against, "flag_before": int(g["flag_before"].sum()), "flag_after": int(g["flag_after"].sum()),
            "flag_plan": int(g["flag_plan"].sum()), "catch_up": ps["catch_up"].sum(), "merit": ps["merit"].sum(),
            "lumps": ps["lump_sums"].sum(), "loaded": ps["total_loaded"].sum(), "total": ps["total"].sum(),
            "above_end": int(ps.loc[ps["review"] == C.REVIEWS[-1], "above_after"].sum()),
            "ccnl_short": cc[cc["headroom"] < 0], "ccnl_short_latest": cc[cc["headroom_latest"] < 0],
            "ccnl_below": int(people["below_floor"].sum()), "ccnl_extra": people["extra_to_floor"].sum(),
            "statutory": o["statutory"].set_index("country")}


def total_facts(o: dict) -> dict:
    """Total pay, the Spanish agreement and the executives, for the report, the brief and the README."""
    s, g, sales, ex = o["pay_summary"], o["pay_gaps"], o["sales"], o["executives"]
    es, p = o["convenio"], o["positions"]
    both = g[g["flag_base"] | g["flag_total"]]
    onto = g[~g["flag_base"] & g["flag_total"]]
    parts = {k: s[k].sum() for k in ("salary", *C.COMPONENTS, "benefits")}
    wider = both[both["total"].abs() - both["base"].abs() >= 0.01]
    dirigenti = p[(p["country"] == "IT") & (p["job_level"] == "L6")]
    return {"parts": parts, "total": s["total"].sum(), "on_top": s["total"].sum() / parts["salary"] - 1,
            "ratio": s.set_index("country")["ratio"], "gaps": g, "both": both, "wider": wider, "onto": onto,
            "flag_base": int(g["flag_base"].sum()), "flag_total": int(g["flag_total"].sum()),
            "flag_after": int(g["flag_after"].sum()), "against_total": int((g["total"] >= C.JPA_THRESHOLD).sum()),
            "sales": sales, "sales_n": int(sales["people"].sum()),
            **{k: int(sales[k].sum()) for k in ("below_base", "below_with", "above_base", "above_with")},
            "to_min_base": sales["to_min_base"].sum(), "to_min_with": sales["to_min_with"].sum(),
            "ex": ex, "ex_n": int(ex["people"].iloc[0]), "ex_low": dirigenti["salary"].min(),
            "ex_below_range": int((dirigenti["status"] == "Below").sum()),
            "es_low": es.loc[es["headroom"].idxmin()], "es_below": int(o["convenio_people"]["below_floor"].sum()),
            "es_extra": o["convenio_people"]["extra_to_floor"].sum()}


def write(o: dict, rob: pd.DataFrame | None = None) -> dict:
    rob = robustness.run() if rob is None else rob
    f = facts(o)
    q = plan_facts(o)
    z = total_facts(o)
    s, st, fam = f["s"], f["st"], f["fam"]
    names = C.ENTITIES
    FIG.mkdir(parents=True, exist_ok=True)

    rows = [(names[c], s.loc[c, "ratio"]) for c in names]
    hi_c = s["ratio"].idxmax()
    lo_c = s["ratio"].idxmin()
    (FIG / "01_market_position.svg").write_text(charts.market_position(
        rows, f"One pay scale, four markets: {names[hi_c].split(' · ')[1]} {signed(s.loc[hi_c, 'ratio'] - 1)}, "
              f"{names[lo_c].split(' · ')[1]} {signed(s.loc[lo_c, 'ratio'] - 1)}",
        "Payroll against what large employers pay for the same occupations, grades A–E, mid-2026"))
    fam_rows = [(d, [fam.loc[d, c] for c in names]) for d in C.DEPARTMENTS]
    tech = fam.loc["Tech"]
    (FIG / "02_family_compa.svg").write_text(charts.family_compa(
        fam_rows, f"Without family premiums, Tech sits {pct(tech.min() - 1)}–{pct(tech.max() - 1)} above the midpoint",
        "Average compa-ratio against the new equal-value midpoint, by family: dot = mean of the four countries, "
        "line = their range"))
    b = o["bands"]
    it_rows = []
    for _, g in C.GRADES:
        x = st.loc[("IT", g)]
        cur = [(f"{r.department} {r.job_level}", r.band_mid) for r in b[(b["country"] == "IT") & (b["grade"] == g)]
               .sort_values("band_mid").itertuples()]
        it_rows.append((g, x["min"], x["mid"], x["max"], cur))
    (FIG / "03_ranges_italy.svg").write_text(charts.ranges(
        it_rows, "Italy: one range per grade where there were up to six family bands",
        "New range by grade (full-time annual base pay) and the current midpoint of each role in the grade"))
    low_c = (s["below"] / s["headcount"]).idxmax()
    pos_rows = [(names[c], s.loc[c, "below"] / s.loc[c, "headcount"], s.loc[c, "within"] / s.loc[c, "headcount"],
                 s.loc[c, "above"] / s.loc[c, "headcount"]) for c in names]
    (FIG / "04_positions.svg").write_text(charts.positions(
        pos_rows, f"{pct(s.loc['PL', 'above'] / s.loc['PL', 'headcount'])} of Poland above the new maximum, "
                  f"{pct(s.loc[low_c, 'below'] / s.loc[low_c, 'headcount'])} of {COUNTRY[low_c]} below the minimum",
        "Employees on the payroll at 30 June 2026 against the range of their grade"))
    shown = q["g"][q["g"]["flag_before"] | q["g"]["flag_after"] | q["g"]["flag_plan"]]
    (FIG / "05_gap_steps.svg").write_text(charts.gap_steps(
        [(f"{names[t.country].split(' · ')[1]} · grade {t.grade}", t.gap_before, t.gap_after, t.gap_plan)
         for t in shown.itertuples()], C.JPA_THRESHOLD,
        f"Grades with a gender gap of {pct(C.JPA_THRESHOLD)} or more: {q['flag_before']} today, "
        f"{q['flag_plan']} after two reviews",
        "Women's gap in base pay by grade (above zero favours men): today, at the new minimum, after two pay reviews"))
    rob_base = rob.iloc[0]
    (FIG / "06_robustness.svg").write_text(charts.tornado(
        tornado_rows(rob, "to_min"), rob_base["to_min"], "What moves the cost of the new minimum",
        "Cost to bring everyone to the minimum, a year, with one assumption moved at a time"))

    pk = o["package"].set_index(["country", "grade"])
    pack_rows = []
    for _, g_ in C.GRADES:
        t, mid = pk.loc[("IT", g_)], st.loc[("IT", g_), "mid"]
        pack_rows.append((g_, [(n_, v, v / mid) for n_, v in (("Target bonus", mid * t["bonus_target"]),
                                                             ("Car allowance", t["car"]), ("Benefits", t["benefits"]))]))
    (FIG / "07_package.svg").write_text(charts.package(
        pack_rows, f"Italy: what sits on top of base pay goes from {pct(pk.loc[('IT', 'C'), 'on_top'])} to "
                   f"{pct(pk.loc[('IT', 'G'), 'on_top'])}",
        "Target bonus, car allowance and benefits at the midpoint of each grade, as a share of base pay"))
    (FIG / "08_total_gap.svg").write_text(charts.gap_shift(
        [(f"{names[t.country].split(' · ')[1]} · grade {t.grade}", t.base, t.total) for t in z["both"].itertuples()],
        C.JPA_THRESHOLD, f"Grades with a gender gap of {pct(C.JPA_THRESHOLD)} or more: {z['flag_base']} in base pay, "
                         f"{z['flag_total']} in total pay",
        "Women's gap by grade today (above zero favours men), in base pay and with everything on top of it"))

    women_share = f["to_min_women"] / f["to_min"]
    it_w = s.loc["IT", "below_women"] / s.loc["IT", "women"]
    it_m = s.loc["IT", "below_men"] / s.loc["IT", "men"]
    pl_share = s.loc["PL", "above_max"] / f["above_max"]
    fp = f["fp"]
    widest = fp.idxmax()
    ads = o["ads"].set_index(["role", "country"])

    L = []
    add = L.append
    add("# From family bands to equal-value pay ranges")
    add("")
    add(f"**Scope:** {listing(names.values())}; {f['headcount']:,} employees on the payroll at 30 June 2026, "
        f"36 roles in six families")
    add(f"**Market:** Eurostat Structure of Earnings Survey 2022 by occupation, aged to mid-2026 with the labour cost "
        f"index, plus a {pct(f['premium'] - 1, 1)} large-employer premium")
    add(f"**Data:** employees and current bands synthetic, from [hr-people-analytics]({C.SOURCE_REPO}); job evaluation "
        f"from [pay-transparency-readiness-kit]({KIT}); market figures real, with their sources in "
        f"[docs/verification.md](../docs/verification.md)")
    add("")
    add("> The Pay Transparency Directive asks for pay structures that compare work of equal value on objective, "
        "gender-neutral criteria (Article 4), the starting pay or its range for applicants before the interview, for example in the vacancy notice (Article 5) and accessible criteria for "
        "pay and progression (Article 6). This review tests the company's bands against all three. Not legal advice.")
    add("")

    add("## The answer")
    add("")
    top, bottom = f["top"], f["bottom"]
    add(f"- **The current bands pay the family, not the job.** At the same level, Tech's midpoint is "
        f"{pct(fp['D'] - 1)} above Customer Service's. Inside grade {widest}, {top['department']} {top['job_level']} "
        f"({top['points']:.0f} points) has a midpoint {pct(top['band_mid'] / bottom['band_mid'] - 1)} above "
        f"{bottom['department']} {bottom['job_level']} ({bottom['points']:.0f} points). The evaluation gives no reason "
        f"for the difference; if the company keeps it, it needs a documented one.")
    add("- **One pay scale, four markets.** Against large employers for the same occupations, payroll is "
        + listing(f"{signed(s.loc[c, 'ratio'] - 1)} in {COUNTRY[c]}" for c in
                  s["ratio"].sort_values(ascending=False).index)
        + f". The bands put Poland at {pct(f['current_vs_it']['PL'])} of Italy; the market puts it at "
          f"{pct(f['market_vs_it']['PL'])}.")
    add(f"- **Bringing everyone to the new minimum costs {m(f['to_min'], 2)} a year for {f['below']:,} people, "
        f"{pct(women_share)} of it for women.** In Italy {pct(it_w)} of women fall below the minimum against "
        f"{pct(it_m)} of men. The families the bands pay least employ more women: Customer Service is "
        f"{pct(f['women']['Customer Service'])} women and HR {pct(f['women']['HR'])}, Tech {pct(f['women']['Tech'])}.")
    add(f"- **{f['above']:,} people are paid above their new maximum, {m(f['above_max'], 2)} a year, "
        f"{pct(pl_share)} of it in Poland.** Their pay is protected, not cut; at Polish wage growth the ranges reach "
        f"half of the people above them in Poland within {f['years']['PL']:.1f} years.")
    add(f"- **Every role now has a range to advertise.** Customer Service L1: "
        f"{ads.loc[('Customer Service L1', 'IT'), 'text'].replace(', full time', '')} in Italy, "
        f"{ads.loc[('Customer Service L1', 'PL'), 'text'].replace(', full time', '')} in Poland. "
        f"All 144 are in [the workbook](../deliverables/equal_value_pay_ranges.xlsx) and the "
        f"[range finder](../site/ads.html), also as each job market writes it: "
        f"*{ads.loc[('Customer Service L1', 'IT'), 'text_local']}*.")
    add(f"- **The new minimum alone does not close the gender gap; two reviews nearly do.** Grades with a gender gap "
        f"of {pct(C.JPA_THRESHOLD)} or more in base pay, in either direction: {q['flag_before']} today "
        f"({q['against']['before']} against women), {q['flag_after']} once everyone is "
        f"at the minimum, {q['flag_plan']} after two reviews in which merit favours pay low in the range "
        f"({q['against']['plan']} against women). What is "
        f"left needs a joint pay assessment or an objective reason.")
    wide = z["wider"].sort_values("total", ascending=False)
    add(f"- **Total pay is {pct(z['on_top'])} more than base pay, and it moves the gaps.** Bonus, commission, allowances "
        f"and benefits come to {m(z['total'] - z['parts']['salary'], 1)} a year on top of "
        f"{m(z['parts']['salary'], 1)}. The grades at {pct(C.JPA_THRESHOLD)} or more go from {z['flag_base']} in base pay "
        f"to {z['flag_total']} in total pay, but "
        + listing(f"{names[t.country].split(' · ')[1]} grade {t.grade} widens from {pct(t.base, 1)} to {pct(t.total, 1)}"
                  for t in wide.itertuples()) + ".")
    add(f"- **Decide what the Sales minimum is tested on.** On base pay {z['below_base']} of {z['sales_n']} salespeople "
        f"are below it; with the {pct(C.COMMISSION_TARGET)} target commission counted in, {z['below_with']}. The two "
        f"readings cost {k(z['to_min_base'])} and {k(z['to_min_with'])} a year.")
    add(f"- **In Italy the collective agreement sets a floor the grades do not see.** "
        f"{len(q['ccnl_short'])} roles have a range that starts below the CCNL Terziario minimum of their level "
        f"({len(q['ccnl_short_latest'])} by February 2027): their advertised range starts at the CCNL minimum. "
        f"With the classification used here, {q['ccnl_below']} of today's salaries sit below it. Italy's {z['ex_n']} "
        f"executives have an agreement of their own, whose rises cost more than their merit budget "
        f"({k(z['ex'].iloc[1]['cost'])} against {k(z['ex'].iloc[1]['merit'])} in 2027). In Spain the contact center "
        f"agreement leaves every range at least {pct(z['es_low']['headroom'])} of room.")
    add(f"- **Two reviews cost {m(q['total'], 1)} in pay, {m(q['loaded'], 1)} with employer on-costs**: "
        f"{m(q['merit'] + q['lumps'], 1)} is the merit budget the company would spend anyway, {m(q['catch_up'], 2)} "
        f"the catch-up to the minimum. The number to check first is the large-employer premium: with none, the cost "
        f"of the new minimum falls to {m(rob.loc[(rob['driver'] == 'Large-employer premium') & (rob['setting'] == 'low'), 'to_min'].iloc[0], 1)}; "
        f"at the highest published, it rises to "
        f"{m(rob.loc[(rob['driver'] == 'Large-employer premium') & (rob['setting'] == 'high'), 'to_min'].iloc[0], 1)}.")
    add("")

    add("## 1. How the current bands are built")
    add("")
    add("Each band midpoint is a country factor times a family premium times a level step. At every level the "
        "premium is the same:")
    add("")
    premium_rows = []
    it_l3 = b[(b["country"] == "IT") & (b["job_level"] == "L3")].set_index("department")["band_mid"]
    for d in C.DEPARTMENTS:
        premium_rows.append([d, k(it_l3[d]), signed(it_l3[d] / it_l3["Customer Service"] - 1, 0),
                             pct((o["positions"]["department"] == d).mean()),
                             pct((o["positions"].loc[o["positions"]["department"] == d, "gender"] == "F").mean())])
    add(table(["Family", "Italy L3 midpoint", "vs Customer Service", "Share of staff", "Women"], premium_rows,
              "lrrrr"))
    add("")
    add("The job evaluation scores the four Article 4(4) criteria (skills, effort, responsibility, working "
        "conditions) and groups roles into seven grades of equal value. Customer Service and Operations score high on "
        "effort and working conditions, which the family premiums ignore.")
    add("")
    add("![Italy: current midpoints and new ranges](figures/03_ranges_italy.svg)")
    add("")

    add("## 2. The market, country by country")
    add("")
    add(f"Each role is matched to an ISCO major group (a contact centre agent to clerical support workers, a Tech L3 "
        f"to professionals) and priced on Eurostat's mean base pay for that group: earnings minus annual bonuses, "
        f"with Italy's thirteenth month and Spain's two extra payments kept in, "
        f"aged from 2022 with the labour cost index for wages and salaries, and raised by "
        f"{pct(f['premium'] - 1, 1)}, what enterprises of 1,000+ pay over enterprises of 10+ in Germany, Spain and "
        f"Poland (Italy's figure is confidential).")
    add("")
    add("![Payroll against market](figures/01_market_position.svg)")
    add("")
    add(table(["Entity", "Payroll against market", "Current bands vs Italy", "Market vs Italy",
               "Labour cost growth, 2025"],
              [[names[c], signed(s.loc[c, "ratio"] - 1), pct(f["current_vs_it"][c]), pct(f["market_vs_it"][c]),
                pct(f["lci"].loc[c, "growth"], 1)] for c in names], "lrrrr"))
    add("")
    add("*Grades A–E only: ISCO group 1 averages every manager, from a shop manager to an Italian dirigente, so it is "
        "not a fair yardstick for grades F and G.*")
    add("")

    add("## 3. The new structure")
    add("")
    add("One range per grade and country. The **midpoint** is the country's market level times a grade index: the "
        "progression between grades in today's bands, with the family premiums averaged out and each grade at least "
        f"{pct(C.MIN_PROGRESSION)} above the one below. The **range** runs from {pct(C.SPREAD['A'])} wide at grade A "
        f"to {pct(C.SPREAD['G'])} at grade G.")
    add("")
    grade_rows = []
    for _, g in C.GRADES:
        row = [g, f"{f['grade_index'][g]:.2f}"]
        for c in names:
            x = st.loc[(c, g)]
            cur = C.CURRENCY[c]
            row.append(f"{x['min_local']:,.0f} – {x['max_local']:,.0f}")
        grade_rows.append(row)
    add(table(["Grade", "Index", *[names[c] for c in names]], grade_rows, "lrrrrr"))
    add("")
    add("*Full-time annual base pay: euro, Poland in zloty. The grade index is 1 at grade D.*")
    add("")

    add("## 4. Who moves")
    add("")
    add("![Positions against the new ranges](figures/04_positions.svg)")
    add("")
    add(table(["Entity", "Below minimum", "Above maximum", "Cost to minimum", "of which women", "Pay above maximum",
               "Years to absorb"],
              [[names[c], f"{int(s.loc[c, 'below']):,}", f"{int(s.loc[c, 'above']):,}", m(s.loc[c, "to_min"], 2),
                pct(s.loc[c, "to_min_women"] / s.loc[c, "to_min"]) if s.loc[c, "to_min"] else "-",
                m(s.loc[c, "above_max"], 2), f"{f['years'][c]:.1f}"] for c in names], "lrrrrrr"))
    add("")
    add("*Costs are annual full-time-equivalent base pay, before employer contributions. Years to absorb: the median "
        "time for the maximum to reach a frozen salary at the country's 2025 labour cost growth.*")
    add("")
    add("![Compa-ratio by family](figures/02_family_compa.svg)")
    add("")
    pl = pl_positioning()
    add("Poland's position is a policy choice the company never made explicitly. Setting its midpoints above the "
        "local market changes the picture:")
    add("")
    add(table(["Poland positioned at", "Below minimum", "Above maximum", "Pay above maximum", "Cost to minimum"],
              [[pct(pos), pct(bl), pct(ab), m(ex, 2), m(tm, 2)] for pos, bl, ab, ex, tm in pl], "lrrrr"))
    add("")
    add("*The wider the positioning, the more staff fall below the minimum instead: Polish pay is dispersed more "
        "widely than a single range can hold.*")
    add("")

    add("## 5. Job advertisements and progression")
    add("")
    add("Article 5 gives applicants the right to the starting pay or its range before the interview, based on "
        "objective, gender-neutral criteria, and bars employers from asking about pay history. The range for each "
        "role follows from its grade:")
    add("")
    sample_roles = ["Customer Service L1", "Operations L2", "Tech L3", "Finance L4", "Sales L5"]
    add(table(["Role", "Grade", *[names[c] for c in names]],
              [[r_, ads.loc[(r_, "IT"), "grade"], *[ads.loc[(r_, c), "text"].replace(" gross", "").replace(", full time", "")
                                                   for c in names]] for r_ in sample_roles], "llllll"))
    add("")
    add("Rounded outwards to €500 or PLN 1,000 a year (PLN 100 a month), so the published range always contains "
        "the real one. Poland advertises monthly gross pay, as its job market does; the others annual. In Italy a "
        "range never starts below the CCNL minimum of the role's level, in Spain below the contact center agreement's "
        "(section 8). The advert carries the range as the local job market writes it, then the variable pay at target "
        "and the collective agreement, which Italy and Spain ask for:")
    add("")
    add(table(["Entity", "Sales L5, in the local language", "After the range"],
              [[names[c], ads.loc[("Sales L5", c), "text_local"], ads.loc[("Sales L5", c), "package_local"]]
               for c in names], "lll"))
    add("")
    add("Article 6 then asks for the criteria that move someone through the range: performance against the role's "
        "objectives and position in the range, set out in the merit matrix of section 9.")
    add("")

    g = q["g"]
    add("## 6. Does the structure close the gender gap?")
    add("")
    add(f"Each grade is a category of workers of equal value, the unit of Article 9. In base pay, {q['flag_before']} of "
        f"the {int(g['gap_before'].notna().sum())} grades large enough to report have a gender gap of "
        f"{pct(C.JPA_THRESHOLD)} or more today: {q['against']['before']} against women, "
        f"{q['flag_before'] - q['against']['before']} against men, and the threshold counts both. Bringing everyone to the new minimum leaves {q['flag_after']}: most of "
        f"the gap is **role mix**, women in the roles of a grade that today's bands pay least, now inside the range "
        f"but low in it, and the minimum does nothing for them. Two reviews that give more merit to pay low in the "
        f"range leave {q['flag_plan']}, {q['against']['plan']} of them against women.")
    add("")
    add("![Gap by grade](figures/05_gap_steps.svg)")
    add("")
    shown = g[g["flag_before"] | g["flag_after"] | g["flag_plan"]]
    add(table(["Entity", "Grade", "Women", "Men", "Today", "At the minimum", "of which role mix", "of which within role",
               "After two reviews"],
              [[names[t.country], t.grade, t.women, t.men, signed(t.gap_before), signed(t.gap_after),
                signed(t.role_mix), signed(t.within_role), signed(t.gap_plan)] for t in shown.itertuples()],
              "llrrrrrrr"))
    add("")
    add(f"*Base pay, full time; above zero favours men. Grades with fewer than {C.MIN_CELL} women or men are not "
        f"reported. The next section adds the rest of pay; [the kit]({KIT}) measures the Directive's hourly "
        f"gap on the same people.*")
    add("")

    add("## 7. Total pay: what the ranges leave out")
    add("")
    add("Pay in the Directive is base pay and everything else, in cash or in kind (Article 3). The variable pay below is "
        f"what the payroll shows, from [the kit's extract]({KIT}); the benefits are an illustrative plan, set at legal or "
        "agreement amounts where there is one, because the payroll holds none.")
    add("")
    ps_ = o["pay_summary"].set_index("country")
    add(table(["Entity", "Base pay", "Bonus", "Commission", "Shift", "Car", "Benefits", "On top of base",
               "Total cash against market"],
              [[names[c], m(ps_.loc[c, "salary"], 1), *[m(ps_.loc[c, x_], 2) for x_ in (*C.COMPONENTS, "benefits")],
                pct(ps_.loc[c, "total"] / ps_.loc[c, "salary"] - 1), signed(z["ratio"][c] - 1)] for c in names],
              "lrrrrrrrr"))
    add("")
    add("*A year, full-time pay times FTE. Total cash against market: grades A–E, bonuses included on both sides, so the "
        "question of which extra monthly payments are base pay does not arise.*")
    add("")
    add("![Italy: on top of base pay](figures/07_package.svg)")
    add("")
    add("The target bonus goes by level, and levels L3 to L6 are grades D to G in every family, so it already follows "
        "equal value. The sales commission does not: it is a family premium, paid on top of a range the other families "
        "share, and it needs the same documented reason as any other.")
    add("")
    add("![Gap in base and in total pay](figures/08_total_gap.svg)")
    add("")
    label = {"salary": "base pay", "bonus": "bonus", "commission": "commission", "shift_allowance": "shift allowance",
             "car_allowance": "car allowance", "benefits": "benefits"}
    add(table(["Entity", "Grade", "Gap, base pay", "Gap, total pay", *[f"from {v}" for v in label.values()],
               "Total, after two reviews"],
              [[names[t.country], t.grade, signed(t.base), signed(t.total),
                *[signed(getattr(t, f"from_{x_}")) for x_ in label], signed(t.after)] for t in z["both"].itertuples()],
              "llrrrrrrrrr"))
    add("")
    add("*The parts add up to the gap in total pay: each is the difference between the men's and the women's average for "
        "that part, over the men's average total pay. After two reviews, bonus and commission move with base pay.*")
    add("")
    add(f"After two reviews {z['flag_after']} grades stay at {pct(C.JPA_THRESHOLD)} or more in total pay. The shift "
        "allowance deserves a look of its own: it pays for working conditions that the job evaluation already scores, so "
        "the same burden can be paid twice.")
    add("")
    add("The minimum can be tested on base pay alone or on base pay plus the commission at target, and in Sales the "
        "choice decides who moves:")
    add("")
    sl = z["sales"]
    add(table(["Sales", "People", "Below, base only", "Below, with commission", "Cost, base only", "Cost, with commission",
               "Above, base only", "Above, with commission"],
              [[names[t.country], t.people, t.below_base, t.below_with, k(t.to_min_base), k(t.to_min_with), t.above_base,
                t.above_with] for t in sl.itertuples()], "lrrrrrrr"))
    add("")
    add("This model tests base pay, the stricter reading: a commission is not certain, and a range that counts it in "
        "should say so in the advert.")
    add("")

    st_ = q["statutory"]
    add("## 8. Legal floors and collective agreements")
    add("")
    add("No range may start below what the law or the collective agreement requires. Against the 2026 statutory "
        "minimum wage, the lowest range minimum has room to spare: "
        + listing(f"{signed(st_.loc[c, 'headroom'], 0)} in {COUNTRY[c]}" for c in st_.index) + ".")
    add("")
    add(f"Italy has no statutory minimum: the floor is the sector agreement, by level. Each role is classified at a "
        f"CCNL Terziario level ([data/ccnl_map.csv](../data/ccnl_map.csv), a judgement with one reason per role) and "
        f"its range minimum compared with that level's minimum over {C.CCNL_PAYMENTS} payments, from "
        f"[controlli-cedolini]({C.CCNL_REPO}):")
    add("")
    short = q["ccnl_short_latest"]
    add(table(["Role", "Grade", "CCNL level", "Range minimum", "CCNL minimum, a year", "Headroom", "From February 2027"],
              [[t.role, t.grade, t.ccnl_level, k(t.range_min), k(t.ccnl_annual), signed(t.headroom),
                signed(t.headroom_latest)] for t in short.itertuples()], "lllrrrr"))
    add("")
    worst = short.loc[short["headroom"].idxmin()]
    peers = o["ccnl"][(o["ccnl"]["grade"] == worst["grade"]) & (o["ccnl"]["headroom"] > 0)]
    peer = peers.iloc[0]["role"] if len(peers) else None
    same = (f"a {worst['role']} and a {peer} share grade {worst['grade']} by the job evaluation, but the CCNL "
            f"classifies the first a level higher" if peer else
            f"the job evaluation puts {worst['role']} in grade {worst['grade']}, below its CCNL level")
    add(f"Grades of equal value cut across the agreement's levels: {same}. The grade's range "
        f"stays; the role's pay and advertised range start at the CCNL minimum. The floor adds "
        f"{k(q['ccnl_extra'])} a year to the cost of the new minimum. With this classification "
        f"{q['ccnl_below']} Italian salaries sit below the agreement today: on a real payroll that is a payroll "
        f"error to fix before any range work; here it shows that the synthetic salaries were generated without the "
        f"agreement.")
    add("")
    ex = z["ex"]
    add(f"**Executives.** Italy's {z['ex_n']} country heads are *dirigenti*, outside the CCNL Terziario: their agreement, "
        f"the {C.EXECUTIVE_AGREEMENT}, sets one minimum and no levels. The lowest of them earns {k(z['ex_low'])}, so nobody "
        f"is below it, and grade G starts {pct(st.loc[('IT', 'G'), 'min'] / ex.iloc[0]['annual'] - 1)} above it. What "
        f"binds is the renewal of November 2025: its rises go on actual pay, and an individual premium above the minimum "
        f"cannot absorb them.")
    add("")
    add(table(["From", "Minimum a year", "Below it, today's pay", "Rise, each", "Cost of the rises",
               "Merit budget of the same people"],
              [[t.date[:7], f"€{t.annual:,.0f}", t.below_today, f"€{t.rise:,.0f}" if t.rise else "in pay already",
                k(t.cost) if t.cost else "-", k(t.merit)] for t in ex.itertuples()], "lrrrrr"))
    add("")
    add(f"The rises take more than the whole merit budget of the grade in both years, and the plan in section 9 does not "
        f"net one against the other. The agreement's own funds (pension, insurance, health, training, welfare) cost the "
        f"employer {k(sum(C.EXECUTIVE_FUNDS.values()))} a year for each executive on top.")
    add("")
    lo = z["es_low"]
    add(f"**Spain.** Each role is placed at a level of the {C.AGREEMENTS['ES']} "
        f"([data/convenio_map.csv](../data/convenio_map.csv), a judgement) and its range compared with the 2026 table. The "
        f"agreement does not bind: the tightest role, {lo['role']}, has {pct(lo['headroom'])} of room. {z['es_below']} of "
        f"today's salaries sit below their level's minimum. An advert in Spain has to name the agreement as well as the pay.")
    add("")

    ps = q["ps"]
    add("## 9. Implementation over two pay reviews")
    add("")
    add(f"The ranges move with each country's labour cost growth at every review. Merit follows a matrix: higher "
        f"performance and lower position in the range get more, scaled so that the spend is exactly the country's "
        f"budget ({listing(f'{pct(C.MERIT_BUDGET[c], 1)} in {COUNTRY[c]}' for c in names)}, the January 2027 budget in "
        f"[workforce-cost-model]({C.WCM_REPO})). Pay that would pass the moved maximum takes its merit as a lump sum. "
        f"Anyone still below the minimum is lifted by {pct(C.CATCH_UP[0])} of the gap at the first review and the rest "
        f"at the second.")
    add("")
    add(table(["Entity", "Review", "Merit in base pay", "Lump sums", "Catch-up", "Total", "Share of payroll",
               "With on-costs", "Below after", "Above after"],
              [[names[t.country], t.review, m(t.merit, 2), m(t.lump_sums, 2), m(t.catch_up, 2), m(t.total, 2),
                pct(t.share_of_payroll, 1), m(t.total_loaded, 2), f"{t.below_after:,}", f"{t.above_after:,}"]
               for t in ps.itertuples()], "llrrrrrrrr"))
    add("")
    add(f"*A year of each review's increases, full-time pay times FTE. On-costs are workforce-cost-model's employer "
        f"rates below the contribution ceilings, an upper bound. After the second review nobody is below the minimum "
        f"and {q['above_end']:,} people are still above the maximum, on lump sums.*")
    add("")
    add("| Performance | Low in the range | Middle | High |")
    add("|---|---:|---:|---:|")
    for rating in sorted(C.MERIT_MATRIX, reverse=True):
        add(f"| {rating} | " + " | ".join(f"{v:.1f}×" for v in C.MERIT_MATRIX[rating]) + " |")
    add("")
    add(f"*Multiples of the country's merit budget, before the scale. Low: compa-ratio under {C.ZONE_LOW:.2f}; "
        f"high: over {C.ZONE_HIGH:.2f}. Illustrative: the client sets the matrix, and publishes it (Article 6).*")
    add("")

    add("## 10. How sure is the answer?")
    add("")
    add("Each assumption moved low and high in turn, the rest as set, and the whole model run again "
        "([reports/robustness.csv](robustness.csv)):")
    add("")
    add("![Robustness](figures/06_robustness.svg)")
    add("")
    add(table(["Assumption", "Setting", "Cost to minimum", "People below", "Pay above maximum", "Catch-up, two reviews",
               "Grades at 5%+ after"],
              [["As set", "", m(rob_base["to_min"], 2), f"{int(rob_base['below']):,}", m(rob_base["above_max"], 2),
                m(rob_base["catch_up"], 2), int(rob_base["grades_flagged"])]] +
              [[t.driver, t.label, m(t.to_min, 2), f"{int(t.below):,}", m(t.above_max, 2), m(t.catch_up, 2),
                int(t.grades_flagged)] for t in rob.iloc[1:].itertuples()], "llrrrrr"))
    add("")
    add("The large-employer premium moves the cost most, because it sets every country's market level: it is the first "
        "number a salary survey should replace. The merit budget and the catch-up pace change the path, not the "
        "destination; a smaller budget leaves more of the gender gap in place.")
    add("")

    add("## 11. Recommendations")
    add("")
    add("1. **Adopt one structure by grade.** Keep a family premium only where the company can document an objective, "
        "gender-neutral market reason, review it every year, and have counsel test it against national law.")
    add(f"2. **Close the gaps to the minimum over two pay reviews**, half at the first: {m(q['catch_up'], 2)} of "
        f"catch-up on top of the merit budget. Publish the merit matrix: it is what closes the gender gap the "
        f"minimum leaves, and Article 6 asks for it.")
    add("3. **Protect pay above the maximum, don't cut it.** Hold increases to lump sums until the range catches up, "
        "and say so in writing to the people affected.")
    add("4. **Decide Poland's positioning deliberately.** Paying above the local market can be a sound retention choice "
        "in Kraków; it should be a decision with a number, not the side-effect of a single scale.")
    add("5. **Publish ranges in every vacancy** in the countries that have transposed Article 5, and remove "
        "pay-history questions from applications and interviews.")
    add("6. **Price the jobs on a salary survey before implementing.** Eurostat gives reliable country levels by "
        "occupation, not level-by-level market rates, and the large-employer premium moves the cost more than any "
        "other assumption.")
    add(f"7. **Settle the commission and the executives' rises on purpose.** Document why Sales alone earns a premium, "
        f"write down whether the minimum counts it, and set aside {k(ex.iloc[1]['cost'])} in 2027 and "
        f"{k(ex.iloc[2]['cost'])} in 2028 for the executives' agreement.")
    add(f"8. **In Italy, start every role at the CCNL minimum of its level**, and fix the {q['ccnl_below']} salaries "
        f"below it first. Run a joint pay assessment for the {q['flag_plan']} grades still at "
        f"{pct(C.JPA_THRESHOLD)} or more after two reviews, unless an objective reason explains them.")
    add("")

    add("## 12. Method and limits")
    add("")
    add("- **Two engines, one answer.** Every figure is computed in pandas and again by live formulas in "
        "[the workbook](../deliverables/equal_value_pay_ranges.xlsx); its Reconciliation sheet checks each pair, and CI "
        "recalculates the workbook with LibreOffice.")
    add("- **Occupations, not jobs.** ISCO major groups are broad and earnings are means, which sit above medians. "
        "The market sets each country's level; it cannot price the step from team lead to manager.")
    add("- **Synthetic company.** Employees, salaries and current bands come from a synthetic organisation, whose "
        "country pay levels were set without reference to the market; the gap to the market is part of the case.")
    add("- **Collective agreements.** Italy is checked against the CCNL Terziario and the executives' agreement, Spain "
        "against the contact center agreement, on classifications that a labour lawyer should confirm. The adverts are "
        "wording to adapt. Full method in [docs/method.md](../docs/method.md).")
    add("- **Ranges are base pay.** Total pay is measured on top of them: the variable pay is the synthetic payroll's, the "
        "benefits are illustrative. Merit is driven by the HRIS performance rating, which carries whatever bias the "
        "ratings carry.")
    add("- **Extra monthly payments.** Eurostat counts them as bonuses. Italy's thirteenth and Spain's two are put back in "
        "base pay; Italy's fourteenth and Germany's customary thirteenth are not, so those two market levels lean low.")
    add("")
    (C.REPORTS / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return f


def main() -> None:
    write(model.run())
    import report_html
    report_html.build()
    print("report -> reports/report.md, reports/index.html, 8 figures")


if __name__ == "__main__":
    main()
