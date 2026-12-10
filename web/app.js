// The range builder's page: payroll and role grid in, columns matched, ranges built, shown and downloaded.
// The calculations are in engine.js, checked against src/own_ranges.py on every change; this file only moves data
// between the user and them. Files are read in the page and never uploaded.
import { run, sex, number } from "./engine.js";
import { createI18n } from "./design/i18n.js";
import { readTable, parseCsv, matchColumns, applyMapping, download, normalise } from "./design/table.js";
import { writeXlsx } from "./design/xlsx.js";

const CFG = await fetch("./inputs.json").then((r) => r.json());

const UI = {
  en: {
    brand: "Equal-value pay ranges", eyebrow: "EU Pay Transparency Directive · Articles 4, 5 and 6",
    title: "Build pay ranges of equal value on your own payroll",
    lead: "One range per grade and country, who is paid below the minimum and what bringing them up costs, women and men apart, and the range to publish in each job advert.",
    privacy: "Use pseudonymous worker IDs. The files are read in this page and never uploaded; nothing is kept after you close it except the language. The Excel download is confidential company data.",
    pathTitle: "Pay transparency, step by step", pathHow: "how the steps fit",
    pathStep1: "What to expect", pathStep2: "Measure your gap", pathStep3: "Set fair ranges", pathStep4: "Report and explain",
    step1: "The files", step1sub: "The same two files as the pay gap assessment: a payroll export, and the role grid it lets you download.",
    dropPaghe: "Payroll extract", dropPagheSub: "Required · one row per worker with base pay",
    dropGriglia: "Role grid", dropGrigliaSub: "Roles scored 1–5 on skills, effort, responsibility and working conditions. Optional if the payroll has a category column.",
    esempio: "Try it with the sample employer", modelli: "Sample files:", modelloPaghe: "payroll", modelloGriglia: "role grid", fareGriglia: "score the roles in step 2",
    step2: "Columns and settings", colonneSub: "{n} rows read from {f}. Check how each column was matched.",
    paese: "Country, if the file has none", paeseSub: "Two-letter code, such as IT or PL.",
    periodo: "Base pay in the file is", pAnnuale: "Annual", p12: "Monthly, 12 payments", p13: "Monthly, 13 payments", p14: "Monthly, 14 payments",
    ore: "Full-time weekly hours", oreSub: "Turns weekly hours into a full-time share.",
    ancora: "Where the midpoints come from", ancoraOwn: "Your own pay",
    ancoraOwnSub: "The average full-time pay of each grade in each country, at least 8% above the grade below: the structure your payroll already implies, with the family premiums averaged out.",
    ancoraMarket: "The market, for Italy, Poland, Germany and Spain",
    ancoraMarketSub: "The midpoints of the worked example, priced on what large employers pay for the same occupations (Eurostat). Other countries fall back on your own pay.",
    valutaNota: "Pay is read in each country's currency: złoty for Poland, euro elsewhere.",
    esegui: "Build the ranges", pulisci: "Clear the files", entitaLabel: "Country",
    f_worker_id: "Worker ID", f_country: "Country", f_role: "Role", f_gender: "Gender", f_base_pay: "Base pay",
    f_fte: "Full-time share (FTE)", f_weekly_hours: "Weekly hours", f_category: "Category or grade",
    nonUsata: "— not in the file —", richiesto: "required", ruoloOCategoria: "a role with a grid, or a category",
    eVuoto: "The file has no rows.", eGriglia: "The role grid needs a role column and the four scores.",
    eNessuno: "No worker could be placed in a grade: check the role names against the grid, or the category column.",
    avviso: "{n} workers left out: no grade (a role missing from the grid or an unknown category), or no pay or hours.",
    kLavoratori: "Workers placed", kSotto: "Below the new minimum", kCosto: "Cost to the minimum, a year", kSopra: "Above the new maximum",
    kSottoNota: "{d} of women, {u} of men", kCostoNota: "{p} of it for women", kSopraNota: "{x} a year above: protected, not cut",
    gradi: "One range per grade",
    gradiSub: "{c}: grades come from the job evaluation, so roles of equal value share a range whatever their family.",
    hGrado: "Grade", hLavoratori: "Workers", hMin: "Minimum", hMid: "Midpoint", hMax: "Maximum", hFonte: "Midpoint from", hRange: "Range",
    fOwn: "own pay", fMarket: "market",
    annunci: "The range to publish, role by role",
    annunciSub: "Article 5: the starting pay or its range goes to applicants before the interview, typically in the advert. Ranges are full-time base pay, rounded outwards so the published range always contains the real one.",
    hRuolo: "Role", hPubblica: "To publish", hLocale: "As the local market writes it", hFrase: "", copia: "Copy the advert sentence", copiato: "Copied: {r}", copiaNo: "Select the text to copy it",
    frase: "Pay: {cur} {lo}–{hi} gross per {per} for a full-time role. The range is set by the role's grade in our gender-neutral job evaluation; the starting point depends on relevant experience.",
    year: "year", month: "month",
    scarica: "Download in Excel",
    dopo: "Then: report and explain",
    dopoSub: "The cost to the new minimum is one of the remedies a flagged category can take. Record it in the justification register, and file the reporting items from the pay gap assessment.",
    dopoVai: "Step 4: report and explain",
    footer: "The same method as src/own_ranges.py in the repository, checked against it on every change. An illustration, not legal or pay advice.",
    rapporto: "Worked example", metodo: "Method", codice: "Code",
    x_gradi: "Ranges", x_annunci: "Adverts", x_sintesi: "Summary", x_lavoratori: "Workers",
    xPaese: "Country", xValuta: "Currency", xPeriodo: "Period", xStato: "Status", xCompa: "Compa-ratio", xAlMin: "To minimum", xSopraMax: "Above maximum",
    xDonne: "Women", xUomini: "Men", xSottoD: "Women below minimum", xSottoU: "Men below minimum", xCostoD: "Cost to minimum, women",
    sBelow: "below", sWithin: "within", sAbove: "above",
  },
  it: {
    brand: "Fasce retributive di pari valore", eyebrow: "Direttiva UE sulla trasparenza retributiva · articoli 4, 5 e 6",
    title: "Costruisci fasce retributive di pari valore sulle tue paghe",
    lead: "Una fascia per grado e paese, chi è pagato sotto il minimo e quanto costa portarlo su, donne e uomini separati, e la fascia da pubblicare in ogni annuncio.",
    privacy: "Usa codici lavoratore pseudonimi. I file vengono letti in questa pagina e mai caricati; alla chiusura non resta nulla tranne la lingua. Il file Excel scaricato è un dato aziendale riservato.",
    pathTitle: "Trasparenza retributiva, passo per passo", pathHow: "come si collegano i passi",
    pathStep1: "Cosa aspettarsi", pathStep2: "Misura il tuo divario", pathStep3: "Fasce di pari valore", pathStep4: "Comunica e spiega",
    step1: "I file", step1sub: "Gli stessi due file della verifica del divario: un export paghe e la griglia dei ruoli che ti fa scaricare.",
    dropPaghe: "Export paghe", dropPagheSub: "Obbligatorio · una riga per lavoratore con la retribuzione base",
    dropGriglia: "Griglia dei ruoli", dropGrigliaSub: "Ruoli valutati da 1 a 5 su competenze, impegno, responsabilità e condizioni di lavoro. Facoltativa se le paghe hanno una colonna di categoria.",
    esempio: "Prova con il datore di lavoro di esempio", modelli: "File di esempio:", modelloPaghe: "paghe", modelloGriglia: "griglia dei ruoli", fareGriglia: "valuta i ruoli al passo 2",
    step2: "Colonne e impostazioni", colonneSub: "{n} righe lette da {f}. Controlla come è stata abbinata ogni colonna.",
    paese: "Paese, se il file non lo indica", paeseSub: "Codice di due lettere, come IT o PL.",
    periodo: "La retribuzione base nel file è", pAnnuale: "Annua", p12: "Mensile, 12 mensilità", p13: "Mensile, 13 mensilità", p14: "Mensile, 14 mensilità",
    ore: "Ore settimanali a tempo pieno", oreSub: "Trasforma le ore settimanali in quota di tempo pieno.",
    ancora: "Da dove vengono i punti medi", ancoraOwn: "Le tue paghe",
    ancoraOwnSub: "La retribuzione media a tempo pieno di ogni grado in ogni paese, almeno l'8% sopra il grado inferiore: la struttura che le tue paghe già contengono, senza i premi di famiglia professionale.",
    ancoraMarket: "Il mercato, per Italia, Polonia, Germania e Spagna",
    ancoraMarketSub: "I punti medi dell'esempio svolto, calcolati su quanto pagano le grandi imprese per le stesse professioni (Eurostat). Gli altri paesi usano le tue paghe.",
    valutaNota: "Le paghe si leggono nella valuta di ogni paese: złoty per la Polonia, euro altrove.",
    esegui: "Costruisci le fasce", pulisci: "Svuota i file", entitaLabel: "Paese",
    f_worker_id: "Codice lavoratore", f_country: "Paese", f_role: "Ruolo", f_gender: "Genere", f_base_pay: "Retribuzione base",
    f_fte: "Quota di tempo pieno (FTE)", f_weekly_hours: "Ore settimanali", f_category: "Categoria o grado",
    nonUsata: "— non presente —", richiesto: "obbligatoria", ruoloOCategoria: "un ruolo con la griglia, o una categoria",
    eVuoto: "Il file non ha righe.", eGriglia: "La griglia dei ruoli richiede una colonna ruolo e i quattro punteggi.",
    eNessuno: "Nessun lavoratore ha un grado: controlla i nomi dei ruoli nella griglia, o la colonna di categoria.",
    avviso: "{n} lavoratori esclusi: senza grado (ruolo assente dalla griglia o categoria sconosciuta), o senza paga o ore.",
    kLavoratori: "Lavoratori collocati", kSotto: "Sotto il nuovo minimo", kCosto: "Costo per arrivare al minimo, annuo", kSopra: "Sopra il nuovo massimo",
    kSottoNota: "{d} delle donne, {u} degli uomini", kCostoNota: "{p} per le donne", kSopraNota: "{x} annui sopra: tutelati, non tagliati",
    gradi: "Una fascia per grado",
    gradiSub: "{c}: i gradi vengono dalla valutazione delle posizioni, quindi i ruoli di pari valore hanno la stessa fascia, qualunque sia la famiglia.",
    hGrado: "Grado", hLavoratori: "Lavoratori", hMin: "Minimo", hMid: "Punto medio", hMax: "Massimo", hFonte: "Punto medio da", hRange: "Fascia",
    fOwn: "paghe proprie", fMarket: "mercato",
    annunci: "La fascia da pubblicare, ruolo per ruolo",
    annunciSub: "Articolo 5: la retribuzione iniziale o la sua fascia va comunicata ai candidati prima del colloquio, di norma nell'annuncio. Le fasce sono retribuzione base a tempo pieno, arrotondate verso l'esterno perché la fascia pubblicata contenga sempre quella reale.",
    hRuolo: "Ruolo", hPubblica: "Da pubblicare", hLocale: "Come lo scrive il mercato locale", hFrase: "", copia: "Copia la frase per l'annuncio", copiato: "Copiata: {r}", copiaNo: "Seleziona il testo per copiarlo",
    frase: "Retribuzione: {lo}–{hi} {cur} lordi {per} per un ruolo a tempo pieno. La fascia dipende dal grado del ruolo nella nostra valutazione delle posizioni neutra rispetto al genere; il punto di partenza dipende dall'esperienza pertinente.",
    year: "annui", month: "mensili",
    scarica: "Scarica in Excel",
    dopo: "Poi: comunica e spiega",
    dopoSub: "Il costo per arrivare al nuovo minimo è uno dei rimedi possibili per una categoria segnalata. Registralo nel registro delle giustificazioni e trasmetti gli indicatori della verifica del divario.",
    dopoVai: "Passo 4: comunica e spiega",
    footer: "Lo stesso metodo di src/own_ranges.py nel repository, confrontato a ogni modifica. Un esempio, non una consulenza legale o retributiva.",
    rapporto: "Esempio svolto", metodo: "Metodo", codice: "Codice",
    x_gradi: "Fasce", x_annunci: "Annunci", x_sintesi: "Sintesi", x_lavoratori: "Lavoratori",
    xPaese: "Paese", xValuta: "Valuta", xPeriodo: "Periodo", xStato: "Posizione", xCompa: "Compa-ratio", xAlMin: "Al minimo", xSopraMax: "Sopra il massimo",
    xDonne: "Donne", xUomini: "Uomini", xSottoD: "Donne sotto il minimo", xSottoU: "Uomini sotto il minimo", xCostoD: "Costo al minimo, donne",
    sBelow: "sotto", sWithin: "dentro", sAbove: "sopra",
  },
};

