"""
Every assumption the model uses, in one place, with its source. The workbook's Settings sheet is
written from this file, so the Python pipeline and the Excel model start from the same numbers.
"""
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SOURCE_EMPLOYEES = DATA / "source" / "employees.csv"
SOURCE_EVALUATION = DATA / "source" / "job_evaluation.csv"
ISCO_MAP = DATA / "isco_map.csv"
EUROSTAT = DATA / "raw" / "eurostat"
DELIVERABLES = ROOT / "deliverables"
REPORTS = ROOT / "reports"
TABLEAU = ROOT / "tableau"
SITE = ROOT / "site"

# The organisation analysed in hr-people-analytics, and the job evaluation scored in
# pay-transparency-readiness-kit: same files, pinned by checksum.
SOURCE_REPO = "https://github.com/D0M3N1C0X/hr-people-analytics"
SOURCE_COMMIT = "201495b"
SOURCE_SHA256 = "372723241e92aa3d233c9298f8a0d2e713e72ff8f0c989e24a7bf743fc7da79c"
KIT_REPO = "https://github.com/D0M3N1C0X/pay-transparency-readiness-kit"
KIT_COMMIT = "e0c7bef"
EVALUATION_SHA256 = "7c4b4ee03db9481893374b9100c8b4a75c4a44b1688b20f9b726df2874c628b0"

# The minimum pay of Italy's CCNL Terziario (Confcommercio) by level, as controlli-cedolini reconstructs it from
# the signatories' circular: same file, pinned by checksum.
CCNL_TERZIARIO = DATA / "source" / "ccnl_terziario.csv"
CCNL_REPO = "https://github.com/D0M3N1C0X/controlli-cedolini"
CCNL_COMMIT = "93d3b00"
CCNL_SHA256 = "8ee52ec44586e519f530e7b73d6985b836647fa0bbfcec30992d30c1de1818b0"
CCNL_MAP = DATA / "ccnl_map.csv"
# The agreement for Italian executives in the same sector (Confcommercio-Manageritalia), renewed on 5 November 2025:
# one minimum, no levels. And Spain's national contact center agreement, the one the Barcelona entity applies.
CCNL_DIRIGENTI = DATA / "source" / "ccnl_dirigenti_terziario.csv"
CONVENIO = DATA / "source" / "convenio_contact_center.csv"
CONVENIO_MAP = DATA / "convenio_map.csv"

# Bonus, commission and allowances of the same people: the kit's payroll extract, same file, pinned by checksum.
PAYROLL_EXTRACT = DATA / "source" / "payroll_extract.csv"
EXTRACT_COMMIT = "3e37237"
EXTRACT_SHA256 = "647531fa917a4f746f674e2313533d4b6528570de3eae5a7d821c7db297b6a93"

SNAPSHOT = date(2026, 6, 30)          # workers on the payroll that day, as in the kit
ENTITIES = {"IT": "IT · Milan", "PL": "PL · Kraków", "DE": "DE · Munich", "ES": "ES · Barcelona"}
DEPARTMENTS = ["Customer Service", "Operations", "Tech", "Sales", "Finance", "HR"]
LEVELS = ["L1", "L2", "L3", "L4", "L5", "L6"]

# ---- Job evaluation (as in the kit) -----------------------------------------------------------
FACTORS = ["skills", "effort", "responsibility", "working_conditions"]
FACTOR_WEIGHTS = {"skills": 35, "effort": 15, "responsibility": 35, "working_conditions": 15}
# Grades are the kit's categories of workers of equal value: point bands, lower limit inclusive.
GRADES = [(100, "A"), (160, "B"), (200, "C"), (250, "D"), (300, "E"), (340, "F"), (400, "G")]
REFERENCE_GRADE = "D"

