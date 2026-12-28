// The range builder's page: payroll and role grid in, columns matched, ranges built, shown and downloaded.
// The calculations are in engine.js, checked against src/own_ranges.py on every change; this file only moves data
// between the user and them. Files are read in the page and never uploaded; a staff list stays on the device only when
// the user asks for it (shelf/).
import { run, number } from "./engine.js";
import { PAYROLL_FIELDS as CAMPI, fromShelf, toShelf, workersFrom } from "./payroll.js";
import { shelfStrip } from "./shelf/strip.js";
import { createI18n } from "./design/i18n.js";
import { readTable, parseCsv, matchColumns, download } from "./design/table.js";
import { numbers } from "./design/values.js";
import { writeXlsx } from "./design/xlsx.js";

const CFG = await fetch("./inputs.json").then((r) => r.json());

const UI = {
  en: {
    brand: "Equal-value pay ranges", eyebrow: "EU Pay Transparency Directive · Articles 4, 5 and 6",
    title: "Build pay ranges of equal value on your own payroll",
    lead: "One range per grade and country, who is paid below the minimum and what bringing them up costs, women and men apart, and the range to publish in each job advert.",
    privacy: "Use pseudonymous worker IDs. The files are read in this page and never uploaded; nothing is kept after you close it except the language, and the staff list if you choose to keep it, locked with your password. The Excel download is confidential company data.",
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
    daOrganico: "This list has roles but no grades from A to G. Add the role grid to build the ranges: step 2, the pay gap assessment, lets you download it.",
    daCambio: "Polish pay was in euro in this list: here it is in złoty, at {x} for one euro.",
    esegui: "Build the ranges", pulisci: "Clear the files", entitaLabel: "Country",
    f_worker_id: "Worker ID", f_country: "Country", f_role: "Role", f_gender: "Gender", f_base_pay: "Base pay",
    f_fte: "Full-time share (FTE)", f_weekly_hours: "Weekly hours", f_category: "Category or grade",
    extra: "Total pay and collective agreement (optional)",
    extraSub: "Amounts of the year, as paid, in the same currency as base pay. The agreement minimum is a year at full time, extra payments included.",
    f_bonus: "Bonus", f_commission: "Commission", f_shift_allowance: "Shift allowance", f_car_allowance: "Car allowance", f_benefits: "Benefits in kind",
    f_agreement_level: "Agreement level", f_agreement_min: "Agreement minimum, a year",
    tabelle: "Look the levels up in the built-in tables",
    tabelleSub: "Italy: CCNL Terziario (Confcommercio) and, for “Dirigente”, CCNL Dirigenti Terziario, June 2026. Spain: contact center agreement, 2026. Leave it off if you apply another agreement, and give the minimum as a column instead.",
    kCcnl: "Below the agreement minimum", kCcnlNota: "{x} a year to reach it, of {n} checked", kCcnlOk: "{n} checked",
    totale: "What total pay adds to the gap",
    totaleSub: "On top of base pay this country pays {x} a year ({p} of base). The ranges govern base pay only; the Directive looks at all of it.",
    totaleEsito: "Grades with a gap of 5% or more, either way: {b} in base pay, {t} in total pay, out of {n} with enough women and men.",
    totaleNessuno: "No grade here has at least {n} women and {n} men, so no gap is shown.",
    totaleNota: "Above zero favours men. The columns on the right add up to the gap in total pay: what each part of pay contributes.",
    hDU: "Women / men", hBase: "Gap, base pay", hTotale: "Gap, total pay", hDa: "from {k}",
    p_base: "base pay", p_bonus: "bonus", p_commission: "commission", p_shift_allowance: "shift allowance", p_car_allowance: "car allowance", p_benefits: "benefits",
    x_totale: "Total pay", xCcnl: "Agreement minimum", xAlCcnl: "To the agreement minimum",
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
    privacy: "Usa codici lavoratore pseudonimi. I file vengono letti in questa pagina e mai caricati; alla chiusura non resta nulla tranne la lingua, e l'organico se scegli di tenerlo, chiuso con la tua password. Il file Excel scaricato è un dato aziendale riservato.",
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
    daOrganico: "Questo organico ha i ruoli ma non i gradi da A a G. Aggiungi la griglia dei ruoli per costruire le fasce: la scarichi dal passo 2, la verifica del divario.",
    daCambio: "Nell'organico le paghe polacche erano in euro: qui sono in złoty, a {x} per un euro.",
    esegui: "Costruisci le fasce", pulisci: "Svuota i file", entitaLabel: "Paese",
    f_worker_id: "Codice lavoratore", f_country: "Paese", f_role: "Ruolo", f_gender: "Genere", f_base_pay: "Retribuzione base",
    f_fte: "Quota di tempo pieno (FTE)", f_weekly_hours: "Ore settimanali", f_category: "Categoria o grado",
    extra: "Retribuzione totale e contratto collettivo (facoltativo)",
    extraSub: "Importi dell'anno, come pagati, nella stessa valuta della retribuzione base. Il minimo contrattuale è annuo a tempo pieno, mensilità aggiuntive comprese.",
    f_bonus: "Premio", f_commission: "Provvigioni", f_shift_allowance: "Indennità di turno", f_car_allowance: "Indennità auto", f_benefits: "Benefit in natura",
    f_agreement_level: "Livello contrattuale", f_agreement_min: "Minimo contrattuale annuo",
    tabelle: "Cerca i livelli nelle tabelle incluse",
    tabelleSub: "Italia: CCNL Terziario (Confcommercio) e, per “Dirigente”, CCNL Dirigenti Terziario, giugno 2026. Spagna: contratto dei contact center, 2026. Lascia spento se applichi un altro contratto e indica il minimo in una colonna.",
    kCcnl: "Sotto il minimo contrattuale", kCcnlNota: "{x} l'anno per raggiungerlo, su {n} controllati", kCcnlOk: "{n} controllati",
    totale: "Che cosa aggiunge al divario la retribuzione totale",
    totaleSub: "Oltre alla base, in questo paese si pagano {x} l'anno ({p} della base). Le fasce riguardano solo la base; la direttiva guarda tutto.",
    totaleEsito: "Gradi con un divario del 5% o più, in un verso o nell'altro: {b} sulla base, {t} sulla retribuzione totale, su {n} con abbastanza donne e uomini.",
    totaleNessuno: "Nessun grado ha almeno {n} donne e {n} uomini: il divario non viene mostrato.",
    totaleNota: "Sopra zero è a favore degli uomini. Le colonne a destra sommano al divario totale: quanto pesa ogni voce.",
    hDU: "Donne / uomini", hBase: "Divario, base", hTotale: "Divario, totale", hDa: "da {k}",
    p_base: "base", p_bonus: "premio", p_commission: "provvigioni", p_shift_allowance: "indennità di turno", p_car_allowance: "indennità auto", p_benefits: "benefit",
    x_totale: "Retribuzione totale", xCcnl: "Minimo contrattuale", xAlCcnl: "Al minimo contrattuale",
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

const GRIGLIA = [["role", true, ["ruolo", "mansione", "job title", "position"]], ["skills", true, ["competenze", "skill"]],
  ["effort", true, ["impegno", "sforzo"]], ["responsibility", true, ["responsabilita", "responsibilities"]],
  ["working_conditions", true, ["condizioni di lavoro", "conditions", "condizioni"]]].map(([key, required, aliases]) => ({ key, required, aliases }));
const PERIODI = { pAnnuale: 1, p12: 12, p13: 13, p14: 14 };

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
const signed = (x) => (!Number.isFinite(x) ? "–" : Math.abs(x) < 0.0005 ? i18n.percent(0, 1) : `${x > 0 ? "+" : ""}${i18n.percent(x, 1)}`);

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
    disegnaMappa(); pronto(); scaffale.refresh();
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
  const riga = (c) => `<div class="s-map-row${c.required && !mapping[c.key] ? " is-missing" : ""}">
      <label class="need" for="m-${c.key}">${esc(t(`f_${c.key}`))}${c.required ? `<small>${esc(t("richiesto"))}</small>` : c.key === "role" || c.key === "category" ? `<small>${esc(t("ruoloOCategoria"))}</small>` : ""}</label>
      <select class="s-select" id="m-${c.key}" data-k="${c.key}"><option value="">${esc(t("nonUsata"))}</option>${f.headers.map((h) => `<option ${mapping[c.key] === h ? "selected" : ""}>${esc(h)}</option>`).join("")}</select></div>`;
  const extra = CAMPI.filter((c) => c.extra), aperto = $("mappa").querySelector("details")?.open ?? extra.some((c) => mapping[c.key]);
  $("mappa").innerHTML = CAMPI.filter((c) => !c.extra).map(riga).join("") +
    `<details class="extra"${aperto ? " open" : ""}><summary>${esc(t("extra"))}</summary><p class="note">${esc(t("extraSub"))}</p><div class="s-map">${extra.map(riga).join("")}</div></details>`;
  $("mappa").querySelectorAll("select").forEach((s) => s.addEventListener("change", () => { mapping[s.dataset.k] = s.value; disegnaMappa(); pronto(); }));
  $("da-organico").textContent = [f.converted && t("daCambio", { x: i18n.number(f.converted, 4) }), f.shelf && mapping.role && !mapping.category && !files.griglia && t("daOrganico")].filter(Boolean).join(" ");
  $("campo-paese").style.display = mapping.country ? "none" : "";
  $("campo-tabelle").style.display = mapping.agreement_level ? "" : "none";
  $("campo-ore").style.display = mapping.weekly_hours && !mapping.fte ? "" : "none";
}

function pronto() {
  const f = files.paghe;
  $("esegui").disabled = !(f && CAMPI.every((c) => !c.required || mapping[c.key]) && ((mapping.role && files.griglia) || mapping.category));
}

const lavoratori = () => workersFrom(files.paghe, mapping, { payments: PERIODI[$("periodo").value] || 1,
  fullTimeHours: Number($("ore").value) || 40, country: $("paese").value });
function griglia() {
  if (!files.griglia || !mapping.role) return null;
  const g = files.griglia, m = matchColumns(g.headers, GRIGLIA).mapping;
  const score = Object.fromEntries(CFG.factors.map((k) => [k, numbers(g.rows.map((r) => r[m[k]]), g.decimalComma)]));
  return g.rows.map((r) => ({ role: String(r[m.role] ?? "").trim(), ...Object.fromEntries(CFG.factors.map((k) => [k, score[k](r[m[k]])])) }))
    .filter((r) => r.role && CFG.factors.every((k) => r[k] >= 1 && r[k] <= 5));
}

$("esegui").addEventListener("click", () => {
  const w = lavoratori(), g = griglia();
  const anchor = document.querySelector('input[name="ancora"]:checked').value;
  const r = run(w, g, anchor, { ...CFG, agreements: mapping.agreement_level && $("tabelle").checked ? CFG.agreements : {} });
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

// the local text, then the collective agreement the advert has to name in Italy and Spain
const locale = (a) => [a.local, a.agreement].filter(Boolean).join("; ");
const presenti = () => CFG.parts.filter((k) => mapping[k]);

function mostraTotale() {
  const parti = presenti(), p = risultato.pay[entita], righe = Object.entries(p.grades);
  $("sez-totale").style.display = parti.length ? "" : "none";
  if (!parti.length) return;
  const somma = parti.reduce((x, k) => x + p.parts[k], 0), oltre = (x) => Math.abs(x) >= CFG.jpa;
  $("totale-sub").textContent = t("totaleSub", { x: soldi(somma, entita), p: i18n.percent(somma / p.base, 0) });
  $("totale-esito").textContent = righe.length ? t("totaleEsito", { b: righe.filter(([, r]) => oltre(r.base_gap)).length,
    t: righe.filter(([, r]) => oltre(r.total_gap)).length, n: righe.length }) : t("totaleNessuno", { n: CFG.min_cell });
  const cella = (x) => `<td${oltre(x) ? ' class="oltre"' : ""}>${signed(x)}</td>`;
  $("tab-totale").innerHTML = righe.length ? `<tr><th class="l">${esc(t("hGrado"))}</th><th>${esc(t("hDU"))}</th><th>${esc(t("hBase"))}</th><th>${esc(t("hTotale"))}</th>` +
    ["base", ...parti].map((k) => `<th class="da">${esc(t("hDa", { k: t(`p_${k}`) }))}</th>`).join("") + "</tr>" +
    righe.map(([g, r]) => `<tr><td class="l"><b>${esc(g)}</b></td><td class="du">${i18n.number(r.women)} / ${i18n.number(r.men)}</td>${cella(r.base_gap)}${cella(r.total_gap)}` +
      ["base", ...parti].map((k) => `<td class="da">${signed(r.adds[k])}</td>`).join("") + "</tr>").join("") : "";
}

function mostra() {
  if (!risultato) return;
  $("risultati").style.display = "block";
  const countries = Object.keys(risultato.structure);
  $("avviso").textContent = risultato.unplaced ? t("avviso", { n: i18n.number(risultato.unplaced) }) : "";
  $("entita").innerHTML = countries.map((c) => `<button type="button" data-e="${esc(c)}" aria-pressed="${c === entita}">${esc(nome(c))}</button>`).join("");
  $("entita").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { entita = b.dataset.e; mostra(); }));
  const s = risultato.summary[entita], st = risultato.structure[entita], ccl = risultato.agreement[entita];
  const below = (n, d) => (d ? n / d : NaN);
  $("kpis").innerHTML = [
    [t("kLavoratori"), i18n.number(s.workers), ""],
    [t("kSotto"), i18n.number(s.below), t("kSottoNota", { d: pct(below(s.below_women, s.women)), u: pct(below(s.below_men, s.men)) }), s.below ? "is-bad" : "is-good"],
    [t("kCosto"), soldi(s.to_min, entita), s.to_min ? t("kCostoNota", { p: pct(s.to_min_women / s.to_min) }) : ""],
    [t("kSopra"), i18n.number(s.above), s.above ? t("kSopraNota", { x: soldi(s.above_max, entita) }) : ""],
    ...(ccl.checked ? [[t("kCcnl"), i18n.number(ccl.below), ccl.below ? t("kCcnlNota", { x: soldi(ccl.to_floor, entita), n: i18n.number(ccl.checked) }) : t("kCcnlOk", { n: i18n.number(ccl.checked) }), ccl.below ? "is-bad" : "is-good"]] : []),
  ].map(([k, v, n, c = ""]) => `<div class="s-kpi ${c}"><div class="k">${esc(k)}</div><div class="v">${v}</div>${n ? `<div class="note">${esc(n)}</div>` : ""}</div>`).join("");

  $("gradi-sub").textContent = t("gradiSub", { c: nome(entita) });
  const grades = Object.entries(st), top = Math.max(...grades.map(([, r]) => r.max)), base = Math.min(...grades.map(([, r]) => r.min)) * 0.9;
  const at = (v) => ((v - base) / (top - base)) * 100;
  $("tab-gradi").innerHTML = `<tr><th class="l">${esc(t("hGrado"))}</th><th>${esc(t("hLavoratori"))}</th><th>${esc(t("hMin"))}</th><th>${esc(t("hMid"))}</th><th>${esc(t("hMax"))}</th><th class="l">${esc(t("hRange"))}</th><th class="l">${esc(t("hFonte"))}</th></tr>` +
    grades.map(([g, r]) => `<tr><td class="l"><b>${esc(g)}</b></td><td>${i18n.number(r.n)}</td><td>${soldi(r.min, entita)}</td><td><b>${soldi(r.mid, entita)}</b></td><td>${soldi(r.max, entita)}</td>
      <td class="l"><span class="track" aria-hidden="true" style="display:block"><span class="fill" style="left:${at(r.min)}%;width:${at(r.max) - at(r.min)}%"></span></span></td>
      <td class="l">${esc(t(r.source === "market" ? "fMarket" : "fOwn"))}</td></tr>`).join("");

  mostraTotale();

  const ads = risultato.adverts.filter((a) => a.country === entita);
  $("tab-annunci").innerHTML = `<tr><th class="l">${esc(t("hRuolo"))}</th><th class="l">${esc(t("hGrado"))}</th><th>${esc(t("hPubblica"))}</th><th class="l">${esc(t("hLocale"))}</th><th class="l"><span class="s-visually-hidden">${esc(t("copia"))}</span></th></tr>` +
    ads.map((a, i) => {
      const [lo, hi] = a.period === "month" ? a.monthly : a.annual;
      return `<tr><td class="l">${esc(a.role)}</td><td class="l">${esc(a.grade)}</td><td>${esc(`${a.currency} ${intero(lo)}–${intero(hi)}`)} <span class="note">/ ${esc(t(a.period))}</span></td>
        <td class="l">${a.local ? `<span lang="${esc(CFG.ad_local[a.country].lang)}">${esc(locale(a))}</span>` : `<span class="note">–</span>`}</td>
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
    { name: t("x_annunci"), widths: [10, 30, 8, 10, 10, 12, 12, 90, 90], rows: [[t("xPaese"), t("hRuolo"), t("hGrado"), t("xValuta"), t("xPeriodo"), t("hMin"), t("hMax"), t("hPubblica"), t("hLocale")],
      ...risultato.adverts.map((a) => { const [lo, hi] = a.period === "month" ? a.monthly : a.annual; return [a.country, a.role, a.grade, a.currency, t(a.period), lo, hi, frase(a), locale(a)]; })] },
    { name: t("x_sintesi"), widths: [10, 10, 10, 10, 12, 18, 18, 14, 18, 14, 16], rows: [[t("xPaese"), t("hLavoratori"), t("xDonne"), t("xUomini"), t("kSotto"), t("xSottoD"), t("xSottoU"), t("xAlMin"), t("xCostoD"), t("kSopra"), t("xSopraMax")],
      ...Object.entries(risultato.summary).map(([c, s]) => [c, s.workers, s.women, s.men, s.below, s.below_women, s.below_men, Math.round(s.to_min), Math.round(s.to_min_women), s.above, Math.round(s.above_max)])] },
    { name: t("x_lavoratori"), widths: [14, 10, 30, 8, 10, 12, 14, 14, 18, 18], rows: [[t("f_worker_id"), t("xPaese"), t("hRuolo"), t("hGrado"), t("xStato"), t("xCompa"), t("xAlMin"), t("xSopraMax"), t("xCcnl"), t("xAlCcnl")],
      ...risultato.graded.map((w, i) => { const p = risultato.placed[i]; return [w.worker_id, w.country, w.role, w.grade, t(`s${p.status[0].toUpperCase()}${p.status.slice(1)}`), Math.round(p.compa * 1000) / 1000, Math.round(p.to_min), Math.round(p.above_max), p.floor === null ? "" : Math.round(p.floor), Math.round(p.to_floor)]; })] },
  ];
  const parti = presenti(), pc = (x) => Math.round(x * 10000) / 10000;
  if (parti.length) sheets.splice(1, 0, { name: t("x_totale"), widths: [10, 8, 10, 10, 16, 16, ...parti.map(() => 16), 16],
    rows: [[t("xPaese"), t("hGrado"), t("xDonne"), t("xUomini"), t("hBase"), t("hTotale"), ...["base", ...parti].map((k) => t("hDa", { k: t(`p_${k}`) }))],
      ...Object.entries(risultato.pay).flatMap(([c, x]) => Object.entries(x.grades).map(([g, r]) => [c, g, r.women, r.men, pc(r.base_gap), pc(r.total_gap),
        ...["base", ...parti].map((k) => pc(r.adds[k]))]))] });
  download(writeXlsx(sheets), `${i18n.lang === "it" ? "fasce_pari_valore" : "equal_value_ranges"}.xlsx`, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
});

$("esempio").addEventListener("click", async () => {
  try {
    for (const [slot, name] of [["paghe", "sample_payroll.csv"], ["griglia", "sample_job_evaluation.csv"]]) {
      const text = await fetch(name).then((r) => r.text());
      const table = parseCsv(text);
      files[slot] = { name, sample: true, ...table };
      $(`nome-${slot}`).textContent = name; $(`drop-${slot}`).classList.add("is-done");
    }
    mapping = matchColumns(files.paghe.headers, CAMPI).mapping;
    $("tabelle").checked = true;      // the sample's levels are those of the built-in tables
    messaggio(""); disegnaMappa(); pronto(); scaffale.refresh();
    $("esegui").click();
  } catch (e) { messaggio(e.message); }
});

$("pulisci").addEventListener("click", () => {
  files.paghe = files.griglia = null; mapping = {}; risultato = null; $("tabelle").checked = false;
  for (const slot of ["paghe", "griglia"]) { $(`file-${slot}`).value = ""; $(`nome-${slot}`).textContent = ""; $(`drop-${slot}`).classList.remove("is-done"); }
  $("risultati").style.display = "none"; disegnaMappa(); pronto(); messaggio(""); scaffale.refresh();
});

// ---- the staff list kept on this device for all the HR tools ------------------------------------------------
const scaffale = shelfStrip({ at: $("shelf"), i18n,
  current: () => files.paghe && { ...toShelf(files.paghe, mapping, { payments: PERIODI[$("periodo").value], country: $("paese").value.trim().toUpperCase(), rate: CFG.eur_pln }), sample: files.paghe.sample },
  use: (list) => {
    const p = fromShelf(list, CFG);
    files.paghe = { ...p.file, shelf: true, converted: p.converted };
    mapping = p.mapping; risultato = null; $("risultati").style.display = "none"; $("tabelle").checked = false;
    // the sample's grid scores the sample's roles
    if (files.griglia?.sample) { files.griglia = null; $("nome-griglia").textContent = ""; $("drop-griglia").classList.remove("is-done"); }
    $("file-paghe").value = ""; $("nome-paghe").textContent = p.file.name; $("drop-paghe").classList.add("is-done");
    $("periodo").value = Object.keys(PERIODI).find((k) => PERIODI[k] === p.payments) || "pAnnuale";
    $("paese").value = p.country || "IT";
    messaggio(""); disegnaMappa(); pronto();
    $("passo-colonne").scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  } });

["periodo", "ore", "paese"].forEach((id) => $(id).addEventListener("change", pronto));
i18n.onChange(() => { opzioni(); disegnaMappa(); mostra(); });
opzioni();
i18n.apply();