// The payroll columns, with the names exports often use for them (as in the kit's tool).
const CAMPI = [
  ["worker_id", true, ["employee_id", "pseudonymous worker id", "pseudonymous id", "worker pseudonym", "employee pseudonym", "id pseudonimo", "codice pseudonimo", "matricola"]],
  ["country", false, ["paese", "nazione", "country code", "kraj", "land", "pais"]],
  ["role", false, ["job title", "job", "position", "ruolo", "mansione", "posizione", "qualifica", "stanowisko", "rolle", "puesto"]],
  ["category", false, ["category of workers", "job grade", "pay grade", "grade", "band", "categoria", "grado", "kategoria", "entgeltgruppe"]],
  ["gender", true, ["sex", "sesso", "genere", "plec", "geschlecht", "sexo", "gender code"]],
  ["base_pay", true, ["base salary", "annual base pay", "annual base salary", "salary", "ral", "retribuzione base", "stipendio base", "retribuzione annua lorda", "grundgehalt", "gehalt", "salario base", "salario", "sueldo", "wynagrodzenie zasadnicze", "pensja"]],
  ["fte", false, ["full time equivalent", "fte %", "part time", "percentuale part time", "etat", "arbeitszeitanteil"]],
  ["weekly_hours", false, ["hours per week", "contractual weekly hours", "weekly working hours", "average weekly hours", "ore settimanali", "orario settimanale", "wochenstunden", "horas semanales", "wymiar godzin"]],
].map(([key, required, aliases]) => ({ key, required, aliases }));
const GRIGLIA = [["role", true, ["ruolo", "mansione", "job title", "position"]], ["skills", true, ["competenze", "skill"]],
  ["effort", true, ["impegno", "sforzo"]], ["responsibility", true, ["responsabilita", "responsibilities"]],
  ["working_conditions", true, ["condizioni di lavoro", "conditions", "condizioni"]]].map(([key, required, aliases]) => ({ key, required, aliases }));