# ---- Market: Eurostat Structure of Earnings Survey 2022 ------------------------------------------
# Mean annual gross earnings by occupation (ISCO-08 major group), enterprises with 10+ employees,
# NACE B-S excluding O (earn_ses22_28). Base pay = earnings minus annual bonuses (indicator BNS), after giving
# back the extra monthly payments (EXTRA_PAYMENTS below) that Eurostat counts among the bonuses.
# Values in national currency, so Poland is priced in zloty.
MARKET_TABLE = "earn_ses22_28"
SIZE_TABLE = "earn_ses22_32"          # same, by enterprise size class
INDEX_TABLE = "lc_lci_r2_a"           # labour cost index, wages and salaries (D11), NACE B-S, 2020=100
MARKET_YEAR = 2022
INDEX_LATEST = 2025
# Large-employer premium: the entities employ 500-1,200 people. Eurostat publishes earnings for
# enterprises of 1,000+ for Germany, Spain and Poland but not Italy (confidential), so one premium,
# the median ratio of 1,000+ to 10+ earnings over these occupations, applies to all four.
PREMIUM_COUNTRIES = ["DE", "ES", "PL"]
PREMIUM_OCCUPATIONS = ["OC1", "OC2", "OC3", "OC4"]
# Eurostat's bonuses hold every payment not made in each pay period, "13th or 14th-month payments" included. In Italy
# and Spain those are base pay: a salary there is quoted for the year with them inside, as this company's are. Taken
# back into base pay: Italy's thirteenth month (every national agreement has it), Spain's two pagas extraordinarias
# (Estatuto de los Trabajadores, art. 31). Italy's fourteenth and Germany's customary thirteenth depend on the
# agreement or the employer and stay in the bonuses, so those two levels lean low.
EXTRA_PAYMENTS = {"IT": 1, "PL": 0, "DE": 0, "ES": 2}
# From 2025 to the snapshot: half a year at each country's 2024-2025 growth. Illustrative.
UPDATE_YEARS = 0.5

EUR_PLN = 4.2568                      # ECB euro reference rate, monthly average June 2026
CURRENCY = {"IT": "EUR", "PL": "PLN", "DE": "EUR", "ES": "EUR"}

# ---- Pay policy (the client's choices; illustrative defaults) --------------------------------------
POSITIONING = {"IT": 1.00, "PL": 1.00, "DE": 1.00, "ES": 1.00}   # midpoint vs large-employer market
# The country level is set on the non-managerial grades: ISCO major group 1 puts every manager in one
# average, from a shop manager to an Italian dirigente, so it is a poor yardstick for grades F and G,
# which follow the grade index instead.
LEVEL_GRADES = ["A", "B", "C", "D", "E"]
# Each grade's midpoint at least this much above the one below. Grades cut across job levels, so
# the current bands alone can leave two adjacent grades almost level (B and C here).
MIN_PROGRESSION = 0.08
# Range spread (maximum / minimum - 1) by grade: narrower at entry grades, wider at the top.
SPREAD = {"A": 0.30, "B": 0.30, "C": 0.30, "D": 0.40, "E": 0.40, "F": 0.50, "G": 0.60}

# ---- Legal floors: no range may start below what the law or the collective agreement requires ---------------
# Statutory minimum wages in force in 2026, as each law states them, and the full-time year they are converted on.
# Italy has no statutory minimum: its floor is the sector agreement, by level (CCNL_* above).
STATUTORY_MINIMUM = {
    "PL": {"amount": 4_806, "per": "month", "periods": 12, "source": "Council of Ministers regulation of 11 Sept 2025"},
    "DE": {"amount": 13.90, "per": "hour", "periods": 40 * 52, "source": "Fünfte Mindestlohnanpassungsverordnung"},
    "ES": {"amount": 1_221, "per": "month", "periods": 14, "source": "Real Decreto 126/2026, 14 payments"},
}
# The CCNL minimum is monthly over 14 payments (13th and 14th month). The tranche in force on the snapshot, and the
# latest one the table holds: a range set in mid-2026 must still clear the agreement in 2027.
CCNL_PAYMENTS = 14
CCNL_TRANCHE = "minimo_2025_11"
CCNL_TRANCHE_LATEST = "minimo_2027_02"
# In data/ccnl_map.csv, the level that means the executives' agreement; its minimum on the snapshot and at each review.
EXECUTIVE = "Dirigente"
EXECUTIVE_DATES = ["2026-01-01", "2027-01-01", "2028-01-01"]
AGREEMENTS = {"IT": "CCNL Terziario (Confcommercio)", "ES": "Convenio estatal de contact center"}
EXECUTIVE_AGREEMENT = "CCNL Dirigenti Terziario (Confcommercio-Manageritalia)"

