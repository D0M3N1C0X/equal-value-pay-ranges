// The range builder's calculations, the same as src/own_ranges.py: tests/js/check_engine.mjs runs both on the same
// cases and fails at the first difference. Pure functions; the page (app.js) only moves data in and out.

export const letters = (cfg) => cfg.grades.map(([, g]) => g);

export function gradeFor(points, cfg) {
  let hit = null;
  for (const [floor, g] of cfg.grades) if (points >= floor) hit = g;
  return hit;
}

export const points = (scores, cfg) => cfg.factors.reduce((s, f) => s + Number(scores[f]) * cfg.weights[f], 0);

// "Cat C", "C" or "grade c" -> "C", as the kit's tool writes its categories
export function gradeOfCategory(label, cfg) {
  let s = String(label ?? "").trim().toUpperCase();
  for (const p of ["CATEGORY", "CATEGORIA", "CAT", "GRADE", "GRADO"]) {
    if (s.startsWith(p)) { s = s.slice(p.length).replace(/^[ .:-]+|[ .:-]+$/g, ""); break; }
  }
  return letters(cfg).includes(s) ? s : null;
}

export const gradesFromGrid = (grid, cfg) => new Map(grid.map((g) => [g.role, gradeFor(points(g, cfg), cfg)]));

const sorted = (xs) => [...new Set(xs)].sort();

export function structure(workers, anchor, cfg) {
  const out = {};
  for (const c of sorted(workers.map((w) => w.country))) {
    const rows = {};
    let prev = null;
    const useMarket = anchor === "market" && Object.hasOwn(cfg.market, c);
    for (const g of letters(cfg)) {
      const pay = workers.filter((w) => w.country === c && w.grade === g).map((w) => w.base_pay / w.fte);
      let mid;
      if (useMarket) mid = cfg.market[c][g];
      else if (pay.length) {
        mid = Math.exp(pay.reduce((s, x) => s + Math.log(x), 0) / pay.length);
        if (prev !== null) mid = Math.max(mid, prev * (1 + cfg.min_progression));
        prev = mid;
      } else continue;
      const s = cfg.spread[g], lo = (mid * 2) / (2 + s);
      rows[g] = { min: lo, mid, max: lo * (1 + s), n: pay.length, source: useMarket ? "market" : "own" };
    }
    out[c] = rows;
  }
  return out;
}

export function place(workers, st) {
  return workers.map((w) => {
    const r = st[w.country][w.grade], pay = w.base_pay / w.fte;
    const status = pay < r.min ? "below" : pay > r.max ? "above" : "within";
    return { worker_id: w.worker_id, status, compa: pay / r.mid,
      to_min: Math.max(r.min - pay, 0) * w.fte, above_max: Math.max(pay - r.max, 0) * w.fte };
  });
}

export function summary(workers, placed) {
  const out = {};
  for (const c of sorted(workers.map((w) => w.country))) {
    const pairs = workers.map((w, i) => [w, placed[i]]).filter(([w]) => w.country === c);
    const count = (f) => pairs.filter(([w, p]) => f(w, p)).length;
    const total = (k, f = () => true) => pairs.filter(([w, p]) => f(w, p)).reduce((s, [, p]) => s + p[k], 0);
    out[c] = {
      workers: pairs.length, women: count((w) => w.gender === "F"), men: count((w) => w.gender === "M"),
      below: count((w, p) => p.status === "below"),
      below_women: count((w, p) => p.status === "below" && w.gender === "F"),
      below_men: count((w, p) => p.status === "below" && w.gender === "M"),
      above: count((w, p) => p.status === "above"),
      to_min: total("to_min"), to_min_women: total("to_min", (w) => w.gender === "F"),
      above_max: total("above_max"),
      compa: pairs.reduce((s, [, p]) => s + p.compa, 0) / pairs.length,
    };
  }
  return out;
}

export const roundOut = (lo, hi, step) => [Math.floor(lo / step) * step, Math.ceil(hi / step) * step];

// The advertised range as the country's job market writes it (config.AD_LOCAL); null for other countries.
// Digits grouped by three by hand, not with toLocaleString, so the text is the same in every browser and in Python.
export function localText(c, lo, hi, cfg) {
  const rule = (cfg.ad_local || {})[c];
  if (!rule) return null;
  const n = (x) => String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g, rule.sep);
  return `${rule.prefix}${n(lo)} – ${n(hi)}${rule.suffix}`;
}

export function adverts(workers, st, cfg) {
  const rows = [];
  for (const c of Object.keys(st)) {
    const cur = cfg.currency[c] || "EUR";
    const roles = sorted(workers.filter((w) => w.country === c).map((w) => `${w.role}\u0000${w.grade}`));
    for (const key of roles) {
      const [role, g] = key.split("\u0000"), r = st[c][g];
      const period = cfg.ad_period[c] || "year";
      const annual = roundOut(r.min, r.max, cfg.ad_step[cur] || cfg.ad_step.EUR);
      const monthly = roundOut(r.min / 12, r.max / 12, cfg.ad_monthly_step);
      rows.push({ country: c, role, grade: g, currency: cur, period, annual, monthly,
        local: localText(c, ...(period === "month" ? monthly : annual), cfg) });
    }
  }
  return rows;
}

// workers: worker_id, country, role, gender (F, M or other), base_pay, fte and optionally category
export function run(workers, grid, anchor, cfg) {
  const grades = grid ? gradesFromGrid(grid, cfg) : null;
  const graded = [];
  let unplaced = 0;
  for (const w of workers) {
    const g = grid ? grades.get(w.role) ?? null : gradeOfCategory(w.category, cfg);
    if (g === null || !(w.base_pay > 0) || !(w.fte > 0)) { unplaced += 1; continue; }
    graded.push({ ...w, grade: g });
  }
  const st = structure(graded, anchor, cfg), placed = place(graded, st);
  return { structure: st, placed, summary: summary(graded, placed), adverts: adverts(graded, st, cfg), unplaced, graded };
}

const SEX = { F: ["f", "w", "female", "woman", "women", "donna", "femmina", "k", "kobieta", "frau", "weiblich", "mujer"],
  M: ["m", "male", "man", "men", "uomo", "maschio", "u", "mezczyzna", "mann", "mannlich", "hombre", "h"] };
// "F", "Donna", "kobieta" -> "F"; anything else is kept for the totals but not compared
export function sex(v) {
  const s = String(v ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[łŁ]/g, "l").trim().toLowerCase();
  return SEX.F.includes(s) ? "F" : SEX.M.includes(s) ? "M" : "X";
}

// "45.000,50" or "45,000.50" or 45000.5 -> 45000.5
export function number(v, decimalComma = false) {
  if (typeof v === "number") return v;
  let s = String(v ?? "").trim().replace(/[\s€$£]|zł|PLN|EUR/gi, "");
  if (!s) return NaN;
  s = decimalComma ? s.replace(/\./g, "").replace(",", ".") : s.replace(/,/g, "");
  return Number(s);
}
