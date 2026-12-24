// The payroll table in, workers out: the one place where the page reads a payroll. A table is what design/table.js
// returns (headers, rows, decimalComma); a mapping gives, for each field below, the header that holds it.
import { applyMapping, normalise } from "./design/table.js";
import { number, sex } from "./engine.js";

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
const COUNTRIES = { ita: "IT", italy: "IT", italia: "IT", pol: "PL", poland: "PL", polska: "PL", polonia: "PL", deu: "DE", germany: "DE",
  deutschland: "DE", germania: "DE", esp: "ES", spain: "ES", espana: "ES", spagna: "ES", gr: "EL", greece: "EL" };

export function countryCode(v) {
  const n = normalise(v);
  return COUNTRIES[n] || (n.length === 2 ? n.toUpperCase() : String(v ?? "").trim().toUpperCase());
}

// options: payments (1 for annual base pay, 12, 13 or 14 for monthly), fullTimeHours, country (where the file has none).
// Base pay is multiplied by the payments; the other amounts are the year's, as paid.
export function workersFrom(table, mapping, { payments = 1, fullTimeHours = 40, country = "" } = {}) {
  const num = (v) => number(v, table.decimalComma), fallback = String(country).trim().toUpperCase() || "IT";
  return applyMapping(table.rows, mapping).map((r) => {
    let fte = 1;
    if (mapping.fte) { fte = num(r.fte); if (fte > 1.5) fte /= 100; }
    else if (mapping.weekly_hours) fte = num(r.weekly_hours) / fullTimeHours;
    return { worker_id: String(r.worker_id ?? "").trim(), country: (mapping.country && countryCode(r.country)) || fallback,
      role: String(r.role ?? "").trim(), category: r.category, gender: sex(r.gender), base_pay: num(r.base_pay) * payments, fte,
      ...Object.fromEntries(AMOUNTS.map((k) => [k, mapping[k] ? num(r[k]) || 0 : 0])),
      agreement_level: mapping.agreement_level ? String(r.agreement_level ?? "").trim() : "" };
  });
}
