// The payroll table in, workers out: the one place where the page reads a payroll. A table is what design/table.js
// returns (headers, rows, decimalComma); a mapping gives, for each field below, the header that holds it.
import { matchColumns } from "./design/table.js";
import { country, genders, number, numbers } from "./design/values.js";
import { gradeOfCategory } from "./engine.js";
import { columns, isPolish, view } from "./shelf/shelf.js";

// The columns, with the names exports often use for them (as in the kit's tool). `extra` ones are shown apart.
export const PAYROLL_FIELDS = [
  ["worker_id", true, ["employee_id", "pseudonymous worker id", "pseudonymous id", "worker pseudonym", "employee pseudonym", "id pseudonimo", "codice pseudonimo", "matricola"]],
  ["country", false, ["paese", "nazione", "country code", "kraj", "land", "pais"]],
  ["role", false, ["job title", "job", "position", "ruolo", "mansione", "posizione", "qualifica", "stanowisko", "rolle", "puesto"]],
  ["category", false, ["category of workers", "job grade", "pay grade", "grade", "band", "categoria", "grado", "kategoria", "entgeltgruppe"]],
  ["gender", true, ["sex", "sesso", "genere", "plec", "geschlecht", "sexo", "gender code"]],
  ["base_pay", true, ["base salary", "annual base pay", "annual base salary", "salary", "ral", "retribuzione base", "stipendio base", "retribuzione annua lorda", "grundgehalt", "gehalt", "salario base", "salario", "sueldo", "wynagrodzenie zasadnicze", "pensja"]],
  ["fte", false, ["full time equivalent", "fte %", "part time", "percentuale part time", "etat", "arbeitszeitanteil"]],
  ["weekly_hours", false, ["hours per week", "contractual weekly hours", "weekly working hours", "average weekly hours", "ore settimanali", "orario settimanale", "wochenstunden", "horas semanales", "wymiar godzin"]],
  ["bonus", false, ["annual bonus", "variable pay", "mbo", "premio", "premio di risultato", "premi", "premia", "pramie", "boni"], true],
  ["commission", false, ["commissions", "sales commission", "provvigioni", "provvigione", "prowizja", "provision", "comision", "comisiones"], true],
  ["shift_allowance", false, ["shift pay", "indennita di turno", "indennita turno", "dodatek zmianowy", "schichtzulage", "plus turnicidad", "plus de turno"], true],
  ["car_allowance", false, ["car", "indennita auto", "dodatek samochodowy", "kfz zulage", "complemento de coche"], true],
  ["benefits", false, ["benefits in kind", "benefit", "fringe benefit", "fringe benefits", "benefit in natura", "swiadczenia", "sachbezuge", "retribucion en especie"], true],
  ["agreement_level", false, ["collective agreement level", "ccnl level", "livello", "livello ccnl", "livello contrattuale", "nivel", "nivel de convenio"], true],
  ["agreement_min", false, ["agreement minimum", "collective agreement minimum", "minimo contrattuale", "minimo tabellare annuo", "salario de convenio"], true],
].map(([key, required, aliases, extra = false]) => ({ key, required, aliases, extra }));

const AMOUNTS = ["bonus", "commission", "shift_allowance", "car_allowance", "benefits", "agreement_min"];

// Eurostat, and so the pay limits here, writes Greece as EL.
export const countryCode = (v) => { const c = country(v).toUpperCase(); return c === "GR" ? "EL" : c; };