# ---- Implementation: two pay reviews (illustrative policy; the client sets every number) ---------------------
# Ranges move with each country's 2025 labour cost growth at every review. The merit budget is a share of payroll per
# country, the one workforce-cost-model plans for January 2027 (its config.py at commit WCM_COMMIT); the matrix
# decides who gets more of it: higher performance and lower position in the range, more. Then anyone still below
# the minimum is lifted by CATCH_UP[k] of the remaining gap; pay above the maximum takes its merit as a lump sum.
WCM_REPO = "https://github.com/D0M3N1C0X/workforce-cost-model"
WCM_COMMIT = "31bfcd6"
REVIEWS = ["Jan 2027", "Jan 2028"]
MERIT_BUDGET = {"IT": 0.025, "PL": 0.050, "DE": 0.030, "ES": 0.030}
CATCH_UP = [0.5, 1.0]                 # share of the gap to the minimum closed at each review: all of it by the second
# Position in the range by compa-ratio against the moved midpoint: below LOW, up to HIGH, above HIGH.
ZONE_LOW, ZONE_HIGH = 0.90, 1.10
# Merit multiplier by performance rating (1-5, from the HRIS) and zone: low, middle, high.
MERIT_MATRIX = {5: (1.8, 1.4, 1.0), 4: (1.4, 1.1, 0.8), 3: (1.1, 0.9, 0.6), 2: (0.5, 0.3, 0.0), 1: (0.0, 0.0, 0.0)}
# Employer on-costs per euro of pay, below the contribution ceilings: workforce-cost-model's loaded factor
# (Italy with TFR). Above a ceiling an increase costs less, so these are an upper bound.
ON_COST = {"IT": 0.2381 + 0.0600 + 1 / 13.5,
           "PL": 0.0976 + 0.0650 + 0.0167 + 0.0245 + 0.0010 + 0.0150 * 0.5,
           "DE": 0.093 + 0.013 + 0.073 + 0.0145 + 0.018 + 0.0015 + 0.0044 + 0.0108,
           "ES": 0.2360 + 0.0075 + 0.0550 + 0.0020 + 0.0060 + 0.0150}

# ---- Gender pay gap by category of equal value (Article 9) -----------------------------------------------
# As in pay-transparency-readiness-kit: a gap of 5% or more in a category, unexplained, triggers a joint pay
# assessment (Article 10(1)); a category with fewer than MIN_CELL women or men is not reported, to protect people.
# Here on full-time base pay, the part of pay the ranges govern; the kit measures total hourly pay.
JPA_THRESHOLD = 0.05
MIN_CELL = 5

# ---- Total pay: what the ranges leave out -------------------------------------------------------------------
# Pay in Article 3(1)(a) is base pay and every other consideration, in cash or in kind. The company's rules, as
# pay-transparency-readiness-kit applies them to the same people: a target bonus by level, a sales commission, a car
# allowance for the two top levels. Levels L3 to L6 are grades D to G, so the bonus already follows the grade.
BONUS_TARGET = {"A": 0.0, "B": 0.0, "C": 0.0, "D": 0.05, "E": 0.08, "F": 0.12, "G": 0.20}
COMMISSION_TARGET = 0.15              # of base pay at an average territory, Sales only
COMMISSION_FAMILY = "Sales"
CAR_ALLOWANCE = {"IT": 6000, "PL": 4200, "DE": 7200, "ES": 5400}   # EUR a year
CAR_GRADES = ["F", "G"]
COMPONENTS = ["bonus", "commission", "shift_allowance", "car_allowance"]
# Benefits in kind, a full-time year in euro: the payroll extract has none, so this is an illustrative plan, the same
# for everyone in a country, set at a legal or agreement amount where there is one (sources in docs/verification.md).
# flat = euro a year; pension = employer contribution as a share of base pay.
WORKING_DAYS = 220
BENEFITS = {
    "IT": {"meals": 10 * WORKING_DAYS, "health": 13 * 12, "pension": 0.0155},     # Fondo EST and Fon.Te
    "PL": {"meals": 0, "health": 1200 / EUR_PLN, "pension": 0.015},               # PPK
    "DE": {"meals": 50 * 12, "health": 0, "pension": 0.02},                       # EUR 50 a month in kind
    "ES": {"meals": 11 * WORKING_DAYS, "health": 500, "pension": 0.0},
}
QUADRI_HEALTH = 390                   # QuAS instead of Fondo EST
# Italian executives: what the employer pays into the agreement's own funds, instead of Fondo EST and Fon.Te.
EXECUTIVE_FUNDS = {
    "Mario Negri (pension)": round(59_224.54 * (0.1286 + 0.0252), 2),
    "Antonio Pastore (insurance)": 4_856.45,
    "Fasdac (health)": round(45_940 * 0.0529, 2),
    "CFMT (training)": 308.00,
    "Welfare credit": 1_500.00,
}

