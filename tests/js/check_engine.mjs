// Recomputes every case in tests/fixtures/js_vectors.json with web/engine.js and fails at the first value that
// differs from src/own_ranges.py by more than a cent's rounding: the page and the method cannot drift apart.
import { readFileSync } from "node:fs";
import { run } from "../../web/engine.js";

const v = JSON.parse(readFileSync(new URL("../fixtures/js_vectors.json", import.meta.url), "utf-8"));
let checked = 0;
function same(a, b, path) {
  if (typeof a === "number" && typeof b === "number") {
    if (Math.abs(a - b) > 1e-6 * Math.max(1, Math.abs(b))) throw new Error(`${path}: ${a} != ${b}`);
    checked += 1; return;
  }
  if (Array.isArray(b)) {
    if (!Array.isArray(a) || a.length !== b.length) throw new Error(`${path}: length ${a?.length} != ${b.length}`);
    b.forEach((x, i) => same(a[i], x, `${path}[${i}]`)); return;
  }
  if (b && typeof b === "object") {
    const ka = Object.keys(a || {}).sort(), kb = Object.keys(b).sort();
    if (ka.join() !== kb.join()) throw new Error(`${path}: keys ${ka} != ${kb}`);
    kb.forEach((k) => same(a[k], b[k], `${path}.${k}`)); return;
  }
  if (a !== b) throw new Error(`${path}: ${a} != ${b}`);
  checked += 1;
}
v.cases.forEach((c, n) => {
  const rows = (c.rows ? c.rows.map((i) => ({ ...v.base[i] })) : v.base.map((r) => ({ ...r })));
  for (const [i, col, value] of c.patch) rows[i][col] = value;
  if (!c.grid) {
    const grade = run(v.base, v.grid, "own", v.cfg).graded.reduce((m, w) => m.set(w.role, w.grade), new Map());
    rows.forEach((w) => { w.category = `Cat ${grade.get(w.role)}`; });
  }
  const r = run(rows, c.grid ? v.grid : null, c.anchor, v.cfg);
  same({ structure: r.structure, summary: r.summary, adverts: r.adverts, agreement: r.agreement, pay: r.pay, unplaced: r.unplaced },
    { structure: c.structure, summary: c.summary, adverts: c.adverts, agreement: c.agreement, pay: c.pay, unplaced: c.unplaced }, `case ${n}`);
});
console.log(`${checked} of ${checked} values agree with own_ranges.py in ${v.cases.length} cases`);
