# Rate Card (Governed — Real Sourced Values)

Backs `scripts/rate_card.py`. Every value here is `CONFIRMED` and traceable to a specific
Qualitech document — never edit a number in `rate_card.py` without updating both the value and
the source note here.

## LAB service line — Qualitech Laboratory Price List

**Source**: `2.LAB Price List 2025.pdf`, effective 14-Jan-2025, signed Apichit Sukprasert
(Laboratory Manager). All prices THB, excl. VAT unless noted. Full list is in
`scripts/rate_card.py::LAB_PRICE_LIST_2025` — this section is the human-readable index.

Categories priced: Tensile Test, Bend Test, Macrostructure Analysis, Hardness Test, Impact Test
(by temperature band, base metal vs. weld coupon), Fracture Test, PMI/OES, Chemical Composition,
Microstructure Analysis, Replica Test (lab and on-site), Ferric Chloride / Pitting / Intergranular
Corrosion Tests, Stud Weld / Shear / Slip Tests, Welding Inspection (CSWIP 3.1, CWI, VT-II, WPS/PQR
document review and sign-off).

**Standard terms from this price list** (apply as defaults unless a specific TOR overrides them):
- Payment: 100% before report release, bank transfer or cash
- Overdue interest: 15% per year
- Quotation validity: 30 days
- Urgent testing (result within 8 working hours) or urgent report (within 24 hours): +100% surcharge

## Labor day rates — general/engineering roles

**Source**: `RBI_BidPriceWorkbook_Qualitech_v2.0.xlsx`, CONFIG tab, PR 1191001085 (RBI Assessment,
PRP & ERP Platforms, PTT PCL). These are **real, filled-in rates from an actual submitted bid
workbook**, not a template placeholder. THB/day, excl. VAT.

| Role | Day Rate (THB) | Note |
|---|---|---|
| Project Manager | 13,000 | API 580 cert; 5+ yr RBI experience |
| Lead Engineer | 12,000 | Methodology owner |
| Corrosion / Materials Specialist | 11,500 | API 571/570 |
| Engineer (data & modelling) | 9,000 | Mid-level |
| QA / Technical Reviewer | 10,000 | Senior, independent review |
| Technical Writer | 6,500 | Report assembly |
| Admin / Coordinator | 4,500 | Part-time throughout |

These are RBI-project rates; treat them as a reasonable general engineering-labor benchmark for
similar-seniority roles on other project types, not as NDT field-team rates (see below).

## Commercial parameters

**Source**: same RBI workbook CONFIG tab.

| Parameter | Value |
|---|---|
| Overhead % (of TDC) | 12.0% |
| Contingency % (of TDC) | 5.0% (raise to 8% if data gaps confirmed at kickoff) |
| Target Gross Profit % | 22.0% (on selling price, not cost — markup factor = 1/(1-GP%)) |
| Minimum acceptable GP % | 15.0% (floor) |
| VAT % | 7.0% (Thai VAT) |

## NDT field-team day rates — NOT YET AVAILABLE

**Source**: `MOC26_PricingFramework.xlsx` / `MOC26_Pricing_Workbook_v2.xlsx` (Mini TA MOC26
Inspection Package, SCG Chemicals). This workbook defines the exact team categories Qualitech
prices NDT field work under, but **every rate cell is explicitly a blank `[ENTER RATE]` template
placeholder** — the workbook itself says "DO NOT invent rates." The team categories that need real
rates filled in before this section can be marked `CONFIRMED`:

IRIS Team, ECT/Eddy Current Team (straight tube), ECT/Eddy Current Team (U-tube 15.9mm), RFT Team
(smooth tube), RFT Team (low-fin tube), PAUT Team (premium — ASNT Level II/III), RVI/Borescope
Team (day shift + mandatory night shift), Replica/Metallographic Team, Hardness Testing Team,
Ferrite Number Measurement Team, UTM/Visual Inspection Team, plus support roles: Safety Lead, Hole
Watchman, Document Reporter, API Inspector.

`scripts/rate_card.py::NDT_FIELD_TEAM_DAY_RATES_THB` holds these as explicit `None` — `lookup_labor_rate()`
returns `None` for these keys, and callers must treat that as "no rate available," never default
to 0 or another role's rate.

## Recurring commercial defaults observed across real Qualitech/PTT TORs

Cross-checked against the actual PTT Water Spray TOR (SAP PR 1121000906, Rev.3) and the BCP AIMS
bid workbook. These recur often enough to use as defaults when a specific TOR is silent, but the
TOR's own stated value always wins if different:

| Parameter | Typical value | Source |
|---|---|---|
| Performance bond | 10% of contract value | PTT TOR 1121000906 §13.1 |
| Liquidated damages | 0.1% of undelivered value per day late | PTT TOR 1121000906 §11 |
| Defects warranty period | ≥365 days from acceptance, 30-day repair window | PTT TOR 1121000906 §12 |
| Bid validity | ≥90 days from submission | PTT TOR 1121000906 §5.1 |
| Advance payment | None (0%) — common on PTT gas-plant work | PTT TOR 1121000906 §14 |