const PERIODI = { pAnnuale: 1, p12: 12, p13: 13, p14: 14 };
const PAESI = { ita: "IT", italy: "IT", italia: "IT", pol: "PL", poland: "PL", polska: "PL", polonia: "PL", deu: "DE", germany: "DE",
  deutschland: "DE", germania: "DE", esp: "ES", spain: "ES", espana: "ES", spagna: "ES", gr: "EL", greece: "EL" };

const i18n = createI18n(UI, "en");
const t = i18n.t;
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const files = { paghe: null, griglia: null };
let mapping = {}, risultato = null, entita = null;

const valuta = (c) => CFG.currency[c] || "EUR";
const soldi = (x, c) => new Intl.NumberFormat(i18n.lang === "it" ? "it-IT" : "en-GB", { style: "currency", currency: valuta(c), maximumFractionDigits: 0 }).format(x);
const intero = (x) => i18n.number(Math.round(x));
const pct = (x) => (Number.isFinite(x) ? i18n.percent(x, 0) : "–");
const paese = (v) => { const n = normalise(v); return PAESI[n] || (n.length === 2 ? n.toUpperCase() : String(v ?? "").trim().toUpperCase()) || $("paese").value.trim().toUpperCase() || "IT"; };

function messaggio(text) { const m = $("errore"); m.textContent = text || ""; m.className = `s-msg is-error${text ? " is-shown" : ""}`; }
function opzioni() {
  const q = $("periodo").value || "pAnnuale";
  $("periodo").innerHTML = Object.keys(PERIODI).map((k) => `<option value="${k}" ${k === q ? "selected" : ""}>${esc(t(k))}</option>`).join("");
}

