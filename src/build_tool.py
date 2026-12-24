"""
Writes what the range builder (web/) needs and the cases its JavaScript is checked against:

- web/inputs.json: the grades, weights, spreads and advert rules of config.py, and the worked example's market
  midpoints by country and grade, in local currency;
- web/sample_payroll.csv and web/sample_job_evaluation.csv: the worked example's employees and roles, in the
  columns the kit's browser tool reads, so the same two files run through steps 2 and 3;
- tests/fixtures/js_vectors.json: that sample and variants of it, each with the result own_ranges.py gives.
  tests/js/check_engine.mjs recomputes every case with web/engine.js and fails at the first difference.
"""
import json
import random

import pandas as pd

import config as C
import model
import own_ranges

WEB = C.ROOT / "web"
VECTORS = C.ROOT / "tests" / "fixtures" / "js_vectors.json"
SAMPLE_COLUMNS = ["worker_id", "country", "role", "gender", "fte", "base_pay", *own_ranges.PARTS, "agreement_level"]


def market(out: dict) -> dict:
    st = out["structure"]
    # Rounded to the cent: the last binary digits of the midpoints differ between CPUs, and the committed files must not.
    return {c: {r.grade: round(float(r.mid_local), 2) for r in st[st["country"] == c].itertuples(index=False)}
            for c in C.ENTITIES}


def agreements() -> dict:
    """The minimums the tool looks agreement levels up in: annual, full time, on the snapshot."""
    it = {t.level.upper(): round(t.now * C.CCNL_PAYMENTS, 2) for t in model.ccnl_minimums().itertuples(index=False)}
    es = {str(t.level): t.annual_2026 for t in pd.read_csv(C.CONVENIO).itertuples(index=False)}
    return {"IT": it, "ES": es}


def cfg(out: dict) -> dict:
    return {
        "grades": [[floor, g] for floor, g in C.GRADES], "factors": C.FACTORS, "weights": C.FACTOR_WEIGHTS,
        "spread": C.SPREAD, "min_progression": C.MIN_PROGRESSION,
        "ad_step": C.AD_STEP, "ad_monthly_step": C.AD_MONTHLY_STEP, "ad_period": C.AD_PERIOD,
        "ad_local": {c: {k: v for k, v in r.items() if k != "why"} for c, r in C.AD_LOCAL.items()},
        "currency": C.CURRENCY, "eur_pln": C.EUR_PLN, "entities": C.ENTITIES, "market": market(out),
        "parts": own_ranges.PARTS, "min_cell": C.MIN_CELL, "jpa": C.JPA_THRESHOLD, "agreements": agreements(),
        "ad_agreement": {c: {k: C.AD_PACKAGE[c][k] for k in ("agreement", "executive")} for c in agreements()},
        "market_note": f"Eurostat SES {C.MARKET_YEAR}, aged to {C.SNAPSHOT.isoformat()}, large employers",
    }


def sample(out: dict) -> list[dict]:
    e = out["employees"]
    pay = out["pay"].set_index("employee_id")
    levels = {"IT": out["ccnl"].set_index("role")["ccnl_level"], "ES": out["convenio"].set_index("role")["convenio_level"]}
    rows = []
    for r in e.itertuples(index=False):
        fx = C.EUR_PLN if C.CURRENCY[r.country] == "PLN" else 1.0
        role = f"{r.department} {r.job_level}"
        extra = {k: round(float(pay.at[r.employee_id, k]) * float(r.fte) * fx, 2) for k in own_ranges.PARTS}
        rows.append({"worker_id": r.employee_id, "country": r.country, "role": role,
                     "gender": r.gender, "fte": float(r.fte), "base_pay": round(float(r.salary) * float(r.fte) * fx, 2), **extra,
                     "agreement_level": str(levels[r.country][role]) if r.country in levels else ""})
    return rows


def grid() -> list[dict]:
    r = model.roles()
    return [{"role": x.role, **{f: int(getattr(x, f)) for f in C.FACTORS}} for x in r.itertuples(index=False)]


def _csv(rows: list[dict], columns: list[str]) -> str:
    return "\n".join([",".join(columns)] + [",".join(str(r[c]) for c in columns) for r in rows]) + "\n"


def write_inputs(out: dict) -> None:
    WEB.mkdir(exist_ok=True)
    (WEB / "inputs.json").write_text(json.dumps(cfg(out), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (WEB / "sample_payroll.csv").write_text(_csv(sample(out), SAMPLE_COLUMNS), encoding="utf-8")
    (WEB / "sample_job_evaluation.csv").write_text(_csv(grid(), ["role", *C.FACTORS]), encoding="utf-8")


def expected(workers: list[dict], g: list[dict] | None, anchor: str, mk: dict,
             tables: dict) -> dict:
    """The result to match; each worker's placement is checked through the totals it adds up to."""
    r = own_ranges.run(workers, g, anchor, mk, tables)
    del r["placed"]
    return r


def write_vectors(out: dict, n: int = 4, seed: int = 11) -> int:
    base, g, mk, tables = sample(out), grid(), market(out), agreements()
    rng = random.Random(seed)
    cases = []
    for anchor in ("own", "market"):
        cases.append({"rows": None, "patch": [], "grid": True, "anchor": anchor, **expected(base, g, anchor, mk, tables)})
    for k in range(n):
        rows = sorted(rng.sample(range(len(base)), rng.randint(60, 600)))
        x = [dict(base[i]) for i in rows]
        patch = []
        for _ in range(rng.randint(3, 12)):
            i = rng.randrange(len(x))
            col = rng.choice(["base_pay", "fte", "country", "bonus", "agreement_level", "agreement_min"])
            v = (rng.choice(["Livello 2", "Quadro", "dirigente", "99", ""]) if col == "agreement_level"
                 else rng.choice([0, 26000, 41000.5]) if col == "agreement_min"
                 else rng.choice([0, 1500.25]) if col == "bonus" else rng.choice([0.5, 0.8, 1.0]) if col == "fte" else rng.choice(["FR", "IT"]) if col == "country"
                 else round(x[i]["base_pay"] * rng.choice([0.6, 0.9, 1.4]), 2))
            x[i][col] = v
            patch.append([i, col, v])
        use_grid = k % 2 == 0
        if not use_grid:                   # a category column instead of the grid, as the kit writes it
            grades = own_ranges.grades_from_grid(g)
            for w in x:
                w["category"] = f"Cat {grades[w['role']]}"
        cases.append({"rows": rows, "patch": patch, "grid": use_grid, "anchor": "own" if k < 2 else "market",
                      **expected(x, g if use_grid else None, "own" if k < 2 else "market", mk, tables)})
    VECTORS.parent.mkdir(exist_ok=True)
    VECTORS.write_text(json.dumps({"cfg": cfg(out), "grid": g, "base": base, "cases": cases},
                                  ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return len(cases)


def main() -> None:
    out = model.run()
    write_inputs(out)
    print(f"range builder -> web/inputs.json; {write_vectors(out)} cases -> tests/fixtures/js_vectors.json")


if __name__ == "__main__":
    main()