// options: payments (1 for annual base pay, 12, 13 or 14 for monthly), fullTimeHours, country (where the file has none).
// Base pay is multiplied by the payments; the other amounts are the year's, as paid.
export function workersFrom(table, mapping, { payments = 1, fullTimeHours = 40, country: usual = "" } = {}) {
  const fallback = String(usual).trim().toUpperCase() || "IT", column = (k) => table.rows.map((r) => r[mapping[k]]);
  const figure = Object.fromEntries(["base_pay", "fte", "weekly_hours", ...AMOUNTS].filter((k) => mapping[k]).map((k) => [k, numbers(column(k), table.decimalComma)]));
  const sex = genders(column("gender")), text = (r, k) => (mapping[k] ? String(r[mapping[k]] ?? "").trim() : "");
  return table.rows.map((r) => {
    const num = (k) => figure[k]?.(r[mapping[k]]) ?? NaN;
    let fte = 1;
    if (mapping.fte) { fte = num("fte"); if (fte > 1.5) fte /= 100; }
    else if (mapping.weekly_hours) fte = num("weekly_hours") / fullTimeHours;
    return { worker_id: text(r, "worker_id"), country: countryCode(text(r, "country")) || fallback,
      role: text(r, "role"), category: r[mapping.category], gender: sex(r[mapping.gender]) ?? "X", base_pay: num("base_pay") * payments, fte,
      ...Object.fromEntries(AMOUNTS.map((k) => [k, num(k) || 0])), agreement_level: text(r, "agreement_level") };
  });
}

// ---- the staff list shared by the HR tools (shelf/) --------------------------------------------------------------------
// The same column under its name there. Here pay is what is paid, in the currency of each country.
const SHARED = { worker_id: "employee_id", country: "country", role: "role", gender: "gender", base_pay: "base_salary", fte: "fte",
  weekly_hours: "weekly_hours", bonus: "bonus" };
const anyPolish = (table, header, country) => (header ? table.rows.some((r) => isPolish(r[header])) : isPolish(country));

// The payroll open here, as the shelf keeps it. rate: zloty for one euro.
export function toShelf(file, mapping, { payments = 1, country = "", rate = 0 } = {}) {
  const m = Object.fromEntries(Object.entries(SHARED).map(([k, s]) => [s, mapping[k] || ""]).filter(([s, h]) => h || !["role", "country", "bonus"].includes(s)));
  if (mapping.category && !columns(file, m).find((c) => c.header === mapping.category)?.key) m.category = mapping.category;
  return { table: file, name: file.name, mapping: m, extra: PAYROLL_FIELDS.filter((f) => f.extra && mapping[f.key]).map((f) => mapping[f.key]),
    answers: { multiplier: payments, paid: true, country, pln: anyPolish(file, mapping.country, country), eurPln: rate } };
}

// A list from the shelf, as a payroll: { file, mapping, payments, country, converted }. Full-time pay becomes what
// part-timers are paid, and Polish pay written in euro becomes zloty (converted is then the rate used).
export function fromShelf(list, cfg) {
  const v = view(list, { keys: [...Object.values(SHARED), "category", "level", "other_costs"], paid: true }), m = v.mapping, a = v.answers;
  const mapping = Object.fromEntries(Object.entries(SHARED).map(([k, s]) => [k, m[s] || ""])), taken = new Set(Object.values(mapping));
  // the columns only this tool knows are recognised by their header, as in a file
  for (const [k, h] of Object.entries(matchColumns(v.table.headers, PAYROLL_FIELDS).mapping)) if (!(k in SHARED) && k !== "category" && !taken.has(h)) mapping[k] = h;
  // a level counts as a grade only when it is written as one, A to G: any other needs the role grid
  mapping.category = [m.category, m.level].find((h) => h && v.table.rows.some((r) => gradeOfCategory(r[h], cfg))) || "";
  // full-time pay with hours and no share: dividing by the hours would raise it twice
  if (!mapping.fte && !a.paid) mapping.weekly_hours = "";
  let rows = v.table.rows, converted = 0;
  if (!a.pln && anyPolish(v.table, mapping.country, a.country)) {
    converted = a.eurPln > 0 ? a.eurPln : cfg.eur_pln;
    const money = new Set([mapping.base_pay, ...AMOUNTS.map((k) => mapping[k])].filter(Boolean));
    rows = rows.map((r) => (isPolish(mapping.country ? r[mapping.country] : a.country)
      ? { ...r, ...Object.fromEntries([...money].map((h) => [h, number(r[h], v.table.decimalComma)]).filter(([, x]) => typeof x === "number").map(([h, x]) => [h, Math.round(x * converted * 100) / 100])) } : r));
  }
  return { file: { name: v.name, ...v.table, rows }, mapping, payments: a.multiplier, country: a.country, converted };
}