async function prendiFile(slot, file) {
  try {
    const table = await readTable(file, { fields: slot === "paghe" ? CAMPI : GRIGLIA });
    if (!table.rows.length) throw new Error(t("eVuoto"));
    if (slot === "griglia" && matchColumns(table.headers, GRIGLIA).missing.length) throw new Error(t("eGriglia"));
    files[slot] = { name: file.name, ...table };
    $(`nome-${slot}`).textContent = file.name;
    $(`drop-${slot}`).classList.add("is-done");
    messaggio("");
    if (slot === "paghe") mapping = matchColumns(table.headers, CAMPI).mapping;
    risultato = null; $("risultati").style.display = "none";
    disegnaMappa(); pronto();
  } catch (e) { messaggio(e.message); }
}
for (const slot of ["paghe", "griglia"]) {
  const input = $(`file-${slot}`), drop = $(`drop-${slot}`);
  input.addEventListener("change", () => input.files[0] && prendiFile(slot, input.files[0]));
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("is-over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("is-over"));
  drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("is-over"); if (e.dataTransfer.files[0]) prendiFile(slot, e.dataTransfer.files[0]); });
}

function disegnaMappa() {
  const f = files.paghe;
  $("passo-colonne").style.display = f ? "block" : "none";
  if (!f) return;
  $("colonne-sub").textContent = t("colonneSub", { n: i18n.number(f.rows.length), f: f.name });
  $("mappa").innerHTML = CAMPI.map((c) => `<div class="s-map-row${c.required && !mapping[c.key] ? " is-missing" : ""}">
      <label class="need" for="m-${c.key}">${esc(t(`f_${c.key}`))}${c.required ? `<small>${esc(t("richiesto"))}</small>` : c.key === "role" || c.key === "category" ? `<small>${esc(t("ruoloOCategoria"))}</small>` : ""}</label>
      <select class="s-select" id="m-${c.key}" data-k="${c.key}"><option value="">${esc(t("nonUsata"))}</option>${f.headers.map((h) => `<option ${mapping[c.key] === h ? "selected" : ""}>${esc(h)}</option>`).join("")}</select></div>`).join("");
  $("mappa").querySelectorAll("select").forEach((s) => s.addEventListener("change", () => { mapping[s.dataset.k] = s.value; disegnaMappa(); pronto(); }));
  $("campo-paese").style.display = mapping.country ? "none" : "";
  $("campo-ore").style.display = mapping.weekly_hours && !mapping.fte ? "" : "none";
}

