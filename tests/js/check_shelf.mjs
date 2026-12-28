// The staff list shared with the other HR tools (web/shelf/): what this page keeps, and the payroll it reads back.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { matchColumns, parseCsv } from "../../web/design/table.js";
import { run } from "../../web/engine.js";
import { PAYROLL_FIELDS, fromShelf, toShelf, workersFrom } from "../../web/payroll.js";
import { columns } from "../../web/shelf/shelf.js";

const read = (path) => readFileSync(new URL(path, import.meta.url), "utf-8");
const CFG = JSON.parse(read("../../web/inputs.json"));
const list = (text, mapping, answers = {}) => ({ name: "staff.csv", company: "", mapping, table: parseCsv(text),
  answers: { multiplier: 1, paid: false, country: "IT", pln: false, eurPln: 0, snapshot: "2026-06-30", ...answers } });
const workers = (p) => workersFrom(p.file, p.mapping, { payments: p.payments, country: p.country });
const KEYS = { employee_id: "id", country: "country", role: "job", gender: "sex", base_salary: "pay" };

// full-time pay becomes the pay of part-timers, euro becomes zloty in Poland, and who has left is not there
let p = fromShelf(list("id,country,job,sex,pay,fte,bonus,left\n1,IT,Agent,F,20000,0.5,100,\n2,PL,Agent,M,10000,1,50,\n3,IT,Agent,M,20000,1,0,2026-01-31\n",
  { ...KEYS, fte: "fte", bonus: "bonus", exit_date: "left" }, { eurPln: 4 }), CFG);
assert.deepEqual(workers(p).map((w) => [w.worker_id, w.base_pay, w.fte, w.bonus]), [["1", 10000, 0.5, 100], ["2", 40000, 1, 200]]);
assert.equal(p.converted, 4);

// pay already in zloty stays as it is; without a rate in the list, the page's own is used
p = fromShelf(list("id,job,sex,pay\n1,Agent,F,5000\n", { ...KEYS, country: undefined }, { country: "PL", pln: true, eurPln: 4, multiplier: 12 }), CFG);
assert.deepEqual([workers(p)[0].base_pay, workers(p)[0].country, p.converted], [60000, "PL", 0]);
p = fromShelf(list("id,country,job,sex,pay\n1,Poland,Agent,F,1000\n", KEYS), CFG);
assert.ok(CFG.eur_pln > 1);
assert.equal(workers(p)[0].base_pay, 1000 * CFG.eur_pln);

// every column is read on its own, and M beside H is a woman (mujer, hombre)
const odd = parseCsv("id;pais;puesto;sexo;pay;fte;bonus\n1;Espa\u00f1a;A;M;45.000,50;0.8;1539.70\n2;Grecia;A;H;30.000;1.000;n/a\n");
assert.deepEqual(workersFrom(odd, { worker_id: "id", country: "pais", role: "puesto", gender: "sexo", base_pay: "pay", fte: "fte", bonus: "bonus" })
  .map((w) => [w.country, w.gender, w.base_pay, w.fte, w.bonus]), [["ES", "F", 45000.5, 0.8, 1539.7], ["EL", "M", 30000, 1, 0]]);

// full-time pay with weekly hours and no share is not divided by the hours a second time
p = fromShelf(list("id,country,job,sex,pay,hours\n1,IT,Agent,F,20000,20\n", { ...KEYS, weekly_hours: "hours" }), CFG);
assert.deepEqual([p.mapping.weekly_hours, workers(p)[0].fte], ["", 1]);

// a level is a grade only when it is written as one
p = fromShelf(list("id,country,job,sex,pay,level\n1,IT,Agent,F,20000,L2\n", { ...KEYS, level: "level" }), CFG);
assert.equal(p.mapping.category, "");
p = fromShelf(list("id,country,job,sex,pay,grade\n1,IT,Agent,F,20000,Grade C\n", { ...KEYS, level: "grade" }), CFG);
assert.equal(p.mapping.category, "grade");

// there and back, the sample payroll gives the same ranges
const table = parseCsv(read("../../web/sample_payroll.csv")), mapping = matchColumns(table.headers, PAYROLL_FIELDS).mapping;
const kept = toShelf({ name: "sample.csv", ...table }, mapping, { country: "IT", rate: CFG.eur_pln }), cols = columns(kept.table, kept.mapping, kept.extra);
assert.deepEqual(cols.filter((c) => !c.keep).map((c) => c.header), [], "every column this page reads is kept");
p = fromShelf({ ...kept, company: "", mapping: Object.fromEntries(cols.filter((c) => c.key).map((c) => [c.key, c.header])), answers: { ...kept.answers, snapshot: "2026-06-30" } }, CFG);
assert.deepEqual(Object.fromEntries(Object.entries(p.mapping).filter(([, h]) => h)), Object.fromEntries(Object.entries(mapping).filter(([, h]) => h)));
const grid = parseCsv(read("../../web/sample_job_evaluation.csv")).rows.map((r) => ({ role: r.role, ...Object.fromEntries(CFG.factors.map((f) => [f, Number(r[f])])) }));
const before = run(workersFrom(table, mapping), grid, "own", CFG), after = run(workers(p), grid, "own", CFG);
assert.ok(before.graded.length > 3000);
assert.deepEqual([after.structure, after.summary, after.pay, after.unplaced], [before.structure, before.summary, before.pay, before.unplaced]);
console.log("The shared staff list: all checks passed");