# ---- Job advertisements (Article 5) ------------------------------------------------------------------
AD_STEP = {"EUR": 500, "PLN": 1000}   # annual ranges rounded outwards to this step
AD_MONTHLY_STEP = 100                 # Poland advertises monthly gross pay, rounded outwards
AD_PERIOD = {"IT": "year", "PL": "month", "DE": "year", "ES": "year"}
# The same range as the country's job market writes it, in its language: prefix, thousands separator, suffix.
# Italy quotes the RAL (gross annual pay), Poland monthly gross in zloty with a space between thousands, Germany and
# Spain annual gross with a point. The wording follows the period above: change the two together.
AD_LOCAL = {
    "IT": {"lang": "it", "prefix": "RAL ", "sep": ".", "suffix": " € lordi annui, tempo pieno",
           "why": "La fascia dipende dal grado del ruolo nella nostra valutazione delle posizioni, neutra rispetto "
                  "al genere; il punto di partenza dipende dall'esperienza pertinente."},
    "PL": {"lang": "pl", "prefix": "", "sep": " ", "suffix": " zł brutto miesięcznie, pełny etat",
           "why": "Widełki wynikają z kategorii stanowiska w naszym neutralnym płciowo wartościowaniu stanowisk; "
                  "wynagrodzenie początkowe zależy od odpowiedniego doświadczenia."},
    "DE": {"lang": "de", "prefix": "", "sep": ".", "suffix": " € brutto pro Jahr, Vollzeit",
           "why": "Die Spanne ergibt sich aus der Stufe der Stelle in unserer geschlechtsneutralen Stellenbewertung; "
                  "der Einstieg richtet sich nach der einschlägigen Berufserfahrung."},
    "ES": {"lang": "es", "prefix": "", "sep": ".", "suffix": " € brutos anuales, jornada completa",
           "why": "La banda depende del grado del puesto en nuestra valoración de puestos, neutra en cuanto al "
                  "género; el punto de partida depende de la experiencia relevante."},
}
# What the advert adds after the range, in the same language: the variable pay at target, the car allowance, and the
# collective agreement with the role's level, which Italy (D.Lgs. 96/2026, art. 5) and Spain (Ley 3/2023, art. 5 g)
# ask for. {p} is a percentage, {n} an amount, {l} a level.
AD_PACKAGE = {
    "IT": {"bonus": "premio obiettivo {p}%", "commission": "provvigioni a obiettivo {p}%",
           "car": "indennità auto {n} € l'anno", "agreement": "CCNL Terziario Confcommercio, livello {l}",
           "executive": "CCNL Dirigenti Terziario"},
    "PL": {"bonus": "premia docelowa {p}%", "commission": "prowizja docelowa {p}%",
           "car": "dodatek samochodowy {n} zł miesięcznie", "agreement": "", "executive": ""},
    "DE": {"bonus": "Zielbonus {p} %", "commission": "Zielprovision {p} %",
           "car": "Kfz-Zulage {n} € im Jahr", "agreement": "", "executive": ""},
    "ES": {"bonus": "bonus objetivo {p} %", "commission": "comisión objetivo {p} %",
           "car": "complemento de coche {n} € al año", "agreement": "Convenio estatal de contact center, nivel {l}",
           "executive": ""},
}