function pronto() {
  const f = files.paghe;
  $("esegui").disabled = !(f && CAMPI.every((c) => !c.required || mapping[c.key]) && ((mapping.role && files.griglia) || mapping.category));
}

function lavoratori() {
  const f = files.paghe, factor = PERIODI[$("periodo").value] || 1, ft = Number($("ore").value) || 40;
  return applyMapping(f.rows, mapping).map((r) => {
    let fte = 1;
    if (mapping.fte) { fte = number(r.fte, f.decimalComma); if (fte > 1.5) fte /= 100; }
    else if (mapping.weekly_hours) fte = number(r.weekly_hours, f.decimalComma) / ft;
    return { worker_id: String(r.worker_id ?? "").trim(), country: mapping.country ? paese(r.country) : paese(""),
      role: String(r.role ?? "").trim(), category: r.category, gender: sex(r.gender),
      base_pay: number(r.base_pay, f.decimalComma) * factor, fte };
  });
}
function griglia() {
  if (!files.griglia || !mapping.role) return null;
  const g = files.griglia, m = matchColumns(g.headers, GRIGLIA).mapping;
  return applyMapping(g.rows, m).map((r) => ({ role: String(r.role ?? "").trim(),
    ...Object.fromEntries(CFG.factors.map((k) => [k, number(r[k], g.decimalComma)])) }))
    .filter((r) => r.role && CFG.factors.every((k) => r[k] >= 1 && r[k] <= 5));
}

$("esegui").addEventListener("click", () => {
  const w = lavoratori(), g = griglia();
  const anchor = document.querySelector('input[name="ancora"]:checked').value;
  const r = run(w, g, anchor, CFG);
  if (!r.graded.length) { messaggio(t("eNessuno")); return; }
  messaggio("");
  risultato = { ...r, anchor };
  const countries = Object.keys(r.structure);
  entita = countries.includes(entita) ? entita : countries[0];
  mostra();
  $("risultati").scrollIntoView({ behavior: "smooth", block: "start" });
});

// the sample employer's entities keep their names; any other file shows the country code
const nome = (c) => (CFG.entities[c] && files.paghe?.name === "sample_payroll.csv" ? CFG.entities[c] : c);

