"""
The range builder's method, on any employer's payroll: the reference the browser tool (web/engine.js) is checked
against, case by case (tests/js/check_engine.mjs).

Each worker gets a grade from the job evaluation (points on the four criteria of Article 4, or a category column
already in the payroll). In each country, each grade gets one range:

- anchored on the employer's own pay: the midpoint is the geometric mean of full-time pay in the grade, as the
  worked example averages its bands, then at least MIN_PROGRESSION above the grade below; a grade with nobody in it
  gets no range;
- or anchored on the market: the midpoints of the worked example's structure, priced on Eurostat for large employers,
  where the country is one of its four.

The spread by grade sets minimum and maximum around the midpoint, as in model.structure. Every worker is placed
against the range: below the minimum, within, above the maximum; what lifting everyone to the minimum costs, women
and men apart; and for every role, the range to publish in a job advert, rounded outwards.
"""
import math

import config as C

GRADE_LETTERS = [g for _, g in C.GRADES]


def grade_for(points: float) -> str | None:
    hits = [g for floor, g in C.GRADES if points >= floor]
    return hits[-1] if hits else None


def grade_of_category(label: object) -> str | None:
    """'Cat C', 'C' or 'grade c' -> 'C', as the kit's tool writes its categories."""
    s = str(label or "").strip().upper()
    for prefix in ("CATEGORY", "CATEGORIA", "CAT", "GRADE", "GRADO"):
        if s.startswith(prefix):
            s = s[len(prefix):].strip(" .:-")
    return s if s in GRADE_LETTERS else None


def grades_from_grid(grid: list[dict]) -> dict:
    return {g["role"]: grade_for(sum(float(g[f]) * w for f, w in C.FACTOR_WEIGHTS.items())) for g in grid}


def structure(workers: list[dict], anchor: str, market: dict) -> dict:
    """{country: {grade: {min, mid, max, n, source}}}"""
    out = {}
    for c in sorted({w["country"] for w in workers}):
        rows, prev = {}, None
        use_market = anchor == "market" and c in market
        for g in GRADE_LETTERS:
            pay = [w["base_pay"] / w["fte"] for w in workers if w["country"] == c and w["grade"] == g]
            if use_market:
                mid = market[c][g]
            elif pay:
                mid = math.exp(sum(math.log(x) for x in pay) / len(pay))
                if prev is not None:
                    mid = max(mid, prev * (1 + C.MIN_PROGRESSION))
                prev = mid
            else:
                continue
            s = C.SPREAD[g]
            lo = mid * 2 / (2 + s)
            rows[g] = {"min": lo, "mid": mid, "max": lo * (1 + s), "n": len(pay),
                       "source": "market" if use_market else "own"}
        out[c] = rows
    return out


def place(workers: list[dict], st: dict) -> list[dict]:
    out = []
    for w in workers:
        r = st[w["country"]].get(w["grade"])
        fte_pay = w["base_pay"] / w["fte"]
        status = "below" if fte_pay < r["min"] else "above" if fte_pay > r["max"] else "within"
        out.append({"worker_id": w["worker_id"], "status": status, "compa": fte_pay / r["mid"],
                    "to_min": max(r["min"] - fte_pay, 0) * w["fte"], "above_max": max(fte_pay - r["max"], 0) * w["fte"]})
    return out


def _totals(pairs: list[tuple[dict, dict]]) -> dict:
    women = [(w, p) for w, p in pairs if w["gender"] == "F"]
    men = [(w, p) for w, p in pairs if w["gender"] == "M"]
    below = lambda xs: sum(1 for _, p in xs if p["status"] == "below")
    return {
        "workers": len(pairs), "women": len(women), "men": len(men),
        "below": below(pairs), "below_women": below(women), "below_men": below(men),
        "above": sum(1 for _, p in pairs if p["status"] == "above"),
        "to_min": sum(p["to_min"] for _, p in pairs), "to_min_women": sum(p["to_min"] for _, p in women),
        "above_max": sum(p["above_max"] for _, p in pairs),
        "compa": sum(p["compa"] for _, p in pairs) / len(pairs),
    }


def summary(workers: list[dict], placed: list[dict]) -> dict:
    return {c: _totals([(w, p) for w, p in zip(workers, placed) if w["country"] == c])
            for c in sorted({w["country"] for w in workers})}


def round_out(lo: float, hi: float, step: float) -> list[float]:
    return [math.floor(lo / step) * step, math.ceil(hi / step) * step]


def local_text(country: str, lo: float, hi: float) -> str | None:
    """The advertised range as the country's job market writes it (config.AD_LOCAL); None for other countries."""
    rule = C.AD_LOCAL.get(country)
    if rule is None:
        return None
    n = lambda x: f"{x:,.0f}".replace(",", rule["sep"])
    return f"{rule['prefix']}{n(lo)} – {n(hi)}{rule['suffix']}"


def adverts(workers: list[dict], st: dict) -> list[dict]:
    rows = []
    for c, grades in st.items():
        cur = C.CURRENCY.get(c, "EUR")
        roles = sorted({(w["role"], w["grade"]) for w in workers if w["country"] == c})
        for role, g in roles:
            r = grades[g]
            period = C.AD_PERIOD.get(c, "year")
            annual = round_out(r["min"], r["max"], C.AD_STEP.get(cur, C.AD_STEP["EUR"]))
            monthly = round_out(r["min"] / 12, r["max"] / 12, C.AD_MONTHLY_STEP)
            rows.append({"country": c, "role": role, "grade": g, "currency": cur, "period": period,
                         "annual": annual, "monthly": monthly,
                         "local": local_text(c, *(monthly if period == "month" else annual))})
    return rows


def run(workers: list[dict], grid: list[dict] | None, anchor: str, market: dict) -> dict:
    """workers: worker_id, country, role, gender (F, M or other), base_pay, fte and optionally category."""
    grades = grades_from_grid(grid) if grid else {}
    graded, unplaced = [], 0
    for w in workers:
        g = grades.get(w["role"]) if grid else grade_of_category(w.get("category"))
        if g is None or not w["base_pay"] > 0 or not w["fte"] > 0:
            unplaced += 1
            continue
        graded.append({**w, "grade": g})
    st = structure(graded, anchor, market)
    placed = place(graded, st)
    return {"structure": st, "placed": placed, "summary": summary(graded, placed), "adverts": adverts(graded, st),
            "unplaced": unplaced}