function frase(a) {
  const monthly = a.period === "month", [lo, hi] = monthly ? a.monthly : a.annual;
  return t("frase", { cur: a.currency, lo: intero(lo), hi: intero(hi), per: t(a.period) });
}

function mostra() {
  if (!risultato) return;
  $("risultati").style.display = "block";
  const countries = Object.keys(risultato.structure);
  $("avviso").textContent = risultato.unplaced ? t("avviso", { n: i18n.number(risultato.unplaced) }) : "";
  $("entita").innerHTML = countries.map((c) => `<button type="button" data-e="${esc(c)}" aria-pressed="${c === entita}">${esc(nome(c))}</button>`).join("");
  $("entita").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { entita = b.dataset.e; mostra(); }));
  const s = risultato.summary[entita], st = risultato.structure[entita];
  const below = (n, d) => (d ? n / d : NaN);
  $("kpis").innerHTML = [
    [t("kLavoratori"), i18n.number(s.workers), ""],
    [t("kSotto"), i18n.number(s.below), t("kSottoNota", { d: pct(below(s.below_women, s.women)), u: pct(below(s.below_men, s.men)) }), s.below ? "is-bad" : "is-good"],
    [t("kCosto"), soldi(s.to_min, entita), s.to_min ? t("kCostoNota", { p: pct(s.to_min_women / s.to_min) }) : ""],
    [t("kSopra"), i18n.number(s.above), s.above ? t("kSopraNota", { x: soldi(s.above_max, entita) }) : ""],
  ].map(([k, v, n, c = ""]) => `<div class="s-kpi ${c}"><div class="k">${esc(k)}</div><div class="v">${v}</div>${n ? `<div class="note">${esc(n)}</div>` : ""}</div>`).join("");

  $("gradi-sub").textContent = t("gradiSub", { c: nome(entita) });
  const grades = Object.entries(st), top = Math.max(...grades.map(([, r]) => r.max)), base = Math.min(...grades.map(([, r]) => r.min)) * 0.9;
  const at = (v) => ((v - base) / (top - base)) * 100;
  $("tab-gradi").innerHTML = `<tr><th class="l">${esc(t("hGrado"))}</th><th>${esc(t("hLavoratori"))}</th><th>${esc(t("hMin"))}</th><th>${esc(t("hMid"))}</th><th>${esc(t("hMax"))}</th><th class="l">${esc(t("hRange"))}</th><th class="l">${esc(t("hFonte"))}</th></tr>` +
    grades.map(([g, r]) => `<tr><td class="l"><b>${esc(g)}</b></td><td>${i18n.number(r.n)}</td><td>${soldi(r.min, entita)}</td><td><b>${soldi(r.mid, entita)}</b></td><td>${soldi(r.max, entita)}</td>
      <td class="l"><span class="track" aria-hidden="true" style="display:block"><span class="fill" style="left:${at(r.min)}%;width:${at(r.max) - at(r.min)}%"></span></span></td>
      <td class="l">${esc(t(r.source === "market" ? "fMarket" : "fOwn"))}</td></tr>`).join("");

  const ads = risultato.adverts.filter((a) => a.country === entita);
  $("tab-annunci").innerHTML = `<tr><th class="l">${esc(t("hRuolo"))}</th><th class="l">${esc(t("hGrado"))}</th><th>${esc(t("hPubblica"))}</th><th class="l">${esc(t("hLocale"))}</th><th class="l"><span class="s-visually-hidden">${esc(t("copia"))}</span></th></tr>` +
    ads.map((a, i) => {
      const [lo, hi] = a.period === "month" ? a.monthly : a.annual;
      return `<tr><td class="l">${esc(a.role)}</td><td class="l">${esc(a.grade)}</td><td>${esc(`${a.currency} ${intero(lo)}–${intero(hi)}`)} <span class="note">/ ${esc(t(a.period))}</span></td>
        <td class="l">${a.local ? `<span lang="${esc(CFG.ad_local[a.country].lang)}">${esc(a.local)}</span>` : `<span class="note">–</span>`}</td>
        <td class="l copia"><button type="button" class="s-btn is-small" data-i="${i}" aria-label="${esc(`${t("copia")}: ${a.role}`)}">${esc(t("copia"))}</button></td></tr>`;
    }).join("");
  $("tab-annunci").querySelectorAll("button").forEach((b) => b.addEventListener("click", async () => {
    const a = ads[Number(b.dataset.i)];
    try { await navigator.clipboard.writeText(frase(a)); $("copiato").textContent = t("copiato", { r: a.role }); }
    catch { $("copiato").textContent = `${t("copiaNo")}: ${frase(a)}`; }
  }));
}

$("scarica").addEventListener("click", () => {
  if (!risultato) return;
  const st = risultato.structure, sheets = [
    { name: t("x_gradi"), widths: [10, 8, 12, 14, 14, 14, 12, 10], rows: [[t("xPaese"), t("hGrado"), t("hLavoratori"), t("hMin"), t("hMid"), t("hMax"), t("hFonte"), t("xValuta")],
      ...Object.entries(st).flatMap(([c, gs]) => Object.entries(gs).map(([g, r]) => [c, g, r.n, Math.round(r.min), Math.round(r.mid), Math.round(r.max), t(r.source === "market" ? "fMarket" : "fOwn"), valuta(c)]))] },
    { name: t("x_annunci"), widths: [10, 30, 8, 10, 10, 12, 12, 90, 48], rows: [[t("xPaese"), t("hRuolo"), t("hGrado"), t("xValuta"), t("xPeriodo"), t("hMin"), t("hMax"), t("hPubblica"), t("hLocale")],
      ...risultato.adverts.map((a) => { const [lo, hi] = a.period === "month" ? a.monthly : a.annual; return [a.country, a.role, a.grade, a.currency, t(a.period), lo, hi, frase(a), a.local ?? ""]; })] },
    { name: t("x_sintesi"), widths: [10, 10, 10, 10, 12, 18, 18, 14, 18, 14, 16], rows: [[t("xPaese"), t("hLavoratori"), t("xDonne"), t("xUomini"), t("kSotto"), t("xSottoD"), t("xSottoU"), t("xAlMin"), t("xCostoD"), t("kSopra"), t("xSopraMax")],
      ...Object.entries(risultato.summary).map(([c, s]) => [c, s.workers, s.women, s.men, s.below, s.below_women, s.below_men, Math.round(s.to_min), Math.round(s.to_min_women), s.above, Math.round(s.above_max)])] },
    { name: t("x_lavoratori"), widths: [14, 10, 30, 8, 10, 12, 14, 14], rows: [[t("f_worker_id"), t("xPaese"), t("hRuolo"), t("hGrado"), t("xStato"), t("xCompa"), t("xAlMin"), t("xSopraMax")],
      ...risultato.graded.map((w, i) => { const p = risultato.placed[i]; return [w.worker_id, w.country, w.role, w.grade, t(`s${p.status[0].toUpperCase()}${p.status.slice(1)}`), Math.round(p.compa * 1000) / 1000, Math.round(p.to_min), Math.round(p.above_max)]; })] },
  ];
  download(writeXlsx(sheets), `${i18n.lang === "it" ? "fasce_pari_valore" : "equal_value_ranges"}.xlsx`, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
});

$("esempio").addEventListener("click", async () => {
  try {
    for (const [slot, name] of [["paghe", "sample_payroll.csv"], ["griglia", "sample_job_evaluation.csv"]]) {
      const text = await fetch(name).then((r) => r.text());
      const table = parseCsv(text);
      files[slot] = { name, ...table };
      $(`nome-${slot}`).textContent = name; $(`drop-${slot}`).classList.add("is-done");
    }
    mapping = matchColumns(files.paghe.headers, CAMPI).mapping;
    messaggio(""); disegnaMappa(); pronto();
    $("esegui").click();
  } catch (e) { messaggio(e.message); }
});

$("pulisci").addEventListener("click", () => {
  files.paghe = files.griglia = null; mapping = {}; risultato = null;
  for (const slot of ["paghe", "griglia"]) { $(`file-${slot}`).value = ""; $(`nome-${slot}`).textContent = ""; $(`drop-${slot}`).classList.remove("is-done"); }
  $("risultati").style.display = "none"; disegnaMappa(); pronto(); messaggio("");
});

["periodo", "ore", "paese"].forEach((id) => $(id).addEventListener("change", pronto));
i18n.onChange(() => { opzioni(); disegnaMappa(); mostra(); });
opzioni();
i18n.apply();
